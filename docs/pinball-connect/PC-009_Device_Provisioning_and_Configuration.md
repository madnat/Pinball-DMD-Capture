# PC-009 — Pinball Capture device provisioning and configuration

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Agreed roadmap scope; implementation and engineering choices pending qualification

## 1. Objective and scope

A single reusable, game-independent Capture device can be installed in its first supported cabinet, moved to another supported cabinet, or reconfigured for changed network and in-cabinet connectivity without recompiling or reflashing firmware. Support standalone, connected and combined installations, with no mandatory Core, cloud account, internet or permanent Wi-Fi connection for standalone operation. A setup-only Wi-Fi access point on the network-owning device is a proposed convenience, not a runtime dependency. USB-only Capture is commissioned through a local USB host/daughterboard; it need not contain radio hardware or store Wi-Fi credentials (PC-010). Recognition and colour/mod content remain downstream in Core or qualified daughterboards.

## 2. Configuration model

| Area | Proposed fields and ownership |
|---|---|
| Identity | Stable unique device ID, friendly name; distinct physical machine ID and separate installation association |
| Cabinet | Manufacturer, title, optional ROM version, validated hardware/platform and capture signal profile, dimensions, frame processing mode |
| Network (owner: daughterboard/host, or direct-network Capture variant) | Wi-Fi/LAN enabled/disabled, SSID, protected credential, DHCP default or validated static address configuration |
| Core | Connected mode enable, discovery/manual endpoint, port and protected device authentication; explicit authorised association |
| Local output | Independent wired output enable, USB link profile and optional supported accessory interface profile and receiver identity or commissioning status where protocol permits |
| Mod integration | Optional downstream adapter enable, selected supported protocol/profile and destination; no game-specific recognition or vendor-specific effects in Capture |
| Diagnostics | Signal/CRC/continuity health, network/local link status, bounded logging |
| Maintenance | Versioned schema, firmware version, configuration export/restore, reset and recovery |

Machine assignment and device identity are independent (FR-MCH-001). A move must end/invalidate the old association, identify the new cabinet even for an identical game title, and start a fresh capture epoch/association as applicable. Core retains old machine history without attributing newly captured frames/events to it. No configuration choice can override physical wiring, voltage, supported input or decoder constraints. Only measured and qualified hardware profiles are selectable; unknown or mismatched profile remains unqualified and must not publish trusted game evidence.

## 3. Setup and reconfiguration

1. First boot without valid configuration: enter local setup mode, offer a protected local setup via USB host/daughterboard portal or device-specific temporary AP on a supported radio-equipped device; local setup is independent of Core.
2. Owner connects a phone/tablet/laptop, authenticates using unique commissioning credentials or physical-presence mechanism, selects machine/capture profile and standalone, connected or combined mode.
3. Configure the desired network/Core and/or local interface; validate fields, scan supported Wi-Fi networks where available, test relevant connectivity and verify capture signal/preview health against the supported machine profile. For standalone, skip network and Core entirely; for receive-only wired broadcast, do not require receiver acknowledgements/pairing unsupported by PC-007. Offer explicit local receiver commissioning/verification where supported.
4. Apply staged configuration atomically; preserve last-known-good settings, roll back unsuccessful connectivity/profile changes or offer local recovery. Close any setup AP on successful commissioning or expiry. USB commissioning is bidirectional; validate configuration ownership and acknowledgement without blocking acquisition. Boot and reconnect with saved validated settings.
5. Later changes via local portal (physical recovery/setup button) or authenticated Core configuration UI when connected. No need to reflash for changing supported machine profile, SSID/credentials, Core endpoint or supported local configuration. Apply hardware-affecting changes only with explicit stop/reinitialisation boundaries; emit discontinuity/new epoch as applicable.
6. Provide owner-authorised reset and redacted configuration backup/restore. Reset wipes credentials and associations without recycling the stable device identity. Firmware updates are a separate maintenance operation, subject to review and rollback design; configuration must survive compatible upgrades.

## 4. Reliability and security constraints

