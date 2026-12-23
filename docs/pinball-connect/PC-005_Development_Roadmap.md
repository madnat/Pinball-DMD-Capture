# PC-005 — Development Roadmap & Validation Strategy

**Revision:** 0.7 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** Deliver the cabinet path independently of Plus. D1–D6 cover the host and shared validation. Local triggers do not depend on the optional D7 full-frame bus.

## 1. Starting point and constraints

Fish Tales is the first development target. Prior acquisition investigations established promising frame reconstruction and hashing, with timing sensitivity when network/display workloads compete with acquisition. The latest D1 MQTT Recogniser was reviewed in the reconciliation reports and PC-006 rev 0.1. Preserve that experimental baseline and port its tested recognition logic/templates to Core. It is not the target wire interface. Do not assume full-rate MQTT or WebSocket operation has been proven. Prefer direct WebSockets subject to controlled resource and reliability comparison. Protect existing firmware and experimental branches.

## Cabinet qualification track

| Gate | Requirements | Evidence required |
|---|---|---|
| V-CAB-01 | FR-CAB-001 | Phone setup and recovery on iOS and Android. Protect credentials before release. |
| V-CAB-02 | FR-CAB-002/003 | Corrupt profile rejection, offline verified cue, CRC collision, repeated dwell and missing frame fixtures. |
| V-CAB-03 | FR-CAB-004 | Compare classic and S3 across all eight profiles with PCP offline, slow and reconnecting. Record internal heap, queue peak, stalls and loss. |
| V-CAB-04 | FR-CAB-005 | Spare-board power interruption during each update and independent rollback. |
| V-CAB-05 | FR-CAB-006/007 | Verify cold boot, one-shot re-entry, wrong credentials, no automatic portal during outages, timeout with and without settings, PCP isolation and recovery. Test boot-held input, bounce, cancellation and confirmed erase. Compare heap and queue peaks in both modes. |
| V-CAB-06 | FR-CAB-008 | Before PCB approval review power paths, enable bias, input isolation and USB coexistence. On a spare prototype scope both rails during cold start, S3 reset, setup, owner reset and commanded C6 off/on. Check load, inrush, decay, backfeed and brownout margins against selected component limits. Require no S3 restart, unintended C6 power pulse or disturbance to the DMD source. |
| V-CAB-07 | FR-CAB-009 | Verify commissioning with C6 present, absent and deliberately off. A missing DMD signal, Wi-Fi or PCP must never trigger switching. In a controlled service test verify one discontinuity, no stale cues, new C6 boot identity and fresh STATE then FULL before resuming recognition. Also test S3-only restart with the C6 boot unchanged. |

These are pending hardware gates. Independently USB-powered boards cannot qualify a switched supply.

## 2. Delivery increments

| Increment | Deliverable | Exit gate |
|---|---|---|
| D0 — Baseline | Review PC-001–008, record split recognition and local expansion decisions, freeze network fixtures | Adopted v0.5 architecture; wire details remain open; evidence and open questions logged |
| D1 — Foundation | Container skeleton, transport-neutral raw-frame ingestion, direct WebSocket candidate adapter and isolated MQTT comparison adapter, machine registry, schema fixtures, SQLite migrations, raw-frame replay simulator and ported Fish Tales recognition | Two independently identified simulated machines; standalone installation and repeatable tests |
| D2 — First live milestone | Fish Tales state and health, session lifecycle, selected validated events, standalone dashboard and HA MQTT discovery | After Core replay passes, adapt capture firmware in separate branch; real machine demonstration, comparison against capture-only baseline; gaps visible |
| D3 — Game tracking | Anonymous multiplayer, scores, turns, extra balls, session recovery, historical views | Annotated replay and real game tests; no invented values |
| D4 — Game intelligence | Versioned Fish Tales feature catalogue, recognition evidence, discovery book, timeline | Per-feature detection metrics; unsupported features labelled |
| D5 — Home experience | Home events, collection and TV dashboards, optional player assignment, automation examples | Eight-machine load and home-event acceptance; no mandatory cloud |
| D6 — Packaging and scale | ARM64/AMD64 images, HA app and Compose, upgrades, backup/restore, documentation | Supported host benchmark; installation and recovery acceptance; twenty-machine exploration |
| D7 — Extensions | Other profiles/platform adapters, optional colourisation, full-frame RS-485 local accessory expansion (PC-007) | Separate scope, compatibility and safety gates; not core release blockers |

Scalability tests start at D1 and recur throughout; eight-machine capacity is required for a core product release, not necessarily the first live prototype. No dates or effort estimates are committed. Any changes to cabinet firmware require separate review and regression evidence.

