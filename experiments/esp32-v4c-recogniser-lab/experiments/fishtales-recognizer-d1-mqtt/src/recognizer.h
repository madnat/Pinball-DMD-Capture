#pragma once

#include <stdint.h>

namespace fishtales {

enum class Event : uint8_t { None, GameStart, BallLock, Multiball, ExtraBall, VideoMode, GameOver };

struct Update {
    Event event = Event::None;
    bool scoreUpdated = false;
    bool finalScoreValid = false;
    bool finalScoreFromBonus = false;
    uint32_t score = 0;
    uint32_t bonusTotal = 0;
    unsigned bonusSequences = 0;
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
    uint32_t bonusSeenMs = 0;
    uint32_t latestStableScore = 0;
    uint32_t bonusCandidate = 0;
    uint32_t bonusAmount = 0;
    uint64_t completedBonusTotal = 0;
    unsigned completedBonusSequences = 0;
    uint32_t postBonusCandidate = 0;
    uint32_t postBonusScore = 0;
    uint8_t eventSeen = 0;
    uint8_t previousBall = 0;
    uint8_t currentBall = 0;
    uint8_t extraBallCandidate = 0;
    bool gameActive = false;
    bool candidateScoreValid = false;
    bool awaitingPostBonus = false;
    bool bonusCandidateValid = false;
    bool bonusAmountValid = false;
    bool missedBonusAmount = false;
    bool postBonusCandidateValid = false;
    bool postBonusScoreValid = false;
};

} // namespace fishtales
