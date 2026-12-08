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
