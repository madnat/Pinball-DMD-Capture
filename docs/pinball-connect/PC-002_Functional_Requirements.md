# PC-002 — Functional Requirements Specification

**Revision:** 0.7 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** FR-CAB applies to Connect. The session, player, achievement, history, dashboard and integration requirements apply to Plus. Device identity, continuity and health span both tiers.

Related: PC-001 vision; PC-003 quality requirements; PC-004 data contracts; PC-005 tests; PC-006 capture interface; PC-007 local expansion. The priorities below are proposed formalisation of agreed direction. Must describes the intended core product, not necessarily the first prototype.

## 1. Actors and journeys

Owner installs a capture device and service, associates a physical machine with a profile, and monitors operation. Guest plays without registration. Owner optionally assigns names before or after play. Host starts a home event spanning several machines; automations react to recognised events; the host reviews the summary. Contributor develops a machine profile using recorded frames. Administrator diagnoses missing data, backs up and restores history.

## 2. Requirements

| ID | Priority | Requirement / observable acceptance |
|---|---|---|
| FR-MCH-001 | Must | Assign stable unique machine identity distinct from capture device and game title; two identical titles remain independent. |
| FR-MCH-002 | Must | Represent power, gameplay and connectivity independently, including unknown and stale states; disconnect is not proof of power-off. |
| FR-MCH-003 | Must | Configure friendly name, manufacturer, title, model year if known, profile and optional ROM version. |
| FR-MCH-004 | Should | Derive monitored sessions, player games, powered-on and playing time; distinguish incomplete observation from zero. |
| FR-MCH-005 | Must | Discover or manually associate devices; show last seen, acquisition gaps and health. |
| FR-SES-001 | Must | Recognise game start and end for supported profiles; persist start/end, duration and session status. |
| FR-SES-002 | Must | Support independent simultaneous sessions across machines and distinguish completed, abandoned, interrupted and uncertain outcomes. |
| FR-PLY-001 | Must | Capture anonymous participants by position and support multiplayer without registration. |
| FR-PLY-002 | Should | Allow default player, optional registered identity and retrospective assignment without changing historical event identity. |
| FR-PLY-003 | Must | Capture supported player scores, final score and ball counters; preserve unknown values and quality metadata. |
| FR-BAL-001 | Must | Record observable player-ball start/end, drain timestamps where detectable, sequential ball index and displayed ball number. |
| FR-BAL-002 | Should | Track extra balls awarded/played, duration, starting/ending score and points including end-of-ball bonus when known. Distinguish turn end from physical drains during multiball or ball save. |
| FR-EVT-001 | Must | Generate standardised uniquely identified game events with machine/session/player context, time, source and quality. |
| FR-EVT-002 | Must | Count distinct supported achievements and multiball starts; deduplicate repeated frames and transport retries. |
| FR-EVT-003 | Should | Track mode starts, completions, awards and durations where observable; expose an event timeline. |
| FR-PRF-001 | Must | Load versioned machine-specific profiles in Core without cabinet firmware flashing or bespoke database columns for every achievement. |
| FR-PRF-002 | Should | Provide discovery book with observed achievements, supported/unsupported distinction and optional tips. |
| FR-HOM-001 | Should | Create and end named home events spanning selected machines, optional players and time window. |
| FR-HOM-002 | Should | Display event highlights and aggregates, including clear treatment of sessions overlapping event boundaries. |
| FR-UI-001 | Must | Provide standalone browser UI for machine configuration, live status and diagnostics, without HA. |
| FR-UI-002 | Should | Provide collection view, personal records, game and ball history, achievement views and games-room TV layout. |
| FR-DMD-001 | Should | Display live grayscale DMD for selected machines without affecting recognition or acquisition. |
| FR-DMD-002 | Could | Provide optional colourised DMD where supported; never require colourisation for core monitoring. |
| FR-INT-001 | Must | Expose versioned MQTT state and events; support HA discovery and automations in first integration. |
| FR-INT-002 | Should | Expose authenticated local API, live subscriptions and documented external integration hooks. |
| FR-INT-003 | Future | Add adapters for additional home automation ecosystems where feasible. |
| FR-HIS-001 | Must | Persist structured game history locally; support backup/restore and explicit retention configuration. |
| FR-HIS-002 | Should | Allow owner-controlled export and deletion of player/history data; make corrections auditable. |
| FR-EXP-001 | Future | Publish Core events usable by optional accessory controllers; physical control remains locally bounded and isolated from original machine controls. |
| FR-EXP-002 | Future | Provide independent receive-only local full-frame DMD broadcast with CRC and timing, usable without Wi-Fi, MQTT or Core; multiple modules may consume the same feed. |
| FR-CAP-001 | Must | Ingest game-independent pixel data, CRC, frame sequence and timing; recognise game-specific content centrally without requiring firmware flashing for profile changes. |
| FR-CAP-002 | Must | Preserve frame transitions, dwell and explicit continuity loss under generic network optimisation; never confuse omitted identical frames with missing frames. |

