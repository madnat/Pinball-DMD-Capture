#ifdef DMD_SPI_FORWARD
#include <driver/spi_slave.h>
#include <esp_attr.h>
#include <soc/gpio_struct.h>
#include "dmd_spi_link.h"

static void fatal(const char *message) {
    Serial.println(message);
    abort();
}

#include "dmd_ws_sender.h"

namespace {
DMA_ATTR dmd_spi::Frame frame;

void IRAM_ATTR readyHigh(spi_slave_transaction_t *) {
    GPIO.out_w1ts = 1UL << dmd_spi::ready;
}

void IRAM_ATTR readyLow(spi_slave_transaction_t *) {
    GPIO.out_w1tc = 1UL << dmd_spi::ready;
}
}

void setup() {
    Serial.begin(115200);
    pinMode(dmd_spi::ready, OUTPUT);
    digitalWrite(dmd_spi::ready, LOW);
    pinMode(dmd_spi::select, INPUT_PULLUP);
    const auto bus = dmd_spi::busConfig();
    spi_slave_interface_config_t config{};
    config.spics_io_num = dmd_spi::select;
    config.mode = dmd_spi::mode;
    config.queue_size = 1;
    config.post_setup_cb = readyHigh;
    config.post_trans_cb = readyLow;
    ESP_ERROR_CHECK(spi_slave_initialize(dmd_spi::host, &bus, &config, SPI_DMA_CH_AUTO));
    wsInit();
}

void loop() {
    static spi_slave_transaction_t transfer{};
    static bool queued = false;
    static uint32_t good = 0, badLength = 0, badCrc = 0, gaps = 0;
    static uint32_t lastSequence = 0, lastSourceEpoch = 0, lastValidMs = 0;
    static uint32_t streamEpoch = 0, lastReport = 0;
    if (!queued) {
        transfer = {};
        transfer.length = sizeof(frame) * 8;
        transfer.rx_buffer = &frame;
        ESP_ERROR_CHECK(spi_slave_queue_trans(dmd_spi::host, &transfer, 0));
        queued = true;
    }
    spi_slave_transaction_t *result = nullptr;
    const esp_err_t status = spi_slave_get_trans_result(dmd_spi::host, &result, pdMS_TO_TICKS(50));
    if (status == ESP_OK) {
        queued = false;
        if (result->trans_len != sizeof(frame) * 8) {
            ++badLength;
        } else if (frame.crc != dmd_spi::checksum(frame)) {
            ++badCrc;
        } else {
            const uint32_t now = millis();
            const uint32_t step = frame.sequence - lastSequence;
            if (!good || now - lastValidMs > 150 || lastSourceEpoch != frame.epoch ||
                step == 0 || step >= 0x80000000UL) {
                ++streamEpoch;
            } else {
                gaps += step - 1;
            }
            ++good;
            lastSequence = frame.sequence;
            lastSourceEpoch = frame.epoch;
            lastValidMs = now;
            wsOffer(nullptr, uint32_t(esp_timer_get_time()), streamEpoch, frame.planes);
        }
        // Preserve the observable READY-low interval from the passing bench link.
        delay(1);
    } else if (status != ESP_ERR_TIMEOUT) {
        ESP_ERROR_CHECK(status);
    }
    if (millis() - lastReport >= 5000) {
        lastReport = millis();
        Serial.printf("D2 SPI valid=%u length_errors=%u crc_errors=%u sequence_gaps=%u\n",
                      unsigned(good), unsigned(badLength), unsigned(badCrc), unsigned(gaps));
    }
}
#endif
