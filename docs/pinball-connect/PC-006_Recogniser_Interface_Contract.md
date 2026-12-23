# PC-006 — Capture Interface Contract (formerly Recogniser Interface Contract)

**Revision:** 0.7 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** PC-006 defines the game-independent frame input. Local recognition is downstream of this input. No local event changes the native image or replaces a frame.

Supersedes the edge-recognition proposal in PC-006 rev 0.1 (preserved in Git history). See [PC-003](PC-003_Technical_Architecture.md), [PC-004](PC-004_Information_Model.md), [PC-005](PC-005_Development_Roadmap.md), [PC-007](PC-007_Local_Expansion_Interface.md).

## 1. Decision and scope

Capture firmware is game-independent within supported DMD electrical/protocol families. Capture, validated pixel reconstruction, CRC32, sequence, timing, generic lossless data optimisation, signal and health reporting belong on the cabinet device. The daughterboard may verify local accessory cues against one profile. Authoritative recognition, OCR, sessions, player attribution, achievements and history belong in Plus. A profile update must not require firmware flashing. The existing D1 Recogniser remains an experimental baseline and source of algorithms/fixtures, not the production interface.

Optional local modules receive full DMD data independently over the proposed PC-007 bus; they may recognise patterns locally for their own effects. Network compression does not alter that feed. Capture must not depend on network, broker or Core connectivity. No network, bus or UI task may block acquisition.

### Two distinct links

Use the [PC-006 grayscale v1.1 bench mapping](../../experiments/three-board-bench/PROTOCOL.md) on the one-way C6 UART. Do not send network handshakes to the C6. Preserve device, boot, epoch, sequence and source timing. The S3 fans out to independent local and optional network consumers. TCP 6006 is the bench transport. The following WebSocket and MQTT candidates concern only the Plus link. A network disconnect must not restart capture or interrupt local cues.

### Power and restart boundaries

The production C6 receives power from the S3 daughterboard. Power control is local hardware, outside PC-006. No configuration traffic or reset command is added to the one-way stream. Distinguish requested rail state, verified power-good if fitted, valid UART traffic, DMD activity and machine power. Without feedback the measured rail state is unknown.

On deliberate C6 power removal, mark a discontinuity, discard partial UART data, flush queued stale frames and cancel pending matches. On restoration require a new source boot identity and valid STATE. A waiting STATE can prove communication. Require a running epoch and verified FULL before recognition resumes. If only the S3 restarts, the C6 may retain its boot identity. Rejoin at a fresh STATE boundary without inventing a source reboot or replaying old cues. Report any missed interval as uncertain.

## 2. Evidence baseline

See [current state](../PINBALL_RECOGNISER_CURRENT_STATE.md), [as-is MQTT](../PINBALL_RECOGNISER_MQTT_INTERFACE_AS_IS.md), [readiness](../PINBALL_CONNECT_INTERFACE_READINESS.md). D1 captures 512-byte mono1 MSB-first row-major 128×32 physical bitplanes at ~122/s, samples every eighth for recognition (~15.25/s), computes IEEE CRC32 and FNV-1a region signatures. 32-bit capture microseconds wrap ~71.6 min. Two final scores matched in three cabinet games; third transcription uncertain. Capture stopped at 102,324 processed frames near shutdown; automatic restart and full target not proven. Fixed topics, no unique identity or boot ID, 16-entry telemetry queue, offline events discarded, no last will. Earlier TTGO grayscale reconstruction ~40.7/s, 1024 bytes packed gray2, is distinct. Wi-Fi has interfered with DMA handover in prior experiments. Full-rate raw network and simultaneous local broadcast not proven.

## 3. Shared logical frame model

| Field | Meaning |
|---|---|
| device_uid | Persistent provisioned UUID; separate from machine UID |
| boot_uid | New UUID at device boot |
| capture_uid | New UUID at acquisition start or re-alignment after discontinuity |
| frame_seq | Monotonically increasing physical or reconstructed frame index within capture epoch; source format declared |
| uptime_us | 64-bit monotonic acquisition timestamp since boot, not transmit time |
| format_id | mono1_msb_row or gray2_packed (exact gray2 packing to validate) |
| width, height | Pixel dimensions |
| pixel_length | Exact payload byte length |
| image_crc32 | CRC-32/ISO-HDLC over exact pixel bytes (reflected polynomial 0xEDB88320; init/final XOR all ones; check vector 123456789 = CBF43926) |
| pixels | Complete image; optional reference only for validated identical-run network mode |
| quality | Validated, discontinuity or unsupported; never silently invent image |