## 3. Simulator and test data

Build replay tooling from annotated recordings of actual Fish Tales gameplay, with original sequence, frame dwell, source format and expected events. Generate unique device/machine/boot/capture IDs, independent time offsets and mixed game scenarios. Test full and change-only streams against identical pixel/timing ground truth, CRC collisions, missing transition and repeat-count records, resynchronisation and reconnect. Do not infer events from CRC alone. Preserve source recordings and ground-truth labels with checksums; do not treat simulated duplicated streams as proof of real wireless capacity or recognition across different titles. Add synthetic inputs for malformed payloads, duplicate/out-of-order delivery, gaps, restarts, clock drift, simultaneous events, power-cycle and reconnect. Test 1, 2, 4, 8, 20 and optionally 40 streams. Exercise synchronized bursts and realistic randomized timings. Separate recognition correctness from ingestion throughput, dashboard fan-out and optional colourisation.

## 4. Validation matrix

| Test ID | Requirements | Scenario and pass condition |
|---|---|---|
| V-001 | FR-MCH-001/003/005 | Two same-title machines and device replacement; stable machine histories, correct association, diagnostics visible |
| V-002 | FR-MCH-002/004, NFR-REL-003 | Attract/in-play/service, power-off and network disconnect; no false power-off, stale/unknown explicitly shown, reconnect isolated |
| V-003 | FR-SES-001/002 | Annotated normal, abandoned and interrupted sessions; correct boundaries and status within measured tolerance |
| V-004 | FR-PLY-001/002/003 | Anonymous and named multiplayer, player change and retrospective assignment; correct score attribution; unknown score retained |
| V-005 | FR-BAL-001/002 | Normal turn, extra ball, ball save, multiball and bonus; no false turn completion; report timing error and unsupported physical drains |
| V-006 | FR-EVT-001/002/003, NFR-REL-002 | Repeated animation, repeated legitimate achievement, duplicate delivery, missing frames; correct counts and event identity; zero cross-machine attribution errors |
| V-007 | FR-PRF-001/002, NFR-EXT-001 | Load two valid profile definitions and reject invalid inputs; no capture firmware flash or core DB change for new feature; discovery distinguishes unknown/not observed |
| V-008 | FR-HOM-001/002 | Multiple machines/sessions over home-event boundary; correct membership, highlights and aggregate policy |
| V-009 | FR-UI-001/002, NFR-ARC-001 | Standalone installation without HA or WAN; live status, history and games-room display where implemented |
| V-010 | FR-INT-001/002 | HA discovery, event automation, retained state freshness, reconnect, API authentication and pagination; no stale trigger replay |
| V-011 | FR-HIS-001/002, NFR-DAT-001 | Restart, container replacement, backup/restore, export/deletion; verify record integrity and retention limits |
| V-012 | NFR-PER-001/003/004/005, NFR-REL-004 | Eight streams, 32 participant records, representative HA load and up to ten viewers; 24-hour soak, no unexplained recognition input loss, stable memory, provisional CPU/latency targets in PC-003 |
| V-013 | NFR-PER-002 | Twenty streams on suitable low-cost host, forty exploratory; record throughput, resource headroom and first saturation point, no claimed capacity before evidence |
| V-014 | NFR-REL-001 | Capture-only versus feature-enabled hardware A/B; compare frame loss, timing, watchdogs and reconnect; no additional loss under agreed conditions |
| V-015 | NFR-REL-002/003, NFR-OBS-001 | Broker/service restart, overloaded queues, single-machine failures; no duplicate durable events, visible gaps, bounded queues, unaffected other streams |
| V-016 | NFR-ARC-002/003 | Fresh install and upgrade on supported ARM64/AMD64 hosts, volume migration and rollback/restore; history preserved |
| V-017 | NFR-SEC-001/002 | Reject malformed/oversized messages, unauthorised publishers and API callers; secrets absent from logs; profile validation |
| V-018 | FR-DMD-001/002 | Selected live grayscale streams; optional colour separately; throttle visual output before core recognition; compare acquisition baseline |
| V-019 | FR-EXP-001, NFR-SAF-001 | Future PC-007 tests: 3 m (5 m stretch), eight listeners, full frames, electrical noise, combined network/bus workload, network-off acquisition, loss of link, reset, limit and safe-off checks; no connection to factory actuators |
| V-020 | FR-INT-003 | Future adapter compatibility test per ecosystem; demonstrate only documented supported capabilities |

## 4a. Additional validation

