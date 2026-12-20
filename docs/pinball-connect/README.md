# Pinball Connect — design baseline

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Consolidated product direction; proposed engineering gates subject to validation | **Product name:** Working title

Pinball Connect brings traditional pinball machines into the smart home. This pack defines two complementary product paths: plug-and-play in-cabinet colour/mods without Core, and connected/deluxe Core recognition and automation. Start with [PC-008 — Product architecture and forward plan](PC-008_Product_Architecture_and_Forward_Plan.md) for current evidence, decisions, milestones and unresolved questions. Home Assistant is the first Core integration, not a dependency of the core service.

| ID | Document | Purpose | Revision |
|---|---|---|---|
| PC-001 | [Product Definition & Vision](PC-001_Product_Definition.md) | Why, audience, boundaries | 0.6 |
| PC-002 | [Functional Requirements](PC-002_Functional_Requirements.md) | What the product shall do | 0.6 |
| PC-003 | [Technical Architecture & NFRs](PC-003_Technical_Architecture.md) | Components, hosting, quality attributes | 0.6 |
| PC-004 | [Information Model & Interfaces](PC-004_Information_Model.md) | Entities, events, proposed contracts | 0.3 |
| PC-005 | [Development Roadmap & Validation](PC-005_Development_Roadmap.md) | Delivery, tests, traceability | 0.6 |
| PC-006 | [Capture Interface Contract](PC-006_Recogniser_Interface_Contract.md) | Transport-independent raw-frame contract; WebSocket preferred, MQTT comparator (legacy filename retained) | 0.4 |
| PC-007 | [Local Expansion Interface](PC-007_Local_Expansion_Interface.md) | Optional independent RS-485 accessory broadcast | 0.6 |
| PC-008 | [Product Architecture & Forward Plan](PC-008_Product_Architecture_and_Forward_Plan.md) | Current state, target architecture, product paths, gates F0–F8 | 0.6 |
| PC-009 | [Device Provisioning & Configuration](PC-009_Device_Provisioning_and_Configuration.md) | First install, machine move, connectivity, recovery and CFG-01–09 | 0.6 |
| PC-010 | [Capture Hardware & USB Interface](PC-010_Capture_Hardware_and_USB_Interface.md) | Custom PCB, passive tap, USB host/device, processor comparison and qualification | 0.6 |

## Reading conventions

- **Agreed direction:** established in product discussions; this pack is still a draft.
- **Proposed:** engineering choice or detailed requirement awaiting review or validation.
- **Future:** deliberately outside the first release.
- Must / Should / Could describe product priority, not implementation status or a guarantee that all features are available in release 1.
- TBD means an unresolved decision; unknown observations must not be converted to zero or false.

## Repository placement

Authoritative location: `docs/pinball-connect/` within `Pinball-DMD-Capture`. Markdown is the authoritative source. Keep existing acquisition experiments unchanged. Revision 0.6 extends the rev 0.4 architectural baseline; wire schemas and engineering parameters require separate qualification before implementation. No code, firmware, live broker configuration or deployment changes are authorised by this pack.

See [CHANGELOG](CHANGELOG.md). Product requirements use `FR-*`; quality requirements use `NFR-*`; validation cases use `V-*`; device interface requirements use `INT-*` and tests in PC-006 and `EXP-V*` in PC-007. Preserve identifiers across revisions and record superseded requirements rather than silently reusing IDs.

Agreed revision 0.2 direction: capture at the machine, recognise in Core, optional independent full-frame RS-485 expansion. Wire and electrical parameters remain proposed.
Agreed revision 0.3 direction: reliability first; deadline-critical acquisition, responsive local expansion and sub-second normal Core interaction. Full-frame reference first, then network batching and only then validated lossless suppression. Engineering parameters and T1–T12 tests remain proposed.
Agreed revision 0.4 direction: minimal cabinet firmware, measurable headroom, common binary records, preferred direct WebSockets subject to NET-01–10 comparison against MQTT; product integration independent. One production network client after selection. PC-002 unchanged at 0.2.

Rev 0.5 direction: standalone wired colour/mod installation and connected Core are complementary; keep Capture minimal, qualify colour compatibility, C6 and local expansion with explicit evidence. PC-004/006 and PC-006 wire v1.0 remain unchanged. PC-008 is the current navigation and forward-plan entry point. No implementation or hardware changes authorised.

Rev 0.5.1 direction: reusable Capture, independent local provisioning and safe reconfiguration for both product paths; PC-009 defines CFG-01–09. No firmware implementation or hardware qualification implied.

Rev 0.6 direction: [PC-010](PC-010_Capture_Hardware_and_USB_Interface.md) is the current hardware/link decision record; USB-C carries data and host power to a custom Capture PCB with passive native DMD pass-through. C6 N8 is the near-term validation platform; FPGA feasibility remains open, RP2040 parked. RS-485 is optional independent accessory expansion. Hardware, BOM, USB performance and processor selection are unqualified; PC-004/006 and wire v1.0 remain unchanged.
