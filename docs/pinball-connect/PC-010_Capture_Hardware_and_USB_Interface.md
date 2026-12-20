# PC-010 — Capture hardware architecture and USB interface

**Revision:** 0.6 | **Date:** 2026-12-20 | **Status:** Product direction agreed; engineering selection and qualification pending

Related: PC-001/002/003/005/006/007/008/009. This record supersedes the rev 0.5 preference for RS-485 between Capture and the standalone daughterboard; it does not supersede the optional PC-007 broadcast use case or change the PC-006 v1.0 wire contract.

## 1. Decisions and boundaries

| Decision | Status |
|---|---|
| Own custom manufactured Capture PCB, rather than a development board as finished product | Agreed product objective |
| EasyEDA component/schematic/layout workflow, LCSC parts cross-reference, JLCPCB assembly/prototype evaluation | Preferred development and supply workflow |
| Passive native DMD connection: J603/equivalent input socket and output pin header | Required; physical gender, keying and orientation to verify against actual ribbon/controller |
| Universal, high-impedance read-only signal front end, independent of chosen acquisition processor | Agreed design direction; platform qualification required |
| Short genuine USB-C device-to-host connection for Capture data and 5 V power | Preferred; USB role, power, electrical and end-to-end throughput qualification pending |
| Intelligent daughterboard provides USB host, Wi-Fi and/or LAN, local colour/recognition/mod integration as needed | Agreed separation of responsibilities; host silicon/OS/display not selected |
| Waveshare ESP32-C6 Dev Kit N8 as immediate experiment; evaluate FPGA as alternative | Agreed investigation; no final silicon selection |
| RP2040 | Parked, not the preferred route |
| RS-485 | Optional separate one-to-many accessory distribution only (PC-007); not the primary daughterboard link |

Capture remains game-independent, deterministic and minimally resourced: acquire, reconstruct validated evidence, label/sequence/time/CRC, transmit and diagnose. Do not duplicate downstream network, recognition or display functionality on a USB-only variant. A direct-network Capture remains an optional candidate/reference, not a production requirement. The same capture interface should support standalone, combined and connected/deluxe installations, including attachment to a qualified PC/Pi USB host. No assumption that a user owns a computer for standalone operation.

```mermaid
flowchart LR
  A[Factory DMD controller] -->|Passive 14-pin connection| B[Native DMD]
  A -. Read-only signal tap .-> C[Protected input front end]
  C --> D[C6 or FPGA acquisition]
  D -->|USB-C device data| E[Daughterboard or PC/Pi USB host]
  E -->|5 V host power and control| D
  E --> F[Local LCD / RGB display and mods]
  E -->|Wi-Fi / LAN| G[Pinball Connect Core]
```

## 2. DMD input and native pass-through

Design a short, keyed 14-pin IDC-compatible interposer: input socket and output male pin header for the existing ribbon to the native DMD. Exact mechanical mating, orientation, pitch, retention and clearance require cabinet verification. Route all 14 positions pin-for-pin with a passive uninterrupted copper path; no logic, resistor, switch or processor in series with the original display. Tap only on a separate branch. The native display must continue on its own if Capture is unpowered, rebooting, USB-disconnected or the downstream system unavailable. Removal restores the original ribbon arrangement.

For the WPC Fish Tales J603 baseline, reserve capture of seven odd-numbered positions (1/3/5/7/9/11/13); qualify functions, polarities and sampling edges against the actual controller, including the presently optional pin 13. Pin 9 DOTCLK is timing-sensitive. Inspect ground/NC mapping for *each* supported machine: do not assume that every even pin on every connector is ground. Preserve all pass-through positions; provision selectable tap-side reference connections where needed (including pin 14 ground/NC choices only after verifying the machine). Never silently short an unverified pin. Do not route display high voltage onto this low-voltage board; review cabinet installation and grounding before power-on.

### Public reference: PIN2DMD

