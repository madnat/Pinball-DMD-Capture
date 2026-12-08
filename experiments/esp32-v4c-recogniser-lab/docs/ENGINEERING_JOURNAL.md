# Engineering journal

## 2026-11-14 — V4c hardware evidence from the preceding authorized session

Original ESP32 TTGO T-Display, CP2104 serial 02073BE4, 115200 baud.
PlatformIO ttgo_tdisplay; espressif32@6.3.2; Arduino ESP32 2.0.9; Core 6.1.13.
Existing firmware built and uploaded successfully using the specified pio
executable; flash hashes verified and uploader reset via RTS. No source changes.
The later capture opened before an explicit RTS reset and saved 45 seconds.
Wiring was not physically inspected; actual pinball pattern was not recorded.
Firmware reported MOVING mode, CPU 240 MHz, startup checks passed.

Raw log: diagnostics/ttgo_serial_20261114_130746.txt (9,851 bytes).
Full startup and early-failure/IDLE reports preserved. Port closed after capture.
Result: STOP: RD phase mismatch, 1914/4096 frames, 1914 processed, elapsed
15,682,207 us; rows=61,263, DCLK=7,841,664, RD=1,914. This is not a full pass.
No root-cause investigation is part of this infrastructure task.

Max arm wait=98 us, max reopen=98 us against 100 us deadline, max CS high=79 us;
last arm/reopen=39 us. Callback last/max=35/87 us; direct read last/max=14/19
cycles. Last deltas RCLK/DCLK/RD=1/128/1, DCLKwhileHigh=0, workerError=0,
staticDiff=0 (MOVING mode, not evidence of a static comparison pass).
First CRC=57FF91FB; last printed periodic CRC=5179DD68 at frame 1844, not a
final-frame CRC. No final CRC was printed. CRC variation alone is expected
in MOVING mode. Initial boot bytes contain a partial/garbled ROM fragment;
all raw bytes remain intact and the application startup is readable.

Baseline SHA-256:

```text
9efe4251b760beb2a900f6e2c2655d09940d6cd229996d0852e4dbe4000b6d56  src/main.cpp
6c65d52eb4efa8b71c94f3b5527c502acabdbb434ed622ec81b9532ad28edc22  platformio.ini
9e5dd849302390a950a15ef1faccf771c802133d33e4376bc099038495c2dc8e  README.md (before automation)
5f6716e61e4bbc071107e9d3e78e51ea071b8e3ad35ae69a01d07434f928abe4  diagnostics/ttgo_serial_20261114_130746.txt
```

Backup: diagnostics/baselines/v4c_20261114_before_automation.zip, containing
these four files before documentation edits. Preserve it locally; raw logs and
archives are ignored by default.

## 2026-11-14 — infrastructure only

Added build, explicit verified upload, bounded raw capture and read-only log
analysis helpers, project guidance, documentation, hardware-free tests and a
prepared GitHub Actions build workflow. Corrected the README's obsolete claim
that this workspace was untested and its stale STATIC-mode instruction.
Source/configuration and prior diagnostic evidence were preserved unchanged.
No hardware port was opened, reset requested, firmware uploaded, or acquisition
test started during this task. No Git history/state operations or user-level
Codex configuration changes were performed.

Validation:
- `sh scripts/build.sh`: SUCCESS; RAM 24,172/327,680 bytes (7.4%), flash
  286,689/1,310,720 bytes (21.9%). Expanded cache access was approved. PlatformIO
  warns Core 6.1.13 is older than previously used 6.2.0; no tools were upgraded.
- Shell syntax and Python AST checks passed for every helper/test script.
- Hardware-free unit tests passed: bounded 0.01/0.45/45-second simulated
  captures, byte preservation, controlled reset, closure on open/read/reset
  failures and interruption, invalid duration, USB mismatch and log analysis.
- All helper --help CLIs passed. Invalid durations 0, -1, nan, inf and invalid
  text returned code 2 before serial access. Missing upload confirmation was
  refused before serial access.
- Read-only analysis of the preserved log reported startup=yes, full pass=no
  and the expected complete failure statistics.
- Real-device capture/upload helper behavior remains intentionally untested
  in this task; the prior manual controlled capture is separate evidence.
- GitHub Actions is prepared locally; no remote execution/push was performed.
- Workflow YAML parsed with the already installed PyYAML; triggers and the
  build-only ttgo_tdisplay command verified. No package installation required.
- Git ignore checks confirmed .txt/.json diagnostics and baseline archives are
  excluded. Archive integrity and SHA-256 checks confirmed original source,
  platformio.ini and the existing diagnostic log remain unchanged.
- Final managed repository status remains clean on feature/v1.2a-acquisition;
  V4c remains outside Git. Build artifacts remain under ignored .pio/.

For each future experiment append date/time and timezone, objective, exact
source/config hashes or commit, tool versions, approved command, hardware and
pattern/mode, reset method, raw log path/hash, complete-vs-partial test result,
counts/timing/CRC/error evidence and any limits or unknowns. Never replace raw
failure evidence with a summary or treat absence of an error as a complete pass.

## 2026-11-14 — experiment separation confirmed

The user confirmed V4c and v1.2a-acquisition are different tests and must be
maintained separately in the repository. Updated AGENTS.md and the integration
proposal to require independent projects/configurations/evidence/builds, with
V4c proposed under experiments/ESP32_DMA_Investigation_V4c/. Existing root
firmware remains untouched. The feature branch's V1.2g source and main's V1.2a
RCLK source must retain their actual identities. Documentation only; no source,
managed repository, hardware or Git state changes.

## 2026-11-29 — MQTT snapshot firmware build

The standalone project in `experiments/v4c-mqtt` is based on the preserved
V4c source and configuration. It adds a one-frame copy in the worker and
starts Wi-Fi only after the final serial report. The broker message includes
frame sequence, elapsed time, CRC and the full-run result.

- Root source SHA-256: `9efe4251b760beb2a900f6e2c2655d09940d6cd229996d0852e4dbe4000b6d56`.
- Configured build used a placeholder SSID, espressif32 6.3.2, Arduino 2.0.9
  and the installed SCons 4.11.1. PlatformIO used an isolated temporary core
  directory and an in-process SCons requirement override for offline validation.
  The configured build linked successfully, using 46,328 bytes of static RAM
  and 882,533 bytes of flash.
- Build verification only. No port activity, capture timing measurements or
  broker delivery evidence for this variant yet.

Experiment source and configuration SHA-256:

```text
6c65d52eb4efa8b71c94f3b5527c502acabdbb434ed622ec81b9532ad28edc22  experiments/v4c-mqtt/platformio.ini
a4b7302608bf6f95510301fb2eb604c6559604b4c0d4275b48c36fe416c378d8  experiments/v4c-mqtt/src/main.cpp
07baacfb637de8968e4114c223d6bbdedd96abea1d3cd954269be7ab9cfaf441  experiments/v4c-mqtt/src/mqtt_snapshot.cpp
6401e4f208e54bb4f3f5be9bf771ddf5d77bc86092ff6be00fb8b32a216db71c  experiments/v4c-mqtt/src/mqtt_snapshot.h
723b924ae7a8094f44ca0913473fcab43875db19c60a6f72f06e47ac5c3795ff  experiments/v4c-mqtt/src/mqtt_config.example.h
```

## 2026-11-29 — Configured MQTT firmware upload

Built the standalone MQTT project with the local credentials header using
PlatformIO and the isolated offline SCons setup described above. Firmware
SHA-256: `b0198e4fbeb88d459c8d90bc7f13fca753e0a722b8f3b2765fd62ad4da44a117`.
Build evidence is in `diagnostics/v4c-mqtt-build-20261129.log`.

User authorized flash. Ran `pio run -d experiments/v4c-mqtt -e ttgo_tdisplay
-t upload --upload-port /dev/cu.usbserial-02073BE4` through the existing
USB identity check and explicit `--confirm-upload` gate. The CP2104 matched
10C4:EA60 and serial 02073BE4. The sandboxed attempt failed to open the port
(`diagnostics/v4c-mqtt-upload-20261129.9s1CVQ`). With serial access enabled,
esptool 4.5.1 wrote and hash-verified the image and hard-reset via RTS
(`diagnostics/v4c-mqtt-upload-20261129.J42Ec9`).

No serial monitor was opened after flashing. Startup, J603 signal/pattern,
frame count, timing, frame CRC, capture errors and broker receipt were
unobserved. The flashed variant uses the V4c MOVING-mode build settings.

## 2026-11-29 10:22 GMT — Fish Tales MQTT delivery attempt

Reused the configured MQTT image from the preceding upload. Ran
`/Library/Frameworks/Python.framework/Versions/3.12/bin/python3 scripts/capture.py
--port /dev/cu.usbserial-02073BE4 --duration 72 --reset`. Raw 115200-baud
serial log and matching JSON sidecar use the base path
`diagnostics/ttgo_serial_20261129_102248_661266+0000`. The saved log confirms
startup after the RTS pulse, a passing local CS jumper check, and acquisition
entry. The requested source was Fish Tales. Display power, pattern and J603
signal presence were not independently observed. Firmware ran in MOVING mode.

Measured result: STOP Initial RD marker timeout. FINAL reported 0/4096
frames, 0 processed, 0 rows, 0 DCLK and 0 RD edges, with elapsed time,
maxArmWait and maxCSHigh all zero. There was no DMA completion, frame CRC or
handover measurement. The firmware reported "MQTT: no completed DMD frame".

The first subscriber launch hit a Paho API version mismatch. Using the
installed client's callback API in a separate subscriber, the configured
broker accepted the login (CONNACK 0) and granted subscription QoS 1.
ESP32 Wi-Fi, publishing and receipt of DMD data remain unverified.

## 2026-11-29 10:29 GMT — Powered Fish Tales MQTT delivery

Reused the configured MQTT image identified by SHA-256 in the upload entry.
Confirmed the Fish Tales Tasmota switch was initially OFF, turned it ON and
allowed 15 seconds for startup. MOVING mode, existing V4c wiring. Physical
display pattern and orientation were not observed. A Paho subscriber on the
configured broker and frame topic received CONNACK 0 and SUBACK QoS 1 before
starting capture.

