# Pinball Recogniser current state

Reviewed 8 December 2026. The latest cabinet-tested application is the Fish Tales D1 MQTT Recogniser. Event payload version is `0.1`; there is no separate published firmware version. The source originally lived outside Git in `ESP32_DMA_Investigation_V4c/experiments/fishtales-recognizer-d1-mqtt`. The reconciliation branch `development/reconciliation-2026-12-08` imports it under [the V4c Recogniser lab](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt). The [SHA-256 manifest](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/SHA256SUMS) identifies the source and locally retained binaries from the 6 December 19:31 GMT flash.

## Hardware and build

Original dual-core ESP32 D1 clone, PlatformIO `d1_mqtt`, board `esp32dev`, Espressif32 6.3.2, Arduino, bundled ESP-IDF SPI slave, PCNT, FreeRTOS and ESP-MQTT. Use the level-shifted Williams Fish Tales J603 signals with common ground. RD is GPIO26, RCLK GPIO25, DCLK GPIO22, SDATA GPIO13 and CS jumper GPIO27 to GPIO32. GPIO2 is the publish activity LED. The observed reliable cabinet run used cabinet power and disconnected USB. The earlier USB-powered startup browned out and a loose connector separately blocked cabinet startup. The Rev A schematic is a separate prototype design.

From the lab root, copy `experiments/v4c-mqtt/src/mqtt_config.example.h` to the sibling ignored `mqtt_config.h` and configure it locally. Build with `pio run -d experiments/fishtales-recognizer-d1-mqtt -e d1_mqtt`. Hardware deployment requires the verified D1 adapter, correct wiring and separate approval. Build and upload speed settings are in [platformio.ini](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/platformio.ini).

## Acquisition

SPI slave DMA captures 512-byte, 128×32, one-bit, row-major frames, with 16 bytes per row and MSB-first pixels. PCNT counts DCLK, RCLK and RD. Software CS, callback generations and counter deltas check DMA handover and framing. Startup checks GPIO/CS and counter behaviour, waits until ten seconds after boot and gates acquisition on MQTT. Acquisition stops on unrecoverable timing or continuity faults and at the configured 109,800-frame limit. The latest D1 loop has no automatic capture restart. Distinguish it from signal recovery in the TTGO WebSocket branch. [Acquisition source, lines 64–72 and 140–235](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L64), [startup and loop, lines 238–509](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L238)

Nominal physical cadence is about 122 frames/s (8.2 ms). Per-frame elapsed microseconds and capture sequence are attached internally. Firmware measures timing and computes CRC-32 (IEEE reflected polynomial `0xEDB88320`) on every processed image. It has no published per-image duration or repeat-run duration. Identical frames still count as physical frames. Only every eighth checked frame is offered to the single-slot overwrite queue, about 15.25 samples/s nominal, and the worker checks sequence gaps. Recognition hashes individual bits in fixed rectangular regions with 32-bit FNV-1a. CRC and recognition signatures serve different purposes. [Capture worker, lines 194–235](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L194), [recognition worker, lines 27–90](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp#L27)

## Recognition and evidence

| Capability | Classification | Scope and evidence |
|---|---|---|
| Individual frames and regions | Implemented and tested | Exact templates for Fish Tales text and score glyphs. Arbitrary frame identification is absent. |
| Frame sequences | Implemented and tested | Repeated stable score and bonus samples, post-bonus matching and sequence-gap rules. Synthetic replay validated separate identical bonuses. |
| Animation | Experimental | Key titles can emit feature events. There is no general animation identity or timeline. |
| Attract mode | Not implemented | Separate TTGO work captured and displayed attract frames. The D1 MQTT firmware emits no attract classification. |
| Game start and game over | Implemented and tested | Three consecutive cabinet games. Start is inferred from two stable ball-1 samples with score ≤100,000. Game over requires the matching screen in an active game. |
| Player number | Not implemented | The profile and live evidence cover single-player layouts. |
| Ball number | Implemented and tested | Exact BALL 1–3 footer signatures. Events carry last known ball, with 0 available as unknown. No standalone ball-transition event. |
| In-play and final score | Implemented and tested | In-play increases limited to about one report per second. End scores matched in two games. One manually transcribed display value differed by 4,000. |
| Ball lock, multiball, video mode, extra ball | Implemented but not fully tested | Label-based events and a CAST AGAIN followed by a stable same-ball scoreboard. Historical replay is limited, and there is no independent live validation for every event on the latest firmware. |
| Live multiple bonus and HOLD BONUS | Experimental | Arithmetic fallback passed archived and synthetic replay tests. Latest cabinet run contained no verified multiple-bonus outcome. |
| Signal presence or power state | Not implemented as recognition | Capture progress and stop reasons provide indirect evidence. Cabinet power requires independent evidence. |

The Fish Tales profile is C++ code and compiled tables, with no loadable profile, firmware profile version, hash database file, confidence field or general pattern lifecycle. The constants encode ball footer IDs, three score fonts, TOTAL BONUS and GAME OVER signatures and feature screen regions. A matching pair of samples stabilises scores. A one-second title gap marks a new bonus sequence, 30 seconds or stable gameplay clears stale bonus context, roughly one second of feature silence permits re-emission, and the extra-ball candidate expires after 15 seconds. New patterns require recorded fixtures, template and test changes, a rebuild and firmware deployment. [Signature and profile rules, lines 6–124 and 129–247](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/recognizer.cpp#L6)

## Measurements and limits

The cabinet run delivered three game sessions in one acquisition. The stop near shutdown reported 102,324 processed frames, zero worker errors and an RCLK notification timeout. The 109,800-frame pass remains unverified. The earlier cabinet-only preflight reached 5,043 frames in 41.3 s. The recorded MQTT stream lacks per-frame continuity evidence and cannot establish absence of frame or event loss. Archived replay and cabinet evidence are indexed in the [technical journal](../experiments/esp32-v4c-recogniser-lab/docs/TECHNICAL_JOURNAL.md).

The firmware tracks maximum recognition cycles, recognition samples and skipped sample slots for serial reporting at stop. The reviewed cabinet MQTT log provides no measured on-board recognition time, CPU utilisation, dynamic heap, queue high-water mark, MQTT overhead or drop count. Static build memory belongs in the [validation report](DEVELOPMENT_RECONCILIATION_2026-12-08.md). The TTGO interrupt watchdog evidence concerns the WebSocket experiments. [Counters and reporting](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp#L27), [capture stop diagnostics](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L452)
