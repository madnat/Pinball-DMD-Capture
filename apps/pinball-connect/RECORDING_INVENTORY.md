# Fish Tales recording inventory

Read-only inspection of local pixel fixtures under
`ESP32_DMA_Investigation_V4c/diagnostics/`. Paths are relative to that
diagnostics directory. The files remain in their original location. Full
bytes and stored CRCs were verified for each populated recording below.

## Timestamped mono1 recordings

Each record is 540 bytes. The host writes a big-endian uint64 Unix receipt
timestamp in nanoseconds and a big-endian uint32 payload length (528).
The payload contains `DMD\0`, three big-endian uint32 fields (capture
sequence, capture-relative elapsed microseconds, pixel CRC32), and 512
row-major MSB-first mono1 pixels at 128×32. Resolution and orientation
come from the source format; they are implicit in the file. The files omit
device, boot, capture and transmit IDs and exact timing of unsampled frames.
Receipt timing includes transport and host scheduling effects.

| File | CRC-checked frames | Cadence |
|---|---:|---|
| `fishtales_live_20261129_115309_324551Z.bin` | 4,126 | Median 65.530 ms within epochs, sequence stride 8. Three segments of 561, 2,952 and 613 frames, separated by resets in sequence and elapsed time. Host receipt span 503.84 s includes interruptions. |
| `fishtales_v01_frames_20261129_124837_776409Z.bin` | 1,023 | 15.26 samples/s |
| `fishtales_v01_frames_20261129_130241_056610Z.bin` | 904 | 15.26 samples/s |
| `fishtales_v01_frames_20261129_132126_201292Z.bin` | 2,277 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_084728_501650Z.bin` | 1,070 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_090236_834949Z.bin` | 270 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_090358_250773Z.bin` | 4,103 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_092048_383133Z.bin` | 3,006 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_092454_433705Z.bin` | 1,625 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_092727_993812Z.bin` | 4,094 | 15.26 samples/s |
| `fishtales_v01_frames_20261130_093254_718743Z.bin` | 209 | 15.26 samples/s |

All ten populated v0.1 clips have sequence stride 8 and a median capture
delta of 65.530 ms. That is consistent with a physical source of about
122 frames/s. Use these as sampled recordings and synthetic fixtures for
full-rate testing. An importer should preserve original sequence and elapsed
time as provenance, split at resets, and assign explicit simulation epochs.
The seven omitted frames between samples cannot be reconstructed.

Recommended continuous clip for the first replay is
`fishtales_v01_frames_20261130_090358_250773Z.bin`, SHA-256
`a2e8e9537676a5f23012056f8c872121f25dfa06b833f71567f94bef63de4ded`.
The longer segmented clip has SHA-256
`0cd86b4804c7489fbd0dc2c7a8d10846d858b7c8bc5ffdd18a8bc4564bfd7305`.

## Other inspected candidates

- `fishtales_mqtt_20261129_102921_316909.bin` contains a single unwrapped
  528-byte `DMD\x01` snapshot with sequence 4096, elapsed 33,551,398 µs,
  CRC `F17B957B` and 512 CRC-verified pixel bytes. It has no host timestamp
  or measurable cadence.
- `fishtales_live_20261129_104343_003692Z.bin` and
  `fishtales_v01_frames_20261130_084545_864753Z.bin` are empty.
- The D1 cabinet event JSONL provides annotations and periodic status.
  It carries no per-frame pixel stream. Scope captures and firmware images
  are separate artifacts.

## Existing readers and next replay step

The [host C++ replay reader](../../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-event-replay/replay.cpp)
reads 540-byte records and checks image CRC. I ran the unchanged host reader
on the 4,126-frame segmented clip and 4,103-frame continuous clip. Both
completed and emitted 46 and 67 legacy event lines respectively. It uses host receipt offsets
for legacy recognition and does not model capture resets. The
[MQTT recorder](../../experiments/esp32-v4c-recogniser-lab/scripts/record_dmd_mqtt.py)
writes the timestamped wrapper. The
[USB bridge parser](../../experiments/esp32-v4c-recogniser-lab/scripts/usb_mqtt_bridge.py)
reads the related UART envelope with `FA D9 4D 21` sync, checks sequence and
image CRC and forwards the 528-byte payload.
[Freezy export tooling](../../experiments/esp32-dma-v4c/scripts/export_freezy.py)
handles a separate grayscale format.

The frozen protocol vectors are synthetic. Import and end-to-end
transport replay of these recordings are pending the wire review.
