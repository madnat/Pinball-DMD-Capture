#pragma once

#include <stdint.h>

namespace fishtales {

enum class Event : uint8_t { None, GameStart, BallLock, Multiball, ExtraBall, VideoMode };

struct Update {
    Event event = Event::None;
    bool scoreUpdated = false;
    uint32_t score = 0;
    uint8_t ball = 0;
};

class Recognizer {
public:
    // Input is a CRC-checked 128x32 one-bit image in DMD capture order.
    Update observe(const uint8_t *pixels, uint32_t milliseconds);

private:
    uint32_t candidateScore = 0;
    uint32_t lastScore = 0;
    uint32_t lastScoreMs = 0;
    uint32_t lastEventSeenMs[4] = {};
    uint32_t castAgainMs = 0;
    uint8_t eventSeen = 0;
    uint8_t previousBall = 0;
    uint8_t currentBall = 0;
    uint8_t extraBallCandidate = 0;
    bool gameActive = false;
    bool candidateScoreValid = false;
};

} // namespace fishtales
