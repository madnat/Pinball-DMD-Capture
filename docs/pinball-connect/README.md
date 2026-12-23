# Pinball Connect — design baseline

**Revision:** 0.7 | **Date:** 2026-12-23 | **Status:** Two-tier architecture adopted. Hardware qualification pending | **Product name:** Pinball Connect and Pinball Connect Plus

Pinball Connect brings traditional pinball machines into the smart home. This pack defines the initial product direction, not a claim of implemented functionality. Home Assistant is the first integration, not a dependency of the core service.

| ID | Document | Purpose | Revision |
|---|---|---|---|
| PC-001 | [Product Definition & Vision](PC-001_Product_Definition.md) | Why, audience, boundaries | 0.5 |
| PC-002 | [Functional Requirements](PC-002_Functional_Requirements.md) | What the product shall do | 0.7 |
| PC-003 | [Technical Architecture & NFRs](PC-003_Technical_Architecture.md) | Components, hosting, quality attributes | 0.7 |
| PC-004 | [Information Model & Interfaces](PC-004_Information_Model.md) | Entities, events, proposed contracts | 0.5 |
| PC-005 | [Development Roadmap & Validation](PC-005_Development_Roadmap.md) | Delivery, tests, traceability | 0.7 |
| PC-006 | [Capture Interface Contract](PC-006_Recogniser_Interface_Contract.md) | Transport-independent raw-frame contract; WebSocket preferred, MQTT comparator (legacy filename retained) | 0.7 |
| PC-007 | [Local Expansion Interface](PC-007_Local_Expansion_Interface.md) | Optional independent RS-485 full-frame broadcast | 0.5 |
| PC-008 | [Product tiers and memory budget](PC-008_Product_Tiers.md) | Adopted product boundary, N16R8 and qualification gates | 0.7 |

## Reading conventions

- **Agreed direction:** adopted architecture. Detailed design and validation remain open where marked.
- **Proposed:** engineering choice or detailed requirement awaiting review or validation.
- **Future:** deliberately outside the first release.
- Must / Should / Could describe product priority, not implementation status or a guarantee that all features are available in release 1.
- TBD means an unresolved decision; unknown observations must not be converted to zero or false.

## Current decision

Revision 0.7 records [daughterboard-supplied C6 power and switch provision](PC-003_Technical_Architecture.md#capture-power-provision). Commissioning stays on the S3. Hardware selection and validation are pending.

Revision 0.6 separates S3 commissioning and operation. See [button timing and reset](PC-008_Product_Tiers.md#commissioning-and-factory-reset).

Start with [PC-008](PC-008_Product_Tiers.md). Connect is a standalone C6 and S3 cabinet product. Pinball Connect Plus (PCP, previously Core) is an optional host. Local cues are independent of Plus. Plus owns authoritative game records. Release status is separate from architectural approval. Keep the classic ESP32 as a regression reference.

[Revision history](CHANGELOG.md) preserves earlier decisions. The 0.5 split supersedes earlier Core-only recognition language for bounded local triggers. Wire details and the accessory interface still require qualification.
