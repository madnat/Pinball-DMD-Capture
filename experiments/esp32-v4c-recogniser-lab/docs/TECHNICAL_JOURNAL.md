# Pinball Recogniser Technical Journal

Updated 8 December 2026. Fish Tales is the first machine profile. The current cabinet-tested configuration is the D1 clone running the MQTT recogniser. It tracked three consecutive single-player games in one capture run on 6 December. Two final scores matched the display exactly. The remaining comparison is uncertain because the display score was entered manually.

## Current configuration

| Item | Configuration |
| --- | --- |
| Firmware | `experiments/fishtales-recognizer-d1-mqtt`, PlatformIO environment `d1_mqtt`, Espressif32 6.3.2 |
| Last verified flash | 6 December 2026 at 19:31 GMT, D1 clone CP2104 serial `020JSRER` |
| Capture wiring | Level-shifted RD → GPIO26, RCLK → GPIO25, DCLK → GPIO22, SDATA → GPIO13 (`TCK)). Local CS jumper GPIO27 → GPIO32 |
| Startup order | Wait 10 seconds from boot, start Wi-Fi and MQTT, wait for the broker connection, then start acquisition and recognition |
| Capture and sampling | 128×32 one-bit DMD at about 122 frames/s. The recogniser samples every eighth checked frame. The current capture run targets 109,800 frames |
| MQTT | `pinball/fishtales/d1/status` for connection, frame count, CRC and stop reason. `pinball/fishtales/d1/events` for score and gameplay events |

The validated firmware binary and source checksums are recorded in the [D1 MQTT build manifest](../experiments/fishtales-recognizer-d1-mqtt/SHA256SUMS). The [upload record](ENGINEERING_JOURNAL.md#2026-12-06-1931-gmt--d1-multiple-bonus-sequence-firmware-upload) identifies the programmed image. The original V4c, its MQTT transport experiments, the frozen recogniser v0.1 and the D1 USB variant have separate source and build records.

## Engineering changes and test evidence

| Date | Change or test | Result and engineering decision |
| --- | --- | --- |
| 14 Nov | V4c DMA handover on the original TTGO T-Display | The hardware run stopped at 1,914 of 4,096 frames on an RD phase mismatch. V4c retained counter, callback and CRC diagnostics for subsequent comparisons. |
| 29 Nov | Host-to-broker frame replay | The broker acknowledged all 4,096 QoS 1 frames at 122.08 frames/s. An independent subscriber verified order and CRCs. This measured broker throughput from a Mac. |
| 29 Nov | Concurrent Wi-Fi and DMA on the TTGO | Snapshot mode and radio-off capture each passed 4,096 frames. Wi-Fi idle stopped after one frame on a late DMA handover. Live MQTT streaming stopped before a complete frame. The 100 µs handover deadline was exceeded during the Wi-Fi idle trial. |
| 29 Nov | Radio-off USB bridge at 115200 baud | All 4,096 capture frames passed. All 512 scheduled samples reached the broker in order with valid CRCs. Sampling gave a reliable route to collect fixtures while preserving the full ESP32 capture checks. |
| 29–30 Nov | On-device recogniser v0.1 and recorded-game review | The recogniser used Fish Tales display templates for game start, ball numbers, in-play score and selected awards. A host replay reduced 4,126 sampled DMD frames to 45 score and event messages. A complete captured game showed a separate `TOTAL BONUS` screen, a post-bonus score of 16,660,690 and then `GAME OVER`. |
| 6 Dec | D1 clone and level-shifted signal checks | DCLK moved to GPIO22. The radio-off USB smoke test reached 2,823 frames in 23.1 seconds. Rigol probes at the ESP32 header showed DCLK around 1 MHz, RCLK around 260 µs apart, RD around 8.2 ms apart and serial data transitions. |
| 6 Dec | USB versus cabinet supply | During a USB-powered startup brownout, the board's 5 V input dipped to 4.03 V and the 3.3 V rail to 2.40 V. On cabinet power, a separate running sample showed 5.00–5.40 V and a 3.29 V average on the 3.3 V rail. The comparison covered different startup conditions. A loose power connector later blocked a multi-game start until corrected and the cabinet was cycled. |
| 6 Dec | MQTT startup reporting and sequencing | Early firmware could stop acquisition before MQTT connected and discard the stop result. Publishing `online` on broker connection and replaying the latest status exposed DMA and row-continuity stops. After introducing the 10-second boot delay and MQTT gate, the cabinet-only smoke test reached 5,043 frames in 41.3 seconds. |
| 6 Dec | End-of-game and bonus recognition | The first successful cabinet-powered game ended with a display score above 47 million and a last reported in-play score of 30,926,260. A later run detected `GAME OVER` but omitted the final score. The direct post-bonus decoder and arithmetic fallback were developed against the recorded frames. |

The [engineering journal](ENGINEERING_JOURNAL.md) holds the complete run-by-run timings, configurations, reset methods, hashes and raw log references. Key source entries cover the [broker replay](ENGINEERING_JOURNAL.md#2026-11-29--mqtt-broker-replay-at-measured-frame-rate), [TTGO timing comparison](ENGINEERING_JOURNAL.md#2026-11-29-10501054-gmt--radio-and-mqtt-timing-comparison), [USB bridge pass](ENGINEERING_JOURNAL.md#2026-11-29-1140-gmt--sampled-usb-bridge-passed-at-115200-baud) and [cabinet-powered startup test](ENGINEERING_JOURNAL.md#2026-12-06-1853-gmt--d1-cabinet-powered-delayed-mqtt-startup).

## How the recogniser now calculates a final score

The [capture code](../experiments/fishtales-recognizer-d1-mqtt/src/main.cpp) checks row, dot-clock, RD and DMA handover continuity. It stops and reports a reason if those checks fail. A separate worker processes the sampled images. The [MQTT transport](../experiments/fishtales-recognizer-d1-mqtt/src/telemetry.cpp) handles network writes outside the capture loop. Gameplay events use QoS 1 and periodic status uses QoS 0. The activity LED pulses after a successful publish call.

The [Fish Tales recogniser](../experiments/fishtales-recognizer-d1-mqtt/src/recognizer.cpp) reads stable score and ball-label samples during play. On `GAME OVER`, it prefers a verified reading of the smaller post-bonus score. If that reading is unavailable, it adds each verified `TOTAL BONUS` sequence to the latest stable in-play score. A title gap of at least one second separates sequences. Each amount must match across two samples, and stable gameplay clears the pending bonus state for the previous ball. This lets the recogniser count equal amounts in separate sequences without counting repeated frames within a sequence.

The `game_over` event identifies the score source. A calculated result includes `base_score`, `bonus_total` and `bonus_sequences`. If the score cannot be verified, the event omits `final_score`. [MQTT event format](../experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp)

Four archived single-bonus games replayed to their known final scores with the post-bonus score frames removed. A synthetic replay with two identical 1,974,000 bonus sequences counted each once and produced 18,634,690. A live game before the multiple-sequence change fell 4,338,000 short, exactly the amount added by the fallback. The user observed two bonus routines and identified HOLD BONUS as a possible explanation. That run did not save pixel frames or the internal bonus values, so the cause remains unverified. [Bonus development and test records](ENGINEERING_JOURNAL.md#2026-12-06-1925-gmt--d1-total-bonus-fallback-live-test)

## Three-game cabinet test on 6 December

All times are GMT and reflect MQTT receipt. Ball 3 was reported at game over in all three games.

| Game | Start | Game over | MQTT final | Display | Method and result |
| --- | --- | --- | ---: | ---: | --- |
| 1 | 19:55:10 | 19:58:52 | 34,474,490 | 34,470,490 | One bonus counted. 4,000-point discrepancy with uncertain manual entry. |
| 2 | 19:59:25 | 20:02:04 | 16,275,670 | 16,275,670 | One bonus counted. Exact match. |
| 3 | 20:02:32 | 20:05:20 | 25,963,440 | 25,963,440 | Read directly from the post-bonus display. Exact match. |

Capture stayed active through all three games. The last report around cabinet shutdown showed 102,324 processed frames, zero worker errors and an RCLK notification timeout. The firmware did not reach its 109,800-frame pass target in this run. MQTT carried periodic checkpoints and event messages, so the broker log cannot independently account for every DMD frame or recover the final display images. [Three-game test and closeout](ENGINEERING_JOURNAL.md#2026-12-06-19512005-gmt--d1-three-game-mqtt-session)

## Open engineering work

- Capture a live final-ball HOLD BONUS sequence with timestamped DMD images through `TOTAL BONUS` and `GAME OVER`. Compare the displayed score with the exact MQTT base, count and bonus total. Capture the same evidence if another small score discrepancy appears.
- Extend the [Home Assistant add-on](../home-assistant/fishtales_dmd/README.md) to consume D1 status and events and store dated final scores. The existing input is the binary frame topic.
- Verify J603 continuity, header keying, footprints and power on the [Rev A schematic](../hardware/rev-a/easyeda-standard/J603-Rev-A-electrical-schematic.json) before routing the PCB. The cabinet-tested prototype uses the separate bench circuit.

## 8 December reconciliation

The D1 source and build configuration matched all eight source entries in
the manifest. The reconciliation build passed with a local placeholder
broker configuration. See the [build matrix](../../../docs/DEVELOPMENT_RECONCILIATION_2026-12-08.md)
and the [experimental MQTT payload review](../../../docs/PINBALL_RECOGNISER_MQTT_INTERFACE_AS_IS.md).
The archived cabinet binary remains in the original workspace.
