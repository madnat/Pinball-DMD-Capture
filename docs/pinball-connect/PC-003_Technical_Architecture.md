# PC-003 — Technical Architecture & Non-Functional Requirements

**Revision:** 0.1 | **Date:** 2026-12-08 | **Status:** Draft for review

## 1. Architecture

Agreed direction: single capture device per cabinet initially; central containerised core independent of the automation platform. Existing MQTT is a test implementation, not a binding contract. Review it read-only before defining an adapter or migration. No extra hardware purchase is assumed.

```mermaid
flowchart TD
  A[Original DMD controller] -->|Read-only signals| B[Cabinet capture device]
  B -->|Frames, timing, health| C[MQTT broker]
  C --> D[Pinball Connect Core]
  D --> E[(Local persistent database)]
  D --> F[Standalone web UI / API]
  D -->|State and events| C
  C --> G[Home Assistant / other adapters]
  C -. Future events .-> H[Optional cabinet expansion controller]
  H -. Local protected drivers .-> I[Accessory lights / motors / animations]
```

## 2. Component responsibilities

| Component | Responsibility | Constraint |
|---|---|---|
| Acquisition | Level-shifted read-only signals; frame reconstruction, hash, sequence, timing and quality | No network/UI processing may jeopardise capture |
| Transport | Bounded asynchronous publication, versioned topics, boot ID and sequence | Never block time-critical acquisition; report gaps |
| Ingestion | Validate payload, route by machine, track connectivity and ordering | Reject malformed messages; isolate machines |
| Recognition | Duplicate detection, known hashes/animation sequences, state-aware template OCR | Preserve short events and durations; recognise uncertainty |
| Session engine | Per-machine lifecycle and player/ball state | Ordered state transitions; explicit interrupted sessions |
| Persistence | Event history and derived summaries | Transactional idempotent writes; durable volume |
| Integration | MQTT states/events, HA discovery, API, optional webhooks | No HA-specific assumptions in core |
| Presentation | Standalone browser UI, optional live DMD | Rate-limit independently of recognition |
| Expansion (future) | Local accessory effects and optional sensors | Safe autonomous operation; no factory control interference |

## 3. Deployment and proposed stack

One service image targeting Linux ARM64 and AMD64; standalone Docker/Compose or HA OS app packaging. On HA Container, deploy alongside HA, not as a Supervisor-managed app. Existing MQTT broker may be reused; standalone installation may optionally deploy its own broker. Persistent database, configuration and profiles must survive container replacement. Develop on Mac with replay tests; version images and migrations via GitHub. Dedicated Pi/NAS/mini PC optional. Host CPU architecture and runtime compatibility must be verified.

Proposed stack: Python, Paho MQTT, NumPy and template OCR, SQLite, FastAPI, WebSockets and browser-based UI. These are not validated choices; benchmark CPU-bound recognition and use native code or multiprocessing if needed. Optional colourisation is a separate component with Linux/ARM compatibility and licensing unresolved. No dependency on colourisation for core operation.

## 4. Concurrency and overload

Maintain one ordered processing context per machine with bounded queues, fair scheduling and a shared worker pool. CPU-heavy work may use separate processes; preserve per-machine sequence on state commit. Store events and session changes transactionally with a single coordinated write path; use SQLite WAL if testing confirms suitability. No permanent raw-frame storage by default. Cap diagnostic recordings by age/size; share encoded display output among viewers.

On overload, first defer analytics and reduce/suspend optional colourisation, live display rate and dashboard refresh. Do not silently discard recognition input: report gaps and mark affected observations incomplete; if bounded buffering is exhausted, loss is explicit. Prioritise lifecycle/event recognition over optional work, while preserving sequence. Do not apply backpressure to time-critical acquisition.

## 5. Capacity model

Earlier Fish Tales tests reported 1,242 grayscale frames in 30.53 s (~40.7 fps); use this as a planning assumption, not a universal machine rate. At 128×32, packed 2-bit grayscale is 1,024 bytes/frame. Unpacked grayscale is 4,096 and RGB24 is 12,288 bytes/frame. Rates exclude MQTT/TCP overhead, retransmission, fan-out, and compression.

