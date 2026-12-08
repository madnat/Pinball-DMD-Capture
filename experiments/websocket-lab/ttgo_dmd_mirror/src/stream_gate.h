#pragma once
#include <stdint.h>
// Used only by the decoder task. Restart the settling window after a gap or reconnect.
struct StreamGate {
    static constexpr unsigned required = 8;
    uint32_t lastEpoch = 0, lastConnection = 0;
    unsigned count = 0;
    bool offer(uint32_t epoch, uint32_t connection) {
        if (!connection) { count = 0; lastConnection = 0; return false; }
        if (epoch != lastEpoch || connection != lastConnection) count = 0;
        lastEpoch = epoch; lastConnection = connection;
        if (count < required) ++count;
        return count >= required;
    }
};