Ran `/Library/Frameworks/Python.framework/Versions/3.12/bin/python3
scripts/capture.py --port /dev/cu.usbserial-02073BE4 --duration 72 --reset`.
The saved 115200-baud log confirms startup after RTS reset. Raw serial log
and JSON metadata use base name
`diagnostics/ttgo_serial_20261129_102921_569991+0000`.

- MOVING COUNTS/RD STREAM PASS. 4096/4096 acquired and processed,
  131072 RCLK rows, 16777216 DCLK edges and 4096 RD edges.
- Capture elapsed 33551416 us, max arm wait 98 us, max reopen 98 us,
  max CS high 79 us, max callback 91 us and max direct read 17 cycles.
  Final row/RD/DCLK deltas were 1/1/128, workerError=0 and staticDiff=0.
- First CRC 17BE4CDC. Last CRC F17B957B. The ESP32 logged a broker
  acknowledgment for frame 4096. The subscriber received a 528-byte
  message, sequence 4096, frame time 33551398 us, streamPass=1, with
  the CRC independently verified against the 512 raw frame bytes.
  Payload saved as `diagnostics/fishtales_mqtt_20261129_102921_316909.bin`.
  SHA-256: `355338384d440a9f2b4d26711c583ed79a06f635bd1eca6d2ca2483d32ec1794`.

The capture helper confirmed serial port closure after 72.013 seconds.
Sent Tasmota Power OFF and queried the relay separately, confirming OFF.

## 2026-11-29 — MQTT broker replay at measured frame rate

Replayed the saved Fish Tales frame from the Mac using two Paho MQTT 3.1.1
clients on the configured broker. Published 4096 messages of 528 bytes each
on a unique non-retained test topic at QoS 1, paced at 122.08 frames/s.
Each message carried a unique sequence number and the original pixel CRC.
Independent subscriber checked message headers, sequence order and CRC.
Fish Tales remained off, with no serial or ESP32 activity.

In 33.54 seconds, the broker acknowledged all 4096 and the subscriber
received all 4096 in order. No missing sequences, duplicates or validation
errors. Host publisher-to-subscriber latency was 5.68 ms at p95 and 23.96 ms
maximum, including both client paths and host scheduling. This measures one
bounded broker replay, with no ESP32 concurrent Wi-Fi and DMA measurement.
Raw results: `diagnostics/mqtt-replay-20261129.SVo8wQ`. Driver:
`diagnostics/mqtt-replay-20261129.py`.

## 2026-11-29 10:44 GMT — Live MQTT firmware and first powered attempt

Built the independent `experiments/v4c-mqtt-live` project with ESP32
PlatformIO espressif32 6.3.2, Arduino 2.0.9 and local SCons 4.11.1.
Image SHA-256
`60129ae8da2bbadf2d5e867ba090ac3dd4e58ae682cb42a77f1cc5c6aac3c49c`.
User authorized flash. The existing USB identity check verified the CP2104
10C4:EA60 serial 02073BE4. Ran PlatformIO upload with
`-d experiments/v4c-mqtt-live -e ttgo_tdisplay -t upload --upload-port /dev/cu.usbserial-02073BE4`.
Esptool 4.5.1 verified the flash hash and reset via RTS. Upload raw log
`diagnostics/v4c-mqtt-live-upload-20261129.i18igr`.

Powered on Fish Tales through Tasmota and verified the relay state. Waited
12 seconds, then ran `scripts/capture.py --port /dev/cu.usbserial-02073BE4
--duration 930 --reset` via Python 3.12, 115200 baud and RTS reset. Existing
harness, MOVING mode, no game started. Raw log and sidecar share base
`diagnostics/ttgo_serial_20261129_104435_244752+0000`.
Firmware startup and MQTT connection observed. STOP Row continuity mismatch,
0/109800 frames, 0 processed, 31 rows, 3968 DCLK, 0 RD edges, 8306 us. Final
row delta RCLK/DCLK/RD 1/154/1. No CRC or handover measured. Zero MQTT frames
submitted. Stopped the monitor, confirmed serial closure, and verified relay
OFF before retrying. The source of the DCLK mismatch is undetermined.

### 10:45 GMT retry

Power cycled Fish Tales and repeated the 12-second startup wait and same
RTS-reset serial capture. Startup and Wi-Fi/MQTT connection succeeded.
Raw log and sidecar share base
`diagnostics/ttgo_serial_20261129_104502_061116+0000`.
Again stopped on row continuity at 31 checked rows, 3968 checked DCLK,
0 RD edges, 8306 us and 0/109800 completed or processed frames. The last
RCLK/DCLK/RD deltas were 1/153/1. No handover/CRC evidence and zero MQTT
submissions. The subscribed recorder captured zero payloads across both
attempts (`diagnostics/fishtales_live_20261129_104343_003692Z`). Stopped both
recorders, confirmed serial closure and independently queried the Tasmota
relay OFF. No game began. Neither attempt isolates the cause of the
RD-boundary timing discrepancy.

## 2026-11-29 10:50–10:54 GMT — Radio and MQTT timing comparison

User authorized the four attract-mode tests and the corresponding flashes.
Used the existing level-shifted Fish Tales capture harness and MOVING mode.
Each run verified Tasmota ON, waited 12 seconds, captured at 115200 baud
with an explicit RTS reset on /dev/cu.usbserial-02073BE4, then verified
Tasmota OFF. Saved startup and port closure are confirmed for all four.
No independent oscilloscope observations in this series.

Used PlatformIO espressif32 6.3.2, Arduino 2.0.9, installed SCons 4.11.1,
esptool 4.5.1 and Python 3.12. Before each upload, the CP2104 identity
10C4:EA60 serial 02073BE4 was checked. PlatformIO command was
`pio run -d PROJECT -e ENV -t upload --upload-port /dev/cu.usbserial-02073BE4`.
Snapshot used experiments/v4c-mqtt and ttgo_tdisplay. The comparison builds
used experiments/v4c-mqtt-diag and the environments in the table.

| Environment | Firmware SHA-256 | Frames acquired/processed | RCLK/DCLK/RD totals | Elapsed (us) | First / last CRC | Result |
| --- | --- | --- | --- | ---: | --- | --- |
| Snapshot | b0198e4fbeb88d459c8d90bc7f13fca753e0a722b8f3b2765fd62ad4da44a117 | 4096/4096 | 131072/16777216/4096 | 33551419 | 57FF91FB / B97196D7 | PASS, one MQTT payload received, CRC checked |
| radio_off | 09b1b6d45ade8b435e54894a981856208f17319a8ce77d715412ed530e302254 | 4096/4096 | 131072/16777216/4096 | 33551419 | 17BE4CDC / 604A58CC | PASS |
| wifi_idle | 42afc23159a066e74baedf6728760d0e26b46bf05218185ab1eb7b1a10e6d6c0 | 1/1 | 32/4096/1 | 8352 | 57FF91FB / 57FF91FB | Next DMA buffer missed quiet deadline |
| mqtt_stream | 9d573b92644de86ebfb4d140c710ae545d6bd272004e5d9c1b3758e33bd6e0de | 0/0 | 31/3968/0 | 8272 | none | Row continuity mismatch, zero submissions and subscriber payloads |

Snapshot max arm/reopen/CS high 98/98/79 us. Radio-off max arm/reopen/CS
high 80/81/62 us. With Wi-Fi idle, the first frame checked correctly but
the DMA callback was recorded 120 us after RCLK and observed at 127 us,
past the 100 us deadline. No CS reopen. Streaming stopped with last
RCLK/DCLK/RD deltas 1/150/1. One RCLK notification. Sample started
35410 cycles (~147.5 us at the reported 240 MHz) after the ISR timestamp;
322-cycle sample duration and 92285-cycle interval from the prior sample.
All worker errors and static difference counters were zero. The late sample
can include clocks from the next row. Exact pin timing and the source of
the software latency remain unverified.

Raw matrix summary: `diagnostics/v4c-mqtt-matrix-20261129.RVuwbR`.
Per-run logs, JSON, upload logs and MQTT records share
`diagnostics/v4c-mqtt-compare-20261129_104958_728949Z-` with the environment
suffix. Snapshot upload log: `diagnostics/v4c-mqtt-upload-20261129.wzzqoI`.
Driver: `diagnostics/v4c-mqtt-compare-driver.py`.
Diagnostic source and config SHA-256:
04fec8c2ab26b9148a80f47038bf851fb96fd380ec298f41417d584748708b06  experiments/v4c-mqtt-diag/platformio.ini
36e3a548afe8098858d8f784da919a7abf5549db4c98d326b86c506d70c67570  experiments/v4c-mqtt-diag/src/main.cpp
50f25c38b39470094f19bcd770f08c5f4ddd38b63f265d71b71bd9439f8cfcd2  experiments/v4c-mqtt-diag/src/mqtt_snapshot.cpp
bde0256c61ff4eb5fe6fdd3ee9a4da27c7e40ef5de5e50c1d5a121067b60f681  experiments/v4c-mqtt-diag/src/mqtt_snapshot.h
478bd427700ae55d9e9048aec862fc2de8ffdb9d6a355560f5703a53106ba53d  experiments/v4c-mqtt-diag/src/mqtt_config.example.h

## 2026-11-29 11:08 GMT — Four-channel RD boundary trace

Rigol DS1054Z at 192.0.2.1, firmware 00.04.04.SP3. User connected
four 10× probes at the ESP32, CH1 GPIO25 RCLK, CH2 GPIO33 DCLK, CH3 GPIO26
RD and CH4 local CS GPIO27/32, with common ground. Used the existing
mqtt_stream diagnostic image from the timing comparison above. Fish Tales
cycling in attract, MOVING mode. Powered on, waited 12 seconds, checked
CP2104 identity, then ran Python 3.12 `scripts/capture.py --port
/dev/cu.usbserial-02073BE4 --duration 8 --reset`, 115200 with RTS reset.
Confirmed startup from the serial log, port closure and Tasmota OFF.

Rigol single trigger was CH4 negative pulse width 6–10 ms at 1.5 V,
100 us/div, centered. The first two attempts queried STOP before single
shot had armed and did not reset the ESP32. Their instrument metadata
is saved under 110724 and 110753. The third attempt confirmed WAIT before
reset and STOP afterward. Each scope channel has 300000 raw byte samples
at 4 ns intervals (250 MS/s). Saved RAW captures, preambles and analysis
share base `diagnostics/rigol-frame-20261129_110821_199053Z`; the scope was
left stopped on that capture. Raw serial log and JSON share base
`diagnostics/ttgo_serial_20261129_110834_790364+0000`.