CRC32 is a lookup hint, not unique identity: compare bytes for suppression and significant recognition cache matches. Cache keys include format/dimensions and profile version in Core. For mono1, 512 bytes at 128×32, row-major, first pixel MSB. Gray2 1024 bytes at 128×32; bit significance, grayscale reconstruction and phase/cadence validation remain open. Physical bitplanes may alternate; never collapse differing planes or equate them with reconstructed images. Choose initial format using paired recordings and recognition equivalence, not bandwidth alone. No fixed decimation until missed short features are quantified.

## 4. Network transport candidates and delivery (proposed)

Common record types INFO, STATE, DIAGNOSTICS, FULL, REPEAT, GAP, HEARTBEAT and bounded BATCH carry the same logical fields on either transport. Binary pixel records and shared golden vectors independent of transport; exact byte layout, endianness and checksum remain open. Metadata encoding may differ only where explicitly specified. No game-specific fields. Direct WebSockets preferred subject to NET-01–10; MQTT comparator. Select one production client stack. Core association, validation and recognition are transport-independent.

### MQTT candidate mapping (not mandatory)

MQTT 3.1.1 minimum, prefix `pinballconnect/v1/device/<device_uid>/`. JSON metadata, binary frame records; schema_version=1 distinct from document revision. Proposed max JSON 2048 bytes; binary single-record max 8192 bytes proposed for initial supported displays (separate batch cap proposed below); reject malformed lengths and unknown major versions, allow additive fields. Unique device client ID and per-device broker ACL/credentials; TLS as trust boundary requires. Core associates UID with machine; never derive identity from title or IP.

| Topic | QoS / retained | Scope |
|---|---|---|
| info | 1 / yes | device, boot, firmware build, supported formats, transport modes, local-bus capability |
| availability | 1 / yes | online/offline; retained Last Will; connectivity not power |
| state | 1 / yes | capture epoch, signal, capture status, current frame/record watermarks |
| diagnostics | 1 / yes | cumulative capture/transport errors, queues, skipped frames, per-output loss, timing |
| frame | 0 or 1 / no | Binary full frames, bounded full-frame batches or validated lossless timeline records; select QoS by A/B test |
| command, command/result | 1 / no | Future optional bounded diagnostic requests only |

Info/state/diagnostics include schema_version, device_uid, boot_uid; state/diagnostics include capture_uid (nullable), uptime_us, increasing revision, last generated frame_seq and tx_record_seq, capture_state waiting/running/degraded/stopped, signal present/absent/unknown, nullable stop reason. Diagnostics additionally report checked_frames, capture_errors, network_drops, local_drops (null if unsupported), queue depth/capacity/highwater, reconnects, optional timing and heap metrics. Counters cumulative per boot unless explicitly capture-local. Proposed state heartbeat 5 s, diagnostics 10 s, stale after 15 s live silence; retained snapshots from old boot or stale session never establish freshness. No score, player, game profile or gameplay state fields are required on capture device. Power unknown unless separately evidenced. Product-facing topics remain PC-004.

### Direct WebSocket candidate

Capture initiates a persistent authenticated connection to a configured Core endpoint (candidate path /api/v1/capture/ws; not frozen). Negotiate protocol version, device/boot identity, capture epoch, supported formats and bounded record/batch size using INFO/HELLO and server acceptance; reject incompatible or unauthorised connections. Bind identity to provisioned credentials, not merely asserted UID; define duplicate connection policy. Use binary WebSocket messages for complete records/batches, not base64. Handle fragmentation with bounded reassembly. STATE/DIAGNOSTICS and heartbeat/ping-pong replace retained topic/will semantics; Core tracks last verified receipt, disconnect and stale state. Connectivity is not machine power. TLS as trust boundary requires; compare equivalent security configurations.

Test simple streaming first, then optional cumulative ACK identifying device/boot/capture and highest contiguous validated tx_record_seq (scope explicitly receiver validation, not persistence or recognition). ACK cadence and bounded retry window TBD; gap reporting/resync must allow progress beyond irrecoverable missing records without falsely acknowledging them as received. Reconnect with bounded exponential backoff/jitter; never block acquisition. On reconnect exchange identity/watermarks and send a full current reference; declare unrecoverable ranges. No durable replay requirement. No stale events/actuation on historical catch-up. No commands beyond minimal handshake/health/optional receipt ACK in initial candidate. Reject oversized/invalid messages and apply per-device bounded server queues. Pinning library versions and measured timeout/heap behavior are qualification tasks.

## 5. Frame record semantics and optimisation

