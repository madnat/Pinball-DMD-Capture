# Pinball Connect interface readiness

The ESP32 should report reliable DMD acquisition and observations. Pinball Connect will interpret observations into machine state, game sessions, players, balls, achievements, statistics and home automation events. The as-is firmware also contains experimental Fish Tales inference. This assessment describes what can be reused when defining a product contract.

Source references for the table refer to the D1 MQTT implementation. [A: main.cpp, lines 194–235, 238–310 and 452–509](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L194), [R: recognizer.cpp, lines 129–247](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/recognizer.cpp#L129), [S: serial_frames.cpp, lines 11–96](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp#L11), [T: telemetry.cpp, lines 25–120](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/telemetry.cpp#L25).

| Information | Current availability | Format | Limitations or work required |
|---|---|---|---|
| Persistent device UID | Absent | Fixed `d1` segment | Minor firmware work to expose a per-device identity. Provisioning policy needs a contract. T |
| Firmware version | Partial | Events `version: "0.1"` | Payload version only. Build ID is minor work. S |
| Boot identifier | Absent | — | Minor work to generate and report one. A |
| Machine profile identifier | Implicit | Fixed `fishtales` segment | Minor work for an explicit field. Multiple profiles require wider development. R/T |
| Profile version | Absent | Compiled signatures | Minor work to publish a version of the built-in profile. R |
| DMD signal presence | Indirect | Progress and stop reason | Publish electrical activity and signal-loss transitions. Continuous recovery needs larger changes in D1. Cabinet power is ambiguous from the feed alone. A |
| Capture status | Published | `capturing`, `stopped` | No complete startup or degraded-state lifecycle. A |
| Frame hash | Partial | CRC-32 in checkpoints | Per-image CRC internal, sampled region signatures private to recognition. A/R |
| Frame sequence number | Published selectively | Event `sequence`, checkpoint `frames` | Capture-relative and shared by events on the same frame. A/S |
| Frame duration | Absent | Frame elapsed time internally | Minor work to calculate inter-frame intervals. Repeat duration requires identical-frame tracking. A |
| Monotonic observation timestamp | Published selectively | 32-bit capture-relative `elapsed_us` | No boot epoch, UTC or independent clock correlation. A/S |
| Recognised pattern identifier | Partial | Named event `type` | No generic pattern ID or direct template reporting. R/S |
| Pattern start and end | Partial | Onset events | End and overlap semantics need development. R |
| Pattern occurrence identifier | Absent | — | Requires lifecycle and occurrence IDs. R/S |
| Recognised animation | Experimental | Specific feature labels | General animation segmentation and identity require significant development. R |
| Recognised game state | Partial | `game_start`, `game_over` | Single-player Fish Tales heuristics. No full state, attract classification or session ID. R/S |
| Recognised score | Published | `score`, optional `final_score` and source | Fish Tales fonts, stable reads and limited validation. R/S |
| Recognised player number | Absent | — | Requires visible layouts, multiplayer fixtures and tests. Unshown player identity is unavailable from the feed. R |
| Recognised ball number | Published with events | `ball` 1–3, 0 unknown | Uses visible BALL footer and previously seen state. R/S |
| Recognised game feature | Published selectively | `ball_lock`, `multiball`, `extra_ball`, `video_mode` | Narrow set, template-specific, limited independent live verification. R/S |
| Observation sequence number | Absent | Frame sequence only | Minor work for an independent per-boot counter, with deliberate handling for dropped events. S/T |
| Capture continuity errors | Partial | Stop reason and worker count | More detail in serial diagnostics. Structured counters and recovery epochs need work. A |
| Acquisition diagnostics | Partial | Frame count, CRC, stop counts and reason | Handover timings and recognition metrics are mostly on serial. A/S |
| Network connectivity | Partial | Non-retained `online` per broker connection | No Last Will or offline signal. Device health cannot be inferred from a silent broker stream alone. T |
| Optional raw DMD frames | Internal / alternate build | 512-byte bitplane, optional binary serial record | No raw D1 MQTT topic. Separate V4c bridge and TTGO WebSocket experiments demonstrate transport with separate constraints. A/S |
| Optional recognition trace | Internal rules only | Compiled signatures, serial summary counters | Structured match decisions and confidence traces require instrumentation. R/S |

Prioritise per-boot identity, capture-relative ordering and continuity, explicit status and networking semantics. First collect a complete annotated cabinet recording with matching pixels, serial diagnostics and MQTT for score and loss validation. Define which observations remain at the acquisition boundary and document how Pinball Connect interprets them, including gaps and repeat frames. Cabinet power and hidden player or game state require corroborating inputs where the DMD does not expose them.