Using 1.8 V rising and 1.2 V falling thresholds, each of four complete
RCLK intervals in the trace contained exactly 128 rising DCLK edges.
At the RD boundary, RD rose 0.048 us after RCLK; CS rose 20.584 us
after RCLK; the next DCLK rose 128.476 us after RCLK. No new-row clocks
occurred before CS rose and CS did not reopen in the trace.

Firmware stopped on row continuity: 0/4096 frames, 0 processed, 31 rows,
3968 accounted DCLK edges, 0 RD edges, 8298 us elapsed and last row/dot/RD
deltas 1/150/1. No completed-frame CRC or DMA handover measurement.
WorkerError=0, zero MQTT submissions. The software read started 35380
cycles (147.417 us at 240 MHz) after the RCLK ISR timestamp, with a
322-cycle sample duration and 92264 cycles since the prior sample.
The scope already shows 19 new-row edges by 147.417 us after the pin
edge. The ISR clock and the pin edge were not independently aligned;
the exact DCLK read occurs within the sample. This demonstrates a late
software sample on a physically regular DMD stream. The trace does
not identify what delayed execution between CS close and sampling.

## 2026-11-29 11:18–11:22 GMT — Early DCLK sample comparison

User authorized the diagnostic flashes and attract-mode tests. Separate
`experiments/v4c-mqtt-early-sample` project reorders the direct PCNT read
before RCLK/RD driver reads and moves the CS-close timestamp conversion
after the reopen path. No check or deadline was relaxed. Built with
PlatformIO espressif32 6.3.2, Arduino 2.0.9 and SCons 4.11.1. Verified
CP2104 10C4:EA60 serial 02073BE4 before each esptool 4.5.1 upload.
Ran `pio run -d experiments/v4c-mqtt-early-sample -e ENV -t upload
--upload-port /dev/cu.usbserial-02073BE4`. Each run used existing Fish Tales
level-shifted harness in MOVING attract mode, 12 seconds of cabinet startup,
115200 serial and an explicit RTS reset, as in the preceding matrix.
Scope trace was not acquired for these three runs.

| Mode | Firmware SHA-256 | Frames/processed | Rows/DCLK/RD | Elapsed us | Outcome |
| --- | --- | --- | --- | ---: | --- |
| mqtt_stream | 17448e06874fc75ef2f2019601162fb46eaad9a0f6e99867e072acfccfc3a110 | 1/1 | 32/4096/1 | 8385 | Callback 144 us, observed 151 us, deadline 100 us |
| wifi_idle | f6722bc54b0b71269185afb40725ecc34dbdbc0da08bbc4854f44a0e194492f3 | 1/1 | 32/4096/1 | 8360 | Callback 129 us, observed 136 us, deadline 100 us |
| radio_off | f20ebea7eda025e4bb146056096baa7b9ac538b25c688560052ccc30751de2ad | 4096/4096 | 131072/16777216/4096 | 33551420 | MOVING COUNTS/RD STREAM PASS |

All last RCLK/DCLK/RD deltas were 1/128/1, workerError=0, staticDiff=0.
Both Wi-Fi modes stopped on Next DMA buffer missed quiet deadline with
no reopen. Their only frame CRC was 57FF91FB. The streaming subscriber
received sequence 1 with valid CRC and no send errors reported. Radio-off
max arm/reopen/CS-high times were 85/85/66 us, first/last CRC
17BE4CDC/604A58CC. Startup and serial closure were logged, and the
cabinet was verified OFF after each run.

Raw files and metadata share `diagnostics/v4c-mqtt-early-compare-20261129_111830_111930Z-`
plus the mode suffix. Matrix summary
`diagnostics/v4c-mqtt-early-matrix-20261129.GLwBwk`, driver
`diagnostics/v4c-mqtt-early-compare-driver.py`. Source/config hashes:
04fec8c2ab26b9148a80f47038bf851fb96fd380ec298f41417d584748708b06  experiments/v4c-mqtt-early-sample/platformio.ini
003a031e659c5920de35d9340261d759f28454b441213d28f7bdd00cffce5c98  experiments/v4c-mqtt-early-sample/src/main.cpp
50f25c38b39470094f19bcd770f08c5f4ddd38b63f265d71b71bd9439f8cfcd2  experiments/v4c-mqtt-early-sample/src/mqtt_snapshot.cpp
bde0256c61ff4eb5fe6fdd3ee9a4da27c7e40ef5de5e50c1d5a121067b60f681  experiments/v4c-mqtt-early-sample/src/mqtt_snapshot.h
478bd427700ae55d9e9048aec862fc2de8ffdb9d6a355560f5703a53106ba53d  experiments/v4c-mqtt-early-sample/src/mqtt_config.example.h

## 2026-11-29 11:23 GMT — Wi-Fi modem sleep disabled

Built and flashed `experiments/v4c-mqtt-no-sleep`, `mqtt_stream`, using
the same build tools, port identity check, PlatformIO upload invocation
and physical capture setup as the early-sample matrix. The change uses
`WiFi.setSleep(false)` before association and confirms WIFI_PS_NONE
after connection. Firmware SHA-256
`20e7f997b16b5bbc41e4a97c6ee7121a977e0ecaf947d96cee06e73c6c7873f3`.
User authorized the test. Reset via RTS after 12 seconds of attract mode;
startup, serial closure and cabinet OFF verified. Logs and metadata share
`diagnostics/v4c-mqtt-no-sleep-compare-20261129_112203_015614Z-mqtt_stream`.
Driver: `diagnostics/v4c-mqtt-no-sleep-compare-driver.py`.

One frame acquired and processed of 4096, 32 rows, 4096 DCLK, 1 RD; frame
CRC 17BE4CDC. Run elapsed 8473 us. STOP Next DMA buffer missed quiet
deadline. SPI callback 208 us from RCLK timestamp, ready observed at 216 us,
no reopen, last row/DCLK/RD 1/128/1 and no worker error. MQTT subscriber
received sequence 1 with valid CRC. No other frames submitted.

Four-channel Rigol trace captured concurrently as before; raw captures,
preambles and analysis share `diagnostics/rigol-no-sleep-20261129_112220_507079Z`.
All four complete RCLK intervals contained 128 DCLK rising edges.
CS closed 21.624 us after RCLK. Next DCLK rose 128.476 us after RCLK.
No reopen was observed. The on-time physical CS edge and late callback
show that the remaining handover delay follows CS closing. Modem sleep
disablement did not make this run meet the deadline.

Source/config hashes:
04fec8c2ab26b9148a80f47038bf851fb96fd380ec298f41417d584748708b06  experiments/v4c-mqtt-no-sleep/platformio.ini
003a031e659c5920de35d9340261d759f28454b441213d28f7bdd00cffce5c98  experiments/v4c-mqtt-no-sleep/src/main.cpp
52932f176e59cf7508398059fcf923466e59b4cb7567c2fc139b19189597ce75  experiments/v4c-mqtt-no-sleep/src/mqtt_snapshot.cpp
bde0256c61ff4eb5fe6fdd3ee9a4da27c7e40ef5de5e50c1d5a121067b60f681  experiments/v4c-mqtt-no-sleep/src/mqtt_snapshot.h
478bd427700ae55d9e9048aec862fc2de8ffdb9d6a355560f5703a53106ba53d  experiments/v4c-mqtt-no-sleep/src/mqtt_config.example.h

## 2026-11-29 11:25 GMT — Level-2 SPI interrupt

Built and flashed `experiments/v4c-mqtt-spi-level2`, `mqtt_stream`, with
the same tools, USB identity check, upload command and physical setup
as the early-sample matrix. The only functional change from early sampling
is `bus.intr_flags=ESP_INTR_FLAG_LEVEL2` for the SPI slave on core 1.
Firmware SHA-256
`91ce1ef8abd6f9048313ec0e9c67db132effa6d8effcc1f4c2b876f9e1483dbd`.
Startup was logged following explicit RTS reset and 12-second attract-mode
warm-up. Serial closure and Tasmota OFF verified. No scope trace in this run.

First frame fully checked and processed, 1/4096, 32 rows, 4096 DCLK, 1 RD,
CRC 57FF91FB. Run elapsed 8388 us. Callback 153 us, observed at 160 us.
STOP Next DMA buffer missed quiet deadline (100 us); no reopen. Last
deltas 1/128/1, staticDiff=0, workerError=0. One MQTT publish submitted,
no send error; subscriber received frame 1 with valid CRC.

Raw files share `diagnostics/v4c-mqtt-spi-level2-compare-20261129_112401_690665Z-mqtt_stream`.
Summary `diagnostics/v4c-mqtt-spi-level2-matrix-20261129.5iEcku`.
Source/config hashes:
04fec8c2ab26b9148a80f47038bf851fb96fd380ec298f41417d584748708b06  experiments/v4c-mqtt-spi-level2/platformio.ini
f81a4d2bb1160c0b82836fb8c7478d4d404579652daa01cd03510e8deb3aae28  experiments/v4c-mqtt-spi-level2/src/main.cpp
50f25c38b39470094f19bcd770f08c5f4ddd38b63f265d71b71bd9439f8cfcd2  experiments/v4c-mqtt-spi-level2/src/mqtt_snapshot.cpp
bde0256c61ff4eb5fe6fdd3ee9a4da27c7e40ef5de5e50c1d5a121067b60f681  experiments/v4c-mqtt-spi-level2/src/mqtt_snapshot.h
478bd427700ae55d9e9048aec862fc2de8ffdb9d6a355560f5703a53106ba53d  experiments/v4c-mqtt-spi-level2/src/mqtt_config.example.h

## 2026-11-29 11:32 GMT — USB-to-MQTT bridge at 921600 baud