| Test | Requirements | Acceptance |
|---|---|---|
| V-021 | FR-CAP-001/002, NFR-EXT-002 | Core recognises annotated raw replay; profile changed without firmware update; full vs optimised replay yields equivalent timeline/events when lossless; detect gaps explicitly. |
| V-022 | FR-EXP-002, NFR-EXP-001/002 | PC-007 bench/cabinet qualification; local feed continues with broker absent and while network queue saturated, without added acquisition errors. |

## 4b. Acquisition and transport investigation programme

Run these engineering experiments against the same annotated source sequences and, where practical, repeatable cabinet/bench conditions. T IDs are experiment identifiers (not replacements for V requirement-validation IDs). Preserve baseline firmware and logs; physical testing and uploads require separate authorisation. Develop Core and replay fixtures first; bench qualification of the optional local bus is not a Core release gate.

| Test | Configuration | Evidence / decision |
|---|---|---|
| T1 | Capture-only physical bitplanes, full rate | Reference frame integrity, source timing, handover, CPU and memory |
| T2 | Capture + grayscale reconstruction | Verify phase, pixels and intensity against reference; additional processing and latency |
| T3 | Full physical frames on RS-485 | Transmit/receive counts, CRC, gaps, acquisition impact |
| T4 | Full grayscale frames on RS-485 | Compare T3 with verified visible-image reconstruction |
| T5 | Full physical frames via WebSockets and MQTT QoS 0 and 1 | Compare delivery, duplicates, outbox/queue use, capture and latency |
| T6 | Full grayscale frames via WebSockets and MQTT QoS 0 and 1 | Compare T5; preserve recognition evidence and acquisition |
| T7 | Network batches 1/2/4/8 for both candidates; proposed max age 200 ms | Measure overhead, memory, delay, burst loss, exact per-frame timing; retain full-frame reference |
| T8 | Simultaneous candidate network transport and RS-485 | Compare all capture/bus/network counters to single-path baseline; independent capacity |
| T9 | Core/network unavailable at boot (broker absent if applicable), disconnect/reconnect and saturated network | Capture and fresh local feed continue; explicit network gaps and full resync |
| T10 | Verified identical-image suppression | Only after batching baseline; compare bytes, transition/dwell/timestamps and recognition outputs; test CRC collision, lost reference and resync |
| T11 | RS-485 1/2/8 listeners, 3 m trunk (5 m exploratory), cabinet noise | Per-receiver packet CRC and sequence, late join, faults and fresh delivery |
| T12 | Extended endurance and repeated recovery | 24 h standard-load target, stable queues/memory, no added acquisition errors; eight-stream Core replay and real radio tests separately |

T1–T2 reference precedes transport tests; T3/T4/T11 and combined local tests may run later with expansion hardware. T5–T7 establish network reference before T10. Compare configurations with equivalent source workload; run normal play, attract, rapid animation, static screens, shutdown/restart and fault injection. Capture counts (physical frames, valid reconstructed frames, alignment and continuity errors, worst handover, watchdog), generated/transmitted/received records and frame counts for each output, broker acknowledgement vs Core ingestion, duplicate/gap/CRC counts for each receiver, queue/outbox capacity and high-water, free heap/CPU, source timestamp fidelity and per-stage latency. Attribute losses to capture, reconstruction, queue, transport or receiver; report unknown causes explicitly.

Primary gate: zero additional acquisition errors attributable to either output under defined standard conditions, no silent loss, valid frame integrity and no cross-path starvation. Report absolute loss as well as comparison to baseline; under injected faults require explicit gaps, bounded recovery and fresh local data, not zero loss. Establish quantitative transport-loss/latency limits from evidence before qualification. Do not adopt sampling as default; only select optimisations after equivalence tests. If combined workload fails, test resource isolation and alternative communications processor/FPGA rather than weakening acquisition. Map T1–T12 to V-012/014/015/019/021/022 and PC-006/007. Record results separately; no test is claimed executed by this document.

## 4c. Controlled network transport comparison (NET)

NET cases refine T1/T5–T9/T12; avoid duplicating equivalent trials. Use separate single-transport firmware builds with identical acquisition, representation, records, buffering/age budget, hardware, source workload, Wi-Fi and equivalent security settings. Test idle connected and disconnected conditions as well as streaming. Start with full-frame data, no compression or game recognition on ESP32.

| Test | Configuration |
|---|---|
| NET-01 | Acquisition-only reference; Wi-Fi off, plus idle Wi-Fi control |
| NET-02 | MQTT QoS 0, individual full frames |
| NET-03 | MQTT QoS 1, individual full frames |
| NET-04 | Direct WebSocket binary individual frames |
| NET-05 | MQTT QoS 0, bounded full-frame batches |
| NET-06 | MQTT QoS 1, same batches |
| NET-07 | WebSocket, same batches |
| NET-08 | WebSocket batches with lightweight cumulative application receipt acknowledgement |
| NET-09 | Both candidates: disconnect, Core unavailable, broker unavailable where applicable, slow receiver, recovery and bounded queue overflow |
| NET-10 | Both qualifying candidates: endurance, representative 1/8/20 Core replay loads and real radio tests; combined RS-485 when hardware available |

