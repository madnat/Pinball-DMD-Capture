#pragma once

#include <Arduino.h>
#include <driver/spi_common.h>
#include <esp_rom_crc.h>
#include "dmd_ws_protocol.h"

namespace dmd_spi {
constexpr int clock = 18, mosi = 23, select = 21, ready = 19;
constexpr auto host = SPI3_HOST;
constexpr int mode = 3;
constexpr int frequency = 4000000;

struct Frame {
    uint32_t sequence;
    uint32_t epoch;
    uint8_t planes[2 * dmd_ws::planeBytes];
    uint32_t crc;
};
static_assert(sizeof(Frame) == 1036, "Two shade planes plus sequence, epoch and CRC");

inline uint32_t checksum(const Frame &frame) {
    return esp_rom_crc32_le(0, reinterpret_cast<const uint8_t *>(&frame), offsetof(Frame, crc));
}

inline spi_bus_config_t busConfig() {
    spi_bus_config_t bus{};
    bus.sclk_io_num = clock;
    bus.mosi_io_num = mosi;
    bus.miso_io_num = -1;
    bus.quadwp_io_num = -1;
    bus.quadhd_io_num = -1;
    bus.max_transfer_sz = sizeof(Frame);
    return bus;
}
}
