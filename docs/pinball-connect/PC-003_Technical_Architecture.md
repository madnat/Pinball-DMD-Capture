# PC-003 — Technical Architecture & Non-Functional Requirements

**Revision:** 0.7 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** The cabinet boundary now includes two processors. Core refers to the optional Plus service. The same cabinet must work with it disconnected.

## 1. Architecture

One C6 and one ESP32-S3 N16R8 per machine. The daughterboard reads PC-006 v1.1 and may forward to a separate Plus host. Production transport remains subject to NET-01–10.

```mermaid
flowchart TD
  P[Cabinet supply] --> R[Daughterboard power input]
  R -->|Unswitched branch| S[Connect S3]
  R --> SW[Provision for C6 load switch]
  S -. Enable control .-> SW
  SW -->|Capture supply| B[Capture C6]
  A[Original DMD controller] -->|Read-only signals| B
  B -->|PC-006 v1.1| S
  S -->|Local cues| L[Accessory event receiver]
  S -->|Opt-in frame stream| D[Pinball Connect Plus]
  D --> E[(Local persistent database)]
  D --> F[Standalone web UI / API]
  D -->|API, optional MQTT broker or adapters| G[Home Assistant / other adapters]
  B -. Full frames over RS-485 .-> H[Optional independent cabinet modules]
  D -. Optional future events .-> H
  H -. Local protected drivers .-> I[Accessory lights / motors / animations]
```

### Capture power provision

**Adopted topology.** The cabinet supplies the daughterboard, which supplies the C6. Both normally power up and down together. Separate USB supplies are a bench arrangement only. Reserve a controllable C6 supply branch so a future service operation can remove C6 power without dropping the S3 or the original machine electronics. Processor resets can still occur separately.

**Proposed implementation for schematic review.** Reserve a high-side load-switch footprint, an S3 control net named `C6_PWR_EN`, common ground, test points before and after the switch and an optional power-good input. The GPIO drives the switch control only. Switching the capture supply is distinct from driving the C6 chip-enable pin. Keep the UART and the reserved return path independent of power control.

| Condition | Intended C6 supply behaviour |
|---|---|
| Power applied or S3 GPIO high impedance | Proposed hardware default on, with a defined bias and no unintended enable pulse during S3 reset |
| Initial setup, re-entry or S3 owner reset | Keep on so the portal can test fresh PC-006 records. Owner reset clears S3 settings only |
| Operation, including offline play, missing DMD signal or PCP outage | Keep on. Never infer a stalled C6 from absent images alone |
| Future explicit service cycle | Invalidate stream state, isolate signals as required, interrupt only the C6 branch, restore and verify a new boot and fresh data |
| Cabinet supply removed | Both boards lose power. Prevent alternate supply paths |

Review the rail voltage and injection point against the actual C6 module or development board. Size the switch and regulator from measured peak current, voltage drop, startup inrush and thermal limits. Verify discharge and minimum off time, reverse-current blocking, fault handling and safe behaviour during brownout. Check every powered interface for backfeed, including DMD inputs and level shifters, UART pull-ups, USB/debug and optional expansion. Do not combine USB VBUS and the daughterboard supply without a reviewed isolation or power-selection circuit. Verify the original machine remains unaffected with the capture rail off.

