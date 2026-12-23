# Pinball Connect and Pinball Connect Plus
PC-008 · Adopted product architecture · Revision 0.7 · 23 December 2026

**Decision.** Build one cabinet product per machine. Make Plus an optional local service that adds recognition, history and multi-machine integration. The same daughterboard and firmware support both tiers. Turning off Plus leaves all standalone features available.

## 1. Product scope

**Pinball Connect** consists of the capture C6 and a communications daughterboard. An owner can commission it by phone, select a supported game profile and map a known scene to a local accessory event without installing a server. Once configured, local triggers continue without Wi-Fi, a broker, the internet or Plus. Network delivery naturally requires a network.

**Pinball Connect Plus (PCP)** runs on a separate Mac, Pi, NAS or small computer. It connects to one or more Connect units. It recognises gameplay, maintains records and serves dashboards and automation integrations. Start with the existing Mac implementation. Host sizing and other platforms require benchmarks. No separate premium daughterboard, cloud account or pricing model is assumed.

The product boundary is adopted. Implementation, electrical choices and resource budgets require qualification. This revision supersedes the Core-only interpretation of recognition for one specific purpose. The daughterboard may run bounded accessory triggers. Plus remains authoritative for gameplay. Earlier references to Core mean the Plus service. Existing firmware has no standalone matcher yet.

## 2. Feature comparison

| Function | Connect on each machine | Plus adds on the host |
|---|---|---|
| DMD acquisition | C6 detects timing family and reconstructs 128×16, 128×32 and 192×64 grayscale | Live native-size mirror, recording and replay |
| Identification | Persistent unit identity, owner name and manual game selection | Machine registry, pairing and profile compatibility across machines |
| Commissioning | Phone setup, Wi-Fi scanning, link check, status LED, reset and USB recovery | Fleet health and configuration overview |
| Recognition | One active profile, exact scenes and short ordered sequences for selected triggers | Masks, contextual animations, OCR and game-specific interpretation |
| Accessory events | Local event queue, cooldowns and a proposed wired event output | Rules across machines, external automation and optional notifications |
| Scores and play | No authoritative scoring or session inference | Players, turns, balls, scores, modes, multiballs and achievements where observable |
| History | Bounded diagnostics and counters | Persistent history, leaderboards, export, retention and backup |
| Automation | Optional simple LAN event publishing in a later release | MQTT state and events, Home Assistant discovery and API |
| Data stream | Opt-in PC-006 v1.1 grayscale stream, off by default | Validates frame continuity and associates scenes with a machine |
| Updates | Local profile import, firmware verification and rollback | Profile library and coordinated deployment later |
| Outages | Keep local triggers running, drop stale network backlog and report gaps | Mark affected intervals uncertain and resume at a verified boundary |
| Scale | One Connect per cabinet | Target eight machines first, explore twenty after measurement |

Only the three image sizes and synthetic bench profiles have been exercised end to end. A timing family is not a game title. Never infer a particular game from geometry or timing alone.

## 3. Delivery and ownership

| ID | Proposed milestone | Acceptance condition |
|---|---|---|
| C-01 | Commissioning and identity | Set up without USB, replace bad credentials, verify fresh records and reset. Preserve device identity across owner reset. |
| C-02 | Reliable forwarding | Validate record integrity and epoch, preserve source time, declare bridge losses and resume without stale replay. Keep capture independent of readers. |
| C-03 | Standalone game profile | Import one versioned, bounded data file with geometry, scene references and timing limits. Reject incompatible files and retain the previous valid profile. |
| C-04 | Offline accessory proof | With router and Plus off, emit one event for a verified trigger, suppress repeated frames and reset matching on a gap. Provide a dry-run counter and a test receiver. |
| C-05 | Recovery | Authenticate updates, withstand interrupted writes, roll back a failed boot and recover setup without exposing stored secrets. |
| P-01 | Plus ingestion | Associate two same-title machines independently. Reconnect, negotiate formats and expose separate acquisition, transport and monitoring health. |
| P-02 | First real game | Qualify Fish Tales against annotated recordings before claiming supported scoring or events. Report uncertain observations explicitly. |
| P-03 | History and integration | Persist sessions locally, render a live mirror and publish deduplicated events to Home Assistant. Verify restore and offline operation. |

**Boundary rules.** The C6 remains game-independent. Use CRCs to select candidates and verify pixels or a second independent feature before emitting an event. Maintain sequence and timing within a single capture epoch. Route each accessory action through one owner to avoid duplicate firing. Clear partial matches after gaps. No cabinet coil, motor or factory control output is authorised by this proposal.

**Accessory interface decision.** Start with a diagnostic event sink and a separate low-voltage accessory receiver. Select the electrical interface before PCB layout. PC-007 describes an independent full-frame RS-485 feed from capture. That feed is different from a daughterboard event output and remains optional. Capture firmware updates over the present one-way UART are outside scope.

