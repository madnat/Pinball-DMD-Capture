#pragma once

#include <stdint.h>

struct DmdSnapshot {
    uint32_t sequence;
    uint32_t elapsedUs;
    uint32_t crc;
    uint8_t pixels[512];
};

void publishDmdSnapshot(const DmdSnapshot &snapshot, bool streamPassed);