Built and flashed the standalone `experiments/v4c-usb-bridge` project,
environment ttgo_tdisplay. This initial build used compile-time 4096
target, 921600 baud and every frame. It included the early DCLK sampling
change, the 100 us deadline, and a core-0 UART sender. Build used PlatformIO
espressif32 6.3.2 / Arduino 2.0.9 / SCons 4.11.1. Existing CP2104 identity
check confirmed 10C4:EA60 serial 02073BE4; ran
`pio run -d experiments/v4c-usb-bridge -e ttgo_tdisplay -t upload --upload-port
/dev/cu.usbserial-02073BE4`. Esptool 4.5.1 hash-verified the write and
reset via RTS. Raw upload log `diagnostics/v4c-usb-bridge-upload-20261129.PIEB3d`.
The initial binary hash was not logged before PlatformIO rebuilt this project.

Fish Tales running attract, prior level-shifted wiring, MOVING mode and
12 s warm-up. Reset using RTS at the start of a 43 s serial session at
921600. Saved raw bytes, separated diagnostics and bridge counts use base
`diagnostics/v4c-usb-bridge-20261129_113245_423331Z`. Saved startup banner
and idle summary recovered. ESP32 reports STREAM PASS with 4096 acquired
and processed, 131072 rows, 16777216 DCLK and 4096 RD, max reopen 73 us.
Last ready observed at 49 us and last callback at 43 us. Full timing and
first/last CRC report were not recovered intact.

The raw UART stream has corruption and missing bytes affecting both frame
records and text. Bridge saw 337 invalid framed candidates, accepted six
valid frames, sequences 200 through 1194 with 989 interior gaps. MQTT
acknowledged all six; independent subscriber validated all six CRCs.
Test failed end-to-end delivery. Subscriber recording
`diagnostics/v4c-usb-received-20261129_113232_029281Z.bin`. Driver and
summary preserved in `diagnostics/v4c-usb-bridge-test-driver.py` and
`diagnostics/v4c-usb-bridge-test-20261129.4n9KJZ`. Port closed and Tasmota
relay verified OFF. Exact UART transport fault remains undetermined.

Two attempts to upload the compiled 1000000-baud alternative failed before
writing flash, with esptool wrong boot mode 0x13. Upload logs
`diagnostics/v4c-usb-1000000-upload-20261129.wNn90R` and
`diagnostics/v4c-usb-1000000-upload-20261129.95H7DS`.

## 2026-11-29 11:36 GMT — USB bridge at 1000000 baud

User entered download mode manually. Verified USB 10C4:EA60 serial 02073BE4
and uploaded firmware with esptool 4.5.1 at 115200, `--chip esp32 --before
no_reset --after hard_reset write_flash 0x10000 firmware.bin`. Kept the
existing bootloader and partition table. Image SHA-256
`8849bb7042c4bfaf088fdb924b8aa2d0755338a321fe021c1b7755ebf49f3947`.
PlatformIO toolchain and wiring as above. Verified flash and RTS reset.
Upload log `diagnostics/v4c-usb-1000000-manual-upload.aIDufd`.

Powered Fish Tales ON, waited 12 s in MOVING attract mode and ran the
bridge for 43 s at 1000000 baud with explicit RTS reset. Saved raw,
extracted text and metadata share base
`diagnostics/v4c-usb-bridge-20261129_113657_317694Z`.
Startup marker and STREAM PASS were recovered. Saved final totals were
4096/4096 frames, 131072 rows, 16777216 DCLK and 4096 RD. Complete timing
and CRC reports were not recovered intact. The host rejected 322 invalid
serial record candidates and accepted zero; MQTT subscriber also received
zero. Port closed and relay verified OFF. Test summary
`diagnostics/v4c-usb-1000000-manual-test.jufhi4`.

The follow-up automatic upload of the 115200-baud/every-eighth-frame
firmware failed before writing because ESP32 reported boot mode 0x13.
Log `diagnostics/v4c-usb-115200-upload-20261129.bxJz63`. The next flash
requires manual download mode.

## 2026-11-29 11:40 GMT — Sampled USB bridge passed at 115200 baud

User entered download mode. Verified CP2104 identity and wrote the
`usb_115200` application with esptool 4.5.1: `--chip esp32 --baud 115200
--before no_reset --after hard_reset write_flash 0x10000 firmware.bin`.
Build toolchain as above. Image SHA-256
`a508f42440d629ef5e6a5d7478b5fb921a838ee563d192f1a0dcbededd2d0293`.
Upload verified in `diagnostics/v4c-usb-115200-manual-upload.7OznUD`.

Fish Tales powered on, 12-second attract warm-up, MOVING mode, existing
level-shifted harness. Python 3.12 bridge and independent Paho 1.6.1
subscriber used a unique test topic at QoS 1. Serial 115200 with explicit
RTS reset and 43-second collection. ESP32 startup and serial closure
confirmed. All 4,096 frames acquired/processed, 131072 RCLK rows,
16777216 DCLK, 4096 RD, elapsed 33551447 us. Max arm wait 76 us, max
reopen 77 us, max CS high 58 us, max callback 66 us, max direct read
35 cycles. Last RCLK/DCLK/RD 1/128/1. Zero worker errors and static
differences. First/last CRC 57FF91FB/C823256F. MOVING COUNTS/RD STREAM PASS.

USB sent 512 scheduled frames, no overwrites. Bridge accepted exactly
512 serial frames and rejected zero records. MQTT acknowledged all 512.
Independent subscriber received all scheduled sequences 8,16,...,4096
in order, zero duplicates and CRC errors. Reported 3577 interior sequence
gaps were scheduled frame omissions, not loss. Verified Fish Tales OFF.
Raw serial, extracted log and sidecar share base
`diagnostics/v4c-usb-bridge-20261129_114045_857914Z`. Subscriber recording
`diagnostics/v4c-usb-received-20261129_114032_442625Z.bin`. Summary
`diagnostics/v4c-usb-115200-manual-test.h4m720`.

## 2026-11-29 11:53–12:01 GMT — Single-player Fish Tales recording

Flashed `usb_gameplay` in `experiments/v4c-usb-bridge` with PlatformIO and
the existing verified CP2104 upload gate. Image SHA-256
`fa78fd030d07bf0d883ff74c2c81eb569fef7fb884fa48270f415c79a2703807`.
Upload hash verified and RTS reset reported in
`diagnostics/v4c-usb-gameplay-upload-20261129.YgtsfR`. Previous build tool
versions apply. 109800 target, MOVING mode, early sampling, radio off,
921600 was not used. At 115200 baud the bridge exported every eighth frame.

Verified Fish Tales ON, waited 12 seconds and started the subscriber on
`pinball/dmd/live/v1` before resetting the TTGO using RTS and opening the
115200 bridge capture. Confirmed attract frames before cueing start.
Single-player game, existing level-shifted wiring. Raw serial, log and
sidecar share `diagnostics/v4c-usb-bridge-20261129_115322_676017Z`.
The session included two further ESP32 boots during gameplay, with the
same host serial and MQTT session open. Fish Tales stayed on for play.

| Segment | Broker timestamps (GMT) | Exported frames | Firmware outcome |
| --- | --- | ---: | --- |
| 1 | 11:53:23.844–11:54:00.545 | 561 | 4493 acquired/processed, 143785 rows, 18404480 DCLK, 4493 RD; 36805713 us; max arm/reopen 81 us, max CS high 54 us. RCLK delta 1 with 0 DCLK and 0 RD, 12279 cycles between samples. STOP Row continuity mismatch. |
| 2 | 11:56:32.185–11:59:45.560 | 2952 | 23618 acquired/processed, 755798 rows, 96742144 DCLK, 23618 RD; 193467171 us; max arm/reopen 73 us, max CS high 54 us. RCLK/DCLK/RD deltas 1/129/1. STOP Row continuity mismatch. |
| 3 | 12:01:07.583–12:01:47.688 | 613 | Captured attract after game end. Host stopped recording after retrieving prior-game score. No full-run result observed. |

No worker errors or UART queue overwrites reported in the two failed capture
segments. All 4126 received serial records passed CRC, and the broker
acknowledged all 4126. Independent timestamped subscriber recording
`diagnostics/fishtales_live_20261129_115309_324551Z.bin` contains exactly
the same per-segment scheduled sequences from 8 onward with valid CRCs.
Its SHA-256 is
`0cd86b4804c7489fbd0dc2c7a8d10846d858b7c8bc5ffdd18a8bc4564bfd7305`.
Verified serial port release and Tasmota OFF at end. Full-run continuity
failed twice; the transport passed for the frames produced.

Observed at the subscriber (GMT):

- 11:53:55.300, sequence 3848: first stable BALL 1 layout and near-zero
  score, used as game start. Last ball-1 reading before the gap was 51,230.
- 11:56:32.185, second segment sequence 8: BALL 2, score 8,945,530.
  The transition happened during the gap and cannot be precisely timed.
- 11:56:41.941, second segment sequence 1200: first BALL 3 footer.
- Around 11:58:29: bonus followed by CAST AGAIN, then BALL 3 resumed at
  56,421,750. Ball number staying at 3 is consistent with an extra ball.
- Game end was unobserved between the second segment cut-out and the
  third segment attract frames. At 12:01:40.020, third segment sequence
  3968, the attract cycle displayed 102,782,920 at top left with FREE PLAY.
  This matches the previous-game-score layout observed before the game,
  and is the inferred final score. GAME OVER itself was not recorded.

Large score digits can blink or be partially animated while the BALL n
footer stays fixed. Bonus and replay prompts can display amounts unrelated
to the live score. Multiball and mode screens can use a different score
layout. CAST AGAIN and a bonus after BALL 3 do not establish game end.

## 2026-11-29 — Event-only gameplay replay

Built a portable C++ recognizer in `experiments/fishtales-event-replay`
using templates derived from the recorded Fish Tales game. Replayed all
4,126 CRC-validated sampled frames on the Mac. Published 39 changed score
updates and six key events on isolated MQTT test topics at QoS 1.
Independent subscriber verified exact order and content for all 45,
a 98.9% reduction in message count versus the recorded frame stream.

Game start detected at 11:53:55.365 GMT, locks at 11:56:59.897,
11:59:11.677 and 11:59:26.028, multiball at 11:59:27.143, and extra ball
at 11:58:33.558 after CAST AGAIN and a return to the same ball. The
standard large-font score reader reached 63,224,460 before the
remaining play was shown in other layouts or lost to the capture gap.
It did not extract the 102,782,920 prior-game score.

