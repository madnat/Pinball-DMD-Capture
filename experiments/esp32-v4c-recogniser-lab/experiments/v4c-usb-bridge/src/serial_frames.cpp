#include <Arduino.h>
#include <atomic>
#include <cstring>
#include "serial_frames.h"

namespace {
std::atomic<uint32_t> sent{0}, skipped{0}, lastSequence{0};

void putU32(uint8_t *out, uint32_t value) {
    for (int byte = 0; byte < 4; ++byte)
        out[byte] = static_cast<uint8_t>(value >> (24 - 8 * byte));
}

void sendFrames(void *context) {
    const auto queue = static_cast<QueueHandle_t>(context);
    DmdSnapshot frame;
    uint32_t previous = 0;
    while (xQueueReceive(queue, &frame, portMAX_DELAY) == pdTRUE) {
        skipped += (frame.sequence - previous) / DMD_SERIAL_STRIDE - 1;
        previous = frame.sequence;
        uint8_t record[4 + 16 + sizeof(frame.pixels)] = {0xFA, 0xD9, 0x4D, 0x21, 'D', 'M', 'D', 0};
        putU32(record + 8, frame.sequence);
        putU32(record + 12, frame.elapsedUs);
        putU32(record + 16, frame.crc);
        memcpy(record + 20, frame.pixels, sizeof(frame.pixels));
        if (Serial.write(record, sizeof(record)) == sizeof(record)) ++sent;
        lastSequence = previous;
    }
    vTaskDelete(nullptr);
}
} // namespace

bool startSerialFrames(QueueHandle_t snapshots) {
    return xTaskCreatePinnedToCore(sendFrames, "dmd-uart", 4096, snapshots, 1, nullptr, 0) == pdPASS;
}

void reportSerialFrames() {
    Serial.printf("USB frames: sent=%lu overwritten=%lu latest=%lu\n",
        static_cast<unsigned long>(sent.load()), static_cast<unsigned long>(skipped.load()),
        static_cast<unsigned long>(lastSequence.load()));
}
