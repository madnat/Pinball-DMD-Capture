# PC-001 — Product Definition & Vision

**Revision:** 0.5 | **Date:** 2026-12-23 | **Status:** Architecture adopted. Detailed interfaces and performance targets subject to qualification.

**Product scope · [PC-008](PC-008_Product_Tiers.md).** Connect is the standalone C6 and S3 cabinet product. Plus (PCP) is the optional host. Existing references to Core mean the Plus service.

## 1. Vision

Pinball Connect brings traditional pinball machines into the modern smart home, helping enthusiasts discover more about their games, personalise their machines and create richer entertainment experiences for friends and family. It is local-first, non-invasive, expandable and independent of commercial competitive gaming platforms.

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
3. Smart home integration is central to the experience.
4. Automation platform independence: Home Assistant first, not mandatory.
5. Local-first: no mandatory cloud account, subscription or internet for normal operation.
6. Container-first: reuse existing computing hardware; dedicated host optional.
7. Open, versioned, documented interfaces.
8. Non-invasive installation; preserve original machine operation.
9. Acquisition integrity takes precedence over new features.
10. Expandable hardware and software; dedicated S3 daughterboard alongside the C6.
11. Community extensibility through game profiles and integrations.
12. Affordable scalability: optimise for eight, design for twenty, explore forty.
13. Capture on the C6, match bounded accessory cues on the S3 and interpret game state in Plus. Cabinet capture firmware remains game-independent within supported display protocols; game profile changes do not require a firmware flash.
14. Optional open local expansion: distribute full DMD data, CRC and timing to independent receive-only modules over a preferred RS-485 broadcast bus for 2–3 m cabinet runs. Network or server availability must not be needed for local expansion; acquisition integrity comes first.

15. Real-time only where necessary: original gameplay remains entirely independent; capture meets the DMD interface deadlines, local expansion prioritises fresh responsive information, and Core prioritises integrity and recognition accuracy with sub-second normal interactive responsiveness. Establish full-frame reliability before optimising; preserve acquisition timestamps regardless of transport delay.

16. Keep C6 deadlines independent of S3 activity. Bound the S3 profile, local matching and queues. Plus owns OCR, game history and integration.
17. Separate acquisition transport from product integration. Use a common transport-independent binary record model; direct WebSockets preferred for acquisition, MQTT retained as comparative candidate pending evidence. One selected network protocol in initial production firmware; no mandatory broker if direct transport selected.

## 5. Product boundaries

| Component | Responsibility | Timing |
|---|---|---|
| Pinball Capture (working component name) | Read-only acquisition, reconstruction, CRC, timing, loss-aware generic transport; no game recognition | Existing acquisition work adapted after contract approval |
| Pinball Connect | C6 acquisition plus S3 setup, one local profile, accessory triggers and opt-in streaming | Standalone product |
| Pinball Connect Plus (Core) | Recognition, sessions, history, events, API and standalone UI | Initial product |
| Pinball Connect for Home Assistant | Discovery, entities, dashboards and automations | First integration |
| Pinball Connect Profiles | Game-specific recognition and feature definitions | Initial Fish Tales; extend later |
| Pinball Connect Expansion | Optional independent local recognition and protected accessory control using the open RS-485 feed; may operate without Connect | Future; reserve architecture now |
| Pinball Connect Colour | Optional colourised replication | Parallel investigation; not release gate |

Other automation platforms (Apple Home, Google Home, SmartThings, Alexa, Homey, Hubitat, Node-RED) may integrate through suitable adapters or open interfaces. Native compatibility is not promised. Matter is an investigation, not the core protocol.

Out of scope: global rankings, commercial tournament management, mandatory cloud infrastructure, competition-driven monetisation, controlling original factory coils or safety systems, guaranteed recognition of every playfield action from DMD alone.

## 6. First milestone and success

Connect first demonstrates a verified offline trigger with no server or router. The Plus milestone is a working Fish Tales experience using existing capture hardware, local game monitoring, a standalone view and Home Assistant integration. Demonstrate reliable machine/session state and selected meaningful events before expanding score extraction and achievements. Anonymous play must work without user intervention. Develop Core and replay simulator first; then adapt capture firmware to the generic data contract with separate regression tests. Preserve the existing experimental Recogniser as a reference.

Success means reliable operation, enjoyable home automations, clear uncertainty when recognition is incomplete, and affordable eight-machine operation demonstrated by testing. No specific hardware capacity or complete recognition coverage has yet been proven for Pinball Connect.

## 7. Open decisions

Working product name and licensing; initial public release scope; profile contribution governance and artwork rights; exact supported host baseline. See PC-002 through PC-007. No monetisation strategy is required at this stage.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-12-08 | Initial draft consolidating product discussions. |
| 0.2 | 2026-12-08 | Agreed central recognition and independent wired expansion direction. |
| 0.3 | 2026-12-08 | Agreed reliability-first design and differentiated timing expectations. |
| 0.4 | 2026-12-08 | Agreed minimal firmware, resource headroom and transport-independent acquisition; WebSockets preferred pending tests. |
