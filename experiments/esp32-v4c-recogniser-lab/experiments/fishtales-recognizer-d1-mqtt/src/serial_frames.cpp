#include <Arduino.h>
#include <atomic>
#include <cstring>
#include "serial_frames.h"
#include "recognizer.h"
#include "telemetry.h"

namespace {
std::atomic<uint32_t> sent{0}, skipped{0}, lastSequence{0};
std::atomic<uint32_t> recognized{0}, eventMessages{0}, scoreMessages{0}, maxRecognizeCycles{0};
constexpr const char *eventNames[] = {"", "game_start", "ball_lock", "multiball", "extra_ball", "video_mode", "game_over"};

uint32_t cycleCount() {
    uint32_t value;
    asm volatile("rsr.ccount %0" : "=a"(value));
    return value;
}

#if DMD_EXPORT_VALIDATION_FRAMES
void putU32(uint8_t *out, uint32_t value) {
    for (int byte = 0; byte < 4; ++byte)
        out[byte] = static_cast<uint8_t>(value >> (24 - 8 * byte));
}

#endif

void sendFrames(void *context) {
    const auto queue = static_cast<QueueHandle_t>(context);
    DmdSnapshot frame;
    uint32_t previous = 0;
    fishtales::Recognizer recognizer;
    while (xQueueReceive(queue, &frame, portMAX_DELAY) == pdTRUE) {
        skipped += (frame.sequence - previous) / DMD_SERIAL_STRIDE - 1;
        previous = frame.sequence;
        const uint32_t started = cycleCount();
        const auto update = recognizer.observe(frame.pixels, frame.elapsedUs / 1000);
        const uint32_t elapsed = cycleCount() - started;
        if (elapsed > maxRecognizeCycles) maxRecognizeCycles = elapsed;
        ++recognized;
        if (update.event == fishtales::Event::GameOver && update.finalScoreFromBonus) {
            queueTelemetry(true, "{\"version\":\"0.1\",\"type\":\"game_over\",\"sequence\":%lu,\"elapsed_us\":%lu,\"ball\":%u,\"final_score\":%lu,\"final_score_source\":\"score_plus_total_bonus\",\"base_score\":%lu,\"bonus_total\":%lu,\"bonus_sequences\":%u}",
                          static_cast<unsigned long>(frame.sequence),
                          static_cast<unsigned long>(frame.elapsedUs), unsigned(update.ball),
                          static_cast<unsigned long>(update.score),
                          static_cast<unsigned long>(update.score - update.bonusTotal),
                          static_cast<unsigned long>(update.bonusTotal), update.bonusSequences);
            ++eventMessages;
        } else if (update.event == fishtales::Event::GameOver && update.finalScoreValid) {
            queueTelemetry(true, "{\"version\":\"0.1\",\"type\":\"game_over\",\"sequence\":%lu,\"elapsed_us\":%lu,\"ball\":%u,\"final_score\":%lu,\"final_score_source\":\"post_bonus_display\"}",
                          static_cast<unsigned long>(frame.sequence),
                          static_cast<unsigned long>(frame.elapsedUs), unsigned(update.ball),
                          static_cast<unsigned long>(update.score));
            ++eventMessages;
        } else if (update.event != fishtales::Event::None) {
            queueTelemetry(true, "{\"version\":\"0.1\",\"type\":\"%s\",\"sequence\":%lu,\"elapsed_us\":%lu,\"ball\":%u}",
                          eventNames[static_cast<unsigned>(update.event)],
                          static_cast<unsigned long>(frame.sequence),
                          static_cast<unsigned long>(frame.elapsedUs), unsigned(update.ball));
            ++eventMessages;
        }
        if (update.scoreUpdated) {
            queueTelemetry(true, "{\"version\":\"0.1\",\"type\":\"score\",\"sequence\":%lu,\"elapsed_us\":%lu,\"ball\":%u,\"score\":%lu}",
                          static_cast<unsigned long>(frame.sequence),
                          static_cast<unsigned long>(frame.elapsedUs), unsigned(update.ball),
                          static_cast<unsigned long>(update.score));
            ++scoreMessages;
        }
#if DMD_EXPORT_VALIDATION_FRAMES
        uint8_t record[4 + 16 + sizeof(frame.pixels)] = {0xFA, 0xD9, 0x4D, 0x21, 'D', 'M', 'D', 0};
        putU32(record + 8, frame.sequence);
        putU32(record + 12, frame.elapsedUs);
        putU32(record + 16, frame.crc);
        memcpy(record + 20, frame.pixels, sizeof(frame.pixels));
        if (Serial.write(record, sizeof(record)) == sizeof(record)) ++sent;
#endif
        lastSequence = previous;
    }
    vTaskDelete(nullptr);
}
} // namespace

bool startSerialFrames(QueueHandle_t snapshots) {
    return xTaskCreatePinnedToCore(sendFrames, "dmd-uart", 4096, snapshots, 1, nullptr, 0) == pdPASS;
}

void reportSerialFrames() {
    Serial.printf("Recognizer v0.1: samples=%lu maxCycles=%lu events=%lu scores=%lu\n",
        static_cast<unsigned long>(recognized.load()), static_cast<unsigned long>(maxRecognizeCycles.load()),
        static_cast<unsigned long>(eventMessages.load()), static_cast<unsigned long>(scoreMessages.load()));
    Serial.printf("USB frames: sent=%lu overwritten=%lu latest=%lu\n",
        static_cast<unsigned long>(sent.load()), static_cast<unsigned long>(skipped.load()),
        static_cast<unsigned long>(lastSequence.load()));
}
