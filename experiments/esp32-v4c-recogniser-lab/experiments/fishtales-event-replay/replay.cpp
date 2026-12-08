#include "recognizer.h"

#include <chrono>
#include <fstream>
#include <iostream>

namespace {
uint64_t bigEndian(const unsigned char *data, unsigned size) {
    uint64_t value = 0;
    for (unsigned i = 0; i < size; ++i)
        value = (value << 8) | data[i];
    return value;
}

uint32_t crc32(const unsigned char *data, unsigned size) {
    uint32_t crc = 0xffffffffu;
    for (unsigned i = 0; i < size; ++i) {
        crc ^= data[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ (0xedb88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}
} // namespace

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::ifstream recording(argv[1], std::ios::binary);
    if (!recording) return 2;
    fishtales::Recognizer recognizer;
    unsigned char record[540];
    uint64_t firstNs = 0;
    uint64_t recognizeNs = 0;
    uint64_t maxNs = 0;
    unsigned frames = 0;
    for (;;) {
        recording.read(reinterpret_cast<char *>(record), sizeof(record));
        if (recording.gcount() == 0 && recording.eof()) break;
        if (recording.gcount() != sizeof(record) || bigEndian(record + 8, 4) != 528 ||
            bigEndian(record + 12, 3) != 0x444d44 ||
            crc32(record + 28, 512) != bigEndian(record + 24, 4)) {
            std::cerr << "Bad frame record after " << frames << " frames\n";
            return 1;
        }
        const uint64_t ns = bigEndian(record, 8);
        if (!firstNs) firstNs = ns;
        const auto begin = std::chrono::steady_clock::now();
        const auto update = recognizer.observe(record + 28, (ns - firstNs) / 1000000);
        const auto end = std::chrono::steady_clock::now();
        const uint64_t took = std::chrono::duration_cast<std::chrono::nanoseconds>(end - begin).count();
        recognizeNs += took;
        if (took > maxNs) maxNs = took;
        ++frames;

        static constexpr const char *events[] = {"", "game_start", "ball_lock", "multiball", "extra_ball", "video_mode"};
        if (update.event != fishtales::Event::None)
            std::cout << "{\"timestamp_ns\":" << ns << ",\"type\":\""
                      << events[static_cast<unsigned>(update.event)] << "\",\"ball\":"
                      << +update.ball << "}\n";
        if (update.scoreUpdated)
            std::cout << "{\"timestamp_ns\":" << ns << ",\"type\":\"score\",\"ball\":"
                      << +update.ball << ",\"score\":" << update.score << "}\n";
    }
    if (!frames) return 1;
    std::cerr << "frames=" << frames << " mean_recognition_us=" << recognizeNs / (frames * 1000.0)
              << " max_recognition_us=" << maxNs / 1000.0 << '\n';
}
