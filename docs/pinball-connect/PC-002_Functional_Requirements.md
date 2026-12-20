# PC-002 — Functional Requirements Specification

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Draft for review

Related: PC-001 vision; PC-003 quality requirements; PC-004 data contracts; PC-005 tests; PC-006 capture interface; PC-007 local expansion; PC-008 forward plan; PC-009 device provisioning; PC-010 hardware and USB. The priorities below are proposed formalisation of agreed direction. Must describes the intended core product, not necessarily the first prototype.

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
| FR-DMD-002 | Could | Provide optional colourised DMD where supported across browser, network display and standalone wired physical display; never require colourisation for Core monitoring. |
| FR-INT-001 | Must | Expose versioned MQTT state and events; support HA discovery and automations in first integration. |
| FR-INT-002 | Should | Expose authenticated local API, live subscriptions and documented external integration hooks. |
| FR-INT-003 | Future | Add adapters for additional home automation ecosystems where feasible. |
| FR-HIS-001 | Must | Persist structured game history locally; support backup/restore and explicit retention configuration. |
| FR-HIS-002 | Should | Allow owner-controlled export and deletion of player/history data; make corrections auditable. |
| FR-EXP-001 | Future | Publish Core events usable by optional accessory controllers; physical control remains locally bounded and isolated from original machine controls. |
| FR-EXP-002 | Future optional accessory distribution | Provide independent receive-only local full-frame DMD broadcast with CRC and timing, usable without Wi-Fi, MQTT or Core; multiple modules may consume the same feed. |
| FR-CAP-001 | Must | Ingest game-independent pixel data, CRC, frame sequence and timing; recognise game-specific content centrally without requiring firmware flashing for profile changes. |
| FR-CAP-002 | Must | Preserve frame transitions, dwell and explicit continuity loss under generic network optimisation; never confuse omitted identical frames with missing frames. |

### Capture provisioning (both product paths)

| ID | Priority | Requirement / observable acceptance |
|---|---|---|
| FR-CAP-003 | Must | Provision Capture locally on first installation without Core or internet; select a qualified machine/profile and standalone, connected or combined connectivity. |
| FR-CAP-004 | Must | Reconfigure supported machine assignments, Wi-Fi/Core on the network-owning device and local interfaces without firmware flashing; retain stable device identity and separate history for each machine. |
| FR-CAP-005 | Must | Persist versioned configuration safely, recover after invalid settings or loss of connectivity, protect credentials and keep acquisition and independent outputs isolated from configuration activity. |
| FR-CAP-006 | Should | Provide authenticated Core management and diagnostics, owner-authorised backup/restore and reset; local recovery remains independent of Core. |

See [PC-009](PC-009_Device_Provisioning_and_Configuration.md) for the CFG-01–09 backlog and acceptance evidence.

### Standalone track (new requirements, proposed acceptance)

| ID | Priority | Requirement / observable acceptance |
|---|---|---|
| FR-DMD-003 | Must for standalone display | Compatible capture and wired daughterboard render authorised colourised output on supported LCD or RGB matrix without Core, Wi-Fi or internet. Demonstrate startup, recovery and sustained capture independence. |
| FR-DMD-004 | Must for colour support | Match verified reference frame keys and render reference outputs for declared colour project/format versions; unsupported content falls back explicitly; qualify each output target independently. |
| FR-EXP-003 | Should | Translate validated local evidence/events into supported third-party mod platform messages, with no stale or duplicate effects and independent safe operation; interface permission and bench qualification required. |
| FR-CAP-007 | Must for custom hardware | Passive pin-for-pin DMD pass-through to native display; verify normal display operation with Capture powered, unpowered, resetting and USB disconnected on each qualified platform. |
| FR-CAP-008 | Must for USB variant | Standards-compliant USB-C device link carrying data and host-supplied 5 V; preserve source evidence, bounded acquisition and explicit gap/reconnect handling; qualify commissioning over the bidirectional link. |

See PC-008 for gates F4–F6 and [PC-010](PC-010_Capture_Hardware_and_USB_Interface.md) for HW/USB qualification. These requirements do not gate the connected Core recognition milestone.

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
0.5 — 2026-12-19 — Standalone display and mod requirements; independent qualification.
0.5.1 — 2026-12-20 — Capture provisioning and reconfiguration requirements (PC-009).
0.6 — 2026-12-20 — Custom hardware and USB link requirements; optional RS-485 scope clarified.
