# Pinball Connect documentation changelog

## 0.1 — 2026-12-08

Initial draft for review. Consolidates product vision, functional requirements, technical architecture and non-functional requirements, logical information model and candidate interfaces, and roadmap/validation. Establishes eight-machine primary target, twenty-machine desirable target and forty-machine exploratory target. Existing experimental MQTT implementation is not normative. No implementation, repository or deployment changes are implied.

## 0.1 — Recogniser interface supplement (2026-12-08)

Added PC-006 as an evidence-based proposed device-to-core contract after reconciliation. Existing five specifications unchanged; PC-004 candidate device interface refined pending review. No firmware changes.

## 0.2 — 2026-12-08 — Architecture revision

User agreed game-independent cabinet capture with raw pixel/CRC/timing transport and central recognition; game profiles update without firmware flashing. Optional local receive-only RS-485 broadcast for distributed 2–3 m cabinet modules, independent of network/Core and full-frame even when network is optimised. Revised PC-001–006, added PC-007. Previous edge-recognition draft superseded in Git history; experimental Recogniser unchanged. Detailed wire/electrical choices and performance remain unvalidated.

## Next revision (planned)

Review and resolve requirements, review PC-006/007 and their open decisions, confirm first milestone and initial test fixtures, and record any changes before approving a development baseline.
