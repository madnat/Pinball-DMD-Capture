#pragma once
#include <stdint.h>
#include <stddef.h>
#include <array>

namespace lab {
constexpr size_t plane_bytes = 512, pixels = 4096;
constexpr size_t dma_ring_bytes = 3072, dma_chunk_bytes = 1536;
using Plane = std::array<uint8_t, plane_bytes>;
using Gray = std::array<uint8_t, pixels>;
uint32_t crc32(const uint8_t *p, size_t n);
uint32_t pin_mask_crc(const Plane &p, const Plane &mask);
uint32_t serum_crc(const Gray &p, const Gray *exclude_mask = nullptr, bool shape = false);
uint8_t reverse_bits(uint8_t x);
void put_be32(uint8_t *dst, uint32_t v);
uint32_t get_be32(const uint8_t *src);
Plane synthetic_plane(uint32_t seq);
bool verify_synthetic(const Plane &p, uint32_t &seq);

// Compares entire deterministic frame, not merely its CRC. Byte alignment only.
struct ScanStats {
    uint64_t valid=0, corrupt=0, gaps=0, duplicate=0, backwards=0, skipped_bytes=0;
    uint32_t last=0;
};
using PlaneFn = void (*)(const Plane &, uint32_t, void *);
class BenchScanner {
public:
    void feed(const uint8_t *data, size_t n, PlaneFn fn=nullptr, void *ctx=nullptr);
    void discontinuity();
    ScanStats stats;
private:
    Plane candidate{};
    size_t used=0;
    bool have_last=false;
};

// Sliding history of sampled bits indexed by the total number of DCLK edges.
// Consecutive markers, not DMA boundaries, define a candidate plane.
// Any discontinuity invalidates retained history; no synthetic interpolation.
class History {
public:
    static constexpr size_t capacity=8192;
    void reset(uint64_t first_byte);
    bool append(uint64_t first_byte, const uint8_t *data, size_t n);
    enum class Result { Ready, Pending, Expired, Invalid };
    Result plane(uint64_t begin_bit, uint64_t end_bit, Plane &out) const;
private:
    std::array<uint8_t, capacity> bytes{};
    uint64_t first=0, next=0;
};

// Three consecutive equal-duration WPC refreshes. Phase/group is provisional
// until verified against actual cabinet/editor output.
class GrayDecoder {
public:
    void gap();
    bool push(const Plane &p, uint64_t seq, Gray &out);
private:
    Gray sum{};
    uint64_t previous=0;
    unsigned count=0;
};
}
