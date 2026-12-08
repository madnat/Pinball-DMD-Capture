# PC-006 — Recogniser Interface Contract

**Revision:** 0.1 | **Date:** 2026-12-08 | **Status:** Proposed contract for review; not yet implemented or approved  
**Related:** [PC-002](PC-002_Functional_Requirements.md), [PC-003](PC-003_Technical_Architecture.md), [PC-004](PC-004_Information_Model.md), [PC-005](PC-005_Development_Roadmap.md)

## 1. Purpose and boundary

Define the device-to-core MQTT interface independently of Home Assistant, machine title and physical acquisition hardware. Preserve working edge recognition; the device may provide direct observations or explicitly labelled inference. Core alone owns durable game sessions, player identity, ball history, feature attribution, home events and semantic product publication. No new cabinet hardware, cloud account or full-rate image stream is required for the initial release. No actuator or firmware-update commands are in scope.

PC-004 remains authoritative for the logical model and product-facing machine namespace. PC-006 refines its candidate device interface only; its topic, schema and timing rules are proposed pending review. The experimental interface is not normative.

```mermaid
flowchart LR
 A[Read-only DMD capture] --> B[Edge recogniser]
 B -->|Observations and health| M[MQTT broker]
 M --> C[Pinball Connect Core]
 C --> D[(Local history)]
 C -->|Validated game events| M
 M --> E[Automation adapters]
 C --> F[Standalone UI]
```

## 2. Verified starting point

Evidence baseline: commit `625fddbc4d9b0cdfe138b9fc5ae8dad4e499c6de` on main. See [current state](../PINBALL_RECOGNISER_CURRENT_STATE.md), [as-is MQTT](../PINBALL_RECOGNISER_MQTT_INTERFACE_AS_IS.md), [readiness](../PINBALL_CONNECT_INTERFACE_READINESS.md), and [reconciliation](../DEVELOPMENT_RECONCILIATION_2026-12-08.md). Source: [serial_frames.cpp](../../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp), [telemetry.cpp](../../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/telemetry.cpp). This is the D1 MQTT snapshot, not the TTGO grayscale/WebSocket implementation.

- 512-byte 128×32 one-bit row-major MSB-first bitplanes at nominal 122 physical frames/s. Every eighth checked frame is offered to a single overwrite slot (~15.25 recognition samples/s); missed slots can occur. CRC-32 IEEE on acquisition; FNV-1a region signatures for recognition. They are not interchangeable.
- Three cabinet-tested single-player games; two confirmed final-score matches, one uncertain transcription. Game start/end inferred, score and BALL 1–3 recognised; ball lock, multiball, extra ball and video mode have limited validation. Post-bonus display and arithmetic fallback are distinct evidence. No multiplayer, attract classification, general animation lifecycle or reliable physical-drain/power detection.
- Capture stopped at 102,324 processed frames near shutdown, with zero worker errors and RCLK timeout. 109,800-frame pass and automatic restart not established. Existing 32-bit capture-relative microseconds wrap after ~71.6 minutes.
- Fixed `pinball/fishtales/d1/status` (QoS 0) and `events` (QoS 1), neither retained. No unique UID, boot ID, independent observation counter, last will or inbound commands. 16-entry RAM queue, 256-byte buffers, nonblocking producer; offline events discarded, latest status replayed. No durable replay or application acknowledgement. Multiple events can share frame sequence. MQTT cannot establish absence of loss.
- Profile is compiled C++ rules/templates, not a downloadable profile. Keep it initially; publish explicit profile ID and version. Do not equate current transport payload version 0.1 with firmware version.

## 3. Ownership and phases

| Responsibility | Device | Core |
|---|---|---|
| Device UID, boot/capture epochs, frame timing, health | Authoritative | Track |
| Pattern/score/ball observations and local inference | Produce, with evidence | Validate and interpret |
| Machine UID and device association | Optional local reference only | Authoritative |
| Session/player/ball IDs and game totals | Not required | Authoritative |
| Feature counts, historical correction and automation events | No | Authoritative |

M1: identity, health, ordered observations, existing single-player functionality, explicit loss, simulator and read-only compatibility adapter if useful. M2: outage recovery, continuous capture recovery, improved recognition coverage and multiplayer after tests. Optional: on-demand images, trace, inbound commands; separate capability gates, no release dependency.

## 4. Transport and topic rules