Use independent monotonically increasing tx_record_seq per boot for generated network records (allocate before queueing), plus capture_uid and frame_seq to distinguish missing transport records from capture discontinuity. Full record includes shared logical fields and record type FULL. First valid image in every epoch/reconnect must be full. Full-frame reference mode is the correctness baseline. Start with complete physical bitplanes at the acquisition boundary, then evaluate reconstructed grayscale against that reference. No deliberate sampling as default. Preserve original frame timestamps and sequence independently of publish time.

Only after full-frame and batching tests, investigate optional change-only mode: send FULL immediately when bytes differ from previous image, and bounded REPEAT records for contiguous identical runs (first/last frame_seq inclusive, count, first/last capture uptime, referenced image CRC and frame_seq). Close previous run before sending new transition, flush repeat at a proposed <=100 ms interval even if image stays static; preserve elapsed dwell, no fabricated intermediate exact timestamps if not transmitted. Periodic FULL resync proposed <=1 s and after any queue loss. If individual capture timestamps are needed, send them or disable run compression; evaluate replay equivalence before enabling. No hash-only cache across sessions required. Never suppress based solely on CRC. No semantic/game-specific filtering on capture.

GAP record (or diagnostics if record cannot be queued) identifies reason, capture epoch, first/last lost frame or record sequence where known and counts; unknown ranges explicitly null. On lost FULL, receiver cannot interpret repeats until next verified full resync. On disconnect, bounded queues and explicit drops; no claim of durable offline replay. Use sequence and snapshot watermarks to detect tail loss. Core deduplicates by device/boot/tx_record_seq, handles bounded reordering, quarantines conflicting duplicates; preserve unknown intervals and never infer game completion on outage. Old-epoch frames cannot overwrite current state. Optional offline replay later only with explicit age, acknowledgements and no stale automation triggers.

Exact binary header, endianness, packing, packet checksum, record sequence policy and executable fixtures must be agreed before coding; logical fields shared with PC-007, not necessarily identical transport framing. No JSON/base64 image requirement.

### Network batching and delivery assurance

Agreed: prioritise complete accurate evidence over minimum network latency; Core normal interactive response is sub-second, not hard real-time. Test individual full frames first, then full-frame batches of 2/4/8, with proposed maximum batch age 200 ms measured from oldest queued frame. Flush on age, count or byte limit and at epoch boundary; do not mix epochs in a batch. Each contained record retains its sequence, source timestamp, format, length, image CRC and packet integrity. A versioned batch envelope shall allow bounded parsing; exact layout and limits pending fixtures. A lost batch may lose multiple frames; detect ranges and duplicates per contained record. No interpolation of missing evidence. Test full-frame batching before identical-run suppression.

At 40.7 grayscale fps, eight frames fill in ~172 ms (oldest to newest), versus ~57 ms at 122 physical frames/s. Message operations fall by 87.5% for full eight-frame batches; pixel volume unchanged. Illustrative 64-byte per-frame overhead: eight grayscale records = 8,704 B before batch framing; this exceeds the previous proposed 8,192 B single-record/message limit. Retain a separate per-record limit and negotiate/test bounded batch size; candidate batch cap 16 KiB including envelope, not a frozen limit. Smaller batches or age/byte caps may be needed for ESP32 heap and broker limits.

For MQTT, QoS 0 and 1 are test candidates, not guarantees; TCP delivery within a connection does not cover application queue drops or reconnect loss. QoS 1 broker acknowledgement is not proof of Core ingestion or persistence; duplicates must be harmless. Instrument broker acceptance and Core verified receive separately. Keep retained health/state QoS 1. No QoS 2 requirement. Use nonblocking producer handoff to a separate network worker; inspect pinned ESP-MQTT enqueue/publish and WebSocket write timeout/allocation behaviour, bound library buffers/outboxes, and never call network APIs in acquisition path. For WebSockets, TCP alone is not proof of validated application receipt; compare optional ACK overhead and receipt evidence. Retries may delay data only within bounded age and capacity; old data may be retained as historical evidence only with provenance, never trigger stale automations. Explicit gap and full resync on loss. No promise of offline recovery beyond available buffers.

### Buffer and latency policy

Preallocated acquisition-owned buffers, independent bounded network/local queues and protected local reserve; immutable ownership until consumers release. Network stalls must not exhaust shared acquisition/local capacity. Size queues by measured burst/heap/outbox limits; 32 records at illustrative 64-byte overhead require ~18 KiB mono1 (~262 ms) or 34 KiB gray2 (~786 ms), before other allocations. No fixed queue size selected. Network may buffer/retry briefly; local path sends fresh complete frames immediately. Drop with explicit counters/ranges rather than block capture, and bound backlog age to prevent stale live state. Test T1–T12 and NET-01–10 in PC-005; timing requirements in PC-003. Preserve full reference records for replay; compare every optimisation for evidence equivalence.