**Transport decision.** Keep TCP 6006 for bench compatibility. Qualify one authenticated production connection with version negotiation, reconnect handling, watermarks and explicit loss reporting. Compare WebSocket and MQTT per PC-005. Avoid shipping both acquisition transports. Home Assistant MQTT is a separate Plus function.

### Commissioning and factory reset

The S3 owns both modes. A configured cold boot enters operation directly. Setup is automatic only without valid settings. Hold the dedicated normally open GPIO4-to-GND switch to request a one-time commissioning restart. The LED uses GPIO21 and capture UART RX uses GPIO18. Confirm all pins before assembly.

| Gesture | Feedback and outcome |
|---|---|
| Under 3 seconds | No change outside the confirmation window |
| 3 to under 10 seconds | Steady pale blue. Release for setup without erasing settings |
| 10 to under 20 seconds | Steady red. Release and tap for 80–1,000 ms within five seconds while red flashes to reset |
| 20 seconds or more, boot-held input or confirmation timeout | Ignore or cancel |

Commissioning lasts up to five minutes. Settings save or explicit exit restarts a configured unit in operation. At timeout, a configured unit reboots normally and a blank unit closes Wi-Fi until the next setup gesture or power cycle. Reset clears customer Wi-Fi and PCP preferences, retaining hardware identity. The S3 owns setup and reset. The C6 has no commissioning role.

### Daughterboard-supplied C6 power