MQTT 3.1.1 minimum, UTF-8 JSON objects for control/observations, no BOM, max JSON payload 2048 bytes (proposed; benchmark on ESP32), max nesting 8, reject duplicate keys. Use explicit lengths and bounded allocations. Topic prefix `pinballconnect/v1/device/<device_uid>/`. UID is a provisioned immutable lowercase UUID string; do not use title, IP or client connection as identity. Device UID may be generated once and persisted in NVS; factory reset/replacement requires explicit re-association. Broker client ID unique per device; broker credentials per device, ACL to its own namespace. Core maps UID to machine UID; unknown devices quarantined until paired. Never infer machine identity from payload profile.

| Suffix | Publisher | QoS | Retain | Phase |
|---|---|---:|---|---|
| info | Device | 1 | yes | M1 |
| availability | Device / broker will | 1 | yes | M1 |
| state | Device | 1 | yes | M1 |
| observation | Device | 1 | no | M1 |
| diagnostics | Device | 1 | yes | M1 |
| command | Core | 1 | no | Optional |
| command/result | Device | 1 | no | Optional |
| frame | Device | 0 | no | Optional |
| trace | Device | 0 | no | Optional |

Only Core publishes `pinballconnect/v1/machine/<machine_uid>/...` semantic state/events (PC-004). Consumers must not trigger achievements directly from device observations. Topic names frame/trace follow PC-004's frame proposal and replace the earlier conversational dmd/frame suggestion. No wildcard publishing; restrict subscriptions and commands. No secrets or personal data in device messages. Local broker access control mandatory; TLS when trust boundary requires it; no internet exposure.

## 5. Common types and envelopes

All JSON messages carry integer schema_version=1, device_uid matching topic, boot_uid (new random UUID per boot). Availability will uses boot_uid set before connecting. Other required fields depend on topic below. IDs lowercase UUID except profile/pattern/feature identifiers (ASCII lowercase letters, digits, dot, underscore, hyphen, max 96 chars). Firmware/profile version strings max 64 chars. Unsigned integer fields nonnegative and <= 9007199254740991 (JSON interoperable range); no float scores, NaN or Infinity. Null means unknown, not zero. Required nullable fields must be present. Unknown optional fields ignored; unknown enum/observation kinds stored as unsupported evidence, not interpreted. Unsupported major version quarantined; additive optional fields allowed in v1, incompatible changes require v2. No unbounded text.

### info (retained)

Required: firmware_version (build identifier), profile_id, profile_version (nullable if none), capabilities object of booleans, display_formats array, schema_version/device_uid/boot_uid. Capabilities distinguish direct and inferred recognition, optional trace/frame/commands, replay support. Absent capability means unsupported. Profile identifiers are stable across compatible rule revisions; Core checks compatibility before semantic processing.

```json
{
  "schema_version": 1,
  "device_uid": "10000000-0000-4000-8000-000000000001",
  "boot_uid": "20000000-0000-4000-8000-000000000001",
  "firmware_version": "d1-contract-dev.1",
  "profile_id": "fish_tales",
  "profile_version": "0.1",
  "capabilities": {
    "game_state_inference": true, "score": true, "ball": true,
    "player": false, "feature": true, "frame": false,
    "trace": false, "commands": false, "replay": false
  },
  "display_formats": ["mono1_msb_row"]
}
```

All examples are synthetic target-contract fixtures, not actual current MQTT outputs.

### availability (retained)

Required: status = online/offline; common fields. Use retained QoS 1 offline Last Will configured before connection; publish info then online, then state/diagnostics after connection. Graceful disconnect publishes offline. Broker keepalive proposed 30 s. Availability indicates transport only, never cabinet power. Ignore stale retained state/health from a different boot; reconnect refreshes snapshots. Core uses receipt timestamps and heartbeat expiry even when retained availability says online.

### state (retained snapshot)

Required: capture_uid (new UUID each acquisition start/re-alignment after continuity loss, null before capture), uptime_us (64-bit monotonic since boot, within JSON range), state_revision (strictly increasing per boot), observation_highwater (last allocated observation_seq; zero before any), signal (present/absent/unknown), capture_state (waiting/running/degraded/stopped), observed_game_state (attract/in_play/game_over/service/startup/unknown), observed_ball_number, observed_player_number, observed_score (nullable integers), power_state (on/off/unknown), stop_reason (nullable string <=128). Each observed value has corresponding sample_uptime_us in a field_times object (null if unknown). Never infer power solely from silence or signal loss. Clear stale observations on capture epoch change; refresh state on changes and at least every 5 s when connected, including stopped capture. Core marks stale after 15 s without a fresh heartbeat, measured from receipt of non-stale live messages, and marks dynamic fields unknown according to profile-specific freshness (default proposed 5 s). Retained snapshot alone does not refresh liveness or reconstruct history.