Reference [EVO128x32 Eagle schematic](https://github.com/lucky01/PIN2DMD/blob/c04d5335dadab8c8194ff1da2d2149e4d694eadb/hardware/EVO128x32/128x32.sch) (specific reviewed revision). In this schematic, the even positions 2–14 connect directly to ground; the resistors are on the odd signal paths, not ground returns. Each odd input uses a 220 ohm series resistor and 47 pF shunt capacitor; the pin 9 clock path also includes an optional pulse-shaping/regeneration stage using a 74LS123D with 1 kohm/47 pF timing components and jumper selection. This is a replacement-display design, not evidence that its loading, regeneration or grounding is correct for our passive probe. Learn from its input network; do not copy it blindly.

Candidate circuit comparison (tap branch only):

| Option | Candidate | Purpose |
|---|---|---|
| A | 3.3 V SN74LVC245A receiver/buffer, direction fixed toward Capture | Baseline level translation; prior bench component family, new circuit unqualified |
| B | 220 ohm / 47 pF input network plus A | Compare ringing, edge delay and input loading |
| C | 3.3 V SN74LVC1G17 non-inverting Schmitt receiver | Compare noise margins and hysteresis |
| D | Filter plus Schmitt input | Compare combined filtering/timing penalty |
| Optional clock path | Clock-only conditioning/regeneration | Add only if measured waveform/CRC evidence demonstrates need; verify pulse widths, phase, edges and setup/hold |

Evaluate 5 V signal tolerance, minimum valid high thresholds from actual sources, Ioff/off-state loading, OE/default direction, no back-drive, source impedance, ground reference/loops, ESD and power sequencing. Review exact manufacturer datasheets and temperature/voltage margins. Optional low-capacitance protection, test pads on native/tap/conditioned clock/data, decoupling, short tap stubs and continuous ground plane; four-layer board is a proposed layout approach. No finalized filter values, power or ground-strap topology.

## 3. Parts reference and manufacturability

Maintain manufacturer part number, datasheet revision, LCSC C-number, EasyEDA symbol and footprint verification, assembly classification/stock and approved alternate. Confirm footprints, pin numbering, package dimensions and availability independently before ordering. Reference initial candidates:

| Function | Candidate | LCSC reference / status |
|---|---|---|
| Octal input buffer | SN74LVC245APWR | C7848; candidate, recheck catalogue |
| Single Schmitt buffer | SN74LVC1G17DBVR | C7836; candidate, recheck catalogue |
| DMD connectors | Matched keyed 14-position input socket / pass-through header | TBD after physical inspection |
| USB-C device receptacle | USB 2.0 capable, mechanically anchored | TBD after mating/assembly review |
| VBUS power path / 3.3 V supply | Protected input with adequate regulator, reverse-current/backfeed control and decoupling | TBD after load/inrush budget |
| Clock/filter/test components | Optional resistor/capacitor population, test points | TBD after scope comparison |
| Acquisition processor | C6 N8 development reference; bare C6/module or small FPGA + USB implementation | Pending cost and evidence |

Do not lock a production BOM from development board prices. Compare landed assembled PCB costs at e.g. 5/100/1,000 units, including flash, USB implementation, oscillators, regulators, buffers, pass-through connectors, protection, assembly/setup, test programming, PCB layers, yields and supply continuity. No supplier quotes or cost targets are approved by this record.

## 4. USB link

Preferred implementation: standards-compliant USB 2.0 full-speed device on Capture and host on daughterboard/PC/Pi; daughterboard sources regulated 5 V VBUS and Capture consumes permitted current. USB-C is the connector, not itself a data protocol. Design correct CC sink termination (both CC pins), USB D+/D- routing/connection for both plug orientations, cable shield/reference, ESD, host current limiting, inrush and backfeed prevention; establish current budget under the selected USB mode before schematic release. No proprietary power/data pin reuse. Do not power or control the native DMD through USB. No assumption USB is galvanically isolated; investigate cabinet grounding and conducted/transient noise. Test normal connect/disconnect and power sequencing before claiming any hot-plug support.

Public installation reference: [Scorbit legacy operation manual](https://support.scorbit.io/support/scorbitron-legacy/scorbitron-operation-manual/) describes a proprietary probe protocol over a USB-C connector. It is useful as a packaging/installation concept, not evidence of standard USB signalling, our chosen power direction or protocol compatibility. No Scorbit compatibility claim.

Measured Fish Tales planning baseline: 128 × 32 mono1 physical plane = 512 bytes, about 122 planes/s = 62,464 B/s (~0.50 Mbit/s) before overhead. An illustrative 1,024-byte record at 122/s is 124,928 B/s (~1.00 Mbit/s); actual reconstructed gray2 cadence may be ~40.7/s, not 122/s. USB full-speed's nominal 12 Mbit/s signalling is not guaranteed application throughput. USB CDC on C6 is the first host bench experiment, with Wi-Fi off; the C6's fixed USB Serial/JTAG device controller is not a general USB host or OTG controller. Keep diagnostics off the binary record interface (or explicitly framed); measure endpoint capacity, sustained delivery, queue pressure and stalls rather than equate baud labels with link speed.

Reuse canonical PC-006 logical evidence (pixels, representation, sequence, CRC, boot/capture epoch, timestamp, gap and freshness). Define separate versioned USB byte-stream framing, maximum sizes, validation and control/status direction with golden vectors before implementation; no change to Core's current WebSocket wire protocol. A host pause/disconnection must not stall acquisition when Capture remains powered; bounded queues, explicit losses and full-record recovery. On VBUS/power removal Capture may legitimately stop; the native DMD must not. Downstream host owns network buffering, authentication, reconnect and Wi-Fi/LAN configuration (PC-009); local commissioning sets Capture's machine/profile and persists appropriate settings through acknowledged USB control, independently of Core. Preserve identity and distinct association/epoch on reassignment. Host-owned network credentials need not be stored on USB-only Capture.

## 5. Production processor options

| Candidate | First assessment | Evidence required |
|---|---|---|
| ESP32-C6 N8 development kit, then module or bare chip | Available immediate PARLIO/GDMA experiment; integrated fixed USB Serial/JTAG device; unused radio on USB-only variant | Deterministic capture and concurrent USB streaming, bounded stall recovery, resource headroom, assembly and complete BOM cost |
| Small FPGA, e.g. Gowin GW1NZ family / Tang Nano 1K lab | Deterministic programmable capture attractive; standalone FPGA does not provide an integrated general-purpose USB device controller; onboard debugger bridge on lab board is not proof | Synthesis utilisation/FIFO depth, timing, evidence reconstruction/CRC, USB device bridge or qualified implementation, programming and complete assembled cost |
| RP2040 | Parked per owner preference; not a selected alternative | Revisit only if measured alternatives fail and total cost justifies it |

For host/daughterboard investigate a USB-host-capable ESP32-class MCU (e.g. S3/P4 with appropriate network hardware) or small Linux host if colour workload requires it. No selected daughterboard processor. FPGA is not assumed cheaper or simpler after USB, buffering, flash and power/support logic; C6 is a validation baseline, not a production commitment.

## 6. Engineering gates (planned)

| ID | Evidence / exit criteria |
|---|---|
| HW-01 | Exact board/controller/connector, pin mapping, ground/NC, nominal logic levels, polarity and source waveforms for each qualified platform; no universal pinout claim. |
| HW-02 | Passive continuity and correct native display with tap attached, USB connected/disconnected, Capture unpowered/rebooting; no unwanted pin loading/back-drive; protected fault simulations and power sequencing. |
| HW-03 | A/B/C/D front end scope comparison on bench and authorised Fish Tales test; edge timing, ringing, setup/hold, reconstruction, CRC/continuity; clock regeneration only with demonstrated need. |
| HW-04 | C6 vs FPGA deterministic acquisition benchmark with identical source vectors and explicit errors; synthesis/CPU/RAM/FIFO margins, USB implementation effort and complete assembled cost. |
| HW-05 | EasyEDA reviewed schematic/footprints, ERC/DRC, board stackup, connectors, BOM availability/alternates, assembly/test plan and measured prototype qualification before production release. |
| USB-01 | C6 N8 CDC host bench (Mac/PC), Wi-Fi off: full-rate known vectors, independent host payload/CRC/sequence checks, measured sustained/peak throughput and lateness. |
| USB-02 | Capture-only vs USB stress, receiver stalls/saturation/disconnect/reset; bounded memory, no added capture errors while powered, explicit gaps and fresh full-record recovery; separate power-loss events. |
| USB-03 | Qualified USB host and cable interoperability, both orientations, electrical noise/grounding, VBUS current/inrush and fault handling; native display remains independent. |
| USB-04 | Candidate daughterboard full workload including colour rendering/network outage/reconnect/mod adapter as applicable; PC-006 equivalence and latency with no capture starvation. |
| USB-05 | Bidirectional local commissioning, machine transfer, identity/epoch, malformed commands, configuration persistence and recovery; trace PC-009 CFG cases. |

Plan F1/F2 C6 deterministic source and Fish Tales baseline; USB-01/02 next; HW-01–04 in parallel; F5 USB daughterboard with F4 colour reference; F7 repeat platform-specific qualification (Fish Tales, Lord of the Rings, Walking Dead, Data East Jurassic Park as available); F8 applicable full product tests. PC-007 EXP-V01–10 apply only if optional broadcast is pursued. No pinout, component circuit, firmware, throughput or hardware pass is asserted here; separately approve actual hardware access and PCB release.

## Revision history

0.6 — 2026-12-20 — Initial decision record for custom hardware, passive native DMD, parts workflow, USB-first link and processor trade study.