No switch part, GPIO number, control polarity, delay or recovery policy is frozen. No automatic retries, remote switching API or mode-dependent shutdown are authorised by this provision. See [load-switch design considerations](https://www.ti.com/document-viewer/lit/html/SSZTBN7/GUID-EB2D4EED-4BEF-4D6A-99E0-BB4E26FF16E2) and V-CAB-06/07 in [PC-005](PC-005_Development_Roadmap.md).

### S3 operating boundary

Once powered, the C6 starts acquisition without waiting for the S3, commissioning, Wi-Fi or Plus. Keep the single PC-006 UART and common ground. Reserve space for a future return channel at PCB layout review. Leave it unconnected and unassigned for now. No C6 setup, reset or credential handling is required.

One S3 image selects its role on boot. An unconfigured board or a one-use software restart request enters commissioning. A configured board otherwise enters operating mode, including after a failed Wi-Fi join. Do not persist a permanent setup flag. A successful save restarts with the new settings.

| Service | Commissioning | Operation |
|---|---|---|
| UART validation, status LED, button, USB status | Active | Active |
| Setup network, captive DNS, HTTP, user scans | Five-minute window | Disabled |
| Customer station | Check saved network if configured | Reconnect as needed |
| PCP stream and dynamic queue | Suspended | Only when enabled |
| Local matcher and accessory output | Disabled | Future operating functions |

This saves runtime resources. Both paths occupy application flash. Keep a dedicated recovery image as a future option pending measured need. Current slots remain A/B. See [PC-008](PC-008_Product_Tiers.md) for physical controls.

## 2. Component responsibilities

| Component | Responsibility | Constraint |
|---|---|---|
| Acquisition | Level-shifted read-only signals; frame reconstruction, hash, sequence, timing and quality | No network/UI processing may jeopardise capture |
| Connect S3 | Provisioning, verified local cues, bounded profile import and forwarding | Offline operation without PCP. No OCR or durable sessions |
| Transport | Bounded asynchronous publication, versioned topics, boot ID and sequence | Never block time-critical acquisition; report gaps |
| Ingestion | Validate payload, route by machine, track connectivity and ordering | Reject malformed messages; isolate machines |
| Recognition (Core) | Frame cache, known hashes/animation sequences, state-aware template OCR and game profiles | Preserve short events and durations; recognise uncertainty; profile updates never require capture firmware flashing |
| Session engine | Per-machine lifecycle and player/ball state | Ordered state transitions; explicit interrupted sessions |
| Persistence | Event history and derived summaries | Transactional idempotent writes; durable volume |
| Integration | MQTT states/events, HA discovery, API, optional webhooks | No HA-specific assumptions in core |
| Presentation | Standalone browser UI, optional live DMD | Rate-limit independently of recognition |
| Expansion (future) | Receive-only RS-485 broadcast from capture, independent local recognition and accessory effects | Full frames; no Wi-Fi/Core dependency; safe autonomous operation; no factory control interference |

## 2a. Independent output paths

Capture produces a validated immutable frame record shared by two bounded, independent output paths: network (full-frame reference, then batching, then generic lossless change optimisation where validated) and optional local RS-485 (full frames at source cadence). Neither output can block acquisition or the other path. No requirement to transmit all physical bitplanes if a validated reconstructed format preserves necessary evidence; evaluate both formats before choosing. Do not suppress alternating bitplanes as though they were identical visible images. Acquisition must start and recover without network or Core connectivity. Reserve UART/pins, transceiver and connector in the next hardware review; no PCB change authorised here. See PC-006 and PC-007.

### Timing and reliability hierarchy (agreed direction)

Original machine safety and gameplay are independent of this product. Acquisition is deadline-critical; local accessories are time-sensitive; Core is near real-time, not a deterministic controller. Correct capture and interpretation outrank minimal network latency. Sub-second responsiveness for normal interactive functions is the agreed user expectation, not a guarantee during outages or when recognition needs longer evidence.

Priority under contention: original machine safety; capture; integrity and timing of evidence; fresh local expansion; network delivery completeness; Core presentation latency; bandwidth/resource optimisation. Local safety and independent physical interlocks always apply. Prioritisation must be verified on hardware, not inferred from task priorities alone.

| Path/function | Proposed measurement or target (not yet demonstrated) |
|---|---|
| Acquisition | Meet actual hardware deadlines; existing V4c 100 µs handover threshold is a baseline for that implementation, not a universal specification. |
| RS-485 | Complete frame available to receiver within 10 ms of validated source frame being available at capture (p95 proposed). |
| Local effect | Initiate within 50 ms after sufficient recognition evidence at module, if safe; mechanical completion separate. |
| Core score | p95 <=500 ms from availability of sufficient captured evidence to displayed update under standard load. |
| Core event / dashboard | p95 <1 s from availability of sufficient captured evidence to published event / visible state under standard load; external automation execution measured separately. |
| History and statistics | 1–5 s illustrative normal update target; historical analysis non-time-critical. |

Record action-to-evidence (where independently observable), evidence-to-capture, capture-to-receiver, recognition and publication/UI latency separately; preserve source timestamps, report p95/p99 and maxima. Do not use unsynchronised clocks to calculate one-way delay without measured correlation/error bounds. No forced inference simply to meet a target.

### Buffer ownership and overload

Preallocate acquisition-owned DMA buffers and bounded output queues/pools; immutable frames with explicit lifetime/ownership. Reserve acquisition and local capacity so a stalled network worker cannot exhaust shared memory or hold the local path. No allocation, blocking publish/enqueue, UART wait or consumer lock in the deadline-critical acquisition path. Copy or share validated data only when measured safe. Separate workers, bounded outboxes and measured high-water marks. Prefer short, fresh queues and no replay for RS-485; network transport may tolerate bounded delay/retries when useful. Report every known loss and uncertain interval; do not claim recovery of absent data. Recover at independently decodable full records. Measure S3 memory and timing with stalled readers and disconnected Wi-Fi.

## 3. Deployment and proposed stack

One service image targeting Linux ARM64 and AMD64; standalone Docker/Compose or HA OS app packaging. On HA Container, deploy alongside HA, not as a Supervisor-managed app. Direct WebSocket acquisition requires no broker. A broker is optional for product integration or necessary if MQTT acquisition wins qualification; reuse or bundle as appropriate. Core recognition and replay operate independently of network adapters. Persistent database, configuration and profiles must survive container replacement. Develop on Mac with replay tests; version images and migrations via GitHub. Dedicated Pi/NAS/mini PC optional. Host CPU architecture and runtime compatibility must be verified.

Proposed stack: Python, optional Paho MQTT adapter, NumPy and template OCR, SQLite, FastAPI, WebSockets and browser-based UI. These are not validated choices; benchmark CPU-bound recognition and use native code or multiprocessing if needed. Optional colourisation is a separate component with Linux/ARM compatibility and licensing unresolved. No dependency on colourisation for core operation.

## 4. Concurrency and overload

Maintain one ordered processing context per machine with bounded queues, fair scheduling and a shared worker pool. CPU-heavy work may use separate processes; preserve per-machine sequence on state commit. Store events and session changes transactionally with a single coordinated write path; use SQLite WAL if testing confirms suitability. No permanent raw-frame storage by default. Cap diagnostic recordings by age/size; share encoded display output among viewers.

On overload, first defer analytics and reduce/suspend optional colourisation, live display rate and dashboard refresh. Do not silently discard recognition input: report gaps and mark affected observations incomplete; if bounded buffering is exhausted, loss is explicit. Prioritise lifecycle/event recognition over optional work, while preserving sequence. Do not apply backpressure to time-critical acquisition.

## 5. Capacity model

Earlier Fish Tales tests reported 1,242 grayscale frames in 30.53 s (~40.7 fps); use this as a planning assumption, not a universal machine rate. At 128×32, packed 2-bit grayscale is 1,024 bytes/frame. Unpacked grayscale is 4,096 and RGB24 is 12,288 bytes/frame. Rates exclude network protocol/TCP overhead, retransmission, fan-out, and compression.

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
| NFR-PER-004 | Proposed | Core p95 evidence-to-publication/dashboard <1 s under standard load; score replication p95 <=500 ms proposed. Supersedes prior 100 ms publication target; measure recognition delay and downstream automation separately. |
| NFR-PER-005 | Should | Ten simultaneous dashboard clients; test selected live DMD streams separately from full colourisation. |
| NFR-REL-001 | Must | No additional capture loss caused by added features under defined standard test conditions; compare against baseline. |
| NFR-REL-002 | Must | Zero cross-machine attribution errors and duplicate durable events in deterministic replay; explicit sequence gaps and incomplete sessions. |
| NFR-REL-003 | Must | Recover after individual machine, network endpoint (including broker if used) or service restart; no false session completion; other machines unaffected by one device failure. |
| NFR-REL-004 | Should | 24-hour standard-load soak with bounded memory, queues and storage; documented recovery test. |
| NFR-DAT-001 | Must | Local owner-controlled data; persistent history, backup/restore and documented retention. |
| NFR-SEC-001 | Must | Broker credentials and least-privilege topic access; authenticated API/configuration; no secrets in repository or logs; no unsolicited internet exposure. |
| NFR-SEC-002 | Must | Validate message sizes, schemas, profile inputs and identifiers; avoid executing untrusted profile code; protect player data. |
| NFR-SAF-001 | Must | Read-only factory interface; future actuators have isolated appropriately rated drivers, limits, watchdog, safe-off defaults, local interlocks and explicit arming; no replay of stale control commands. |
| NFR-OBS-001 | Must | Expose per-machine input rate, gaps, queue depth, recognition failures, latency, service health and version. |
| NFR-EXT-001 | Must | Versioned public semantic contracts and machine profiles; no schema changes for each new title. |
| NFR-EXT-002 | Must | Game-independent capture contract; machine-specific recognition and profile updates run in Core without firmware flashing. |
| NFR-EXP-001 | Future | Receive-only RS-485 broadcast for distributed 2–3 m cabinet runs; validate 5 m and eight modules as proposed engineering targets. |
| NFR-EXP-002 | Future | Local feed independent of network and Core; bounded buffers, explicit loss, no additional acquisition errors under validated conditions. |

| NFR-PER-006 | Future / proposed | Local expansion p95 frame delivery <=10 ms after frame availability; effect initiation <=50 ms after recognition where safe; validate independently of Core. |
| NFR-REL-005 | Must | Full-frame reliability baseline first; bounded independent buffers, explicit loss, automatic resynchronisation and no transmission-induced acquisition errors under standard test conditions. |

| NFR-RES-001 | Must | Minimal cabinet firmware; measure per-core CPU, timing margin, minimum free heap, largest free block, stack high-water, static RAM/flash and reconnect peaks; protect acquisition and local reserves. |
| NFR-TRN-001 | Must | Select one production network transport based on NET-01–10 reliability/resource evidence; WebSockets preferred candidate, MQTT comparator. No mandatory broker for direct acquisition; independent product adapters. |

### Resource selection gate

Compare the same source, acquisition code, hardware, build options, binary records, queue/age budgets, wireless conditions and security configuration. Reliability gates precede resource ranking: no added acquisition errors, explicit losses and recovery, acceptable verified delivery and latency. Among qualifying candidates favour worst-case timing margin, heap/stack headroom, CPU and simple deployment; do not optimise average utilisation at the expense of deadlines. Establish quantitative headroom thresholds from baseline measurements before qualification. Only bounded accessory matching is permitted on the S3. Exclude game logic from the C6. Keep the cabinet UI limited to commissioning and diagnostics. Reconstruction, batching and compression only when validated evidence and overall resource benefit justify them. Separate experimental builds from production.

## 7. Open technical decisions

Network transport selection (NET-01–10), resource budgets, frame representation, rate and loss-aware compression; RS-485 transceiver, pin allocation, topology, power, protection and baud validation; transport and buffering capabilities of current firmware; clock synchronisation; exact message encoding and QoS; recognition coverage and CPU profiling; database migration/backup procedure; HA discovery mapping; security and credential onboarding; optional Matter/adapters; future local expansion protocol. Existing acquisition has previously shown timing sensitivity when Wi-Fi/WebSockets were enabled; review latest evidence before assuming current firmware can sustain full-rate publishing.

## Revision history

0.1 — 2026-12-08 — Initial draft.
0.2 — 2026-12-08 — Central recognition, independent output paths and optional RS-485 expansion.
0.3 — 2026-12-08 — Reliability hierarchy, buffer isolation and separate acquisition/local/Core latency targets; supersedes 100 ms Core publication proposal.
0.4 — 2026-12-08 — Minimal firmware, resource selection gates and direct acquisition versus product integration separation.