### diagnostics (retained snapshot)

Required: uptime_us, capture_uid, observation_highwater, checked_frames, recognition_samples, expected_sample_stride, skipped_sample_slots, capture_errors, observation_drops, queue_depth, queue_capacity, queue_highwater, reconnects, last_stop_reason. Cumulative counters per boot; use null for unavailable measurement, not zero. Counter resets only with boot change; capture-local frame counters may instead be explicitly separate. Include optional max_handover_us, max_recognition_us, free_heap_bytes and transport_publish_failures. Publish every 10 s and on critical changes; separate nonblocking status slot from observation queue. Do not send every frame diagnostic.

## 6. Observation message

Required fields: common fields; capture_uid (nullable for device-level signal/health), observation_seq (starts at 1, increments for every generated observation before queueing, never reused within boot), uptime_us (time supporting observation was captured, not publish time), profile_id/profile_version (nullable for nonrecognition), observation_type, quality (observed/inferred/unknown), value object, evidence object (may be empty for health observations). Optional occurrence_uid for matched pattern lifecycle. Evidence: frame_seq (capture-relative >=1), frame_crc32 (uppercase 8 hex chars, CRC-32/ISO-HDLC over actual frame bytes), format_id, method, sample_stride; optional region signature and algorithm. Frame sequence is NOT message identity. Multiple observations from one frame use distinct observation_seq. Core records observed_at UTC reception and only sets occurred_at when time mapping is justified; no device UTC required. Use 64-bit monotonic timer, preserve original timestamp on retry. Capture UID separates frame sequence resets; boot UID separates observation sequence resets. Device must report known continuity gaps and counter rollover rather than silently restart numbering.

```json
{
  "schema_version": 1,
  "device_uid": "10000000-0000-4000-8000-000000000001",
  "boot_uid": "20000000-0000-4000-8000-000000000001",
  "capture_uid": "30000000-0000-4000-8000-000000000001",
  "observation_seq": 1843,
  "uptime_us": 8643050000,
  "profile_id": "fish_tales",
  "profile_version": "0.1",
  "observation_type": "score",
  "quality": "observed",
  "value": {
    "score": 48750120,
    "score_role": "current",
    "displayed_player_number": null,
    "displayed_ball_number": 2
  },
  "evidence": {"frame_seq": 351768, "method": "digit_template", "sample_stride": 8}
}
```

### Vocabulary and value constraints

| observation_type | Required value fields | Meaning |
|---|---|---|
| signal | status: present/absent/unknown | Electrical DMD activity, not power |
| game_state | state: startup/attract/in_play/game_over/service/unknown; transition: started/ended/detected | Candidate state, not session ID |
| score | score: integer or null; score_role: current/final/bonus/jackpot/high_score/unknown; displayed_player_number, displayed_ball_number: positive integer or null | Displayed or inferred value, not durable game total |
| ball | displayed_ball_number: positive integer or null; extra_ball: boolean or null | Visible ball state, not physical drain |
| player | displayed_player_number: positive integer or null | Position, not identity |
| pattern | pattern_id; action: started/ended/detected | Profile-defined display evidence |
| feature | feature_id; action: started/ended/awarded/detected/completed; displayed_player_number, displayed_ball_number: positive integer or null | Candidate semantic hint, not counted achievement |
| capture_gap | reason; first_frame_seq, last_frame_seq: integer or null; lost_count: integer or null | Lost continuity; range inclusive if known |

For pattern/feature start/end pairs, require occurrence_uid, stable across the pair, unique within boot. Discrete detected hints do not assert duration. Do not synthesise end timestamps at disconnection. Repeated display matches may represent one or multiple real occurrences; Core decides using profile and game context. Do not turn feature label detection into an award automatically. Explicit score_role final with quality inferred and method score_plus_total_bonus must include base_score, bonus_total, bonus_sequences in evidence. Direct post-bonus display uses method post_bonus_display. Score arithmetic checked without double counting; unknown final score stays null. No uncalibrated numeric confidence.

