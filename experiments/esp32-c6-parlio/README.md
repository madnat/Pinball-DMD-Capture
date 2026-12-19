# ESP32-C6 continuous DMD acquisition experiment — v0.1 (19 December 2026)

Independent laboratory firmware for the Waveshare ESP32-C6-WROOM-1-N8 development boards. Existing D1 firmware and the Core protocol remain unchanged.

## Hypothesis and design

The earlier WPC SPI-slave experiments captured 32-row refreshes successfully with networking disabled, but missed the approximately 100 us rearm deadline when Wi-Fi/WebSockets were active. Test whether the C6 PARLIO receiver's infinite transaction and linked GDMA descriptors eliminate that per-refresh software rearm dependency.

* External DCLK clocks one serial data input (128 bits per row, 32 rows per monochrome refresh, 512 bytes).
* One 3,072-byte DMA ring, expected to generate two 1,536-byte descriptor callbacks per cycle. Each callback copies the completed block into an eight-slot preallocated software ownership queue. No per-frame receive restart, allocation, network send or CRC in the ISR.
* Independent pulse counters for DOTCLK, RCLK and RDATA; RDATA GPIO ISR snapshots the DOTCLK count. This is **not** hardware edge-latching. Marker timing, phase, bit ordering and actual descriptor behaviour must be demonstrated on hardware.
* Arbitrarily bit-aligned marker candidates reconstructed from sliding byte history. No invented pixels after an observed discontinuity.
* Independent deterministic generator checker verifies every byte, sequence and embedded CRC. It does not rely on marker alignment or DMA boundaries.
* CRC-32/ISO-HDLC (reflected polynomial 0xEDB88320, initial and final XOR 0xffffffff, check 0xcbf43926). PIN2DMD-style packed plane/mask CRC and Serum-style unpacked 4096-byte grayscale/shape/exclusion-mask CRC helpers are separate. These are algorithm and representation experiments, not proof of matching a specific installed colourisation project's frame IDs.
* Three equal-duration 1-bit refreshes can form a candidate 0–3 grayscale frame. WPC grouping/order and input polarity remain provisional; other machines need separate decoders.
* Optional nonblocking UDP sender is a deliberate Wi-Fi stress test with a separate bounded queue. It is not PC-006 or Freezy. No colourisation assets are included.

Reference implementation: ESP-IDF v6.0.2, [PARLIO driver](https://github.com/espressif/esp-idf/blob/v6.0.2/components/esp_driver_parlio/src/parlio_rx.c) and [PARLIO test application](https://github.com/espressif/esp-idf/blob/v6.0.2/components/esp_driver_parlio/test_apps/parlio/main/test_parlio_rx.c). [Waveshare board documentation](https://www.waveshare.com/wiki/ESP32-C6-WROOM-1-N8).

## Current verification

Host: six C++ test groups (including 3,000 deterministic planes, corruption/deletion, sequence wrap, arbitrary bit offsets, marker history, grayscale gap reset, CRC vectors) and five Python UDP tests passed. C++ core also passed ASan/UBSan with leak detection disabled (host sandbox limitation). No ESP-IDF toolchain in authoring environment; target compilation and physical timing are unverified. The claimed DMA block size is an explicit runtime check, not an established measurement.

## Build on Mac mini

Use native ESP-IDF, not Arduino/PlatformIO, for this experiment. If v6.0.2 is not installed:

```sh
mkdir -p ~/esp
git clone --recursive --branch v6.0.2 https://github.com/espressif/esp-idf.git ~/esp/esp-idf-v6.0.2
cd ~/esp/esp-idf-v6.0.2
./install.sh esp32c6
. ./export.sh
```

From the experiment directory (in the same shell with ESP-IDF activated):

```sh
./tests/run.sh
./tools/idf_lab.sh rx set-target esp32c6
./tools/idf_lab.sh rx build
./tools/idf_lab.sh tx set-target esp32c6
./tools/idf_lab.sh tx build
ls /dev/cu.usb*
```

Different sdkconfig and build directories prevent confusing the two roles. Use the actual USB serial port for each board:

```sh
./tools/idf_lab.sh rx -p /dev/cu.usbmodemREPLACE flash monitor
./tools/idf_lab.sh tx -p /dev/cu.usbmodemREPLACE flash monitor
```

Use separate terminals. Label the boards RX and TX. Leave TX powered off or held in reset until RX says ARMED. Ctrl-] exits IDF monitor. Before flashing, disconnect cabinet wiring. For changes use `./tools/idf_lab.sh rx menuconfig` (or tx), under Pinball Capture C6 laboratory. Do not rerun set-target after editing configuration unless intending to reset it. Confirm roles in build logs and serial banner.

## Stage 1: two-board bench wiring

Both boards powered by their respective USB connectors, not connected to the pinball machine. GPIO numbers, **not header pin numbers**; check labels against the board schematic. Connect GND and four signals with short wires.

| Signal | TX GPIO (output) | RX GPIO (input) |
|---|---:|---:|
| GND | GND | GND |
| DOTCLK | 18 | 18 |
| SDATA | 19 | 19 |
| RDATA | 20 | 20 |
| RCLK | 21 | 21 |
| COLLAT | 22 | Not connected (scope only) |