Native replay took about 4 us per frame on average on the Mac. Xtensa
cross-compilation succeeded, with 937 bytes of text reported for the
recognizer object. No on-device timing, new flash or cabinet power
activity. Same-recording validation limits generalization.
Outputs: `diagnostics/fishtales-event-replay.jsonl` and
`diagnostics/fishtales-event-broker-replay.json`.

## 2026-11-29 12:48 GMT — v0.1 direct flash blocked, attract recording active

User explicitly authorized flash and requested Fish Tales left powered in
attract. Target validation image SHA-256
`12c3c3a7ab638978eee342e8da6839f969e48b4faee7173130a2a8a4a57e554c`.
CP2104 verified for two PlatformIO auto-upload attempts with
`-d experiments/fishtales-recognizer-v0.1 -e recognizer_v01_validation
-t upload --upload-port /dev/cu.usbserial-02073BE4`. Both esptool 4.5.1
attempts stopped before writing at wrong boot mode 0x13. Logs
`diagnostics/fishtales-v01-upload-20261129.FhUT0n` and
`diagnostics/fishtales-v01-upload-20261129.Hf2kJg`.

Powered on Fish Tales, verified Tasmota ON and waited 12 seconds. The
installed radio-off USB gameplay image remains in use. RTS capture at
115200 confirmed startup and broker receipt of attract frames; no v0.1
on-device event test occurred. Monitor logs
`diagnostics/fishtales-v01-monitor.PVuO2O`, frame recording
`diagnostics/fishtales_v01_frames_20261129_124837_776409Z.bin`, serial raw
and text base `diagnostics/v4c-usb-bridge-20261129_124851_377915Z`. Left
Fish Tales on and monitoring at the user's request. Manual download
mode needed for v0.1 flash.

## 2026-11-29 13:02 GMT — v0.1 validation uploaded and monitoring

Closed the previous 115200-baud recorder before writing the user-approved
validation build. User entered manual download mode. CP2104 10C4:EA60
serial 02073BE4 verified. Esptool 4.5.1 with `--chip esp32 --baud 115200
--before no_reset --after hard_reset write_flash 0x10000 firmware.bin`
verified the application write and reset via RTS. Image SHA-256
`12c3c3a7ab638978eee342e8da6839f969e48b4faee7173130a2a8a4a57e554c`.
Upload log `diagnostics/fishtales-v01-manual-upload.SL6JjA`.

Tasmota ON verified, 12 s attract wait, subscriber armed on frame and
recognizer topics. Opened bridge at 115200 with RTS reset. Serial startup
confirmed Fish Tales recognizer v0.1 in MOVING mode, target 109800, first
frame CRC 98E0558E. Attract frames reached independent subscriber before
the ready cue. Monitor intentionally left running and cabinet ON at
user request. No gameplay or final continuity result at the cue.
Monitor log `diagnostics/fishtales-v01-active.58gAJR`; frame and event
files `diagnostics/fishtales_v01_frames_20261129_130241_056610Z.bin` and
`diagnostics/fishtales_v01_events_20261129_130241_056610Z.jsonl`;
serial output base `diagnostics/v4c-usb-bridge-20261129_130253_707747Z`.

### First v0.1 game result

The serial run stopped after 59.245011 s with 7232 acquired and processed
frames, 231446 rows, 29625088 DCLK, 7232 RD rising edges, and
STOP Row continuity mismatch. Last RCLK/DCLK/RD delta 1/35/0;
sample offset 4781 cycles and sample interval 34179 cycles. Max arm
wait/reopen/CS-high 73/73/54 us; max callback 63 us. WorkerError=0.
First CRC 98E0558E; last printed CRC BC64AC36 at sequence 7128.
No scope trace for this run, so the cause of the unexpected row is unknown.

Recognizer analyzed 904 samples, max measured elapsed 157544 cycles
(656.4 us at 240 MHz), one game start and 16 score updates. USB sent all
904 scheduled samples with zero overwrites. Independent subscriber
verified sequence 8,16,...,7232 and all pixel CRCs. All 921 MQTT publishes
(904 frames and 17 observations) were acknowledged. Offline replay on
the exact frames with ESP32 elapsed timestamps matched all 17 outputs
by type, sequence, ball and score. Host receive times alone can shift
which frame triggers the one-second score limit.

Subscriber game_start at 13:03:07.011 GMT, Ball 1 score 0. First visual
BALL 2 footer at 13:03:24.432 GMT; first Ball 2 score update 149280 at
13:03:24.463 GMT. Last on-device score 6767910 at 13:03:47.203 GMT.
The final received frame, still in Ball 2 play, arrived at 13:03:54.056 GMT.
No Ball 3, GAME OVER or final score was captured. Closed the recorder
when the user reported the game over, confirmed serial closure and
queried Tasmota OFF.

## 2026-11-29 — v0.1 gameplay with short-RCLK trigger

Same v0.1 validation image and CP2104, MOVING mode, existing level-shifted
wiring, 115200 and RTS reset through the USB bridge. Rigol CH1 normal low
width 0.240–0.244 us and high width 255.732–255.736 us. Armed CH1 positive
pulse width <200 us at 1.5 V. Baseline raw and metadata share
`diagnostics/rigol-rclk-baseline-20261129_132118_579593Z`. Serial raw/log/JSON
base `diagnostics/v4c-usb-bridge-20261129_132126_496381Z`; frame/event base
`diagnostics/fishtales_v01_` with suffix `20261129_132126_201292Z`.

Firmware logged 18223 captured/processed frames, 583136 rows, 74641408 DCLK,
18223 RD, elapsed 149269639 us, max arm/reopen/CS-high 72/73/54 us
(rounded per firmware). STOP Row continuity mismatch, last deltas 1/129/0,
sample interval 61099 cycles. 2277 scheduled frames CRC-valid, one
game-start and seven score updates reached MQTT. Last score was 102490
on Ball 1, not a final score. Max recognizer elapsed 134582 cycles.
Scope binary captures, preambles and analysis use base
`diagnostics/rigol-rclk-short-20261129_132401_128187Z`. Analysis shows
a narrow threshold excursion on RCLK near -18.688 us, coincident with
an extra DCLK threshold crossing and a brief RD excursion. Counts across
neighboring normal RCLK crossings are 128/129/128/128. This trace is
evidence of a physical disturbance, but firmware and trigger clocks
were not synchronized closely enough to uniquely link the two failures.

## 2026-11-30 — Repeat blocked by absent DMD activity at the tap

No firmware change. Relay ON was verified twice, with a 5 s off interval
and a 12 s restart wait. Scope edge trigger could not acquire RCLK;
live auto sweep measured 0.16 Vpp RCLK, 0.24 Vpp DCLK and 0.12 Vpp RD,
with no measurable RCLK frequency. Relay state alone did not establish
that the display was powered or connected. Attract status unverified.

Started the same v0.1 115200 USB bridge with CP2104 verification and
RTS reset. Saved startup and STOP Initial RD marker timeout, 0 frames,
0 rows, 0 measured DCLK/RD, 0 elapsed, no CRC or handover, and zero MQTT
payloads. Raw serial/log/JSON base
`diagnostics/v4c-usb-bridge-20261130_084546_011985Z`; monitor log
`diagnostics/fishtales-v01-scope-repeat.1IcFlt`. Closed the serial port
and independently verified Tasmota OFF. No cue to play was issued.

## 2026-11-30 08:47–08:49 GMT — v0.1 short-RCLK gameplay repeat

Reissued Tasmota Power ON and verified ON. Prior v0.1 validation image
12c3c3a7ab638978eee342e8da6839f969e48b4faee7173130a2a8a4a57e554c;
no firmware change. Existing level-shifted harness and four 10× probes.
Attract baseline recorded RCLK high width 255.732–255.736 us and low width
0.240–0.244 us (`diagnostics/rigol-rclk-baseline-20261130_084715_573058Z`).
Armed Rigol CH1 positive width <200 us at 1.5 V, 100 us/div. Verified
USB CP2104, reset via RTS and captured 115200 serial in MOVING mode;
MQTT attract frames confirmed before single-player-game cue.

Firmware stopped at 8561/109800 acquired and processed after 70126766 us,
273957 checked rows, 35066496 DCLK edges and 8561 RD. Row mismatch last
deltas RCLK/DCLK/RD 1/2/2, 18531 cycles (77.21 us) between samples.
Max arm/reopen/CS-high 72/73/54 us, max callback 62 us. Zero worker errors.
First CRC 8A36DBBC. Recognizer max 125248 cycles (~522 us), one start and
11 score updates. All 1070 scheduled frames independently passed sequence
and CRC checks, zero overwrites, all 1082 publishes acknowledged. Last
recognized score 8042330 on Ball 1, no game end observed. Serial log
base `diagnostics/v4c-usb-bridge-20261130_084728_591292Z`; MQTT frame/event
files end in `20261130_084728_501650Z`.

Rigol trigger first observed stopped 08:48:39.923 GMT. Four RAW waveforms
sampled at 250 MS/s, preambles saved under
`diagnostics/rigol-rclk-short-20261130_084839_923427Z`. Three complete
RCLK intervals contained 128 DCLK each at 1.8/1.2 V thresholds. At trigger,
RCLK briefly dipped to 1.44 V and DCLK, RD, and CS simultaneously showed
negative excursions, with apparent minima -1.54, -1.01, and -2.70 V.
These are probe measurements referenced to the chosen ground. The
waveform and firmware stop are close in host time, but no shared hardware
timestamp and no proof the MCU counted this exact transient. Source of
disturbance and probe-ground contribution are still open. Stopped recorder
on game-over notice, confirmed serial closure and Tasmota OFF.

## 2026-11-30 09:02–09:08 GMT — Level-shifter comparison and complete game

With cabinet off, user connected CH1 J603-5 RCLK input, CH2 RCLK output
to GPIO25, CH3 DCLK and CH4 local 3.3 V. Attract baseline showed ~5.1 V
RCLK input, ~3.27 V output and ~3.33 V rail. CH3 had ~5.1 V DCLK high,
so treated as cabinet-side. Baseline raw data and preambles use
`diagnostics/rigol-shifter-all-baseline-20261130_090214_107698Z`.
Armed Rigol trigger on CH2 high-pulse width <200 us, threshold 1.5 V,
with 4 ns sample interval. Existing v0.1 validation firmware SHA-256
12c3c3a7ab638978eee342e8da6839f969e48b4faee7173130a2a8a4a57e554c,
MOVING, existing harness. Verified USB CP2104 before opening serial at
115200 and pulsing RTS. MQTT received attract frames before gameplay cue.

