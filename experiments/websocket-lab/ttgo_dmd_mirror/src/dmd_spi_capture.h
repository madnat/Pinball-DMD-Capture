#pragma once

#include <driver/spi_master.h>
#include <esp_attr.h>
#include <WiFi.h>
#include "dmd_spi_link.h"

namespace {
struct PendingSpiFrame {
    dmd_spi::Frame frame;
    uint32_t queuedMs;
};

QueueHandle_t spiCaptureQueue;
spi_device_handle_t spiCaptureDevice;
DMA_ATTR dmd_spi::Frame spiCaptureDma;

void spiCaptureTask(void *) {
    PendingSpiFrame pending;
    uint32_t sent = 0, dropped = 0, faults = 0, lastReport = 0;
    for (;;) {
        if (xQueueReceive(spiCaptureQueue, &pending, pdMS_TO_TICKS(250)) == pdTRUE) {
            if (digitalRead(dmd_spi::ready) == LOW ||
                millis() - pending.queuedMs > 100) {
                ++dropped;
            } else {
                spiCaptureDma = pending.frame;
                spi_transaction_t transfer{};
                transfer.length = sizeof(spiCaptureDma) * 8;
                transfer.tx_buffer = &spiCaptureDma;
                digitalWrite(dmd_spi::select, LOW);
                delayMicroseconds(3);
                const esp_err_t status = spi_device_polling_transmit(spiCaptureDevice, &transfer);
                digitalWrite(dmd_spi::select, HIGH);
                const uint32_t done = micros();
                while (digitalRead(dmd_spi::ready) == HIGH && micros() - done < 2000)
                    delayMicroseconds(5);
                const bool acknowledged = digitalRead(dmd_spi::ready) == LOW;
                if (status == ESP_OK && acknowledged) ++sent;
                else ++faults;
            }
        }
        if (millis() - lastReport >= 5000) {
            lastReport = millis();
            Serial.printf("D1 SPI sent=%u dropped=%u faults=%u\n",
                          unsigned(sent), unsigned(dropped), unsigned(faults));
        }
    }
}

void spiCaptureOffer(const uint8_t *pixels, uint32_t epoch) {
    static uint32_t sequence = 0;
    PendingSpiFrame pending{};
    pending.frame.sequence = ++sequence;
    pending.frame.epoch = epoch;
    dmd_ws::gray2Planes(pending.frame.planes, pixels);
    pending.frame.crc = dmd_spi::checksum(pending.frame);
    pending.queuedMs = millis();
    xQueueOverwrite(spiCaptureQueue, &pending);
}

void spiCaptureInit() {
    WiFi.persistent(false);
    WiFi.mode(WIFI_OFF);
    pinMode(dmd_spi::ready, INPUT_PULLDOWN);
    digitalWrite(dmd_spi::select, HIGH);
    pinMode(dmd_spi::select, OUTPUT);
    const auto bus = dmd_spi::busConfig();
    ESP_ERROR_CHECK(spi_bus_initialize(dmd_spi::host, &bus, SPI_DMA_CH_AUTO));
    spi_device_interface_config_t device{};
    device.clock_speed_hz = dmd_spi::frequency;
    device.mode = dmd_spi::mode;
    device.spics_io_num = -1;
    device.queue_size = 1;
    ESP_ERROR_CHECK(spi_bus_add_device(dmd_spi::host, &device, &spiCaptureDevice));
    spiCaptureQueue = xQueueCreate(1, sizeof(PendingSpiFrame));
    if (!spiCaptureQueue ||
        xTaskCreatePinnedToCore(spiCaptureTask, "dmd-spi-tx", 4096, nullptr, 1, nullptr, 0) != pdPASS)
        fatal("D1 SPI queue/task allocation");
}
}