### Standalone cabinet acceptance

| ID | Priority | Observable acceptance |
|---|---|---|
| FR-CAB-001 | Must | Commission by phone, check fresh records, disable streaming by default and reset ownership settings without changing unit identity. |
| FR-CAB-002 | Must | Import one active bounded data profile without flashing. Reject damaged or incompatible replacements and retain the last valid profile. |
| FR-CAB-003 | Must | Verify scene and short sequence triggers offline. Deduplicate dwell frames and cancel partial sequences on loss or epoch change. |
| FR-CAB-004 | Must | Isolate PCP and accessory queues. Losing PCP must not stop local matching or delay the C6. Report uncertain intervals explicitly. |
| FR-CAB-005 | Must | Verify firmware authenticity and recovery after interrupted updates. Restore firmware and profile independently. |
| FR-CAB-006 | Must | Boot configured units into station-only operation. Allow one deliberate commissioning session without erasing credentials. Never reopen setup solely on network failure. |
| FR-CAB-007 | Must | Provide a local button with a separate reset confirmation, cancellation and stuck-button protection. Preserve device identity. |
| FR-CAB-008 | Must | Supply the capture C6 from the daughterboard in production. Reserve an S3-controlled switch on the C6 supply branch. Keep the S3 powered when that branch is off. |
| FR-CAB-009 | Must | Keep commissioning, credentials and owner reset on the S3. Support a live capture check during setup. Separate power intent, measured supply and communication health. A deliberate C6 interruption must break continuity and suppress stale cues. |

## 3. Fish Tales candidate feature catalogue

The following are owner-proposed targets, not verified DMD observability or exact rules. Profile development shall establish distinct semantics and evidence for each.

| Feature ID | Candidate measurements |
|---|---|
| multiball | Starts, ends, duration |
| video_mode | Starts, completions |
| rock_the_boat | Activations, awards |
| feed_frenzy | Starts, duration |
| tales_told | Count |
| big_fish | Catches |
| super_jets | Activations |
| little_fish | Catches |
| monster_fish | Activations, awards |
| fishing_tournament | Starts, wins |
| long_cast | Count |
| fish_finder | Awards and types |
| jackpot / super_jackpot | Counts and points (proposed additions) |
| extra_ball | Awards and plays |

## 4. Initial release slicing

First milestone: FR-CAP-001/002, FR-MCH-001/002/003/005, FR-SES-001/002 for validated states, FR-PLY-001, FR-EVT-001 for selected events, FR-PRF-001, FR-UI-001, FR-INT-001, FR-HIS-001. Progressively add scores, ball tracking, achievements, multiplayer accuracy, home events, dashboards and history. An unsupported detection is not a failed game event; label it as unsupported. PC-005 defines the delivery sequence and test gates.

## 5. Open decisions

Default identity policy for multi-player sessions; home-event boundary aggregation; score correction workflow; exact HA entities and automation triggers; profile feature coverage and first public release scope.

## Revision history

0.1 — 2026-12-08 — Initial draft.
0.2 — 2026-12-08 — Central recognition and independent local expansion requirements.