Initial attempt stopped in attract at 2166 checked frames, 69320 RCLK,
8872960 checked DCLK, 2166 RD, elapsed 17744581 us. Last row/dot/RD
deltas 1/129/1. Max arm wait 73 us, max CS high 54 us. No recognition
event. Raw serial log basename `v4c-usb-bridge-20261130_090237_089975Z`.
Trigger trace basename `rigol-shifter-short-20261130_090256_117925Z`.
The sample window around trigger showed nearly simultaneous dips in
both RCLK probes and the measured rail (minima 2.018, 0.866 and
0.627 V respectively). DCLK showed a concurrent negative excursion.
This observation does not separately establish actual rail droop versus
a shared ground-reference shift or probe pickup.

User asked for restart; re-armed CH2 and reset TTGO with the cabinet
left on. New run remained active through all three balls, end-of-ball
bonus, post-bonus score, GAME OVER, and attract. No short-pulse trigger
recorded in the watch log before recorder closure, and no ESP32 stop
in the serial log. Host ended the capture on the user's game-over
message, so no 109800-frame FINAL or final timing/recognizer summary.
Last printed processed count 32808, elapsed 268738901 us, first CRC
604A58CC, last printed CRC 57FF91FB, staticDiff=0. Full raw serial log
and sidecar base `diagnostics/v4c-usb-bridge-20261130_090358_356404Z`.
Verified serial closed and Tasmota OFF afterward.

Independent subscriber verified 4103 scheduled images (sequence
8,16,...,32824) with valid CRCs and no missing records. MQTT acknowledged
all 4170 publishes. Recorded one game_start, 64 score updates and two
ball_lock events in `diagnostics/fishtales_v01_events_20261130_090358_250773Z.jsonl`.
Image recording `diagnostics/fishtales_v01_frames_20261130_090358_250773Z.bin`.

GMT: game_start event 09:05:02.659, first BALL 2 footer 09:05:20.254,
BALL 3 09:07:05.494. Locks at 09:06:22.869 and 09:07:57.097.
Last v0.1 active score 14686690. TOTAL BONUS 1974000 and post-bonus
score 16660690 visible at 09:08:08.731 (first identical score bitmap,
sequence 30432). GAME OVER first clean frame at 09:08:14.038
(sequence 31080). v0.1 still has no automatic game-end or final-score rule.

Correction to the 09:02–09:08 run timestamps: frame-by-frame review
locates the first complete TOTAL BONUS bitmap at 09:08:09.320 (30504),
the 16,660,690 score bitmap at 09:08:10.893 (30696), and the complete
GAME OVER bitmap at 09:08:17.774 (31536). Earlier frame references for
its final score and GAME OVER were from adjacent screens. Score and
three-ball outcome are unchanged.

## 2026-11-30 09:21–09:33 GMT — Five games, TOTAL BONUS review

Used the flashed v0.1 validation image (SHA-256
12c3c3a7ab638978eee342e8da6839f969e48b4faee7173130a2a8a4a57e554c).
Existing level-shifted Fish Tales wiring and MOVING mode, Wi-Fi off.
Verified the CP2104 and Tasmota ON, waited 12 s in attract and captured
115200 USB and MQTT using the same bridge and independent subscriber.
Authorized RTS resets restarted each stopped session with cabinet power
maintained. No scope trace for these games. All four serial sessions
closed and the Tasmota switch was queried OFF after game 5.

| Capture serial basename suffix | Checked frames / rows / DCLK / RD | Elapsed us | Result | Last RCLK/DCLK/RD | Scheduled images |
| --- | --- | ---: | --- | --- | ---: |
| 092101_769973Z | 24055 / 769766 / 98530048 / 24055 | 197042565 | Row continuity mismatch | 1/78/0 | 3006 |
| 092455_698428Z | 13007 / 416234 / 53277952 / 13007 | 106546379 | Row continuity mismatch | 1/0/0 | 1625 |
| 092728_189446Z | 32758 / 1048270 / 134178560 / 32758 | 268333253 | Row continuity mismatch | 2/128/0 | 4094 |
| 093256_109030Z | No FINAL, stopped by host during attract | — | Score recovery | — | 209 |

Raw serial/log/JSON files use prefix `diagnostics/v4c-usb-bridge-20261130_`.
The three failed segments had max arm wait 73/74/73 us, max CS
high 54 us each, max callback 63 us each and zero worker errors.
CRC reports remain in the logs. The subscriber independently checked all
8934 scheduled frame CRCs and sequence coverage within each segment.
MQTT acknowledged all 9006 messages including 72 on-device observations.
Frame and event files are prefixed `diagnostics/fishtales_v01_` and end
in `20261130_092048_383133Z`, `20261130_092454_433705Z`,
`20261130_092727_993812Z` or `20261130_093254_718743Z`.

Host review used first BALL 1, the verified TOTAL BONUS title, GAME OVER,
and the small previous-game score near the upper left. Repeated title
frames were grouped as one ball ending. When GAME OVER fell in a gap,
the first recovered previous-game score established that the game was
over, with no precise end timestamp. This was host-side review; v0.1
on-device game state still begins once per boot.

| Game | First BALL 1 GMT | GAME OVER or first recovered score GMT | Final score | Ball count evidence |
| --- | --- | --- | ---: | --- |
| 1 | 09:21:23.513 | GAME OVER 09:23:32.084 | 14220850 | 3 TOTAL BONUS episodes |
| 2 | 09:23:47.025 | Recovered 09:27:30.412 | 8553630 | At least 3 from ball footers. One TOTAL BONUS observed; gaps obscure extras. |
| 3 | 09:27:46.464 | GAME OVER 09:29:29.542 | 6569750 | 3 TOTAL BONUS episodes |
| 4 | 09:29:58.768 | GAME OVER 09:31:27.627 | 3754560 | 3 TOTAL BONUS episodes |
| 5 | 09:31:48.466 | Recovered 09:33:02.145 | 710190 | BALL 1 recorded; subsequent ball count unknown. |

The replay helper and screen-review transcript are
`diagnostics/fishtales-five-games-review.py` and
`diagnostics/fishtales-five-games-review.txt`.

## 2026-12-06 17:56 GMT — D1 clone recogniser USB upload

Approved upload only. D1 clone CP2104 at `/dev/cu.usbserial-020JSRER`
(USB 10C4:EA60, serial 020JSRER). PlatformIO 6.2.0, Espressif32 6.3.2,
esptool 4.5.1 at 115200. Image SHA-256
`0fd3b7d171521b69d3dd7cce5edc5c2ac2ffb8bb891cdc6a12b21c1189ba6b31`.
Source and build hashes are in the D1 clone project's SHA256SUMS.

Ran the clone project's upload.py with the explicit port and
--confirm-upload. Both macOS port names enumerated but failed to open
under sandboxed execution. The hardware-access retry connected to an
ESP32-D0WDQ6 rev 1.0, verified all written regions, and issued a hard
reset via RTS. PlatformIO reported success in 18.65 s.
Logs are diagnostics/fishtales-d1-upload-20261206T175619Z.log,
diagnostics/fishtales-d1-upload-20261206T175619Z-alias.log, and
diagnostics/fishtales-d1-upload-20261206T175619Z-hardware.log.
No serial capture or acquisition test was performed. Startup, frame
counts, timing, and capture CRC remain unverified.

## 2026-12-06 18:00 GMT — D1 clone attract-mode smoke test

User authorized an acquisition test. Same flashed D1 clone image and source
hashes as the preceding upload. Tasmota ON confirmed, 12 s warm-up, then
`scripts/capture.py --port /dev/cu.usbserial-020JSRER --duration 25 --reset`
with Python 3.12, 115200 baud, and an RTS pulse. Bench mapping expected
RD=26, RCLK=25, DCLK=22, SDATA=13, CS jumper 27 to 32 after the level
shifter. The startup log confirms the firmware pin map and v0.1 banner.
Raw capture and metadata: diagnostics/ttgo_serial_20261206_175957_179459+0000.txt
and matching .json. 4832 bytes captured in 25.113 s, serial port closed,
and Tasmota OFF independently queried. Capture stopped at the observation
window, before the firmware's 109800-frame final report.

Last sampled frame checkpoint: V4c processed=2823/109800 staticDiff=0 firstCRC=57FF91FB lastCRC=4E8606F0 elapsed=23124657 us

## 2026-12-06 18:03 GMT — D1 clone MQTT USB upload

User approved flashing the separate d1_mqtt environment. Confirmed CP2104
10C4:EA60 serial 020JSRER on /dev/cu.usbserial-020JSRER. PlatformIO 6.2.0,
Espressif32 6.3.2, esptool 4.5.1 at 115200. Checked the D1 MQTT project's
SHA256SUMS before running PlatformIO with the explicit port and upload
target. Firmware SHA-256
afe3ce4c41f0572fa72251aa1b64601f632d2950b4e7fd34a3c5daec80a0aed4.
Esptool verified the programmed data and hard-reset the ESP32 via RTS.
PlatformIO reported success in 58.65 s. Raw log:
diagnostics/fishtales-d1-mqtt-upload-20261206T180312Z.log.
No acquisition, startup monitoring, or MQTT verification in this upload.

## 2026-12-06 18:10 GMT — D1 clone independent 5 V MQTT smoke test

User confirmed independent power and USB disconnected. Tested the preceding
D1 MQTT image with the existing local broker settings. Paho subscriber
connected and received a QoS 1 subscription acknowledgement for
pinball/fishtales/d1/# before cabinet power-on. Cabinet ON 18:10:48 GMT
for 48 seconds. User reported pressing RESET during the test exchange.
The subscriber received zero status or event messages. No device startup,
frame total, timing, or CRC was observable over MQTT. Cabinet OFF was
confirmed by a separate query at 18:11:36 GMT. Raw observer records are
diagnostics/fishtales-d1-mqtt-test-20261206T181047Z.jsonl. The earlier
observer attempt stopped before power-on due to a Paho API version mismatch.

