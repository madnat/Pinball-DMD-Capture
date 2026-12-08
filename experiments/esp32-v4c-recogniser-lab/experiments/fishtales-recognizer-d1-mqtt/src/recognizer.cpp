#include "recognizer.h"

namespace fishtales {
namespace {

uint32_t signature(const uint8_t *pixels, int x0, int y0, int x1, int y1) {
    uint32_t hash = 2166136261u;
    for (int y = y0; y < y1; ++y) {
        const uint8_t *row = pixels + 16 * y;
        for (int x = x0; x < x1; ++x)
            hash = (hash ^ ((row[x / 8] >> (7 - x % 8)) & 1u)) * 16777619u;
    }
    return hash;
}

uint8_t ballNumber(const uint8_t *pixels) {
    switch (signature(pixels, 20, 27, 51, 32)) {
        case 0x0f811adcu: return 1;
        case 0x562ba7b5u: return 2;
        case 0xa0f6ce1au: return 3;
        default: return 0;
    }
}

bool decodeScore(const uint8_t *pixels, uint32_t &value) {
    static constexpr uint32_t digits[] = {
        0xf5604897u, 0xc6a244a1u, 0x951bc1bdu, 0xe55e6977u, 0xdf5f461bu,
        0x5862855du, 0x38f49f73u, 0x46058ec8u, 0x468a6169u, 0xccd2b47au
    };
    uint8_t columns[16] = {};
    for (int y = 2; y < 18; ++y)
        for (int byte = 0; byte < 16; ++byte)
            columns[byte] |= pixels[y * 16 + byte];

    int digitCount = 0;
    value = 0;
    for (int x = 0; x < 128;) {
        if (!(columns[x / 8] & (0x80u >> (x % 8)))) {
            ++x;
            continue;
        }
        const int start = x;
        do { ++x; } while (x < 128 && (columns[x / 8] & (0x80u >> (x % 8))));
        if ((x - start != 4 && x - start != 11) || ++digitCount > 9) return false;
        const uint32_t glyph = signature(pixels, start, 2, x, 18);
        uint32_t digit = 0;
        while (digit < 10 && digits[digit] != glyph) ++digit;
        if (digit == 10) return false;
        value = value * 10 + digit;
    }
    return digitCount >= 2;
}

// The post-bonus screen uses six-pixel digits and its own footer.
bool decodePostBonusScore(const uint8_t *pixels, uint32_t &value) {
    if (signature(pixels, 0, 27, 128, 32) != 0xfa15336du) return false;
    for (int i = 144; i < 432; ++i)
        if (pixels[i]) return false;

    static constexpr uint32_t digits[10][3] = {
        {0x1e284c50u, 0xa3ee4c03u, 0x8f2fe8edu},
        {0x5e5f3590u},
        {0xe1ead5a1u, 0x04a2c8efu},
        {0x42e828dau, 0x28959056u},
        {0x23067cc2u, 0xd24717b6u},
        {0xe24e1459u, 0x6769fe6du},
        {0x09784579u, 0x8e14da73u},
        {0xaa2f1d14u, 0x5994da4eu},
        {0xb34a6509u, 0xb61ac835u, 0x5f753447u},
        {0x27e61740u, 0xf0f0ccecu, 0x188cc64cu},
    };
    uint8_t columns[16] = {};
    for (int y = 0; y < 6; ++y)
        for (int byte = 0; byte < 16; ++byte)
            columns[byte] |= pixels[y * 16 + byte];

    value = 0;
    int count = 0;
    for (int x = 0; x < 128;) {
        if (!(columns[x / 8] & (0x80u >> (x % 8)))) {
            ++x;
            continue;
        }
        const int start = x;
        do { ++x; } while (x < 128 && (columns[x / 8] & (0x80u >> (x % 8))));
        const uint32_t glyph = signature(pixels, start, 0, x, 6);
        unsigned digit = 0;
        while (digit < 10 && glyph != digits[digit][0] &&
               glyph != digits[digit][1] && glyph != digits[digit][2]) ++digit;
        if (digit == 10 || ++count > 9) return false;
        value = 10 * value + digit;
    }
    return count >= 2;
}

// TOTAL BONUS is in the title above a separate 13-pixel digit font.
bool decodeBonusAmount(const uint8_t *pixels, uint32_t &value) {
    static constexpr uint32_t digits[] = {
        0x8cc2ea57u, 0x97c6e2b0u, 0xd2f1e69cu, 0xb9bbf9b2u, 0x376d8ff7u,
        0xef43365fu, 0xd611a67fu, 0xb5225438u, 0x8679e288u, 0x0d54eb9fu
    };
    constexpr uint32_t Comma = 0xd90f615cu;
    uint8_t columns[16] = {};
    for (int y = 17; y < 30; ++y)
        for (int byte = 0; byte < 16; ++byte)
            columns[byte] |= pixels[y * 16 + byte];

    value = 0;
    unsigned count = 0;
    for (int x = 0; x < 128;) {
        if (!(columns[x / 8] & (0x80u >> (x % 8)))) {
            ++x;
            continue;
        }
        const int start = x;
        do { ++x; } while (x < 128 && (columns[x / 8] & (0x80u >> (x % 8))));
        const uint32_t glyph = signature(pixels, start, 17, x, 30);
        if (glyph == Comma) continue;
        unsigned digit = 0;
        while (digit < 10 && glyph != digits[digit]) ++digit;
        if (digit == 10 || ++count > 9) return false;
        value = 10 * value + digit;
    }
    return count > 0;
}

} // namespace

Update Recognizer::observe(const uint8_t *pixels, uint32_t milliseconds) {
    Update out;
    const uint8_t ball = ballNumber(pixels);
    uint32_t score = 0;
    const bool read = ball && decodeScore(pixels, score);
    const bool stable = read && candidateScoreValid && previousBall == ball &&
                        candidateScore == score;
    if (read) candidateScore = score;
    candidateScoreValid = read;
    previousBall = ball;

    if (!gameActive && stable && ball == 1 && score <= 100000) {
        gameActive = true;
        out.event = Event::GameStart;
        out.scoreUpdated = true;
        lastScore = score;
        lastScoreMs = milliseconds;
    }

    if (!gameActive) return out;
    if (stable && score >= latestStableScore) latestStableScore = score;
    if (awaitingPostBonus && (stable || milliseconds - bonusSeenMs > 30000)) {
        awaitingPostBonus = false;
        postBonusCandidateValid = false;
        postBonusScoreValid = false;
        bonusAmountValid = false;
        bonusCandidateValid = false;
        completedBonusTotal = 0;
        completedBonusSequences = 0;
        missedBonusAmount = false;
    }
    if (!ball && signature(pixels, 0, 0, 128, 13) == 0xd908f807u) {
        constexpr uint32_t BonusScreenGapMs = 1000;
        if (awaitingPostBonus && milliseconds - bonusSeenMs >= BonusScreenGapMs) {
            if (bonusAmountValid) {
                completedBonusTotal += bonusAmount;
                ++completedBonusSequences;
            } else {
                missedBonusAmount = true;
            }
            bonusAmountValid = false;
            bonusCandidateValid = false;
            postBonusCandidateValid = false;
            postBonusScoreValid = false;
        }
        awaitingPostBonus = true;
        bonusSeenMs = milliseconds;
        uint32_t amount = 0;
        const bool valid = decodeBonusAmount(pixels, amount);
        if (valid && bonusCandidateValid && amount == bonusCandidate) {
            bonusAmount = amount;
            bonusAmountValid = true;
        }
        bonusCandidate = amount;
        bonusCandidateValid = valid;
    } else {
        bonusCandidateValid = false;
    }
    if (awaitingPostBonus) {
        uint32_t total = 0;
        const bool valid = decodePostBonusScore(pixels, total) && total >= lastScore;
        if (valid && postBonusCandidateValid && total == postBonusCandidate) {
            postBonusScore = total;
            postBonusScoreValid = true;
        }
        postBonusCandidate = total;
        postBonusCandidateValid = valid;
    }
    if (!ball && signature(pixels, 0, 0, 128, 32) == 0x7f16b6c1u) {
        out.event = Event::GameOver;
        out.ball = currentBall;
        const uint64_t bonusTotal = completedBonusTotal + bonusAmount;
        out.finalScoreFromBonus = !postBonusScoreValid && bonusAmountValid &&
                                  !missedBonusAmount && bonusTotal + latestStableScore <= UINT32_MAX;
        out.finalScoreValid = postBonusScoreValid || out.finalScoreFromBonus;
        out.score = postBonusScoreValid ? postBonusScore : latestStableScore;
        if (out.finalScoreFromBonus) {
            out.bonusTotal = static_cast<uint32_t>(bonusTotal);
            out.bonusSequences = completedBonusSequences + 1;
            out.score += out.bonusTotal;
        }
        *this = Recognizer{};
        return out;
    }
    if (ball) currentBall = ball;
    if (stable && score > lastScore && milliseconds - lastScoreMs >= 1000) {
        lastScore = score;
        lastScoreMs = milliseconds;
        out.scoreUpdated = true;
    }

    const bool locked = signature(pixels, 78, 2, 126, 13) == 0x870e4a60u;
    const uint32_t multiball = signature(pixels, 3, 2, 126, 7);
    const bool multi = multiball == 0x5ac17eb3u || multiball == 0x9c1a9203u;
    const bool castAgain = signature(pixels, 11, 10, 112, 21) == 0xd5c48204u;
    const bool videoMode = signature(pixels, 26, 0, 102, 9) == 0xa930bfd0u;
    const bool matched[] = {locked, multi, castAgain, videoMode};
    static constexpr Event events[] = {Event::BallLock, Event::Multiball, Event::None, Event::VideoMode};
    for (unsigned i = 0; i < sizeof(matched) / sizeof(matched[0]); ++i) {
        if (!matched[i]) continue;
        const bool first = !(eventSeen & (1u << i)) || milliseconds - lastEventSeenMs[i] > 1000;
        eventSeen |= 1u << i;
        lastEventSeenMs[i] = milliseconds;
        if (!first) continue;
        if (i == 2) {
            extraBallCandidate = currentBall;
            castAgainMs = milliseconds;
        } else if (out.event == Event::None) {
            out.event = events[i];
        }
    }
    if (extraBallCandidate && milliseconds - castAgainMs > 15000) extraBallCandidate = 0;
    if (extraBallCandidate && stable && ball == extraBallCandidate && out.event == Event::None) {
        out.event = Event::ExtraBall;
        extraBallCandidate = 0;
    }
    out.ball = currentBall;
    out.score = lastScore;
    return out;
}

} // namespace fishtales