## 6. Performance and processing

At full payload (excluding overhead): mono1 122×512 B/s = 0.50 Mbps/device, 4.00 Mbps at eight, 9.99 Mbps at twenty; gray2 40.7×1024 = 0.33 Mbps/device, 2.67 Mbps at eight, 6.67 Mbps at twenty. Change-only savings unknown and scene-dependent. Eight active machines is essential, twenty desirable, forty exploratory. No server or ESP32 capacity guarantee before tests. Measure CPU, Wi-Fi contention, queue occupancy, handover, source and transport gaps and latency; compare capture-only, network-only, bus-only and combined output. Core processes per machine in order, uses bounded queues and shared workers; prioritise recognition over optional UI/colourisation. Raw persistent storage optional and bounded; structured history retained separately.

## 7. Migration and development

1. Freeze generic binary fixtures and schema; build raw-frame simulator and Core ingestion first.
2. Port and test existing Fish Tales templates, score/bonus and lifecycle logic from D1 to Core against annotated recordings; no firmware change for profiles.
3. Establish full-frame reference replay; evaluate physical versus reconstructed format; compare full-frame batching before lossless change-mode equivalence.
4. Adapt capture firmware only after Core tests, in separate branch; preserve current Recogniser and hardware evidence. Remove network startup gate (including legacy broker gate) only with regression tests. Test sustained acquisition and recovery under network load.
5. Reserve optional local interface in hardware review; PC-007 implementation not a core release gate.

Legacy events may be used as comparison/annotation only, or explicitly isolated transitional adapter, never silently mixed into raw recognition sessions. No legacy topic compatibility obligation.

## 8. Requirements and validation

INT IDs preserve intent where possible; edge-specific observation responsibilities in rev 0.1 superseded.

| ID | Requirement / validation |
|---|---|
| INT-001/004/016 | Stable unique source identity; simultaneous same-title devices; eight-stream isolation |
| INT-002/014 | Build/format/capability compatibility; validate each profile on its consuming tier |
| INT-003 | Versioned bounded wire schema; malformed and oversized fixtures |
| INT-005/006 | Deduplicate record retry, detect missing middle/tail and invalid repeat references |
| INT-007 | Boot/capture epochs and 64-bit monotonic time; >72 min replay and restart tests |
| INT-008/009 | Profile feature IDs, sessions and players in Core; no firmware flash on profile changes |
| INT-010/018 | Raw frame feed required for recognition; optional preview independent of recognition |
| INT-011/017 | Explicit loss, no capture blocking; outage, overload, recovery and A/B regression |
| INT-012 | Unknown distinct from zero/false |
| INT-013 | Optional commands reserved; no actuator control, retained or unbounded commands |
| INT-015 | Automation-platform independence |
| INT-019 | Full vs lossless optimised replay equivalence including short transitions, CRC collision and dwell |
| INT-020 | Independent local full-frame feed; network congestion or absence must not disrupt it |

See PC-005 V-014/015/021/022 and PC-007. Eight-device replay/soak and real radio validation required. No implementation tests have been run for the new design.

| INT-021 | Full-frame batching preserves each record and bounded age/size; per-record gaps and duplicate detection; T5–T7 |
| INT-022 | Independent preallocated acquisition/local reserves, bounded network buffers/outbox and no network API in acquisition path; T8–T9 |
| INT-023 | Common records and transport adapters; WebSocket handshake/heartbeat/optional receipt ACK, MQTT candidate mapping; NET-01–10 |
| INT-024 | One selected minimal production transport, measurable resource headroom and no unnecessary cabinet processing; PC-003 NFR-RES-001/NFR-TRN-001 |

## 9. Open decisions

Final network transport, WebSocket handshake/ACK and reconnect policy, resource thresholds, initial frame representation and packing, exact binary schema and golden vectors, full vs change-only default, batch count/age/byte cap, QoS, buffering, repeat flush/resync limits, timing precision, security provisioning, capture recovery, measured throughput and recognition coverage. All numerical wire parameters are proposals. Optional command details and durable replay are deferred.

0.1 — 2026-12-08 — Edge-recognition proposal (superseded).
0.2 — 2026-12-08 — Agreed generic capture and central recognition direction; independent local broadcast.
0.3 — 2026-12-08 — Full-frame reliability first, MQTT batching before suppression, bounded independent buffers, delivery evidence and near-real-time targets.
0.4 — 2026-12-08 — Common binary protocol; direct WebSocket preferred, MQTT comparator, one production client after qualification.
