# PC-001 — Product Definition & Vision

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Draft for review

## 1. Vision

Pinball Connect brings traditional pinball machines into the modern smart home, helping enthusiasts discover more about their games, personalise their machines and create richer entertainment experiences for friends and family. It is local-first, non-invasive, expandable and independent of commercial competitive gaming platforms. It also enables plug-and-play in-cabinet colour displays and intelligent mods without a dedicated computer, while the connected/deluxe Core installation adds game intelligence and smart-home experiences. See [PC-008](PC-008_Product_Architecture_and_Forward_Plan.md).

## 2. Audience and positioning

The primary user is a private pinball owner, often with a dedicated games room and one to eight machines. Larger collections of up to twenty simultaneous games are a scalability opportunity, not the typical installation. Guests should be able to play without registering, using a phone or interacting with a dashboard. Owners and community contributors may configure profiles and integrations; developers may build intelligent modifications.

The product is not intended to compete head-to-head with Scorbit or recreate a commercial tournament ecosystem. Personal and household records, friendly local comparisons and party summaries serve enjoyment rather than monetisation. This positioning reflects the owner's stated intent, not an independent assessment of Scorbit's capabilities or business model.

## 3. Experience pillars

| Pillar | Example outcome |
|---|---|
| Connected games room | See which machines are on, available or in play; display live scores and DMD where supported. |
| Home entertainment | Start a Pinball Night scene, celebrate achievements through lighting or announcements, and review an evening summary. |
| Discovery | Explore game features through a personal achievement book, with reliable counts and optional tips. |
| Ownership insights | Review game history, ball durations, personal records, usage and diagnostics. |
| Intelligent modifications | Future local controllers for animations, lighting, motors and dedicated accessory solenoids. |

## 4. Design principles (agreed direction)

1. Enthusiast-first: enhance ownership and enjoyment.
2. Entertainment rather than commercial competition.
3. Smart home integration is central to the connected experience, not a dependency of standalone installation.
4. Automation platform independence: Home Assistant first, not mandatory.
5. Local-first: no mandatory cloud account, subscription or internet for normal operation.
6. Container-first for Core: reuse existing computing hardware; no host required for a standalone cabinet installation.
7. Open, versioned, documented interfaces.
8. Non-invasive installation; preserve original machine operation.
9. Acquisition integrity takes precedence over new features.
10. Custom manufactured Capture PCB and downstream daughterboard; modular product architecture, with C6 and FPGA acquisition options qualified before selection. Development boards are validation tools, not the intended finished product.
11. Community extensibility through game profiles and integrations.
12. Affordable scalability: optimise for eight, design for twenty, explore forty.
13. Capture at the machine, recognise and interpret in Pinball Connect. Cabinet capture firmware remains game-independent within supported display protocols; game profile changes do not require a firmware flash.
14. Preferred short USB-C device-to-host link carries Capture data and 5 V power from the daughterboard/host. Optional receive-only RS-485 distribution remains a separate future accessory candidate; not required for standalone operation. See [PC-010](PC-010_Capture_Hardware_and_USB_Interface.md).

15. Real-time only where necessary: original gameplay remains entirely independent; capture meets the DMD interface deadlines, local expansion prioritises fresh responsive information, and Core prioritises integrity and recognition accuracy with sub-second normal interactive responsiveness. Establish full-frame reliability before optimising; preserve acquisition timestamps regardless of transport delay.

16. Minimum viable cabinet firmware: implement only necessary acquisition, integrity, timing, efficient transport and essential diagnostics. Delegate game intelligence to Core or independent accessory modules. Measure and protect CPU, memory and acquisition timing headroom; avoid redundant protocol stacks and optional processing without demonstrated benefit.
17. Separate acquisition transport from product integration. Use a common transport-independent binary record model; direct WebSockets preferred for acquisition, MQTT retained as comparative candidate pending evidence. One selected network protocol on the network-owning device (daughterboard or qualified direct-network Capture variant); no mandatory broker if direct transport selected.

## 5. Product boundaries

| Component | Responsibility | Timing |
|---|---|---|
| Pinball Capture (working component name) | Read-only acquisition, reconstruction, CRC, timing, loss-aware generic transport; no game recognition | Existing acquisition work adapted after contract approval |
| Pinball Connect Core | Recognition, sessions, history, events, API and standalone UI | Initial product |
| Pinball Connect for Home Assistant | Discovery, entities, dashboards and automations | First integration |
| Pinball Connect Profiles | Game-specific recognition and feature definitions | Initial Fish Tales; extend later |
| Pinball Connect Expansion | Independent local recognition and protected compatible accessory integration using the preferred USB-C daughterboard link or optional independent accessory feed; operates without Core | Parallel standalone product track |
| Pinball Connect Colour | Downstream colourisation in Core or independent wired daughterboard; browser, network display and in-cabinet LCD/RGB output | Parallel product track; separate release gates |

Other automation platforms (Apple Home, Google Home, SmartThings, Alexa, Homey, Hubitat, Node-RED) may integrate through suitable adapters or open interfaces. Native compatibility is not promised. Matter is an investigation, not the core protocol.

Out of scope: global rankings, commercial tournament management, mandatory cloud infrastructure, competition-driven monetisation, controlling original factory coils or safety systems, guaranteed recognition of every playfield action from DMD alone.

The plug-and-play and connected/deluxe paths share Capture and may be deployed independently or together. Neither is required to qualify the other. A local daughterboard does not require Wi-Fi, an internet connection or Core. Evaluate an open local mod integration, initially Stumblor Lolly board, subject to protocol and permission checks.

## 6. First milestone and success

A working Fish Tales experience using existing capture hardware, local game monitoring, a standalone view and Home Assistant integration. Demonstrate reliable machine/session state, score and ball in play, then selected meaningful events and achievements. In parallel, qualify portable colour matching and a standalone display/module receiver following PC-008. Anonymous play must work without user intervention. Develop Core and replay simulator first; then adapt capture firmware to the generic data contract with separate regression tests. Preserve the existing experimental Recogniser as a reference.

Success means reliable operation, enjoyable home automations, clear uncertainty when recognition is incomplete, and affordable eight-machine operation demonstrated by testing. No production hardware capacity or complete recognition coverage has yet been established; measured baseline evidence is indexed in PC-008.

## 7. Open decisions

Working product name and licensing; initial public release scope; profile contribution governance and artwork rights; exact supported host baseline. See PC-002 through PC-008. No monetisation strategy is required at this stage.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-12-08 | Initial draft consolidating product discussions. |
| 0.2 | 2026-12-08 | Agreed central recognition and independent wired expansion direction. |
| 0.3 | 2026-12-08 | Agreed reliability-first design and differentiated timing expectations. |
| 0.4 | 2026-12-08 | Agreed minimal firmware, resource headroom and transport-independent acquisition; WebSockets preferred pending tests. |
| 0.5 | 2026-12-19 | Standalone cabinet and connected paths, colour and mod integration direction; see PC-008. |
| 0.6 | 2026-12-20 | Custom hardware, passive DMD pass-through and USB-C daughterboard preference; PC-010. |