## 2026-12-06 18:18 GMT — D1 clone MQTT activity LED USB upload

User confirmed independent 5 V was disconnected and approved the flash.
CP2104 10C4:EA60 serial 020JSRER verified on /dev/cu.usbserial-020JSRER.
PlatformIO 6.2.0, Espressif32 6.3.2, d1_mqtt upload at 115200, using
esptool 4.5.1. Source and build hashes verified from SHA256SUMS.
Firmware SHA-256: de92db1bc6ee6b8965e5ac356ef81d2efef62523a86920b6bf6f1125e8624b83.
Esptool verified the programmed image and issued an RTS hard reset.
PlatformIO reported success in 56.93 s.
Raw log: diagnostics/fishtales-d1-mqtt-led-upload-20261206T181810Z.log.
No acquisition test or LED observation performed. GPIO2 polarity,
startup and MQTT traffic remain unverified on hardware.

## 2026-12-06 18:28 GMT — D1 clone four-channel header scope test

Rigol DS1054Z 192.0.2.1, FW 00.04.04.SP3. User confirmed probes placed
at ESP32 GPIO22 DCLK, GPIO25 RCLK, GPIO26 RD, GPIO13 SDATA. Fish Tales was
already ON. DC coupling, 10x probe setting, 1 V/div, 1.5 V rising edge
trigger, RCLK for frame/row and DCLK for dot views. No serial open/reset.
Raw 1200-point/channel captures at 2 ms/div, 20 us/div and 2 us/div:
diagnostics/d1-rigol-wave-20261206T182814Z.json. All four crossed 1.5 V.
RD period 8.20 ms, RCLK median 260 us, DCLK about 1 MHz in the dot view.
Observed frame-view extrema by channel in volts: -0.44 to 3.80,
-0.48 to 3.76, -0.36 to 3.60, and -0.64 to 3.96. Probe ground lead
ringing versus real overshoot was not resolved. Earlier waveform capture
had CH4 clipping and the earlier measurement queries returned misaligned
responses. Firmware frames, CRC and MQTT receipt were not evaluated.

## 2026-12-06 18:30 GMT — D1 clone LED MQTT build USB and broker check

User authorized test. Same image and checksums as 18:18 upload. Cabinet
already ON, D1 ports enumerated; USB serial 115200, RTS reset,
scripts/capture.py --port /dev/cu.usbserial-020JSRER --duration 27 --reset.
Analogue inputs had been verified at the header in the preceding scope
test with RD=26, RCLK=25, DCLK=22, SDATA=13 and firmware's CS 27-to-32 check.
Paho obtained QoS 1 SUBACK for both D1 topics, with zero messages in 34 s.
Serial startup reached capture after an observed SW_CPU_RESET. It
processed 7 frames and stopped on Row continuity mismatch at 65344 us.
First frame CRC EFE70DB4. Final counters rows=253, DCLK=32384, RD=7;
max arm wait 63 us and max CS high 43 us. Worker error 0. No recogniser
samples (stride 8). Root cause and device broker association unverified.
Raw serial and metadata: diagnostics/ttgo_serial_20261206_182943_846685+0000.txt
and matching .json. MQTT log: diagnostics/fishtales-d1-mqtt-test-20261206T182941Z.jsonl.
Serial closed and cabinet OFF independently verified.
The first startup explicitly logged "Brownout detector was triggered"
immediately before the SW_CPU_RESET. Rail voltage and cause were not
measured during the brownout.

## 2026-12-06 18:36 GMT — D1 clone USB power rail measurements

Rigol DS1054Z, CH1 3.3 V, CH2 USB 5 V, DC, 10x probes, Fish Tales off
for this check. D1 clone LED MQTT build from 18:18 upload. Serial via
020JSRER at 115200 using scripts/capture.py --duration 12 --reset (RTS).
Baseline 3.28–3.36 V on CH1 and 4.60–4.84 V on CH2. With corrected scope
offsets, 200 mV/div, 1 ms/div, single falling-edge CH1 trigger read back
at 3.18 V and WAIT before reset. Trigger stopped during acquisition.
Minima were 2.400 V on CH1 and 4.032 V on CH2. Startup captured, serial
released. No DMD frame counts or CRC expected with the cabinet off.
Raw waveform diagnostics/d1-rigol-rails-20261206T183631Z.json and
serial diagnostics/ttgo_serial_20261206_183637_782040+0000.txt with
matching metadata. Earlier attempts rejected an empty waveform or had
an incorrect threshold due to offset changes. No supply substitutions
were tested.

## 2026-12-06 18:40 GMT — D1 cabinet-powered rails

Rigol CH1 3.3 V and CH2 cabinet-fed 5 V at ESP32, DC, 10x, 1 V/div.
With cabinet OFF both probes read near zero. Armed a 2.5 V rising edge
on CH2 at 20 ms/div, then powered Fish Tales via Tasmota. Scope triggered.
At 2 ms/div after startup, 5 V measured 5.00–5.40 V (mean 5.153 V) and
3.3 V measured 3.00–3.52 V (mean 3.293 V), including observed excursions.
No serial reset, serial capture, MQTT capture, firmware frame counts or
CRC in this check. Cabinet OFF independently confirmed after measurement.
Raw data: diagnostics/d1-rigol-cabinet-rails-20261206T183947Z.json.

## 2026-12-06 18:44 GMT — D1 MQTT startup-status diagnostic upload

User explicitly approved flashing. Tasmota reported cabinet OFF. USB
identity verified as 10C4:EA60 serial 020JSRER. Checked the project
SHA256SUMS. PlatformIO 6.2.0, Espressif32 6.3.2, d1_mqtt upload via
esptool 4.5.1 at 115200 on /dev/cu.usbserial-020JSRER.
Firmware SHA-256: 8030c4e619fbea5cea8684fb599926f7f38e9f88fa4c748806cd447f3ee32874.
Esptool verified all written regions and performed an RTS hard reset.
PlatformIO reported success in 57.02 s. Raw log:
diagnostics/fishtales-d1-mqtt-startup-upload-20261206T184400Z.log.
Cabinet remained off. No acquisition, MQTT messages, frame counts or
CRC were tested during the upload.

## 2026-12-06 18:45 GMT — D1 cabinet-powered MQTT diagnostic start

Subscriber obtained both exact topic acknowledgements before Tasmota ON
at 18:45:27.793 GMT. Receipts on status, QoS 0, non-retained: online at
18:45:57.204 and stopped at 18:45:57.247, frames=16, processed=16,
worker_error=0, reason "Next DMA buffer missed quiet deadline". No event
messages. Time from cabinet ON confirmation to online about 29.4 s.
Image and wiring as preceding D1 diagnostic tests. Cold cabinet power-on,
no USB serial or RTS capture; acquisition elapsed time and CRC unavailable.
During window the scope read 3.288 V mean on CH1, 5.152 V mean on CH2.
Cabinet switched OFF and independently queried OFF. Logs:
diagnostics/fishtales-d1-mqtt-test-20261206T184527Z.jsonl and
diagnostics/d1-rigol-rails-20261206T184559Z.json.

## 2026-12-06 18:47 GMT — D1 cabinet-powered game test preflight

Same MQTT diagnostic image, cabinet power only, D1 topics subscribed
before cabinet ON. First online followed by stopped after 8 processed
frames, "Next DMA buffer missed quiet deadline". A second online and
stopped report after requested manual reset showed 7 processed frames,
"Row continuity mismatch". Both reported worker_error=0. No cue to
start a game was issued; no game events or scores were received.
No serial, CRC or scope data in this preflight. Cabinet OFF verified.
Raw MQTT log: diagnostics/fishtales-d1-mqtt-test-20261206T184653Z.jsonl.

## 2026-12-06 18:50 GMT — D1 MQTT boot-order firmware upload

User approved flash and confirmed USB ready. Cabinet reported OFF. USB
identity 10C4:EA60 serial 020JSRER verified. Checked project SHA256SUMS.
PlatformIO 6.2.0, Espressif32 6.3.2, d1_mqtt, esptool 4.5.1 at 115200
on /dev/cu.usbserial-020JSRER. Firmware SHA-256: 794a1015fed937ba739ebdad96bdf8e97c580b9208cad616f31521ea8760825e.
Firmware waits ten seconds from boot before starting Wi-Fi and MQTT,
then gates capture and recognition on MQTT connection. Esptool verified
the image and issued an RTS hard reset. Upload succeeded in 56.77 s.
Raw log: diagnostics/fishtales-d1-mqtt-boot-order-upload-20261206T185046Z.log.
No acquisition, MQTT or frame/CRC validation in this flash.

## 2026-12-06 18:53 GMT — D1 cabinet-powered delayed MQTT startup

User confirmed USB disconnected and cabinet supply connected. Exact D1
status/event subscriptions acknowledged before Tasmota ON at 18:53:06.678
GMT. Boot-order build and hashes as preceding upload. Cabinet cold start,
no RTS or serial reset; no scope trace. MQTT online at 18:53:29.703
(23.025 s after ON). First checkpoint 1 frame, 8162 us, CRC 01EEFA23.
42 capture checkpoints received; latest 5043 frames at 41309482 us,
about 122.1 frames/s, CRC 01EEFA23, with changing CRCs during attract.
No stopped report or game events in this window. Full firmware run was
not completed; cabinet switched off at 18:54:11.748 and OFF was queried
independently. Raw MQTT: diagnostics/fishtales-d1-mqtt-test-20261206T185306Z.jsonl.

## 2026-12-06 18:59 GMT — D1 cabinet-powered single-player game

Same delayed MQTT build and cabinet-only power as preceding attract test.
Subscribed before cabinet ON. No serial or manual reset; cabinet cold boot.
MQTT game_start at 18:55:43.286 GMT, seq 2880; first Ball 2 score
18:56:17.910 seq 7120 and first Ball 3 score 18:56:44.851 seq 10408.
Received 70 score updates and one start event. Last score 30,926,260
at 18:58:43.780, seq 24928; user confirmed game over, display score not
independently confirmed. No automatic game-end event. Last frame status
29272 at 239780138 us, CRC 8A36DBBC, with changing CRCs in run and no
capture-stop report. Cabinet OFF verified after game confirmation.
Raw MQTT log: diagnostics/fishtales-d1-mqtt-test-20261206T185456Z.jsonl.

