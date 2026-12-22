#pragma once
#include "lab_core.h"
namespace labnet {
void start();
void offer(const lab::Plane &plane, uint32_t source_seq);
// Bench-only UDP; never blocks acquisition. Counters are monotonically wrapping.
uint32_t drops();
uint32_t sent();
}
