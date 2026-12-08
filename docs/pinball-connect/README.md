# Pinball Connect — design baseline

**Revision:** 0.4 | **Date:** 2026-12-08 | **Status:** Initial architectural baseline; engineering choices subject to validation | **Product name:** Working title

Pinball Connect brings traditional pinball machines into the smart home. This pack defines the initial product direction, not a claim of implemented functionality. Home Assistant is the first integration, not a dependency of the core service.

| ID | Document | Purpose | Revision |
|---|---|---|---|
| PC-001 | [Product Definition & Vision](PC-001_Product_Definition.md) | Why, audience, boundaries | 0.4 |
| PC-002 | [Functional Requirements](PC-002_Functional_Requirements.md) | What the product shall do | 0.2 |
| PC-003 | [Technical Architecture & NFRs](PC-003_Technical_Architecture.md) | Components, hosting, quality attributes | 0.4 |
| PC-004 | [Information Model & Interfaces](PC-004_Information_Model.md) | Entities, events, proposed contracts | 0.3 |
| PC-005 | [Development Roadmap & Validation](PC-005_Development_Roadmap.md) | Delivery, tests, traceability | 0.4 |
| PC-006 | [Capture Interface Contract](PC-006_Recogniser_Interface_Contract.md) | Transport-independent raw-frame contract; WebSocket preferred, MQTT comparator (legacy filename retained) | 0.4 |
| PC-007 | [Local Expansion Interface](PC-007_Local_Expansion_Interface.md) | Optional independent RS-485 full-frame broadcast | 0.3 |

## Reading conventions

- **Agreed direction:** established in product discussions; this pack is still a draft.
- **Proposed:** engineering choice or detailed requirement awaiting review or validation.
- **Future:** deliberately outside the first release.
- Must / Should / Could describe product priority, not implementation status or a guarantee that all features are available in release 1.
- TBD means an unresolved decision; unknown observations must not be converted to zero or false.

## Repository placement

Suggested location: `docs/pinball-connect/` within `Pinball-DMD-Capture`. Markdown is the authoritative source. Keep existing acquisition experiments unchanged. Revision 0.4 establishes architectural direction; wire schemas and engineering parameters require separate qualification before implementation. No code, firmware, live broker configuration or deployment changes are authorised by this pack.

See [CHANGELOG](CHANGELOG.md). Product requirements use `FR-*`; quality requirements use `NFR-*`; validation cases use `V-*`; device interface requirements use `INT-*` and tests in PC-006 and `EXP-V*` in PC-007. Preserve identifiers across revisions and record superseded requirements rather than silently reusing IDs.

Agreed revision 0.2 direction: capture at the machine, recognise in Core, optional independent full-frame RS-485 expansion. Wire and electrical parameters remain proposed.
Agreed revision 0.3 direction: reliability first; deadline-critical acquisition, responsive local expansion and sub-second normal Core interaction. Full-frame reference first, then network batching and only then validated lossless suppression. Engineering parameters and T1–T12 tests remain proposed.
Agreed revision 0.4 direction: minimal cabinet firmware, measurable headroom, common binary records, preferred direct WebSockets subject to NET-01–10 comparison against MQTT; product integration independent. One production network client after selection. PC-002 unchanged at 0.2.