For inferred game_start/game_over, preserve evidence and optional last observed ball/score context; a later score message may share the triggering frame. Core must support this without duplicate sessions.

## 7. Delivery, gaps and recovery

INT-005/006/017: QoS 1 is at least once, not durable exactly once. Core deduplicates by (device_uid, boot_uid, observation_seq) in persistent storage; identical duplicate is harmless, conflicting duplicate quarantined and reported. Validate before interpreting. Persist observation and semantic state/event/outbox transactionally; publish event with stable event_uid. Per-device serial application; no global order across machines or MQTT topics. State snapshots never increment achievement counters. Core keeps per-boot highwater, detects missing sequences (including tail loss via snapshots), allows bounded reordering (proposed 2 s/128 observations per device), records gaps and marks affected history incomplete. Late arrivals stored with provenance; reconcile explicitly, never replay stale automation events. Snapshot watermark is evidence of generated observations, not receipt acknowledgement. Initial mid-boot connection may lack prior history; mark uncertain instead of fabricating a start.

M1 device queue proposed 32 observations, bounded and measured (maximum JSON size does not mandate fixed 2 KB per slot; use compact internal records). Preserve FIFO; on full/offline discard new observation only if necessary, increment sequence and drop counter, never block capture. Attempt reconnect without stopping acquisition where validated; current boot gate and stop behaviour remain limitations until changed and tested. Publish current snapshot and counters after reconnect; no promise of replay in M1. Do not retry application-level messages with new IDs. Optional M2 bounded replay with capability, expiry and receiver acknowledgement requires separate revision; no durable offline guarantee today. Reboot, outage, capture stop and signal loss must not imply game over. Core marks active session uncertain/interrupted as appropriate and only resumes if evidence supports same session. Old-boot late messages cannot overwrite new state. Distinguish intentional stride sampling from unintended lost samples and observation loss; all can affect recognition coverage.

## 8. Optional interfaces

Frame topic intentionally reserved, disabled for M1. Binary format proposal requires separate wire appendix and test fixtures before activation: fixed versioned header carrying device/boot/capture identity, frame_seq, uptime_us, encoding, dimensions, payload length and CRC. Support mono1_msb_row (512 bytes for 128×32) and separately validated packed gray2 (1024 bytes); never label current bitplanes grayscale. Explicit gaps and keyframes required for change-only transport. Preview may drop frames, never a substitute for reliable recognition. Trace is bounded diagnostics, off by default. No permanent raw retention by default.

Commands reserved, unsupported by default. Before enabling: define command_uid, target boot, expiry with reliable clock or fresh nonce/lease, allowlist, parameters, result status (accepted/rejected/completed/failed), idempotency and maximum duration. Proposed request_state, request_diagnostics, set_frame_stream, set_trace only; device may reject if capture at risk. No retained commands, no remote actuator control, restart or profile flashing in M1.

## 9. Migration from experimental interface

| Existing message | Proposed observation or state | Notes |
|---|---|---|
| status online | availability + info | Requires unique UID, boot and will |
| status capturing/stopped | state + diagnostics | Distinguish signal and capture, unknown power |
| game_start | game_state in_play/started, inferred | Preserve existing low-score/ball-1 heuristic |
| game_over | game_state game_over/ended, inferred | Separate optional final score observation |
| score | score/current | Legacy ball 0 maps null; player unknown |
| ball_lock, multiball, video_mode | feature/detected | Profile validates count/action |
| extra_ball | feature/detected | Do not assert award vs played without evidence |
| final_score_source | score evidence method | Keep bonus arithmetic provenance |
| sequence/elapsed_us | frame_seq and capture timing | New observation_seq, uptime_us and epochs needed |

A read-only legacy adapter may support one configured device for development, with explicitly synthetic identities, unknown gaps and incomplete history; do not run two same-namespace D1 builds concurrently. Adapter cannot guarantee loss detection or make old code compliant. Do not dual-publish both legacy and new observations into same semantic session. Preserve current firmware and tests in separate branch; implement serializer and replay fixtures before live modifications.

## 10. Capacity and validation

Eight active machines / 32 participants required (four-player planning assumption), twenty desirable, forty exploratory. Normal traffic hypothetical 5 observations/s/device × 400 bytes = 0.128 Mbps at eight, 0.32 Mbps at twenty, excluding overhead and snapshots. Current stride ~15.25 samples/s/device, not observation rate. Full physical mono1 stream at 122 fps would be ~4.0 Mbps at eight, ~10.0 Mbps at twenty; previous 40.7 fps packed gray2 scenario is different. Measure actual throughput, burst lengths, queue use, CPU, Wi-Fi contention and capture handover; no hardware capacity guarantee. No raw stream needed for M1. Prioritise acquisition and core events over optional display, trace or analytics.

