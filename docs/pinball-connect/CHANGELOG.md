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

## 0.5 — 2026-12-19 — Standalone and connected product architecture (proposed consolidation)

Added PC-008 as current project direction, evidence snapshot and dependency-based forward plan. Establish plug-and-play wired daughterboard for colour display/local mods alongside connected/deluxe Core. Preserve minimal Capture, independent transports and existing evidence/IDs; separately qualify C6 bench/physical trials, real image/CRC compatibility, embedded colourisation, local interface and accessory adapters. Update PC-001/002/003/005/007 and README; PC-004/006 and wire v1.0 unchanged. No firmware, hardware, deployment, merge or test run implied.

## 0.5.1 — 2026-12-20 — Capture provisioning and configuration (draft supplement)

Added PC-009 with CFG-01–09 for local first-time setup, machine reassignment, Wi-Fi/Core and independent wired connectivity, persistence, remote management, credential protection, recovery and qualification. Update PC-002/005/008 and README; existing firmware, PC-006 wire and PC-007 electrical/interface requirements retained. Scope agreed; engineering parameters and implementation pending. No hardware or test run.

## 0.6 — 2026-12-20 — Custom hardware and USB Capture link

Added PC-010: passive native DMD pass-through, universal input front-end investigation, EasyEDA/LCSC/JLCPCB design workflow, USB-C device/host data plus power, C6 N8 and FPGA feasibility/cost comparison with RP2040 parked. RS-485 retained only as optional accessory broadcast. Updated PC-001/002/003/005/007/008/009 and README; PC-004/006 and PC-006 wire v1.0 unchanged. Hardware and USB gates remain unexecuted, no processor/BOM/PCB release or firmware change.

## Next revision (planned)

Reconcile current D1/Core run evidence, execute authorised C6 bench gates, validate colour reference vectors and review standalone interfaces before selecting hardware or claiming compatibility.