| Concurrent machines | Participants (4 each) | Frames/s | Packed Mbps | Raw packed GB/hour |
|---:|---:|---:|---:|---:|
| 1 | 4 | 40.7 | 0.33 | 0.15 |
| 8 | 32 | 325.6 | 2.67 | 1.20 |
| 20 | 80 | 814 | 6.67 | 3.00 |
| 40 | 160 | 1,628 | 13.34 | 6.00 |

Participants are not independent DMD streams. Four is a planning assumption, not a universal game limit. RGB payload is twelve times packed grayscale. Eight is the essential target on modest shared hardware; twenty desirable on suitable hardware; forty exploratory. Raspberry Pi 4-class (4 GB) is a candidate for eight; Pi 5/low-power mini PC for twenty, subject to benchmarks alongside HA. No guaranteed hardware rating. At eight machines, a hypothetical 2 ms CPU cost per frame consumes 0.65 core equivalents before overhead; at twenty, 1.63. Actual recognition time must be measured.

## 6. Non-functional requirements

| ID | Priority | Requirement / provisional acceptance |
|---|---|---|
| NFR-ARC-001 | Must | Core operates without any automation platform or WAN; HA integration detachable. |
| NFR-ARC-002 | Must | Container-first deployment; persistent volumes; repeatable installation and upgrades. |
| NFR-ARC-003 | Should | Publish ARM64 and AMD64 builds and documented standalone/HA packaging. |
| NFR-PER-001 | Must | Eight concurrent active games and 32 participant records on affordable hardware; validate alongside representative HA workloads. |
| NFR-PER-002 | Should | Twenty concurrent active games on suitable low-cost hardware; explore forty without making it a release gate. |
| NFR-PER-003 | Proposed | At eight-machine standard test, host average CPU below 70%, stable memory and sufficient HA headroom; profile p95/p99 queue delays. |
| NFR-PER-004 | Proposed | Recognised-event-to-publication p95 <100 ms, dashboard state update within 1 s; measure action-to-recognition separately. |
| NFR-PER-005 | Should | Ten simultaneous dashboard clients; test selected live DMD streams separately from full colourisation. |
| NFR-REL-001 | Must | No additional capture loss caused by added features under defined standard test conditions; compare against baseline. |
| NFR-REL-002 | Must | Zero cross-machine attribution errors and duplicate durable events in deterministic replay; explicit sequence gaps and incomplete sessions. |
| NFR-REL-003 | Must | Recover after individual machine, broker or service restart; no false session completion; other machines unaffected by one device failure. |
| NFR-REL-004 | Should | 24-hour standard-load soak with bounded memory, queues and storage; documented recovery test. |
| NFR-DAT-001 | Must | Local owner-controlled data; persistent history, backup/restore and documented retention. |
| NFR-SEC-001 | Must | Broker credentials and least-privilege topic access; authenticated API/configuration; no secrets in repository or logs; no unsolicited internet exposure. |
| NFR-SEC-002 | Must | Validate message sizes, schemas, profile inputs and identifiers; avoid executing untrusted profile code; protect player data. |
| NFR-SAF-001 | Must | Read-only factory interface; future actuators have isolated appropriately rated drivers, limits, watchdog, safe-off defaults, local interlocks and explicit arming; no replay of stale control commands. |
| NFR-OBS-001 | Must | Expose per-machine input rate, gaps, queue depth, recognition failures, latency, service health and version. |
| NFR-EXT-001 | Must | Versioned public semantic contracts and machine profiles; no schema changes for each new title. |

## 7. Open technical decisions

Transport and buffering capabilities of current firmware; clock synchronisation; exact message encoding and QoS; recognition coverage and CPU profiling; database migration/backup procedure; HA discovery mapping; security and credential onboarding; optional Matter/adapters; future local expansion protocol. Existing acquisition has previously shown timing sensitivity when Wi-Fi/WebSockets were enabled; review latest evidence before assuming current firmware can sustain full-rate publishing.

## Revision history

0.1 — 2026-12-08 — Initial draft.
