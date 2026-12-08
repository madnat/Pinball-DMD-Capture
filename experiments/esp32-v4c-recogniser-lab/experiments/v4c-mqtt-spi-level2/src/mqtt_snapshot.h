#pragma once

#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"

struct DmdSnapshot {
    uint32_t sequence;
    uint32_t elapsedUs;
    uint32_t crc;
    uint8_t pixels[512];
};

bool startDmdStream(QueueHandle_t snapshots);
void reportDmdStream();
