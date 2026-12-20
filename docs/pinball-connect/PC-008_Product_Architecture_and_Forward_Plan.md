# PC-008 — Product architecture and forward plan

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Agreed product direction; proposed delivery gates for review

Read this first for the current direction and next steps. PC-001–007, PC-009 and PC-010 remain the detailed specifications; their requirements, evidence and existing test IDs remain valid unless explicitly amended. This document does not approve hardware changes, firmware uploads or a production protocol revision.

## 1. What changed

The original vision was a network-connected monitor for pinball enthusiasts. Reliable acquisition is now a foundation for two equally legitimate installation paths, not a requirement to own a computer:

| Installation | Components | Customer outcome |
|---|---|---|
| Plug-and-play cabinet | Capture + wired local daughterboard; optional compatible accessory module | Colourised physical display and/or responsive local mods; no PC, Core, Wi-Fi or internet for normal operation |
| Connected / deluxe | Capture + USB host/daughterboard + Core, or qualified direct-network Capture | Recognition, scores, ball-in-play, achievements, live browser DMD, history, smart-home integrations, external displays |
| Combined | The same capture module feeding both paths | Local display/mods work without Core; network services add capabilities without replacing capture |

Both paths are first-class product directions. Neither is a claim of a released product. Standalone colourisation is a separate qualification track, not a prerequisite for the first useful Core recognition release. Core is not mandatory for standalone products; it is required for the connected features it hosts.

## 2. Target architecture

```mermaid
flowchart LR
    A[Original machine DMD controller] -->|Passive pin-for-pin| P[Native DMD]
    A -. Read-only signal tap .-> B[Pinball Capture]
    B -->|USB-C data; host supplies 5 V| D[Local daughterboard / USB host]
    B -. Optional future RS-485 .-> C[Independent accessory listeners]
    D --> E[Colour engine]
    E --> F[LCD or RGB matrix]
    D --> G[Local recognition / event adapter]
    G --> H[Compatible mod controller]
    D -->|Wi-Fi/LAN authenticated binary WebSocket| I[Pinball Connect Core]
    B -. Optional direct-network variant .-> I
    I --> J[Recognition and game state]
    I --> K[Colour engine or adapter]
    J --> L[Dashboard / history / home automation]
    K --> M[Browser animation]
    K --> N[Remote display endpoint]
    K --> O[External colour display adapter]
```

The three colour output targets are browser, a network-connected physical display endpoint, and an in-cabinet wired display. External display protocols (including ZeDMD/Freezy where appropriate) are adapters, not the canonical capture record. Local accessory integration may share a daughterboard or use a separate listener; no commitment to either topology yet. A mod adapter translates evidence into the receiving platform's supported messages; it must not forward arbitrary capture data as actuator commands.

### Architecture decisions

| Decision | Status |
|---|---|
| Read-only capture; original gameplay independent; no factory coil control | Retained from rev 0.4 |
| Keep Capture game-independent, minimal and resource-isolated; preserve pixels, sequence, CRC, timing and gaps | Retained |
| Authenticated binary WebSocket PC-006 v1.0 for existing Core reference; retain NET comparators until production hardware qualified | Implemented reference, production validation open |
| Short USB-C device-to-host link with power and data; RS-485 retained only for optional independent accessory expansion | Preferred direction; electrical, throughput and host qualification open (PC-010 / PC-007) |
| Custom manufactured Capture PCB with passive native DMD pass-through and platform-qualified input front end | Agreed direction; schematic, parts and qualification pending (PC-010) |
| C6 N8 lab baseline vs FPGA plus USB implementation; RP2040 parked | Production silicon not selected; compare complete manufactured cost and reliability |
| Recognition and colourisation run downstream (Core or local daughterboard), not in time-critical capture | Agreed |
| Game-specific signal decoders and game/colour profiles are separate: electrical protocol differs by platform; semantic recognition and colour assets update independently | Agreed principle; profile interfaces to design |
| Reuse existing colour ecosystem assets/engines when compatible and licensed; no mandatory conversion or single engine commitment | Agreed direction, technical and rights checks open |
| Open, documented local mod integration; evaluate Stumblor Lolly board as first candidate | Investigation, no partnership or compatibility claim |
| Existing D1 remains regression reference; C6 is a separate experiment, not an assumed successor | Agreed approach |