Connect with power disconnected. Do not join 5 V or 3.3 V supply rails. No level shifter needed between these two 3.3 V boards.

Generator sends 3,000 planes by default (1,000 groups of three), nominal 1 MHz bursts, 128 clocks per row, minimum 256 us row period (actual timing includes software overhead), RDATA followed by 36 us quiet time before first DCLK, fake row/latch pulses and a final RDATA sentinel. Not an electrical replica of any cabinet. Scope actual timings if needed. The receiver starts first; then reset TX and observe TX DONE, wait for RX reports to settle.

### Acceptance gate

| Counter | Expected for one run |
|---|---:|
| DOTCLK | 12,288,000 |
| RCLK | 96,000 |
| RDATA | 3,001 |
| bytes | 1,536,000 |
| callbacks / processed | 1,000 each, assuming expected node size |
| bench_ok | 3,000 |
| last | 2,999 |
| aligned / marker_ok | 3,000 each |
| gray (provisional) | 1,000 |
| drop, size_err, chunk_gaps, mark_drop, count_err | 0 |
| invalid, expired, marker_bad, corrupt, lost, duplicate, backwards, skipped | 0 |

Expected only after full run, not mid-run. End callback count is informational. If callbacks differ, inspect actual IDF DMA descriptor lengths before changing buffer sizes. If scanner succeeds but marker checks fail, isolate RDATA edge timing/ISR latency versus DCLK and do not declare WPC alignment solved. If scanner fails, use scope and try sampling-edge/bit-pack options one at a time. Save TX and RX logs. Reboot both between runs; do not reset only TX mid-run. Repeat three times, then a longer run (e.g. 120,000 planes, about 17 minutes); avoid crossing signed PCNT count limit (particularly if increasing clock duty/rate). Do not use indefinitely until wrap-safe counters are implemented.

## Stage 2: Wi-Fi coexistence

In receiver menuconfig, enable LAB_WIFI, enter a local 2.4 GHz SSID, password and Mac mini LAN IPv4 address. Keep credentials local; sdkconfig and build outputs are ignored by git. TX unchanged. On Mac:

```sh
python3 tools/udp_listener.py --port 9876
```

Allow local incoming UDP if firewall requires. Reflash RX, wait for ARMED and Wi-Fi association before starting TX. Repeat Stage 1 and compare all acquisition metrics. Listener independently validates CRC and payload; expect first=0, last=2999, valid=3000, bad/lost/duplicates/backwards=0 in baseline. If UDP loss occurs but capture passes, investigate separately. Then introduce Wi-Fi loss/recovery and network congestion: capture must remain intact even if UDP drops. Distinguish capture loss, sender queue drops and network delivery. Local unencrypted bench UDP only, not a production transport.

## Stage 3: real Fish Tales — only after bench gates

Never connect TX outputs to a cabinet. Power off before wiring; keep clear of high-voltage DMD circuitry. Use the existing suitable SN74LVC245A input level-translation circuit, confirmed orientation, measured logic voltages, 3.3 V output and common logic ground; **do not connect 5 V signals to C6 GPIO**. Verify the connector pinout against the actual controller and prior scope captures. The provisional mapping from previous J603 investigation is:

| WPC J603 signal | Pin | RX GPIO after level shifting |
|---|---:|---:|
| DOTCLK | 9 | 18 |
| SDATA | 11 | 19 |
| RDATA | 3 | 20 |
| RCLK | 5 | 21 |
| COLLAT | 7 | scope only |

Disable deterministic generator checking (LAB_SYNTHETIC) in RX menuconfig. Start receiver with machine signal inactive, then enable machine; do not enable any output on cabinet tap. Verify actual row/clock/marker counts, marker offset and polarity against scope and the known vertical-line pattern; validate all rows and orientations against a known frame. C6RA packets contain unvalidated marker-aligned 512-byte candidates when Wi-Fi is enabled:

```sh
python3 tools/raw_listener.py fish-tales-candidates.jsonl
```

Check visible images, repeated-frame CRCs, correct grayscale grouping and matching reference masks against an authorised project/editor. CRC match alone does not prove reliable capture. The actual cabinet does not embed test sequence numbers, so exact synthetic verification must not be confused with cabinet continuity evidence. If the source is active at receiver arm, current marker reconstruction is disabled until a quiet restart.

## Subsequent gates

1. Proven capture continuity on two boards without and with Wi-Fi, including repeated stress runs.
2. WPC real-signal alignment and repeatable reference frame/CRC/gray comparisons.
3. Port the existing PC-006 authenticated WebSocket binary transport with a nonblocking bounded queue and explicit loss reporting; compare Core's continuity statistics with the C6 counters and D1 baseline.
4. Validate colourisation CRC representation against specific authorised PIN2DMD/Serum assets; then investigate other manufacturers' capture structures (Stern Whitestar, SAM, Data East, etc.) separately.

Nothing in this experiment changes baseline Pinball Capture or Pinball Connect.
