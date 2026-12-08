# PC-007 — Local Expansion Interface Contract

**Revision:** 0.1 | **Date:** 2026-12-08 | **Status:** Agreed architecture; proposed electrical and wire details, unvalidated

Related: [PC-001](PC-001_Product_Definition.md), [PC-003](PC-003_Technical_Architecture.md), [PC-006](PC-006_Recogniser_Interface_Contract.md).

## 1. Purpose

Open optional one-to-many local data bus for independent in-cabinet lighting, motorised models, displays and other accessory modules anywhere in the cabinet. Design for 2–3 m cable runs in an electrically noisy machine. Preferred physical layer RS-485 rather than conventional single-ended SPI. Single capture transmitter, receive-only modules; no addresses, polling, acknowledgements or forwarding required. Local modules may recognise frames themselves and must not depend on Wi-Fi, broker, internet or Core. Capture remains game-independent and non-invasive. No requirement to implement bus in first Core release.

```mermaid
flowchart LR
 A[DMD signals] --> B[Capture]
 B -->|Optimised network frames| C[Core recognition]
 B -->|Full-frame UART TX| D[RS-485 transmitter]
 D --- E[Bus trunk]
 E --- F[RX lighting]
 E --- G[RX motorised model]
 E --- H[RX display]
```

## 2. Physical design targets

| Parameter | Proposed target |
|---|---|
| Topology | Continuous twisted-pair trunk, short stubs, pass-through connectors; not star or active forwarding |
| Length | 3 m required design target; 5 m exploratory qualification |
| Listeners | Eight proposed, subject to transceiver unit load and cable testing |
| Signalling | Differential RS-485, one fixed driver, receive-only nodes |
| UART | 2 Mbaud 8N1 initial target; validate supported clock/error and alternatives |
| Termination | At physical ends as appropriate to chosen one-driver topology and cable impedance; nominal 120 ohm for matching cable, not every module |
| Reference/protection | Signal reference or isolation per grounding design; transient protection, fail-safe idle, ESD and common-mode limits |
| Connector | Locking keyed connector, pinout and voltage TBD; candidate A/B/reference/optional auxiliary power/reserved |
| Power | Do not assume capture board can supply accessories; separately protected motor/solenoid/high-current loads |

Pass-through must preserve trunk when module is unpowered; validate unpowered node loading and hot-connect behaviour before promising hot-plug. Select 3.3 V-compatible transceiver rated at speed and common-mode limits; review spare hardware UART, GPIO conflicts, PCB Rev A and grounding. Avoid routing parallel to high-current coil wiring. No pinout, auxiliary power voltage, component or PCB release authorised here.

## 3. Data contract

Share PC-006 logical frame representation, CRC algorithm, boot/capture epochs, frame sequence and monotonic timing. Local output sends every validated frame of the selected source representation at full cadence (not network change-only or sampled mode). Representation decision remains open: physical mono1 bitplanes (~122/s) versus reconstructed gray2 (~40.7/s); if choosing grayscale, verify reconstruction and recognition suitability, no implicit loss of required evidence. Local module can ignore pixels or inspect CRC and image regions as desired. No game IDs, scores, achievements or actuator instructions are required on bus.

Binary packet types: FRAME (complete pixels and metadata), STATUS (signal/capture state, epoch, format and watermarks), GAP (known lost range/count/reason), HEARTBEAT (liveness). Proposed self-delimiting framing (e.g. COBS with zero delimiter) and independent packet CRC protecting header and pixels; image CRC separately over pixel bytes. Include version, type, length, boot/capture identity, frame_seq, uptime_us, dimensions, format and image CRC. Exact layout, maximum packet, endianness and golden vectors TBD. Receiver must resynchronise after corruption, reject invalid lengths/CRC, recognise epoch changes and detect missing frames. No assumption of acknowledged delivery or replay; periodic status/full images enable late joining. Never interpret invalid, stale or discontinuous data as a confirmed effect trigger.

## 4. Capacity and isolation

Illustrative 32-byte overhead (not final header size): mono1 544×122×10 = 663,680 bits/s (~33.2% of 2 Mbaud); gray2 1056×40.7×10 = 429,792 bits/s (~21.5%). Packet times 2.72 ms and 5.28 ms respectively. Additional framing, larger actual metadata and interpacket gaps increase usage. Eight listeners do not multiply bandwidth but add electrical load. No measured throughput or noise margin yet.

Use independent bounded network and local queues referencing validated immutable buffers. Neither can backpressure capture or the other. A slow receiver cannot request retransmission or hold the bus; transmitter reports local output drops and acquisition gaps. A short/faulty module must not affect original machine or acquisition; electrical protection and fault testing required. Remove existing broker startup dependency only with validated recovery. Use UART hardware/DMA or interrupt-driven TX as available; measure CPU and interrupt contention, not assume independent resources. Bus disabled until configured/tested; no extra work required in base product.

## 5. Accessory safety

Bus distributes evidence only, never actuator commands. Local module owns recognition, duplicate suppression, action bounds and safety. Use appropriately rated isolated/protected drivers, independent power protection, current/thermal limits, physical travel limits/interlocks, watchdog, safe-off defaults and explicit arming where applicable. Loss of valid data, reset, invalid packet or stale state must lead to defined safe behaviour within a measured module-specific timeout. Do not rely on DMD recognition or network messages as safety interlocks. Do not connect to or override original factory coil or safety circuits. Never replay old frames into live physical effects. Separate hardware review and authorisation before energising accessories.

## 6. Validation gates

| ID | Test |
|---|---|
| EXP-V01 | One transmitter, 1/2/8 receivers, 3 m trunk; 5 m stretch; every receiver validates same frames, CRC and order under standard load |
| EXP-V02 | Corrupt/truncate packet, missed frame, late join, reset, epoch change; resynchronise and report gaps |
| EXP-V03 | Real cabinet electrical-noise testing with normal machine operation, protected bench loads and unpowered nodes; measure errors and common-mode limits |
| EXP-V04 | Capture-only vs bus-only vs network-only vs combined; no additional acquisition errors under agreed conditions; bounded queues and measured handover |
| EXP-V05 | Broker absent at boot, disconnected, network saturated, Core off; full local feed remains operational where capture valid |
| EXP-V06 | Receiver/link failure, protected fault simulation, stale data, duplicate patterns, watchdog and safe-off; independent local safety checks |
| EXP-V07 | Verify shared frame/CRC/timing vectors against PC-006, including bitplane/grayscale distinction |
| EXP-V08 | Review GPIO, UART, transceiver, connectors, power, termination, protection and installation guidance before PCB release |

Record raw evidence, topology, cable, transceiver, load, baud, firmware and environmental conditions. Set quantitative error/latency acceptance thresholds before claiming supported hardware. No tests performed for this interface yet. Cross-reference PC-005 V-019/V-022.

## 7. Open decisions

Exact packet schema and frame representation, baud and UART allocation, termination/bias, isolation/reference, transceiver and connector selection, auxiliary supply and fault budgets, buffer limits, heartbeat and receiver timeout, module count qualification and licensing of open interface. All detailed values above are engineering proposals. Reserve architecture now; implementation is optional and future.

0.1 — 2026-12-08 — Initial local expansion architecture following agreed central recognition design.