In production the daughterboard supplies both processors from one cabinet input. Reserve an S3-controlled switch for the C6 branch only. The proposed default keeps capture powered through setup, operation and S3 resets. This preserves the live link check. Independent USB supplies remain a development exception. The [power design](PC-003_Technical_Architecture.md#capture-power-provision) and [hardware gates](PC-005_Development_Roadmap.md) precede any implementation. The current firmware does not drive a power switch.

The one-client HTTP prototype still exposes credentials and administrative actions to nearby users during setup. Physical activation narrows exposure. Authenticated configuration and protected transfer remain release gates. See [firmware and acceptance procedure](https://github.com/madnat/Pinball-ESP32-Daughterboard/blob/0412f674f934a3f85d821cc47af0c7883efab0e7/COMMISSIONING.md).

## 4. Measured baseline and application budget

The unflashed classic ESP32 development image is 866,688 bytes (846.38 KiB). Its 1,024 KiB application partition has 177.62 KiB free. The current 4 MiB chip has 2.94 MiB outside the existing partition layout. The 17% indicator describes one application partition. The separate ESP-IDF 6.0.2 ESP32-S3 build with commissioning uses 892,032 bytes (871.13 KiB), or 21.27% of one 4 MiB slot. The slot retains 3,224.88 KiB. This is a compile result. Runtime memory, hardware and RF behaviour remain untested.

| Application component | KiB per image | Evidence |
|---|---:|---|
| Existing firmware, including commissioning | 872 | Rounded up from S3 build |
| SDK and board variation | 152 | Allowance bringing baseline to 1 MiB |
| Production transport, authentication and recovery | 384 | Estimate |
| Signed updates, configuration migration and rollback | 192 | Estimate |
| Profile importer and local matcher | 320 | Estimate |
| Event rules, accessory interface and diagnostics | 192 | Estimate |
| Additional mobile assets and onboarding | 160 | Estimate |
| Total planned image | 2,272 | Estimate including allowances |
| Unused in each 4 MiB OTA slot | 1,824 | 44.5% margin |

These are design ceilings, not measured library costs. Rebuild after each milestone and replace allowances with map-file differences. Flag a release at 75% slot usage (3,072 KiB). Both slots must independently hold the complete signed image. Never add the two slot sizes together when checking whether a build fits.

## 5. Flash and working memory

| 16 MiB flash allocation | MiB | Purpose |
|---|---:|---|
| System region | 0.25 | Bootloader, partition table, NVS, OTA metadata, keys and PHY |
| OTA A and OTA B | 8.00 | Two independent 4 MiB images |
| Profile banks | 4.00 | Two 2 MiB banks for active and replacement data |
| Bounded diagnostic storage | 0.50 | Crash and service information, no continuous frame log |
| Unallocated reserve | 3.25 | Future storage and partition adjustments |
| Total | 16.00 | Verified build layout, no partition table installed |

The development layout places OTA slots at 0x40000 and 0x440000, profile banks at 0x840000 and 0xA40000, and diagnostics at 0xC40000. Allocating space does not implement updates, rollback, profile import or diagnostic storage.

The web page is already included in the image. The profile banks store data only. A 2 MiB bank holds at most 682 uncompressed 192×64 two-bit images before metadata. Start with 512 references, leaving 512 KiB for indices, sequence rules and metadata. Do not store a complete animation library in the cabinet.

| PSRAM allocation | MiB | Purpose |
|---|---:|---|
| Active profile | 2.00 | Read-only profile data and lookup index |
| Local matcher | 0.50 | Short sequence state and scratch space |
| Frame queue extension | 0.25 | Cold buffers, only after latency validation |
| Network, setup and update scratch | 1.00 | Eligible bulk buffers, avoid simultaneous update and gameplay |
| Diagnostics and future data | 0.25 | Bounded |
| Planned reserve | 4.00 | Nominal capacity subject to hardware configuration |
| Total | 8.00 | Do not treat PSRAM as internal DMA memory |

**Internal RAM.** The existing UART ring needs 32 KiB. Eight 3,200-byte slots use 25 KiB, decoded scratch 12 KiB and the input record about 3.12 KiB. The minimum data path is about 72.1 KiB before stacks, queue metadata, Wi-Fi and system allocations. At 24 internal slots this rises to about 122.1 KiB. Keep the initial eight internal. Test moving the other 16 to PSRAM only if needed. Do not add these estimates to the linker report because static buffers overlap.

The earlier 0.5 classic build map reports 77,167 bytes static DRAM and 92,979 bytes IRAM. A running older bridge sample recorded 64,696 bytes minimum free internal heap. None of these measures runtime headroom for the new portal or the S3. Initial engineering targets are at least 64 KiB minimum free internal heap, a 32 KiB largest free block and 25% unused stack per task in stress tests. These are proposed thresholds to validate, not measured results.

**Plus host.** Start benchmarking with two CPU cores, 2 GiB service RAM and 16 GiB local storage excluding recordings. These are test allocations, not a guaranteed machine count. At the largest geometry one 3,196-byte record at 60 fps uses about 658 MiB per hour per machine before controls and file overhead. Eight simultaneous streams need roughly 5.14 GiB per hour. Keep continuous raw recording off by default. Retain structured events and use explicit capture windows.

## 6. Hardware decision

| Option | Assessment |
|---|---|
| Existing 4 MiB ESP32 | Keep for bridge regression and protocol tests. Two 1.75 MiB slots would each be 480 KiB short of the proposed image. |
| ESP32-S3-DevKitC-1-N8R8 | Useful low-cost S3 porting board. Enough for the image, but cannot validate the proposed full storage layout. |
| ESP32-S3-WROOM-1-N16R8 | 16 MiB flash and 8 MiB PSRAM, integrated PCB antenna. Candidate where cabinet RF tests pass. |
| ESP32-S3-WROOM-1U-N16R8 | Preferred cabinet module. Same memory and a connector for a separately positioned external antenna. Use a compatible antenna and qualify performance in the actual cabinet. |

Prototype with a carrier populated with the exact 1U-N16R8 module if available. Keep one hardware SKU for both tiers. Confirm antenna placement, supply margin and temperature before layout approval. The S3 lacks GPIO23. Retain GPIO18 as a candidate UART RX, move the WS2812B to a free pin such as GPIO21 after schematic review, preserve native USB pins 19 and 20 and avoid memory-reserved pins. No wiring changes are requested.

## 7. Release gates

1. Compare the S3 and classic commissioning builds on spare boards. Measure boot heap, queue capacity and reconnect peaks. Verify the 2 Mbaud link at the largest frame size.
2. Exercise Wi-Fi scans and reconnects during all eight profiles. Verify zero new UART loss, no false triggers or hidden gaps. Repeat with a slow PCP reader and with Plus offline.
3. Test interrupted profile import, failed OTA and power recovery on a spare board. Keep firmware and profile rollback independent.
4. Measure a 24-hour soak, then benchmark eight isolated streams on Plus. Compare against the existing three-board reference. No capacity or production claim before these tests.

## 8. Evidence and traceability

Prior design baseline PC-001 through PC-007 revision pack 0.4, especially FR-MCH-001/005, FR-PRF-001, FR-CAP-001/002, NFR-RES-001, NFR-SEC-001, NFR-TRN-001 and INT-023/024. The newer PC-006 grayscale v1.1 draft governs the daughterboard link. Local measurements come from work/rc1/modes-esp32.log and modes-esp32s3.log, the corresponding ESP-IDF partition table and map, and the bridge main.cpp and wifi.hpp buffers. The current commissioning prototype has only been tested offline. S3 results come from the development build and decoded partition table. The classic ESP32 running RC1 stays the hardware reference.

- [Previous architecture and roadmap](https://github.com/madnat/Pinball-DMD-Capture/tree/36de0b301d94bb8663b9363bead6c8c99ad37db8/docs/pinball-connect)
- [Espressif WROOM-1 and WROOM-1U module specifications](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf#page=3)
- [S3 GPIO restrictions](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/gpio.html)
- [S3 external RAM constraints](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/external-ram.html)
- [OTA slots and rollback](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/ota.html)
- [DevKitC-1 variants](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp-dev-kits-en-master-esp32s3.pdf#page=8)