- Acquisition deadline, frame integrity and independence of local/network outputs remain higher priority than provisioning convenience (PC-003/006/007). Setup/diagnostic work never blocks acquisition or its bounded queues; if live configuration cannot meet margins, restrict it to explicit maintenance mode with visible capture pause and recovery. Original machine gameplay is always independent.
- No persistent open configuration AP; use bounded commissioning windows, per-device access protection and physical recovery. Authenticate remote configuration and authorise changes per device. Verify secure credential storage and transport choices for supported hardware; never echo credentials in logs, public docs, API responses or ordinary exports. Test rejected/unauthorised requests and stale association.
- Validate schema/version, integrity, ranges, supported profiles and migration. Use power-failure-tolerant transactional persistence, rate-limit writes, preserve previous valid state; do not write per-frame state to configuration storage.
- Network loss must not disable local output; local faults must not disable network output or acquisition. Discovery/manual endpoint fallback and local recovery must remain available without cloud services. Enabling Wi-Fi on supported network-owning hardware after an offline installation is supported without reflashing; a USB-only Capture does not require Wi-Fi.
- USB-C is the preferred bidirectional local Capture/host transport (PC-010). Optional RS-485 broadcast is not a pairing protocol. Electrical and protocol limits, mod permissions and receiver verification remain governed by PC-007/008. Do not change the PC-006 frame wire contract or adopt a second production network stack without separate review.

## 5. Development backlog and acceptance

All items are planned, not implemented or tested by this document. CFG-01–04 are the early C6 configuration foundation, after/alongside preserving the deterministic acquisition reference. Do not replace the capture-only baseline or block F1 proof on UI work.

| ID | Deliverable | Acceptance evidence |
|---|---|---|
| CFG-01 | Versioned persistent configuration | Defaults/schema, validation, atomic update, corrupted/old schema, power interruption and reboot/upgrade tests; recover last valid config |
| CFG-02 | First boot and physical recovery setup mode | Uncommissioned device and changed/lost Wi-Fi can enter protected USB-host local setup or supported temporary AP without Core; exit/timeout; no exposed credentials |
| CFG-03 | Mobile-friendly local browser portal | First-install and edit workflow on phone/browser, independent mode selection, connectivity/diagnostic feedback, invalid input rejection and rollback |
| CFG-04 | Machine/profile selection and reassignment | Move between two qualified profiles or distinct same-title machine IDs without flashing; stable device identity, fresh association/epoch, preserve old histories, reject unsupported profile |
| CFG-05 | Wi-Fi and Core discovery/configuration | DHCP/static validation, wrong password, router change, Core discovery/manual endpoint, authentication and reconnect; standalone Wi-Fi-off operation |
| CFG-06 | In-cabinet connectivity configuration | Enable/disable independent wired output, supported receiver verification and compatible downstream mod settings; test local-only and combined operation, cable/receiver fault isolation; USB commissioning acknowledgement; no mandatory return channel on optional RS-485 |
| CFG-07 | Remote Core management | Authorised per-device configuration, redacted status, validated staging and reconnect/rollback; offline local recovery and stale/replayed request rejection |
| CFG-08 | Maintenance, reset, backup/restore | Safe redacted export and schema-aware restore, credential wipe, stable identity, authorised reset, migration and upgrade compatibility |
| CFG-09 | Provisioning regression and product qualification | Capture-only vs configured combined runtime/setup load comparison; record CPU/memory, deadline/CRC/gaps, output independence, first-install/reassignment/recovery across qualified machines; no unexplained loss or new regression |

Host tests and fixture-driven validation first; record separately authorised device runs with source/board/configuration provenance, full logs and measured timing. Integrate CFG-01–04 with early C6 work while preserving F1; CFG-05/07 alongside F2 and Core's device registry; CFG-06 with F5/F6; cross-machine verification at F7; applicable CFG-08/09 required at F8 for each supported installation mode.

## 6. Open engineering choices

Commissioning AP security and physical button/indicator design; storage protection and schema migration details; Core discovery/authenticated management contract; allowed hardware profile parameters; receiver commissioning when receive-only; exact restart boundaries, resource budgets and fault recovery thresholds. Validate resource headroom and USB host ownership before selecting production portal/transport implementations. No new wire protocol, hardware change, firmware implementation, flashing or test run is authorised or claimed here.

0.6 — 2026-12-20 — Network settings move to network-owning hardware; USB-host commissioning without mandatory Capture radio.
