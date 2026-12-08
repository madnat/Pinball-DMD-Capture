#pragma once
#ifdef DMD_DISCARD_COMPARE
#include <atomic>
#include "discard_policy.h"
static std::atomic<discard_compare::Variant> discardSelected{discard_compare::Variant::Unselected};
static discard_compare::State discardState; // Core 1 until trace freeze, then deferred reader.
static bool discardReclaimPending=false;
static uint32_t discardReclaimStarted=0;
static constexpr uint32_t discardReclaimLimitUs=50000;
static void discardReport() {
    Serial.printf("DISCARD SUMMARY variant=%s disposition=%s deliberate=%u reclaimed=%u discardedCandidates=%u discardedBytes=%u\n",
        discard_compare::name(discardSelected.load()),discardState.disposition,unsigned(discardState.triggered),
        unsigned(discardState.reclaimed),discardState.candidates,discardState.bytes);
}
#endif