| Test ID | Acceptance / evidence |
|---|---|
| IC-V01 | Two identical builds with distinct UID cannot cross-attribute; eight-machine replay, twenty stretch |
| IC-V02 | Repeated MQTT delivery, same-frame multiple observations, conflicting duplicate; zero double counts |
| IC-V03 | Missing middle/tail observations, queue overflow, stale retained state; explicit incompleteness |
| IC-V04 | Boot/capture epoch change, >72 min monotonic timing, old-boot late message; no false game completion |
| IC-V05 | Broker outage/reconnect, hard power loss and silent capture stop; distinguish connectivity/power |
| IC-V06 | Valid and invalid JSON, UID mismatch, oversized and unknown version/type; isolate failure |
| IC-V07 | Replay three annotated single-player games, score and final score provenance; compare existing baseline |
| IC-V08 | Repeated feature animation, identical bonus sequences and missing boundaries; no duplicate achievement |
| IC-V09 | On-device A/B capture with MQTT off/on, measured handover and loss; no added capture loss under standard conditions |
| IC-V10 | Eight-machine 24 h soak, bounded queues/memory and host headroom; p95 recognised-event-to-publication <100 ms proposed (not action-to-recognition) |
| IC-V11 | Core restart, persistence/outbox replay; no stale event actuations or duplicate durable records |
| IC-V12 | Multiplayer and multiple bonus fixtures, explicit unknown attribution until validated; later phase |
| IC-V13 | Optional commands/frame/trace disabled by default; invalid/expired requests rejected before any activation |

Simulator uses independent IDs, staggered recorded timelines, deterministic expected outcomes, malformed and loss-injection fixtures. Real multi-device radio and cabinet tests separately authorised. Benchmark against the D1 capture baseline and ensure no GPIO or factory-control change.

## 11. Traceable contract requirements

All are proposed for review. Must applies to M1 except optional/future capabilities explicitly marked.

| ID | Requirement | Validation |
|---|---|---|
| INT-001 | Persistent unique device UID | IC-V01 |
| INT-002 | Advertise capabilities, build and profile | IC-V06 |
| INT-003 | Versioned bounded schemas | IC-V06 |
| INT-004 | Source attribution independent of title | IC-V01 |
| INT-005 | Durable idempotency | IC-V02,11 |
| INT-006 | Detect sequence gaps and tail loss | IC-V03 |
| INT-007 | Preserve monotonic time and epochs | IC-V04 |
| INT-008 | Profile-defined feature IDs | IC-V08 |
| INT-009 | Core owns sessions and players | IC-V07,12 |
| INT-010 | Optional live image independent of observations | IC-V13 |
| INT-011 | Nonblocking acquisition and diagnostics | IC-V09 |
| INT-012 | Unknown distinct from zero/false | IC-V05,07 |
| INT-013 | Optional bounded authenticated commands, acknowledgement | IC-V13 |
| INT-014 | Verify profile compatibility | IC-V06,07 |
| INT-015 | Automation-platform independence | IC-V01 |
| INT-016 | Independent concurrent devices | IC-V01,10 |
| INT-017 | Explicit continuity and recovery limitations | IC-V03,04,05,11 |
| INT-018 | Optional server recognition using raw data | IC-V13 |

Maps to PC-003 NFR-REL-001/002/003, NFR-PER-001/002/004, NFR-SEC-001/002, NFR-OBS-001 and NFR-EXT-001; PC-004 device identity, quality and event model. Existing PC-005 validation remains applicable.

## 12. Decisions and implementation gate

Review edge-observation boundary, UID provisioning, JSON limits, QoS/heartbeat, queue/drop policy, epoch semantics, profile vocabulary and M1/M2 split. Exact JSON Schema files and executable golden fixtures to be created and reviewed before modifying firmware; optional binary header and command schema not frozen. Live recognition reliability, capture restart, multiple bonus, multiplayer, attract mode and Wi-Fi concurrency are unresolved. Neither publication nor contract approval authorises flashing hardware. No implementation change in this revision.

0.1 — 2026-12-08 — Initial evidence-based device contract, draft for review.