## 3. Where development stands

### Repository-confirmed baseline

- Main at [915706b](https://github.com/madnat/Pinball-DMD-Capture/commit/915706bbc27fb1717a4f78d518ce5d2e2ec62a99) contains the initial Core and WPC-Emu RAW replay via PR #7. The [Core README](../../apps/pinball-connect/README.md) documents authenticated ingestion, strict validated FULL records, per-device registry in SQLite, bounded 128-message socket admission, dashboard freshness and replay. The [wire addendum](../../apps/pinball-connect/protocol/PC-006_WIRE_DRAFT.md) specifies PC-006 v1.0 mono1, not live gray2. Simulator four-shade preview is specifically a replay convention, not proven real-machine plane grouping.
- The [C6 v0.2 lab at 7e6411e](https://github.com/madnat/Pinball-DMD-Capture/tree/7e6411ef1b50274cf0927587fe0fff9e7109260c/experiments/esp32-c6-parlio) is separate from main. It investigates continuous externally-clocked PARLIO/GDMA with a bounded ownership queue, rather than per-refresh software rearm. Marker timing, reconstruction and descriptor callbacks require physical validation. The lab records nine C++ test groups and nine Python tests passing; [target compile workflow](https://github.com/madnat/Pinball-DMD-Capture/actions/runs/50523167925) succeeded. No board-level success is implied by host or compile tests.
- WPC Fish Tales is the measured starting point (128×32, ~500 kHz DOTCLK, 128 clocks/row, 32 rows/refresh, ~122 refreshes/s). Previous D1/ESP32 experiments are retained, not superseded by C6. Use their logs and recordings as regression evidence, not guaranteed production performance.

### Reported project progress requiring reconciliation

Prior Core test reports describe two Fish Tales recording replays, about eight simulated devices at 122 frames/s each, bounded-queue isolation/recovery, and extended 30/40-minute runs with explicit planned losses and no unexplained loss reported. The live D1 streaming adapter was reported more reliable. Bring the exact current branch/build, logs and test results into the repository before marking physical reliability, recognition or scale release gates passed. This document does not independently reproduce those tests. Simulated throughput is not radio or multi-cabinet qualification.

### Not yet established

C6 physical capture and combined Wi-Fi reliability; real-machine grayscale/bitplane grouping beyond measured evidence; equivalent colour asset keys and complete colour playback logic; real DMD score/ball/achievement recognition at product accuracy; wired receiver timing/noise margins; embedded colour workload capacity; physical display choice; accessory-platform protocol compatibility; cross-manufacturer pinouts or electrical equivalence. These are not implied by passing CI.

## 4. Colourisation strategy and compatibility

A common immutable source record feeds independent consumers. Establish an authorised frame fixture corpus with raw bitplanes, reconstructed intensity images, timing, expected masks and reference outputs. Keep integrity and colour lookup separate:

| Layer | Required evidence |
|---|---|
| Capture integrity | Exact pixels, orientation/bit order, timestamps, continuity and PC-006 image CRC |
| Reference match | CRC-32/ISO-HDLC check vector 123456789 → CBF43926; exact bytes, plane order, masking/exclusion/shape rules, orientation and expected project keys. A common polynomial is insufficient for compatible keys. |
| Colour semantics | Compare PIN2DMD-style packed plane/mask and Serum-style unpacked grayscale/shape/exclusion helpers against authorised golden vectors; prove masks, palettes, animation/scene transitions, dwell, layering and dynamic content where supported. |
| Render output | Compare rendered pixels, colours, timing and recovery with an authorised reference implementation; independent browser, network display and local LCD/RGB output timing. |

Freezy/dmdext, PIN2DMD and Serum are reference ecosystems, not interchangeable implementations. Determine actual format/version, API or supported export/import, licence, provenance and permission before integrating or redistributing code or colour assets. No commercial ROMs, recordings, extracted proprietary implementation or unsupported keys/assets in public Git. Prefer supported adapters and original implementation where needed. CRC collisions and repeated animation frames must not become false events or incorrect scene transitions.

Local daughterboard candidates: ESP32-class MCUs (including C6 as available for feasibility work), more capable display-oriented MCUs or another small processor if benchmarked memory/compute/output bandwidth require it. Compare candidate implementation against the same golden vectors and full-load capture independence before selecting hardware. Neither RAM/flash budget nor embedded colourisation parity is established.

## 5. Local mods / accessory integration

Evaluate public Stumblor Lolly board interface resources, including the [Cirqus Voltaire GameData example](https://github.com/Stumblor/firmware-updates/blob/main/GameData/Cirqus%20Voltaire/gamedata.txt), as an early integration investigation; no assumption that the file itself defines a transport. Determine message framing, vocabulary, event vs level/animation semantics, acknowledgements, deduplication, timing, electrical interface, supported firmware versions and authorisation. Map a small validated game event set to a harmless mock receiver first, then demonstrate supported messages on a bench module with actuators disabled. A local mod path must operate without Core and must not rely on a network for safety. Any physical effects require separate safety review under PC-007, stale/gap handling and bounded output. No commercial agreement or vendor endorsement is implied.

## 6. Delivery plan and exit gates

Run tracks in parallel where independent; no dates or committed effort estimates. The suggested ordering is dependency-driven and subject to review.

| Gate | Work and success evidence | Depends on |
|---|---|---|
| F0 — Reconcile | Record exact D1/Core and C6 commits, CI, run logs, test provenance, known failures and remaining questions; freeze comparison fixture corpus | Current baseline |
| F1 — C6 bench | Two-board RX/TX deterministic tests; 3 × 3,000 planes then longer run (~120,000 proposed), zero unexplained errors, correct marker/CRC/payload counts; diagnostic, grayscale and authorised private replay modes; compare Wi-Fi off/on and outage stress, capture loss separately from UDP loss | F0, hardware authorisation |
| F2 — Fish Tales / transport | Read-only tap; validate rows, frame orientation, bitplane timing/grouping against scope/display; repeat capture-only vs network load; port PC-006 FULL using bounded queues; verified Core CRC, sequence, explicit gaps, fresh FULL reconnect and retained acquisition headroom; retain D1 baseline | F1 for C6; D1 may continue independently |
| F3 — Core recognition | Simulator-first annotated replay from Fish Tales; machine/session state, score including player attribution, ball in play, extra ball, ball lock, multiball; then named game achievements; per-feature correctness, false-positive/negative and delay metrics, explicit unknown and gaps; real-play comparison; then HA events | F0 fixtures; real play gate also F2 or qualified D1 |
| F4 — Colour reference | Golden vectors prove matching representations and permitted asset compatibility; first reproduce a validated animation and dynamic score in host/browser; benchmark memory/latency and compare outputs | F0; physical evidence F2 for real input |
| F5 — Wired local proof of concept | PC-010 USB device/host receiver, verify full-frame cadence, packet CRC, loss/recovery and local independence; F4 engine on candidate daughterboard driving LCD or RGB matrix; test no Core/Wi-Fi, combined load, measured latency and safe-off; compare cost/installation complexity | F2/F4; HW/USB qualification PC-010; EXP-V01–10 only if optional broadcast pursued |
| F6 — Mod integration | Document compatible platform protocol and fixture mapping; mock then authorised benign hardware test; dedup/stale/gap recovery; local operation independent of Core | F3/F5; interface permission |
| F7 — Platform coverage | Separate machine signal measurement and decoder profiles; deterministic/replay bench emulation follows measurement; pass real capture and colour/recognition fixtures separately on each platform | F1/F2 methodology |
| F8 — Product qualification | Independent standalone install and combined mode; supported hardware/firmware matrix, installation and fault recovery, security, rights and packaging; Core eight-device standard load including recognition, 24h soak and real radio evidence before capacity claim | Applicable earlier gates; original PC-005 acceptance |

### Capture configuration and provisioning

[PC-009](PC-009_Device_Provisioning_and_Configuration.md) is a dedicated workstream shared by both installation paths. A reusable Capture device must support first-time local commissioning, transfer to another supported cabinet, changed Wi-Fi/Core settings on the network-owning device and in-cabinet connectivity without reflashing. The proposed local setup portal is independent of Core, hosted by a USB host/daughterboard or supported direct-network Capture; normal standalone operation remains independent of Wi-Fi. Prioritise CFG-01–04 during early C6 work without blocking F1 deterministic measurement. Qualify CFG-05/07 with F2/Core, CFG-06 with F5/F6, cross-machine reconfiguration with F7 and applicable CFG-08/09 with F8. Preserve capture deadlines, stable device identity, separate machine history, recovery and credential protection.

### Core recognition priorities

1. Score (player, changing values, final score and bonus where observable), ball in play, session state.
2. Extra ball, ball lock and multiball start/end, distinguish awards from actual plays.
3. Fish Tales: little fish, big fish, monster fish, feed frenzy, video mode, rock the boat, tale(s) told, super jets, fishing tournament wins, long casts and fish finders. Profile-specific evidence and distinct event semantics; no guessed counts.
4. Integrations and richer history after trustworthy recognition; multi-machine feature UI can wait, while preserving per-device isolation in the base.

### Machine validation sequence

| Platform / game | Current evidence | Next decision |
|---|---|---|
| Bally/Williams WPC — Fish Tales | Prior signal measurements; primary test fixture | C6 physical capture, grayscale and continuity |
| Stern modified Whitestar — Lord of the Rings | Candidate accessible machine; unmeasured | Independent signal worksheet and input tap review |
| Stern SAM — The Walking Dead (original) | Candidate accessible machine; unmeasured | Independent signal worksheet and input tap review |
| Data East — Jurassic Park | Additional candidate; unmeasured | Add measurement worksheet and signal decoder only after evidence |
| Stern Spike 2 / Linux-based systems | Separate research path | Park; not a DMD electrical compatibility requirement |

For each: exact platform/edition/controller/connector, logic levels, ground, polarity, sampling edge, clocks per row, rows, markers, timing and weighting, pixel mapping, safe read-only input, known display tests, attract and games. Never apply WPC pinouts blindly. Logical replay does not prove wire-level compatibility.

## 7. Next working sessions

- First: reconcile current D1/Core logs and confirm the C6 firmware build/board identification; obtain separate hardware approval, then execute the two-board deterministic baseline with Wi-Fi disabled and save full logs.
- In parallel in software: build annotated Fish Tales score/ball/event fixture tests using existing Core and replay; start with known reference vectors for colour CRC representation.
- Next: C6 stress and real WPC measurement, then PC-006 coexistence. Test C6 USB device output (radio off), then receiving daughterboard/host and mod adapter; compare FPGA feasibility and complete cost in parallel. See PC-010.
- At each gate record source SHA, toolchain, configuration, expected vs observed counts, timings, CPU/memory, unexplained loss, raw log checksums and decision. Where a gate fails, isolate the failure rather than lowering integrity criteria. Avoid premature hardware commitment or claimed interoperability.

Keep the stage ordering visible in PC-005; this addendum does not replace its existing T, NET, V or EXP validation cases. Revisit after the first C6 hardware results and first colour reference comparison.

0.6 — 2026-12-20 — Custom Capture PCB, USB-C daughterboard direction and hardware gates in PC-010; production silicon open.