Correction to the 18:59 gameplay report: user confirmed the displayed
final score exceeded 47,000,000. The last MQTT score of 30,926,260 was
an in-play reading and missed the final result. Frame status continued
after that reading, and the MQTT run recorded CRCs but no pixel payloads.
The v0.1 decoder requires a recognised BALL footer and the large score
layout; it has no GAME OVER or small post-bonus score decoding. The
specific score-screen transition in this game is unverified.

## 2026-12-06 — D1 post-bonus recogniser build and offline replay

Added small post-bonus score decoding after TOTAL BONUS, with two matching
samples and a score at least as high as the last accepted active score.
Recognized GAME OVER emits game_over with final_score only when a valid
post-bonus reading is available. Offline replay of CRC-verified recording
fishtales_v01_frames_20261130_090358_250773Z.bin (4103 samples) emitted
game_over on ball 3 with final_score 16,660,690, the verified display
value. PlatformIO D1 MQTT build succeeded. No upload or hardware test.

## 2026-12-06 19:03 GMT — D1 MQTT post-bonus score upload

User approved the upload. Verified cabinet OFF and clone USB 10C4:EA60
serial 020JSRER. Checked project SHA256SUMS and used PlatformIO 6.2.0,
Espressif32 6.3.2, d1_mqtt, esptool 4.5.1, and port
/dev/cu.usbserial-020JSRER at 115200. Firmware SHA-256: cec93e9b8a83dcde392e53e4e87a0a355986e6f0793808b4a219b562ce8e1450.
Esptool verified written data and reset via RTS. Success after 57.27 s.
Raw log: diagnostics/fishtales-d1-mqtt-final-score-upload-20261206T190346Z.log.
No live acquisition, MQTT, frame counts, CRC, or final score verified.

## 2026-12-06 19:06 GMT — D1 post-bonus live game attempt

User confirmed ready for cabinet-power game test. Same D1 post-bonus
image as 19:03 flash, exact D1 MQTT topics subscribed before cabinet ON.
Tasmota ON 19:05:53.245 GMT, MQTT online 19:06:16.337 and first frame
status at 19:06:16.386 (CRC B30AC067). User cued to play. Received
game_start and score 0 at frame 2960, acquisition elapsed 24246680 us.
Capture stopped after processing frame 2961 with Row continuity mismatch
and worker_error=0. No game_over or final_score could be verified.
No scope or serial capture, no manual reset. Raw MQTT log:
diagnostics/fishtales-d1-mqtt-test-20261206T190552Z.jsonl.
User reported the final display score as 17,491,450. This is ground
truth, not an MQTT result. Cabinet OFF verified after the score report.

## 2026-12-06 19:14 GMT — D1 post-bonus live retry

Same post-bonus image, USB disconnected, cabinet-powered cold boot.
Both MQTT topics subscribed before cabinet ON. Frame 1 CRC AD24A824;
game start 19:12:08 GMT, first Ball 2 score 19:13:10, first Ball 3
score 19:13:27. Received 43 score updates and one ball lock.
Last in-play score 10,206,790 at 19:14:00.968. game_over received at
19:14:12.638 (frame 17032, elapsed 139516777 us) with no final_score
field. User confirmed display final score 11,259,790, difference
1,053,000. No capture-stop event. Exact decoder gate responsible
unverified because no pixel payloads were recorded. No serial or scope
capture in this run. Cabinet OFF verified after the score report.
Raw MQTT: diagnostics/fishtales-d1-mqtt-test-20261206T191129Z.jsonl.

## 2026-12-06 — D1 TOTAL BONUS fallback build

Added separate TOTAL BONUS digit decoding and a two-sample check. On
GAME OVER the directly recognized post-bonus display remains preferred;
if unavailable, report the most recent stable in-play score plus the
last verified bonus once, with final_score_source in the MQTT event.
Clears bonus state when normal stable gameplay resumes. Offline replay
with post-bonus score frames removed still recovered four known totals:
16,660,690, 14,220,850, 6,569,750, and 3,754,560. Intact replay also
verified the direct-reading path. D1 MQTT build and hashes saved.
No flash or new hardware run.

## 2026-12-06 19:18 GMT — D1 MQTT TOTAL BONUS fallback upload

User authorized flash. Tasmota confirmed OFF. Verified clone USB
10C4:EA60 serial 020JSRER and source/build SHA256SUMS. PlatformIO
6.2.0, Espressif32 6.3.2, d1_mqtt, esptool 4.5.1 at 115200 via
/dev/cu.usbserial-020JSRER. Firmware SHA-256: 88579b96913bd12dea615546066ab7f8e57c93f712b95078daf4d57d36505c2a.
Esptool verified flash and issued RTS reset. Success in 57.41 s.
Raw log: diagnostics/fishtales-d1-mqtt-bonus-sum-upload-20261206T191800Z.log.
No live acquisition, MQTT, frame counts or final score verified.

## 2026-12-06 19:25 GMT — D1 TOTAL BONUS fallback live test

User confirmed ready, cabinet powered with USB disconnected. Same image as
19:18 flash, subscriber armed before cabinet ON. Cold boot first CRC
E4147816, then Row continuity mismatch after 333 frames. On manual reset
while cabinet stayed on, capture held through the game and returned to
attract. Game start 19:21:26.116 GMT; first Ball 2 score 19:21:43.181;
first Ball 3 score 19:22:16.190. Received 63 score updates, five lock
events and one multiball event. Last published active score 26,859,370.
GAME OVER at 19:25:46.596, frame 35312, elapsed 289256516 us, reported
31,197,370 via score_plus_total_bonus. User reported display score
35,535,370, a shortfall of 4,338,000. No directly decoded final score,
and no pixel frames or intermediate bonus values were logged. The
shortfall equals the difference between the last published score and
the fallback score, but that alone cannot establish a missed bonus or
a stale base because the fallback uses the last stable internal reading.
Cabinet OFF verified after the user score. Raw MQTT:
diagnostics/fishtales-d1-mqtt-test-20261206T191946Z.jsonl.

## 2026-12-06 — Multiple TOTAL BONUS sequences offline

Added a one-second title gap to partition separately verified TOTAL BONUS
sequences, including identical amounts. Active scoreboard resumption
clears pending bonuses; direct post-bonus scores retain precedence.
Calculated game_over JSON includes the base score, bonus total and
sequence count. Four archived single-bonus games replayed to their known
totals using the fallback. A synthetic second 1,974,000 sequence added to
the 16,660,690 fixture produced 18,634,690 with two sequences. Intact
fixture still read 16,660,690 directly. PlatformIO build passed; no live
HOLD BONUS capture or flash.

## 2026-12-06 19:31 GMT — D1 multiple-bonus-sequence firmware upload

User explicitly approved flash. Cabinet verified OFF. D1 USB identity
10C4:EA60 serial 020JSRER verified. Source, configuration and binary
hashes checked against the project's SHA256SUMS. PlatformIO 6.2.0,
Espressif32 6.3.2, d1_mqtt, esptool 4.5.1 at 115200 on
/dev/cu.usbserial-020JSRER. Firmware SHA-256: b06cbd3cbadf0602c3fc3f8c498f98fbee1e5dafa8e411c46cf8241d281adccd.
Esptool verified programmed data and issued an RTS hard reset.
Upload succeeded in 56.92 s.
Raw log: diagnostics/fishtales-d1-mqtt-bonus-sequences-upload-20261206T193142Z.log.
No acquisition, MQTT or live bonus-sequence validation during upload.

## 2026-12-06 19:47–19:50 GMT — Multiple-game session blocked at startup

User requested tracking a few games. Clone USB bridge absent from host
enumeration. Same bonus-sequence image as 19:31 upload, expected
cabinet-only power. Both exact MQTT topics acknowledged before each
power-on. First and second cold cabinet starts produced no D1 messages;
one cabinet power cycle was performed. Asked user to check clone power
and try RESET/EN; manual reset not confirmed. No play cue, game, frame
counts, CRC, serial or scope evidence. Cabinet OFF verified after each
attempt. Raw logs: diagnostics/fishtales-d1-mqtt-test-20261206T194714Z.jsonl
and diagnostics/fishtales-d1-mqtt-test-20261206T194929Z.jsonl.

## 2026-12-06 19:51–20:05 GMT — D1 three-game MQTT session

Multiple-bonus image from 19:31 upload, USB disconnected, cabinet power.
Initial no-telemetry condition coincided with scope readings near zero
(CH1 0.286 V, CH2 0.040 V), later recovering to 3.295 V and 5.153 V.
User found a loose power connector. Requested cabinet cycle at 19:54:36
GMT, MQTT online at 19:54:59.113. First frame CRC B39BD2FF. One continuous
acquisition through all three games, no serial/RTS resets between games,
no stop report or complete 109800-frame final in this test window.
Game 1 start 19:55:10.892, end 19:58:52.502, frame 28472, MQTT 34,474,490
vs display 34,470,490; one bonus, calculated.
Game 2 start 19:59:25.156, end 20:02:04.307, frame 51888, MQTT and display
16,275,670; one bonus, calculated.
Game 3 start 20:02:32.038, end 20:05:20.965, frame 75896, MQTT and display
25,963,440; direct post-bonus read. No multiple-sequence outcome seen.
Cabinet left on and MQTT subscriber left running for session continuity.
Raw log: diagnostics/fishtales-d1-mqtt-test-20261206T195111Z.jsonl.
Scope records: diagnostics/d1-rigol-rails-20261206T195118Z.json and
diagnostics/d1-rigol-rails-20261206T195228Z.json.
User subsequently said the Game 1 display score may have been misread
or entered incorrectly. The 4,000-point discrepancy is unverified as a
recognizer error; the original manual entry and MQTT value are retained.
Games 2 and 3 remain exact verified matches.

Session closeout reviewed on 8 December. The broker received the final
status at 20:08:57.506 GMT with 102,324 frames processed, zero worker
errors, and RCLK notification timeout. Tasmota reported OFF twice at
20:08:57.896 and 20:08:57.932 after the user's shutdown request. The
timeout was reported around cabinet shutdown, after all three games.
The configured 109,800-frame pass was unverified.