Record frame-level verified delivery at Core, duplicates, gaps, CRC, acknowledgement scope, latency, worst handover and deadline margin, per-core CPU, interrupt effects, static RAM/flash, min heap and largest free block, stack watermarks, queue/outbox high-water and reconnect peaks. Record build/toolchain/library versions and TLS configuration; do not compare plaintext against encrypted transport as if equivalent. Define resource and loss/latency thresholds from baseline before declaring pass; prioritise no added capture errors, explicit loss/recovery, isolation and headroom (PC-003 NFR-RES-001/NFR-TRN-001). Select one production transport; do not require both in production. WebSockets preferred if reliability and headroom support it; MQTT if demonstrably better. Optional RS-485 qualification not a blocker for Core development. No test results implied.

## 5. Acceptance and measurement protocol

For each run record commit/image digest, firmware version, profile versions, host CPU/RAM/storage, transport and endpoint/broker settings, network conditions, stream count/rates, viewer count, HA workload, duration and raw logs. Measure frame sequence gaps, per-machine queue lag, CPU average/peak, memory peak/trend, database growth, event recognition precision/recall against annotation, false events, score accuracy, p50/p95/p99 latency and restart recovery. Establish feature-specific timing/accuracy thresholds from labelled data before calling a feature supported. Measure event recognition-to-publication separately from physical action-to-recognition. Proposed Core p95 evidence-to-publication/UI <1 s and score update <=500 ms replace the prior 100 ms publication proposal; local delivery <=10 ms and effect initiation <=50 ms after recognition are separate proposed targets. Measure stages and clock correlation uncertainty as specified by PC-003; no target justifies guessing an event. CPU <70% average under standard load is provisional; record core saturation and HA responsiveness too.

Use a wired host where practical; run eventual multi-device wireless tests to validate contention and capture impact. Simulated load alone cannot qualify Wi-Fi performance. Report unsupported observations, gaps and failures as such. A release report shall link each applicable requirement to test evidence or an explicit waiver and limitation. Future features need not pass before core release.

## 6. Repository and implementation workflow

Maintain documentation in `docs/pinball-connect/`. Proposed future code location `pinball-connect/` at repository root, subject to review of actual repository layout. Use a documentation-only branch/PR initially. Keep capture experiments intact. Codex should reference requirement and test IDs in implementation plans, tests and PR descriptions; prefer small reversible changes. CI should run unit, schema, replay, integration and container build tests, with hardware tests separately recorded. Never publish credentials, private recordings or unlicensed game assets. Review profile licences before distribution. Version schemas, profiles and database migrations separately from application release versions.

## 7. Decision and risk register

| ID | Risk / unresolved decision | Next action |
|---|---|---|
| R-01 | Network transport not selected; MQTT experimental | Freeze transport-independent fixtures; NET-01–10 comparison and documented selection |
| R-02 | DMD cannot expose all game events | Annotate real games, classify observability, define optional sensors only where justified |
| R-03 | Network work affects capture timing | A/B hardware regression; bounded nonblocking transport; consider expansion only if necessary |
| R-04 | Recognition CPU cost or Wi-Fi limits at scale | Replay benchmarks and physical multi-device validation |
| R-05 | Ambiguous scores, player and ball transitions | Context-aware recognition and explicit unknown/incomplete state |
| R-06 | Power-off confused with connectivity loss | Validate signal/power evidence and independent states |
| R-07 | Colourisation compatibility/licensing | Separate investigation; optional scope |
| R-08 | Profile/artwork rights and community quality | Define licences, review and validation process |
| R-09 | Data loss on service update or restart | Transactional persistence, backup/restore, migration tests |
| R-10 | Unsafe future physical effects | Separate local safety architecture and hardware validation before enabling |
| R-11 | Other platforms have limited event/device semantics | Adapter feasibility review; do not promise parity |

## Revision history

0.1 — 2026-12-08 — Initial roadmap, test strategy and risk register.
0.2 — 2026-12-08 — Raw replay and Core-first development; expansion validation reserved.
0.3 — 2026-12-08 — T1–T12 reliability investigation, differentiated latency gates and full-frame-first optimisation.
0.4 — 2026-12-08 — NET-01–10 comparison, resource headroom and transport-neutral Core development.
