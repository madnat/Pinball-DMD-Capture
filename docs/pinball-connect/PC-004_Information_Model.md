# PC-004 — Information Model & Interface Specification

**Revision:** 0.5 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** Keep the owner’s machine identity separate from C6 source identity, daughterboard identity and profile revision. Plus owns durable game state.

## Cabinet cue model

A local profile has a profile ID, revision, geometry, reference data, trigger rules, integrity digest and compatible firmware range. A cue identifies the daughterboard, source device, source boot, capture epoch, profile revision, rule ID, terminal frame sequence and source timestamp. Deduplicate by those identities and rule occurrence. A cue is transient. Plus derives authoritative game events from verified frames independently. Never infer a score or award from an accessory firing.

## 1. Model

```mermaid
erDiagram
  PROFILE ||--o{ MACHINE : describes
  MACHINE ||--o{ SESSION : hosts
  SESSION ||--o{ PLAYER_GAME : includes
  PLAYER o|--o{ PLAYER_GAME : identifies
  PLAYER_GAME ||--o{ BALL : plays
  MACHINE ||--o{ EVENT : emits
  SESSION o|--o{ EVENT : contextualises
  PLAYER_GAME o|--o{ EVENT : attributes
  BALL o|--o{ EVENT : contextualises
  HOME_EVENT ||--o{ HOME_EVENT_SESSION : includes
  SESSION ||--o{ HOME_EVENT_SESSION : links
  PROFILE ||--o{ FEATURE : defines
```

Machine identity is independent of hardware UID and title; device association can change. Use immutable globally unique IDs (UUID proposed), UTC timestamps (ISO 8601 on wire), integer scores and durations in milliseconds. Unknown is null, not zero. Records carry observation source and quality where relevant. Derived counters are reproducible from records/events; corrections preserve provenance.

## 2. Entity dictionary

| Entity | Key fields and semantics |
|---|---|
| Machine | machine_uid, friendly_name, game_name, manufacturer, model_year?, profile_id, ROM version?, installation timestamp?, capture_device_uid?, last_seen; power_state, gameplay_state, connectivity; derived monitored sessions/player games/operating and playing time |
| Capture device | device_uid, firmware version, capabilities, boot_uid, last_seen, capture counters; association history to machine |
| Profile | profile_id, version, title/manufacturer, compatible ROM/display formats, feature dictionary, recognition rules, template assets, provenance/licence |
| Session | session_uid, machine_uid, profile_version, start/end timestamps?, duration?, status, participant count?, completeness; derived totals and winner if known |
| Player | player_uid, display_name, optional preferences; local identity, no account required |
| Player game | player_game_uid, session_uid, player_uid?, position, name snapshot?, latest/final score?, balls played?, extra balls awarded/played?, multiball count/duration?, active duration?, finishing position? |
| Ball | ball_uid, player_game_uid, sequence, displayed_ball_number?, extra_ball?, start/end/drain time?, duration?, starting/ending score?, points earned?, completeness |
| Event | event_uid, machine_uid, session_uid?, player_game_uid?, ball_uid?, occurred_at?, observed_at, event_type, feature_id?, action, value?, unit?, source, quality, evidence?, profile_version? |
| Feature | profile_id/version, feature_id, display_name, allowed actions, value semantics, recognition support, optional tips |
| Home event | home_event_uid, name, start/end, status, selected machines, optional participants/scene reference; derived totals and highlights |
| Home event session | home_event_uid, session_uid, overlap start/end; explicit membership or time-window rule (TBD) |

`?` denotes nullable or optional. A machine can have at most one active session in the initial design. Player position is unique within a session; anonymous players are valid. A player record can be linked retrospectively without changing event identity. A ball is a player turn including extra balls, not necessarily each physical ball in multiball. Physical drains, when observable, are distinct events; ball save is not automatically turn end. Ending score should include bonuses when observable; retain missing values. Home events may overlap; aggregation policy must avoid misleading totals.

## 3. State and quality

| Dimension | Candidate values |
|---|---|
| Power | on, off, unknown |
| Gameplay | startup, attract, in_play, game_over, service, unknown |
| Connectivity | online, offline, stale, unknown |
| Session | active, completed, abandoned, interrupted, uncertain |
| Observation source | dmd_recognition, external_sensor, manual, derived |
| Quality | observed, inferred, unknown, disputed; completeness separately tracked |

A disconnected device is not proof of power-off. Detect power-off only from validated evidence, otherwise unknown. A missing score or unrecognised feature must not imply zero. Confidence scores optional, only if calibrated and defined; no invented precision. Preserve observed and inferred time separately; receiver time is not necessarily physical action time. On reboot or gaps, mark uncertain intervals and reconcile only with evidence.

## 4. Event vocabulary

Examples: session.started/completed/interrupted; player.changed; score.observed; ball.started/ended; physical_ball.drained; extra_ball.awarded; feature.started/ended/awarded/completed. Feature IDs defined by profile (Fish Tales catalogue in PC-002). Count semantic occurrences, not displayed frames. Match mode starts and ends using occurrence IDs where available; derive durations only when both boundaries known. Use durable idempotency keys; duplicate transport delivery must not duplicate game events. Retain evidence references (hash, sequence, recording offset) without requiring raw frames permanently.

