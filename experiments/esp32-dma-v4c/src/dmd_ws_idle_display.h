#pragma once

#include "dmd_ws_protocol.h"

namespace dmd_ws {

inline void idlePixel(uint8_t *planes, unsigned x, unsigned y, unsigned shade) {
    const unsigned offset = y * (width / 8) + x / 8;
    const uint8_t bit = 1u << (x % 8);
    if (shade & 1u) planes[offset] |= bit;
    if (shade & 2u) planes[planeBytes + offset] |= bit;
}

inline void idleText(uint8_t *planes, const char *text, unsigned y, unsigned shade) {
    constexpr char letters[] = " 23ACEFHILOPSTV?";
    constexpr uint8_t rows[][7] = {
        {0,0,0,0,0,0,0}, {14,17,1,2,4,8,31}, {30,1,1,14,1,1,30},
        {14,17,17,31,17,17,17}, {14,17,16,16,16,17,14},
        {31,16,16,30,16,16,31}, {31,16,16,30,16,16,16},
        {17,17,17,31,17,17,17}, {31,4,4,4,4,4,31},
        {16,16,16,16,16,16,31}, {14,17,17,17,17,17,14},
        {30,17,17,30,16,16,16}, {15,16,16,14,1,1,30},
        {31,4,4,4,4,4,4}, {17,17,17,17,17,10,4}, {14,17,1,2,4,0,4},
    };
    static_assert(sizeof(rows) / sizeof(rows[0]) == sizeof(letters) - 1, "idle glyph table");
    unsigned x = (width - (6 * strlen(text) - 1)) / 2;
    for (; *text; ++text, x += 6) {
        const char *glyph = strchr(letters, *text);
        if (!glyph) continue;
        for (unsigned row = 0; row < 7; ++row)
            for (unsigned col = 0; col < 5; ++col)
                if (rows[glyph - letters][row] & (16u >> col))
                    idlePixel(planes, x + col, y + row, shade);
    }
}

inline void idleFrame(uint8_t (&out)[frameBytes], uint32_t timestampMs, uint32_t step) {
    memcpy(out, frameCommand, sizeof(frameCommand));
    putU32(out + sizeof(frameCommand), timestampMs);
    uint8_t *planes = out + frameHeaderBytes;
    memset(planes, 0, 2 * planeBytes);
    idleText(planes, "FISH TALES OFF?", 4, 3);
    idleText(planes, "ESP32 ACTIVE", 15, 2);
    for (unsigned dot = 0; dot < 4; ++dot)
        for (unsigned y = 26; y < 28; ++y)
            for (unsigned x = 0; x < 2; ++x)
                idlePixel(planes, 54 + 6 * dot + x, y, dot == step % 4 ? 3 : 1);
}

} // namespace dmd_ws
