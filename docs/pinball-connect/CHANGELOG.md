# Pinball Connect documentation changelog

## 0.1 — 2026-12-08

Initial draft for review. Consolidates product vision, functional requirements, technical architecture and non-functional requirements, logical information model and candidate interfaces, and roadmap/validation. Establishes eight-machine primary target, twenty-machine desirable target and forty-machine exploratory target. Existing experimental MQTT implementation is not normative. No implementation, repository or deployment changes are implied.

## 0.1 — Recogniser interface supplement (2026-12-08)

Added PC-006 as an evidence-based proposed device-to-core contract after reconciliation. Existing five specifications unchanged; PC-004 candidate device interface refined pending review. No firmware changes.

## 0.2 — 2026-12-08 — Architecture revision

User agreed game-independent cabinet capture with raw pixel/CRC/timing transport and central recognition; game profiles update without firmware flashing. Optional local receive-only RS-485 broadcast for distributed 2–3 m cabinet modules, independent of network/Core and full-frame even when network is optimised. Revised PC-001–006, added PC-007. Previous edge-recognition draft superseded in Git history; experimental Recogniser unchanged. Detailed wire/electrical choices and performance remain unvalidated.

## 0.3 — 2026-12-08 — Reliability and timing

Agreed reliability-first architecture: original gameplay independent, deadline-critical capture, fresh local full-frame RS-485 delivery, and near-real-time Core with sub-second normal interactions. Preserve timestamps and evidence; no transmission backpressure on acquisition or cross-path starvation. Establish full-frame baseline, evaluate physical versus grayscale, test MQTT batching before change suppression, benchmark QoS 0/1, and distinguish broker acknowledgement from Core receive. Added T1–T12 investigation programme and revised provisional latency targets (supersedes Core 100 ms publication target). Updated PC-001/003/005/006 to 0.3, PC-007 to 0.2, README and changelog; PC-002/004 unchanged at 0.2. All numeric engineering settings remain unvalidated; no firmware, hardware or tests executed.

## 0.4 — 2026-12-08 — Minimal firmware and network transport

Agreed lightweight game-independent cabinet firmware and explicit resource headroom. Separate acquisition from product integration; direct WebSocket preferred, MQTT comparison candidate, common binary records and one selected production network stack. No mandatory broker for direct transport. Added NET-01–10 controlled comparison and resource gates; RS-485 independent of either candidate. PC-001/003/005/006 at 0.4, PC-004/007 at 0.3, PC-002 unchanged 0.2, README updated. Architectural baseline approved; wire details, resource thresholds and final transport remain open. No firmware or hardware changes or tests.

## Next revision (planned)

Review and resolve requirements, review PC-006/007 and their open decisions, confirm first milestone and initial test fixtures, and record any changes before approving a development baseline.

## 0.5 — 2026-12-23 — Two-tier architecture adopted

Added PC-008. Updated PC-001 through PC-007 for Connect and optional Plus. The C6 retains game-independent sensing. The N16R8 daughterboard owns setup, bounded accessory cues and optional forwarding. Plus owns authoritative recognition, history and integrations. Added FR-CAB-001 through 005 and V-CAB-01 through 04. The S3 build and storage plan have offline evidence only. The classic ESP32 remains the reference.

## 0.6 — 2026-12-23 — Physical commissioning and reset

Updated PC-002, PC-003, PC-005 and PC-008. Added FR-CAB-006/007 and V-CAB-05. Configured S3 units start without a setup network. Added the GPIO4 button, two-step reset, bounded setup window, new build measurements and recovery tests. No C6 change. Physical validation pending.

## 0.7 — 2026-12-23 — Daughterboard-supplied capture power

Updated PC-002, PC-003, PC-005, PC-006 and PC-008. Added FR-CAB-008/009 and V-CAB-06/07. The S3 retains commissioning. Reserve hardware for switching only the C6 supply. Documented separate boot identities, recovery and bench power exceptions. Documentation only, with no switch fitted or firmware behaviour changed.