## 5. Transport-independent acquisition and candidate MQTT mapping

Separate generic raw device input from semantic product output. Authoritative game observations are internal to Core, not required from capture firmware. PC-006 defines transport-independent binary records and candidate WebSocket/MQTT mappings; direct WebSockets preferred pending qualification. The device-topic rows below apply only if MQTT is selected or used in tests; they are not required for WebSocket deployments. Core semantic MQTT topics are an independent optional integration.  PC-007 defines the optional local broadcast sharing pixel/CRC/time semantics. The existing experimental MQTT topics shall be reviewed but are not normative. Proposed namespace below, subject to design and validation. Broker permissions restrict publishers to their role/device; machine association happens in core. Use binary frames rather than base64 by default (encoding TBD).

| Topic under `pinballconnect/v1/` | Producer | QoS / retention proposal |
|---|---|---|
| `device/<device_uid>/info` | Capture | 1 / retained |
| `device/<device_uid>/availability` | Capture / broker will | 1 / retained |
| `device/<device_uid>/state` | Capture | 1 / retained; explicit acquisition and signal state |
| `device/<device_uid>/frame` | Capture | Non-retained; QoS 0/1 benchmark pending PC-006; full or lossless change records |
| `device/<device_uid>/diagnostics` | Capture | 0 or 1 / latest snapshot |
| `machine/<machine_uid>/info` | Core | 1 / retained |
| `machine/<machine_uid>/availability` | Core | 1 / retained |
| `machine/<machine_uid>/state` | Core | 1 / retained |
| `machine/<machine_uid>/session/current` | Core | 1 / retained; explicit inactive state |
| `machine/<machine_uid>/player/<position>/state` | Core | 1 / retained; clear stale positions |
| `machine/<machine_uid>/event` | Core | 1 / non-retained |
| `machine/<machine_uid>/statistics` | Core | 1 / retained |
| `machine/<machine_uid>/diagnostics` | Core | 1 / retained |
| `service/availability` | Core / broker will | 1 / retained |

QoS 1 means at-least-once delivery, not exactly once. Persist semantic event and outbox in one transaction; retry publication with same event_uid. Consumers deduplicate. MQTT non-retained events are not a historical store; reconnecting clients can query history. Raw transport selection (including MQTT QoS where tested) requires empirical delivery, latency and resource tests. Core must consume identical validated logical records regardless of transport; direct connection handshake/status/ack semantics are in PC-006. The local RS-485 feed is independent and full-frame; network optimisation may omit only verified identical consecutive images while retaining timeline and continuity. Use per-device boot_uid and capture_uid, monotonic sequence, boot-relative capture timestamp, format, width/height, grayscale depth, hash algorithm/version, quality and payload length in frame envelope (exact binary layout TBD). Duplicate-frame optimisation must preserve sequence/timing and transitions; use periodic full frames or resynchronisation markers. State snapshots carry source timestamp, revision and freshness; retained stale data cannot be interpreted as live. Clear obsolete retained topics during removal.

### Illustrative semantic event

```json
{
  "schema_version": 1,
  "event_uid": "7aaacbd8-5105-4ab0-9d04-8a7eed36cfd2",
  "machine_uid": "ft-demo-001",
  "session_uid": "session-demo-001",
  "player_game_uid": "pg-demo-001",
  "ball_uid": "ball-demo-003",
  "occurred_at": null,
  "observed_at": "2026-12-08T19:42:16.230Z",
  "event_type": "feature",
  "feature_id": "monster_fish",
  "action": "awarded",
  "value": 1,
  "unit": "count",
  "source": "dmd_recognition",
  "quality": "inferred",
  "profile_version": "0.1"
}
```

IDs and values are illustrative, not a production fixture. No physical action timestamp is asserted. Exact JSON Schema, validation rules, size limits, compatibility policy and frame encoding to be drafted before production implementation.

## 6. API and integration boundaries

Proposed REST resources: `/api/v1/machines`, `/sessions`, `/players`, `/home-events`, `/profiles`, `/events`; scoped filtering and pagination for history, authenticated configuration mutations, owner-controlled export/deletion. WebSocket subscriptions for live selected DMD/state, bounded client queues. Optional authenticated webhooks with retry/dedup policy. HA MQTT discovery maps core state and event data into devices/entities/triggers; exact entity definitions and lifecycle TBD. Other platforms receive adapters, not core-specific schema changes. Do not expose high-frequency raw frames as HA recorder entities.

Future physical commands use a separate authenticated command namespace and explicit expiry, acknowledgement, allowlists and local safety constraints; never directly replay historical events into actuators. No command contract approved in this revision.

## 7. Decisions required before interface freeze

UID allocation; association/onboarding; raw frame format, packet encoding and transport QoS (PC-006); RS-485 physical and packet details (PC-007); clock and sequence policy; event naming and feature occurrence semantics; schema evolution and retained topic lifecycle; home-event overlap policy; confidence and corrections; API authentication; HA discovery entity map; data retention/backup; profile validation and asset licensing.

## Revision history

0.1 — 2026-12-08 — Initial logical model and candidate interface.
0.2 — 2026-12-08 — Raw acquisition separated from Core-internal recognition; shared local expansion data model.
0.3 — 2026-12-08 — Transport-independent acquisition model; MQTT device mapping conditional, product integration separate.
