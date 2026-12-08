> Copied from the original V4c workspace as historical infrastructure documentation.
> Current repository layout/status: ../../../docs/DEVELOPMENT_AUTOMATION_REVIEW.md.
> Prior raw logs and backup archives remain in the original V4c folder; they are not copied here.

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

## 2026-11-17 — Fish Tales normal attract sequence investigation
User authorized one diagnostic flash and up to ten 55-second captures, one explicit
ESP32 reset per capture; stop at two RD phase stops plus two passes, or ten runs.
Fish Tales normal attract mode was reported by the user and left running between
ESP32 resets. No game controls or oscilloscope were operated. Physical wiring and
waveforms were not independently inspected. Logged pin configuration remained
RD=26, RCLK=25, DCLK=33, SDATA=13, local CS jumper 27 -> 32; retained
level-shifted J603/common-ground wiring is assumed from the existing setup.

Worktree: /Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence
Branch: experiment/esp32-attract-sequence-recovery; HEAD 415ef81657a8e3d2a3e776f7c29c53620bba6e26
plus recovered RD trace and attract sequence patches. No firmware edits were made
in this batch. GitHub, commits, branches and stale worktree registration unchanged.
All timestamps below are Europe/London (UTC +00:00).

Nine hardware-free Python tests passed. Diagnostic build passed: RAM 58,484 bytes,
flash 288,061 bytes. Python 3.12.2, PlatformIO Core 6.1.13, espressif32 6.3.2,
Arduino ESP32 2.0.9, Xtensa GCC 8.4.0+2021r2-patch5, esptool 4.5.1.
PIO warned that Core 6.1.13 is older than previously used 6.2.0; it installed
required tool-scons 4.40600.0 and removed 4.41101.0 during build resolution.
No tool/core upgrade was requested. Port freedom was checked with lsof against
both adapter aliases before upload and between captures. Upload helper verified
CP2104 10C4:EA60 serial 02073BE4 and flashed once successfully, with hash verification
and an uploader RTS reset. Each subsequent capture explicitly pulsed RTS/EN once
with DTR/GPIO0 deasserted. Startup is confirmed from each raw log, rather than
inferred from reset behavior. Early boot bytes, including a partial initial boot
banner in run 1, remain unfiltered in the raw logs.

Commands from experiments/esp32-dma-v4c (Python/PIO from
/Library/Frameworks/Python.framework/Versions/3.12/bin on PATH):

```sh
export PLATFORMIO_SETTING_ENABLE_TELEMETRY=no
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_tdisplay_attract_sequence
python3 scripts/upload.py --environment ttgo_tdisplay_attract_sequence --port /dev/cu.usbserial-02073BE4 --confirm-upload
# Repeated once per numbered run, always allowed to complete:
python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --duration 55 --reset
# Each exact raw path below was passed to:
python3 scripts/analyse_log.py RAW_LOG_PATH
```

The local batch driver /private/tmp/pinball_attract_batch.py invoked these exact
capture commands and validated each saved sidecar and dump before proceeding.
Validation used compare_sequences.load_capture: exactly one startup and FINAL,
MOVING mode, matching complete frame/worker counts, matching SEQ BEGIN/END,
a full per-refresh CRC timeline and up to 32 complete pixel payloads whose CRCs
match. Every valid capture ran 55 seconds, returned zero, recorded startup,
and reported port_closed=true; lsof found no holder afterward. No receive bytes
were purged. No capture/dump verification errors occurred.

### Provenance

```json
{
  "src/main.cpp": "87e4a00a7dd9d49d2859b019630e28290d726579b39dd25ebdfd6b3d91e48e34",
  "platformio.ini": "2231ac775bc3bc42f5d4578451dacc407186836c07baea9c9812c36c9dd20ea1",
  "scripts/capture.py": "451be39946cd2eb92b3dc67956f1942cd46599cd4e1341f9039f89bc19159045",
  "scripts/upload.py": "853d4cb539a305df4df76b81772b4f0d30c7a80b04758cf6ece7a8f705c39363",
  "scripts/analyse_log.py": "a95a2e5c8c5ea3ef32176118121b52eaa10a46afbb610dd5bd28ca4a399daded",
  "scripts/compare_sequences.py": "0a982ed31e534edf2331028f85ef21db3d50a78686df550c804a335063b5d70a",
  ".pio/build/ttgo_tdisplay_attract_sequence/firmware.bin": "9b371fbaf9a533bfa772d1d7c6acaff423de6eed2bc7265f57ed6ad6d64f3958",
  ".pio/build/ttgo_tdisplay_attract_sequence/firmware.elf": "0317630930e9e22ede0950aabe7d83703ab8deed81da5ce968cde4089d47db19"
}
```

Full local batch artifacts: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/attract_batch_20261117_164715+0000`. Source diff, untracked diagnostic source snapshots,
manifest, per-run analyser/capture output and exact comparison command are retained there.
The raw logs and sidecars remain local and ignored.

### Run results

Frames are complete processed refreshes out of 4096. Row indices/slots are zero-based
acquisition positions, not a confirmed physical display-row mapping. Last deltas on
passes describe the final accepted row, not a failure.

| Run | Start UTC | Outcome | Frames | maxReopen µs | Failing row / slot | Last RCLK/DCLK/RD |
|---:|---|---|---:|---:|---|---|
| 1 | 2026-11-17T16:47:15.847686+00:00 | PASS | 4096 | 71 | — | 1/128/1 |
| 2 | 2026-11-17T16:48:11.151591+00:00 | RD phase mismatch | 728 | 73 | 23303/7 | 1/128/1 |
| 3 | 2026-11-17T16:49:06.466998+00:00 | PASS | 4096 | 71 | — | 1/128/1 |
| 4 | 2026-11-17T16:50:01.764512+00:00 | PASS | 4096 | 70 | — | 1/128/1 |
| 5 | 2026-11-17T16:50:57.064250+00:00 | PASS | 4096 | 70 | — | 1/128/1 |
| 6 | 2026-11-17T16:51:52.379451+00:00 | PASS | 4096 | 70 | — | 1/128/1 |
| 7 | 2026-11-17T16:52:47.660348+00:00 | PASS | 4096 | 70 | — | 1/128/1 |
| 8 | 2026-11-17T16:53:42.960506+00:00 | PASS | 4096 | 70 | — | 1/128/1 |
| 9 | 2026-11-17T16:54:38.232309+00:00 | PASS | 4096 | 71 | — | 1/128/1 |
| 10 | 2026-11-17T16:55:33.543153+00:00 | RD phase mismatch | 2557 | 70 | 81836/12 | 1/128/1 |

Full evidence paths, SHA-256 values, timing/count/CRC and RD evidence follow.

Run 1:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164715_847642+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164715_847642+0000.json`
- Raw SHA-256: `df4b09c3a4cc6809939472ac20305b0197863205ce57594ebd0b762567afb251`
- Sidecar SHA-256: `6f1307a0dc85a0540d5b5b61ac6f92b542aa658bfb98b85c67e79bbd1baa6b08`
- Capture window: 55.017 s; 91834 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=38 us lastReopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=63 us observedReady=38 us directRead=0 cycles maxDirectRead=24 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=38 us reopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=38 us directRead=0 cycles maxDirectRead=24 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=67D75B8E lastCRC=67D75B8E elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=67D75B8E lastCRC=404FD954 elapsed=33551443 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 2:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164811_151553+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164811_151553+0000.json`
- Raw SHA-256: `f0b287279908f41d0e035fc55884f68b4acea88e3682ddb212460e31dd91e9ca`
- Sidecar SHA-256: `a56c77ec7432c1c03282b26bc92391acfe6696b1ef7d128cd7dc62dda8227325`
- Capture window: 55.016 s; 61390 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: no
V4c FINAL frames=728/4096 processed=728 rows=23303 DCLK=2982784 RDedges=728 elapsed=5965291 us maxArmWait=72 us maxCSHigh=53 us
Handover: lastArm=46 us lastReopen=46 us maxReopen=73 us reopened=1 DCLKwhileHigh=0 deadline=100 us
Timing: callbackSeen=1 callback=43 us maxCallback=65 us observedReady=46 us directRead=15 cycles maxDirectRead=1806 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
STOP: RD phase mismatch
Saved final: frames=728/4096 processed=728 rows=23303 DCLK=2982784 RD=728
Saved handover: arm=46 us reopen=46 us maxReopen=73 us reopened=1 DCLKwhileHigh=0
Saved timing: callbackSeen=1 callback=43 us observed=46 us directRead=15 cycles maxDirectRead=1806 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
RD trace failure: row index=23303, slot=7 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4931 cycles after RCLK ISR timestamp.
RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=6C1AE638 lastCRC=6C1AE638 elapsed=8207 us
Last CRC report: V4c processed=616/4096 staticDiff=0 firstCRC=6C1AE638 lastCRC=5F7CA39A elapsed=5045811 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 3:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164906_466961+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164906_466961+0000.json`
- Raw SHA-256: `9780669659ee4ff16a4ccbc1e7a838885edece3ba94ac49a6348c0b2b202a8c9`
- Sidecar SHA-256: `1b88b8b11bedaf6b6f9f4488b3abe80f43ceb1bb1ed0d016443c1b96faa24b7a`
- Capture window: 55.012 s; 91811 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=38 us lastReopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=63 us observedReady=38 us directRead=0 cycles maxDirectRead=35 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=38 us reopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=38 us directRead=0 cycles maxDirectRead=35 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=B3CD8D41 lastCRC=B3CD8D41 elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=B3CD8D41 lastCRC=C0034C7E elapsed=33551443 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 4:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165001_764480+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165001_764480+0000.json`
- Raw SHA-256: `c0538c739f67c2de330e8bd4cff0b83a3d22140195c5a66418c475baf55bcef2`
- Sidecar SHA-256: `b9616518759c12c8aaea7d1264bbd32632e792f618c975c66fee540ad735e308`
- Capture window: 55.016 s; 91811 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551457 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=39 us lastReopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=62 us observedReady=39 us directRead=0 cycles maxDirectRead=18 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=39 us reopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=39 us directRead=0 cycles maxDirectRead=18 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=17BE4CDC lastCRC=17BE4CDC elapsed=8198 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=17BE4CDC lastCRC=1BFA4EEA elapsed=33551435 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 5:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165057_064214+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165057_064214+0000.json`
- Raw SHA-256: `945e5278e5d9fef70154ae2f6107317ad7831efbe5d9662ad738daac31cd4990`
- Sidecar SHA-256: `5a2d25bc2af3dc971a2b0f57f3c010d572972c83953ca1052770de99dbb78a19`
- Capture window: 55.023 s; 91822 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=39 us lastReopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=62 us observedReady=39 us directRead=0 cycles maxDirectRead=25 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=39 us reopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=39 us directRead=0 cycles maxDirectRead=25 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=3EF7E028 lastCRC=3EF7E028 elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=3EF7E028 lastCRC=BFD0144A elapsed=33551442 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 6:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165152_379415+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165152_379415+0000.json`
- Raw SHA-256: `065322e14fc518712234d719127b5aba4f2c09f1dc14a05d545ac089d44da810`
- Sidecar SHA-256: `2650e201641c7bd2165ff1f7a0d12b3a3c5e5db674cc529d1621aa3e0f958186`
- Capture window: 55.017 s; 91806 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551470 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=38 us lastReopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=62 us observedReady=38 us directRead=0 cycles maxDirectRead=35 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=38 us reopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=38 us directRead=0 cycles maxDirectRead=35 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=F17B957B lastCRC=F17B957B elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=F17B957B lastCRC=BE134293 elapsed=33551442 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 7:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165247_660310+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165247_660310+0000.json`
- Raw SHA-256: `127a51f7f658667bfe6cf3162fb71af524ae72a3b14b7f9b0ebf8fa252f59e8d`
- Sidecar SHA-256: `0c0e2b662ad3eab9c6b5c9e5ffedc71ea49af9dd02b78787d62daa118b6ea5f0`
- Capture window: 55.014 s; 91836 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551464 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=39 us lastReopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=62 us observedReady=39 us directRead=0 cycles maxDirectRead=1812 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=39 us reopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=39 us directRead=0 cycles maxDirectRead=1812 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=23D0FB92 lastCRC=23D0FB92 elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=23D0FB92 lastCRC=6C1AE638 elapsed=33551442 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 8:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165342_960465+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165342_960465+0000.json`
- Raw SHA-256: `93bc6d89ea3b32142207028e316493ee9bbf4dc1e774e91f8e65b09a82a056f9`
- Sidecar SHA-256: `c9977aacf8f4365fbe64ef49db2c70ad58b17bd14e5c7c8b97017beb2bb994a9`
- Capture window: 55.016 s; 91838 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=38 us lastReopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=62 us observedReady=38 us directRead=0 cycles maxDirectRead=1812 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=38 us reopen=0 us maxReopen=70 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=38 us directRead=0 cycles maxDirectRead=1812 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=CD2206DC lastCRC=CD2206DC elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=CD2206DC lastCRC=57FF91FB elapsed=33551443 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 9:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165438_232276+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165438_232276+0000.json`
- Raw SHA-256: `96d7a82be2a2994d83c5ce193ecb912e27c0f3f7d0094d61376d0bed8f19a232`
- Sidecar SHA-256: `1cd4b99d7e7d29d3ce8cc86992cfacedbe0095f2c4733d0e69fbf462f1875dcd`
- Capture window: 55.016 s; 91822 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=39 us lastReopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=63 us observedReady=39 us directRead=0 cycles maxDirectRead=23 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=39 us reopen=0 us maxReopen=71 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=39 us directRead=0 cycles maxDirectRead=23 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=23D0FB92 lastCRC=23D0FB92 elapsed=8206 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=23D0FB92 lastCRC=6824AA8E elapsed=33551442 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

Run 10:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165533_543115+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165533_543115+0000.json`
- Raw SHA-256: `5d71dd7a7d1ba553f062f745cc2878d64001e3fc3773796c5f9826fb8c864576`
- Sidecar SHA-256: `58b948a92d3f6bbf0aa6eba78879bd96d6ab9d5206c77d7288c2600f0a71fbb0`
- Capture window: 55.016 s; 77839 bytes.

```text
Startup captured: yes
Complete 4096-frame passing test: no
V4c FINAL frames=2557/4096 processed=2557 rows=81836 DCLK=10475008 RDedges=2557 elapsed=20948409 us maxArmWait=70 us maxCSHigh=51 us
Handover: lastArm=42 us lastReopen=42 us maxReopen=70 us reopened=1 DCLKwhileHigh=0 deadline=100 us
Timing: callbackSeen=1 callback=39 us maxCallback=63 us observedReady=42 us directRead=15 cycles maxDirectRead=27 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
STOP: RD phase mismatch
Saved final: frames=2557/4096 processed=2557 rows=81836 DCLK=10475008 RD=2557
Saved handover: arm=42 us reopen=42 us maxReopen=70 us reopened=1 DCLKwhileHigh=0
Saved timing: callbackSeen=1 callback=39 us observed=42 us directRead=15 cycles maxDirectRead=27 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
RD trace failure: row index=81836, slot=12 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4799 cycles after RCLK ISR timestamp.
RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=17BE4CDC lastCRC=17BE4CDC elapsed=8205 us
Last CRC report: V4c processed=2459/4096 staticDiff=0 firstCRC=17BE4CDC lastCRC=740A2DDE elapsed=20142328 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
```

### Sequence comparison

Exact argv (all valid logs from this batch):

```json
[
  "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3",
  "scripts/compare_sequences.py",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164715_847642+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164811_151553+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164906_466961+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165001_764480+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165057_064214+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165152_379415+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165247_660310+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165342_960465+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165438_232276+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165533_543115+0000.txt"
]
```

Full comparison output:

```text
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164715_847642+0000.txt: PASS, 4096 refreshes, 1240 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164811_151553+0000.txt: RD phase mismatch, 728 refreshes, 3 content runs
  RD trace failure: row index=23303, slot=7 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4931 cycles after RCLK ISR timestamp.
  RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_164906_466961+0000.txt: PASS, 4096 refreshes, 474 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165001_764480+0000.txt: PASS, 4096 refreshes, 794 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165057_064214+0000.txt: PASS, 4096 refreshes, 1024 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165152_379415+0000.txt: PASS, 4096 refreshes, 691 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165247_660310+0000.txt: PASS, 4096 refreshes, 633 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165342_960465+0000.txt: PASS, 4096 refreshes, 1362 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165438_232276+0000.txt: PASS, 4096 refreshes, 497 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_165533_543115+0000.txt: RD phase mismatch, 2557 refreshes, 518 content runs
  RD trace failure: row index=81836, slot=12 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4799 cycles after RCLK ISR timestamp.
  RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
Before RD phase mismatch in ttgo_serial_20261117_164811_151553+0000.txt
  6C1AE638 x507 -> B2AA7578 x16 -> 5F7CA39A x205
  The last dwell may end early because capture stopped.
  ttgo_serial_20261117_164715_847642+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  same capture: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_164906_466961+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165001_764480+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165057_064214+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165152_379415+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165247_660310+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165342_960465+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165438_232276+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165533_543115+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
Before RD phase mismatch in ttgo_serial_20261117_165533_543115+0000.txt
  5F14E717 x1 -> F637A38E x2 -> 5F14E717 x1
  The last dwell may end early because capture stopped.
  ttgo_serial_20261117_164715_847642+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_164811_151553+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_164906_466961+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165001_764480+0000.txt: 3 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165057_064214+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165152_379415+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165247_660310+0000.txt: 3 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165342_960465+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_165438_232276+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  same capture: 2 match(es) followed by another content change, 0 other terminal match(es).
```

### Interpretation

Measured outcome: ten full 55-second serial captures, eight complete 4096-frame
MOVING COUNTS/RD STREAM PASS results and two RD phase mismatch stops (runs 2 and
10). No row continuity or handover stops. No capture/dump errors. Both stopping
conditions were reached on run 10; no further captures were started.

The last three collapsed CRC content runs differed between the two RD stops:
- Run 2: 6C1AE638 x507 -> B2AA7578 x16 -> 5F7CA39A x205.
- Run 10: 5F14E717 x1 -> F637A38E x2 -> 5F14E717 x1.
There was no matching three-content-run terminal sequence between the RD stops.
Run 2's suffix occurred followed by another content change in passing runs 3, 6,
and 9. In runs 3 and 6 the matching sequence dwells were 608/16/382 refreshes,
followed by B2AA7578; run 2 started partway through its first dwell and stopped
partway through its last dwell. Run 10's suffix occurred followed by another
content change three times in passing run 4, three times in passing run 7, and
twice earlier within run 10 itself. Thus neither three-signature suffix is a
sufficient trigger for an RD stop. This batch provides no evidence that the
same immediate display sequence precedes both RD failures. It does not rule out
a more subtle content/timing association or a common earlier game state.

Both RD failures reported last deltas RCLK/DCLK/RD=1/128/1, with notify=1,
expected RD level/edge=0, and sampled RD level 0->0. Run 2 failed at index 23303,
slot 7, sample end 4931 cycles after the RCLK ISR timestamp; run 10 failed at
index 81836, slot 12, sample end 4799 cycles. These are different acquisition
row positions. The counter observed an RD rising edge without a sampled high
level. This is consistent with an edge/pulse ending before the GPIO sample or
occurring around the counter/level reads; pulse width and electrical source
cannot be determined from these software snapshots. Scope work remains on hold.

maxReopen was 70–73 us across this batch, below the existing 100 us deadline;
RD stops had 73 us and 70 us. workerError=0 and staticDiff=0 in every run, though
staticDiff in MOVING mode does not validate animated pixel correctness. All
passes checked 131072 rows, 16777216 DCLK edges and 4096 RD rising edges. The
added sequence diagnostic may affect scheduling; prior RD-trace-only raw logs
were not recovered, so an empirical before/after timing comparison is unavailable.

Sequence matching here uses CRC32 signatures with adjacent duplicates collapsed,
not named Fish Tales scenes or a verified full-pixel identity across all frames.
Only the last 32 complete pixel refreshes are retained per run. The incomplete
refresh at each failing row has no validated pixel payload. CRC collisions,
grayscale refresh phases, finite windows and partial first/last dwells limit
inference; counts/RD passes are bounded runs, not proof of indefinite capture.

## 2026-11-17 — raw and 80-cycle filtered RD comparison

Worktree: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence`. Branch `experiment/esp32-attract-sequence-recovery`,
base HEAD `415ef81657a8e3d2a3e776f7c29c53620bba6e26` plus the pre-existing uncommitted
RD trace/attract changes and this authorized opt-in diagnostic. The earlier journal
and 17 November attract batch were retained. Before edits, saved all modified and
untracked source/docs and the previous attract firmware in
`/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/rd_filter_preserved_20261117_171117/prechange_files.zip`, plus `prechange_diff.patch` and
`existing_evidence_sha256.json`. All 51 pre-existing evidence files were SHA-256
verified unchanged. No commits, pushes, merges, branch changes or GitHub operations.

User authorized this diagnostic, build, one verified-device flash and up to ten
55-second captures, each with one explicit ESP32 RTS/EN reset. Fish Tales normal
attract mode was reported by the user; it remained running between ESP32 resets.
No game controls, wiring or scope changes. Physical wiring and pulse waveform
were not independently inspected. Retained configuration: level-shifted J603
RD26/RCLK25/DCLK33/SDATA13, common ground and local CS jumper GPIO27 -> GPIO32.
All timestamps are Europe/London, UTC +00:00.

### Implementation and verification

Added `ttgo_tdisplay_rd_filter_compare`, extending the attract-sequence environment;
all existing environments retained. Only this macro-enabled build configures PCNT
unit 3/channel 0 on GPIO26 with rising increments, falling disabled, KEEP/no control
pin, low limit 0 and high limit 30000, matching raw RD unit 2. Source/dependency
inspection found units 0/1/2 only in use; compile-time assertions keep unit 3
independent. The legacy PCNT API has no ownership query: availability is established
by source audit, not a runtime reservation. No counter interrupts were added.

Unit 3 alone enables the 80-cycle filter; startup checks/logs threshold readback,
hardware filter-enable bit, raw unit-2 filter disabled and APB frequency. Saved
startup records confirm cycles=80/readback=80/enabled=1/rawFilterEnabled=0,
APB_Hz=80000000, settleCpuCycles=240 at CPU=240 MHz. Nominal filter interval is
1 us. API/register layout checked against the installed Arduino ESP32 2.0.9
headers and [Espressif PCNT documentation](https://docs.espressif.com/projects/esp-idf/en/v4.4/esp32/api-reference/peripherals/pcnt.html).

Raw RD, GPIO level and the original row/RD STOP conditions remain authoritative.
No filter discrepancy resynchronizes the stream or changes a STOP decision.
`fastReopen` was compared byte-for-byte as source and is unchanged, as are the
100 us deadline and DMA rearm logic. Rebuilding the original attract environment
retained identical executable disassembly and RAM/flash sizes (58484/288061 bytes).
Its complete firmware binary hash changed after rebuild (ELF/debug metadata affects
the embedded image hash), so disassembly equality is the recorded executable check,
not a claim of full binary equality. The original firmware binary/ELF is preserved.

Twelve Python tests passed, including independent counter wrap/offset and bracket
ambiguity tests; `git diff --check` passed. Filter build RAM=64412 bytes,
flash=291037 bytes. Python 3.12.2; PlatformIO Core 6.1.13; espressif32 6.3.2;
Arduino ESP32 2.0.9; Xtensa GCC 8.4.0+2021r2-patch5; esptool 4.5.1. Existing
Core-version notice remains. Telemetry disabled with
`PLATFORMIO_SETTING_ENABLE_TELEMETRY=no`. Python/PIO executables were selected
from `/Library/Frameworks/Python.framework/Versions/3.12/bin` on PATH.

Port freedom checked with lsof on both adapter aliases before upload and each
capture, and after each capture. Upload helper allowlist was extended to the new
environment; it verified CP2104 10C4:EA60 serial 02073BE4. Exactly one flash
completed with hash verification and an uploader RTS reset. The subsequent capture
helper pulses RTS/EN once per run, DTR/GPIO0 deasserted, at 115200 baud. Boot/startup
was confirmed in saved logs; all raw bytes were retained, not receive-buffer purged.

Commands from experiments/esp32-dma-v4c:

```sh
export PLATFORMIO_SETTING_ENABLE_TELEMETRY=no
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_tdisplay_rd_filter_compare
# Compatibility build, not flashed:
sh scripts/build.sh ttgo_tdisplay_attract_sequence
python3 scripts/upload.py --environment ttgo_tdisplay_rd_filter_compare --port /dev/cu.usbserial-02073BE4 --confirm-upload
# Each numbered run:
python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --duration 55 --reset
python3 scripts/analyse_log.py RAW_LOG_PATH
python3 scripts/analyse_filter_log.py RAW_LOG_PATH
```

Capture invocation and complete analyser output are saved per run. The batch
validates filtered diagnostics using the same `analyse()` function as the latter
CLI. Existing `load_capture()` also validates one startup/FINAL, MOVING mode,
complete worker counts, matching SEQ BEGIN/END, all frame CRC records and up to
32 pixel payloads with matching CRC. No future run starts after a validation
error or repeated normal-marker disagreement (two expected markers not counted
as one in both counters, including ambiguous cases).

### Read ordering and ambiguity

Each snapshot retains original RCLK/DCLK -> raw RD -> GPIO ordering, with CPU
ccount timestamps added around raw and GPIO reads. There is no filtered driver
read or settling delay before the original GPIO sample; timestamp instructions
have overhead and may shift timing relative to the earlier diagnostic. The legacy
`sampleEndAfterISR` remains the time through that GPIO read, not through the extra
reads. Then read filtered RD, wait only as needed until at least 80 APB cycles
from rawEnd, read filtered RD again, and finally re-read raw RD. Full ordering and
absolute unsigned-32-bit CPU timestamps are logged at startup and in every
supplemental retained row, alignment anchor and disagreement event.

Each delta is calculated within its own counter using V4c modulo-30000 wrap logic;
absolute raw/filtered count equality is not assumed. A comparison is marked
ambiguous if either current or previous snapshot's raw or filtered bracket moves,
or if row/notification continuity is nonunit. Stable brackets rule out observed
counter movement over these read windows, not all unknown waveforms or pulse
widths. Settled filtered confirmation helps distinguish a pending filter response.
Anchor index=4294967295 is an explicit sentinel; its delta fields are placeholders.

Whole-run summary counts all recorded rows and expected markers, including passing
runs. The first 16 disagreements retain previous/current snapshots even when they
leave the 64-row tail; total/saved counts disclose any event truncation. No per-row
diagnostic printing occurs until capture ends. Existing RD/sequence formats remain
intact with supplemental `RD FILTER` lines. See docs/RD_FILTER_COMPARE.md.

### Batch results

Batch directory: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/rd_filter_batch_20261117_171454+0000`. Source/config/firmware hashes, source snapshots, complete
local diff, upload/build logs, manifest, capture output and analyses are retained
there and ignored. The previous 17 November attract batch is separate and unchanged.

| Run | Start UTC | Outcome | Frames | maxReopen us | Both counters correct at expected markers | All-row disagreements | Ambiguous comparisons |
|---:|---|---|---:|---:|---|---:|---:|
| 1 | 2026-11-17T17:16:08.193866+00:00 | PASS | 4096 | 94 | 4096/4096 | 0 | 0 |
| 2 | 2026-11-17T17:17:03.490657+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 3 | 2026-11-17T17:17:58.795721+00:00 | RD phase mismatch | 2771 | 89 | 2771/2771 | 1 | 0 |
| 4 | 2026-11-17T17:18:54.190002+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 5 | 2026-11-17T17:19:49.515351+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 6 | 2026-11-17T17:20:44.808504+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 7 | 2026-11-17T17:21:40.106752+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 8 | 2026-11-17T17:22:35.387954+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 9 | 2026-11-17T17:23:30.692452+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |
| 10 | 2026-11-17T17:24:25.972145+00:00 | PASS | 4096 | 89 | 4096/4096 | 0 | 0 |

Complete passes=9; comparable raw RD stops=1; halt error=None.

Exact provenance SHA-256 values:

```json
{
  "src/main.cpp": "6fdfc36db5055a54f1a2881d0710342bc3eaf966df818a1db219f3c994b68fcd",
  "platformio.ini": "5c3ab2a1aed191448fb711dcac3c294c59617db82f4bb7ed1e7a61e4bb7895fe",
  "scripts/upload.py": "07582758c8684f077b322733c3febf22213c1acd3413acc5304b9fa84339aa9a",
  "scripts/capture.py": "451be39946cd2eb92b3dc67956f1942cd46599cd4e1341f9039f89bc19159045",
  "scripts/analyse_log.py": "a95a2e5c8c5ea3ef32176118121b52eaa10a46afbb610dd5bd28ca4a399daded",
  "scripts/analyse_filter_log.py": "f9ff5550a59e5cf67c058f4654b904e04aeaaaec98f91dbb4a4678f0aa7810c6",
  "scripts/test_filter_log.py": "a2898270bca600607d679e854101f7ba5e0187185583776f20e4caf42f2da2bc",
  "scripts/compare_sequences.py": "0a982ed31e534edf2331028f85ef21db3d50a78686df550c804a335063b5d70a",
  ".pio/build/ttgo_tdisplay_rd_filter_compare/firmware.bin": "bd9139cc13691799ff7102b6dd74ecd9c508ee9e957fd2da6c90bd1a4849060d",
  ".pio/build/ttgo_tdisplay_rd_filter_compare/firmware.elf": "0e4184e0e220e6ea4cfa1f7f1f9d3bf22e75397c1360f107cfac62b64c0577f4"
}
```

### Filter batch run 1

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171608_193828+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171608_193828+0000.json`

Raw SHA-256: `8ebca3474b71e0200b1e9283bd47fee8fe52a707e51c3947adf6b79c719f570e`

Sidecar SHA-256: `f98880434d580221ca036ee3c5bac49760f452c16148d5958a9394c91f688084`

Capture: 55.013 s, 114646 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551473 us maxArmWait=93 us maxCSHigh=75 us
Handover: lastArm=40 us lastReopen=0 us maxReopen=94 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=78 us observedReady=40 us directRead=0 cycles maxDirectRead=17 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=40 us reopen=0 us maxReopen=94 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=40 us directRead=0 cycles maxDirectRead=17 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=F17B957B lastCRC=F17B957B elapsed=8219 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=F17B957B lastCRC=697A3C94 elapsed=33551443 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189755107 rawEnd=189755176 levelEnd=189755225 filteredStart=189755227 filteredEnd=189755295 settledStart=189755427 settledEnd=189755496 rawAfterEnd=189755565 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 94,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 2

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171703_490625+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171703_490625+0000.json`

Raw SHA-256: `64f9b6ef7d981ff640d171fd38dc6f0f251ffcb11933f85a67f061ea4dcf4bda`

Sidecar SHA-256: `e03b191bf0e91498b541f571d82c8e7287b777906c59e9bb38c8d27ec4e30c3c`

Capture: 55.019 s, 114676 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551472 us maxArmWait=89 us maxCSHigh=69 us
Handover: lastArm=40 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=79 us observedReady=40 us directRead=0 cycles maxDirectRead=29 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=40 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=40 us directRead=0 cycles maxDirectRead=29 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=CD01A2CB lastCRC=CD01A2CB elapsed=8214 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=CD01A2CB lastCRC=5F7CA39A elapsed=33551441 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189261461 rawEnd=189261530 levelEnd=189261579 filteredStart=189261581 filteredEnd=189261649 settledStart=189261781 settledEnd=189261850 rawAfterEnd=189261919 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 3

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171758_795689+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171758_795689+0000.json`

Raw SHA-256: `a707758c2d9e3be9db42a99f138ec1b846d5cddecd64015a0c3be4cea7f424c6`

Sidecar SHA-256: `34ed738946bf1265f6de8c9b7c0f272ecb83d15fc3e40c94a6a36e6eb3afcf3f`

Capture: 55.016 s, 103313 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: no
V4c FINAL frames=2771/4096 processed=2771 rows=88680 DCLK=11351040 RDedges=2771 elapsed=22700324 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=41 us lastReopen=41 us maxReopen=89 us reopened=1 DCLKwhileHigh=0 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=79 us observedReady=41 us directRead=15 cycles maxDirectRead=28 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
STOP: RD phase mismatch
Saved final: frames=2771/4096 processed=2771 rows=88680 DCLK=11351040 RD=2771
Saved handover: arm=41 us reopen=41 us maxReopen=89 us reopened=1 DCLKwhileHigh=0
Saved timing: callbackSeen=1 callback=35 us observed=41 us directRead=15 cycles maxDirectRead=28 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
RD trace failure: row index=88680, slot=8 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4941 cycles after RCLK ISR timestamp.
RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=51F7A1EA lastCRC=51F7A1EA elapsed=8214 us
Last CRC report: V4c processed=2704/4096 staticDiff=0 firstCRC=51F7A1EA lastCRC=8A36DBBC elapsed=22149186 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=190803109 rawEnd=190803178 levelEnd=190803227 filteredStart=190803229 filteredEnd=190803297 settledStart=190803429 settledEnd=190803498 rawAfterEnd=190803567 isrCycles=0
RD FILTER SUMMARY rows=88681 markers=2771 rawMarkerOK=2771 filteredMarkerOK=2771 bothMarkerOK=2771 markerDisagree=0 disagree=1 comparableDisagree=1 ambiguous=0 ambiguousMarkers=0 eventsSaved=1 eventsTotal=1
```

Failing row=88680, slot=8; RCLK/DCLK=1/128, raw/filtered RD deltas=1/0, expected=0, GPIO=0, ambiguity=0.

Previous and failing entries (unmodified trace lines):

```text
RD ROW index=88679 slot=7 expected=0 RCLK=29490 DCLK=21776 RD=2795 level=0 notify=1 isrCycles=1343848084 sampleEndAfterISR=4926 failed=0
RD ROW index=88680 slot=8 expected=0 RCLK=29491 DCLK=21904 RD=2796 level=0 notify=1 isrCycles=1343909521 sampleEndAfterISR=4941 failed=1
RD FILTER ROW index=88679 anchor=0 raw=2795 filtered=2795 rawAfter=2795 filteredAfter=2795 rawDelta=0 filteredDelta=0 expected=0 level=0 ambiguous=0 rawStart=1343852892 rawEnd=1343852961 levelEnd=1343853010 filteredStart=1343853012 filteredEnd=1343853080 settledStart=1343853212 settledEnd=1343853281 rawAfterEnd=1343853350 isrCycles=1343848084
RD FILTER ROW index=88680 anchor=0 raw=2796 filtered=2795 rawAfter=2796 filteredAfter=2795 rawDelta=1 filteredDelta=0 expected=0 level=0 ambiguous=0 rawStart=1343914344 rawEnd=1343914413 levelEnd=1343914462 filteredStart=1343914464 filteredEnd=1343914532 settledStart=1343914664 settledEnd=1343914733 rawAfterEnd=1343914802 isrCycles=1343909521
```

Failing-snapshot timing (unsigned CPU cycle offsets from rawStart; CPU=240 MHz):

- rawStart: 0 cycles (0.0000 us).
- rawEnd: 69 cycles (0.2875 us).
- levelEnd: 118 cycles (0.4917 us).
- filteredStart: 120 cycles (0.5000 us).
- filteredEnd: 188 cycles (0.7833 us).
- settledStart: 320 cycles (1.3333 us).
- settledEnd: 389 cycles (1.6208 us).
- rawAfterEnd: 458 cycles (1.9083 us).

The current and previous raw/filtered brackets were stable.

Full comparison validation result:

```json
{
  "outcome": "RD phase mismatch",
  "frames": 2771,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 88681,
    "markers": 2771,
    "rawMarkerOK": 2771,
    "filteredMarkerOK": 2771,
    "bothMarkerOK": 2771,
    "markerDisagree": 0,
    "disagree": 1,
    "comparableDisagree": 1,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 1,
    "eventsTotal": 1
  },
  "comparable_rd_stop": true,
  "repeated_marker_disagreement": false,
  "failure": {
    "previous_raw": "RD ROW index=88679 slot=7 expected=0 RCLK=29490 DCLK=21776 RD=2795 level=0 notify=1 isrCycles=1343848084 sampleEndAfterISR=4926 failed=0",
    "failing_raw": "RD ROW index=88680 slot=8 expected=0 RCLK=29491 DCLK=21904 RD=2796 level=0 notify=1 isrCycles=1343909521 sampleEndAfterISR=4941 failed=1",
    "previous_filter": {
      "index": 88679,
      "anchor": 0,
      "raw": 2795,
      "filtered": 2795,
      "rawAfter": 2795,
      "filteredAfter": 2795,
      "rawDelta": 0,
      "filteredDelta": 0,
      "expected": 0,
      "level": 0,
      "ambiguous": 0,
      "rawStart": 1343852892,
      "rawEnd": 1343852961,
      "levelEnd": 1343853010,
      "filteredStart": 1343853012,
      "filteredEnd": 1343853080,
      "settledStart": 1343853212,
      "settledEnd": 1343853281,
      "rawAfterEnd": 1343853350,
      "isrCycles": 1343848084
    },
    "failing_filter": {
      "index": 88680,
      "anchor": 0,
      "raw": 2796,
      "filtered": 2795,
      "rawAfter": 2796,
      "filteredAfter": 2795,
      "rawDelta": 1,
      "filteredDelta": 0,
      "expected": 0,
      "level": 0,
      "ambiguous": 0,
      "rawStart": 1343914344,
      "rawEnd": 1343914413,
      "levelEnd": 1343914462,
      "filteredStart": 1343914464,
      "filteredEnd": 1343914532,
      "settledStart": 1343914664,
      "settledEnd": 1343914733,
      "rawAfterEnd": 1343914802,
      "isrCycles": 1343909521
    },
    "row": 88680,
    "slot": 8
  }
}
```

### Filter batch run 4

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171854_189966+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171854_189966+0000.json`

Raw SHA-256: `554ea0a70e3ba72377d4d741bbc8007ae8e97dadd6975a3f7769e8a0ec10554d`

Sidecar SHA-256: `8c89c2ed6c76de4deef356c75a044da9f43956f0b725ed0216b73e918bc5a4a2`

Capture: 55.019 s, 114673 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551471 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=36 us maxCallback=79 us observedReady=41 us directRead=0 cycles maxDirectRead=28 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=36 us observed=41 us directRead=0 cycles maxDirectRead=28 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=5F7CA39A lastCRC=5F7CA39A elapsed=8213 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=5F7CA39A lastCRC=57FF91FB elapsed=33551441 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189815462 rawEnd=189815531 levelEnd=189815580 filteredStart=189815582 filteredEnd=189815650 settledStart=189815782 settledEnd=189815851 rawAfterEnd=189815920 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 5

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171949_515315+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171949_515315+0000.json`

Raw SHA-256: `b28015ea3c9cf66dc9bdc363b01153008b70a82e3a6ab3ffa4d011cf1f6ee22c`

Sidecar SHA-256: `36260ca781152d6abd0a60d96dec5dbb2d45f8dcc8edb0afff403db92bb5c4f5`

Capture: 55.02 s, 114671 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551465 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=42 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=36 us maxCallback=79 us observedReady=42 us directRead=0 cycles maxDirectRead=1812 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=42 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=36 us observed=42 us directRead=0 cycles maxDirectRead=1812 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=AFA1691D lastCRC=AFA1691D elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=AFA1691D lastCRC=A1A57E39 elapsed=33551434 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=190576476 rawEnd=190576545 levelEnd=190576594 filteredStart=190576596 filteredEnd=190576664 settledStart=190576796 settledEnd=190576865 rawAfterEnd=190576934 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 6

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172044_808463+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172044_808463+0000.json`

Raw SHA-256: `ab1de26bb09f35764ed4da6b3e94b86c77deb2a7b1ea41765687b742b325c807`

Sidecar SHA-256: `0e870c95c70e778aaf6e807150b876a7b31cc2b37d61765b3b443aee5b97c303`

Capture: 55.014 s, 114639 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551470 us maxArmWait=88 us maxCSHigh=70 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=78 us observedReady=41 us directRead=0 cycles maxDirectRead=28 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=41 us directRead=0 cycles maxDirectRead=28 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=57FF91FB lastCRC=57FF91FB elapsed=8213 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=57FF91FB lastCRC=EFE70DB4 elapsed=33551440 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189427051 rawEnd=189427120 levelEnd=189427169 filteredStart=189427171 filteredEnd=189427239 settledStart=189427371 settledEnd=189427440 rawAfterEnd=189427509 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 7

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172140_106721+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172140_106721+0000.json`

Raw SHA-256: `cb8e7e5a3b43edb51564fe7df1c930183e1be4252745aac3823b5d3a5e49ba6c`

Sidecar SHA-256: `15b3a79f39ad44f3d728656f3a5cd0c02a7cf46239089605cd83a0b161117f5d`

Capture: 55.02 s, 114676 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551464 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=40 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=79 us observedReady=40 us directRead=0 cycles maxDirectRead=24 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=40 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=40 us directRead=0 cycles maxDirectRead=24 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=67D75B8E lastCRC=67D75B8E elapsed=8207 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=67D75B8E lastCRC=DB030581 elapsed=33551434 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=190286758 rawEnd=190286827 levelEnd=190286876 filteredStart=190286878 filteredEnd=190286946 settledStart=190287078 settledEnd=190287147 rawAfterEnd=190287216 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 8

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172235_387919+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172235_387919+0000.json`

Raw SHA-256: `341b3d0faa1426d63a0205c8b999ef8739fdf4916753148884835b38243f54cf`

Sidecar SHA-256: `8464eab2573584db79959635206230af50ef978c30656abcf5379b8254ea8eca`

Capture: 55.021 s, 114675 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551471 us maxArmWait=89 us maxCSHigh=70 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=79 us observedReady=41 us directRead=0 cycles maxDirectRead=24 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=41 us directRead=0 cycles maxDirectRead=24 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=52321B34 lastCRC=52321B34 elapsed=8214 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=52321B34 lastCRC=5F7CA39A elapsed=33551440 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189908286 rawEnd=189908355 levelEnd=189908404 filteredStart=189908406 filteredEnd=189908474 settledStart=189908606 settledEnd=189908675 rawAfterEnd=189908744 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 9

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172330_692420+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172330_692420+0000.json`

Raw SHA-256: `081d4f41c1bceb148a5a5f649613485f111b9dc58c3cea49d09c29a29c1ed4f0`

Sidecar SHA-256: `fefca1e6b0fbc9fe8994bf17dafa226972f5aa3ddccfb0307732ba2fbc48ec4d`

Capture: 55.018 s, 114652 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551467 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=36 us maxCallback=79 us observedReady=41 us directRead=0 cycles maxDirectRead=32 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=36 us observed=41 us directRead=0 cycles maxDirectRead=32 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=2D1A264A lastCRC=2D1A264A elapsed=8210 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=2D1A264A lastCRC=F2011251 elapsed=33551437 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189088870 rawEnd=189088939 levelEnd=189088988 filteredStart=189088990 filteredEnd=189089058 settledStart=189089190 settledEnd=189089259 rawAfterEnd=189089328 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Filter batch run 10

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172425_972111+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172425_972111+0000.json`

Raw SHA-256: `08b6742fd53e776b015a1d9b3565f3ad696f414bb3ce5d26378df303c86de51b`

Sidecar SHA-256: `c1a61696f4cad5d6ab610c06d848bbe7efa70cf734161ddd4150c42296525930`

Capture: 55.021 s, 114650 bytes; reset_requested=true, startup_captured=true, port_closed=true.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551472 us maxArmWait=88 us maxCSHigh=69 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=36 us maxCallback=79 us observedReady=41 us directRead=0 cycles maxDirectRead=28 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=36 us observed=41 us directRead=0 cycles maxDirectRead=28 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=5F7CA39A lastCRC=5F7CA39A elapsed=8214 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=5F7CA39A lastCRC=17BE4CDC elapsed=33551442 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.

RD FILTER COMPARE enabled: rawUnit=2 filteredUnit=3 pin=26 limit=30000 cycles=80 readback=80 enabled=1 rawFilterEnabled=0 APB_Hz=80000000 settleCpuCycles=240
RD FILTER ANCHOR index=4294967295 anchor=1 raw=24 filtered=24 rawAfter=24 filteredAfter=24 rawDelta=0 filteredDelta=0 expected=0 level=1 ambiguous=0 rawStart=189143224 rawEnd=189143293 levelEnd=189143342 filteredStart=189143344 filteredEnd=189143412 settledStart=189143544 settledEnd=189143613 rawAfterEnd=189143682 isrCycles=0
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full comparison validation result:

```json
{
  "outcome": "PASS",
  "frames": 4096,
  "maxReopen": 89,
  "config": {
    "rawUnit": 2,
    "filteredUnit": 3,
    "pin": 26,
    "limit": 30000,
    "cycles": 80,
    "readback": 80,
    "enabled": 1,
    "rawFilterEnabled": 0,
    "APB_Hz": 80000000,
    "settleCpuCycles": 240
  },
  "summary": {
    "rows": 131072,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "comparable_rd_stop": false,
  "repeated_marker_disagreement": false
}
```

### Sequence comparison (secondary evidence)

Exact argv:

```json
[
  "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3",
  "scripts/compare_sequences.py",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171608_193828+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171703_490625+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171758_795689+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171854_189966+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171949_515315+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172044_808463+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172140_106721+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172235_387919+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172330_692420+0000.txt",
  "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172425_972111+0000.txt"
]
```

```text
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171608_193828+0000.txt: PASS, 4096 refreshes, 824 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171703_490625+0000.txt: PASS, 4096 refreshes, 447 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171758_795689+0000.txt: RD phase mismatch, 2771 refreshes, 617 content runs
  RD trace failure: row index=88680, slot=8 (zero-based), expected RD level/edge=0, sampled level=0, notifications=1, sample end=4941 cycles after RCLK ISR timestamp.
  RD trace deltas RCLK/DCLK/RD=1/128/1; sampled RD level 0->0.
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171854_189966+0000.txt: PASS, 4096 refreshes, 1129 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_171949_515315+0000.txt: PASS, 4096 refreshes, 404 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172044_808463+0000.txt: PASS, 4096 refreshes, 772 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172140_106721+0000.txt: PASS, 4096 refreshes, 1592 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172235_387919+0000.txt: PASS, 4096 refreshes, 440 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172330_692420+0000.txt: PASS, 4096 refreshes, 972 content runs
/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_172425_972111+0000.txt: PASS, 4096 refreshes, 1133 content runs
Before RD phase mismatch in ttgo_serial_20261117_171758_795689+0000.txt
  CD01A2CB x1 -> 52321B34 x12 -> 8A36DBBC x153
  The last dwell may end early because capture stopped.
  ttgo_serial_20261117_171608_193828+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_171703_490625+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  same capture: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_171854_189966+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_171949_515315+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_172044_808463+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_172140_106721+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_172235_387919+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_172330_692420+0000.txt: 1 match(es) followed by another content change, 0 other terminal match(es).
  ttgo_serial_20261117_172425_972111+0000.txt: 0 match(es) followed by another content change, 0 other terminal match(es).
```

### Interpretation and limits

The ten-capture limit was reached: nine full 4096-frame MOVING COUNTS/RD
passes, one comparable raw RD phase stop (run 3), no row continuity or handover
stops. The requested two-stop sample was not obtained; no captures beyond ten
were started. Every capture ran 55 seconds with a single explicit reset,
confirmed startup/readback/FINAL/SEQ END, complete pixel/CRC and filter dumps,
and port closure. No dump failures or repeated normal-marker disagreements.

Across 1268329 sampled rows, both counters counted exactly one edge at all
39635 expected marker positions. Passing runs had no raw/filtered
disagreements anywhere, not just in the retained tail. Exactly one all-row
disagreement was recorded, on run 3's failing row. No ambiguous comparisons
were flagged anywhere; no disagreement events were truncated.

Run 3 stopped after 2771 complete frames at zero-based index 88680, slot 8.
RCLK/DCLK deltas=1/128; raw RD delta=1, filtered RD delta=0, expected edge count=0;
sampled GPIO remained 0->0, notify=1. Previous raw/filtered counts=2795/2795,
failing counts=2796/2795, and both confirmation reads retained those respective
counts. Counter offsets are immaterial: deltas were computed independently.
The GPIO sample ended 4941 CPU cycles (20.5875 us) after the RCLK ISR timestamp.
The raw-to-first-filtered interval was bracketed by timestamps and stable raw
confirmation; the second filtered read ended 320 CPU cycles (1.3333 us) after
the initial raw read ended, still showing no increment. The previous snapshot
was stable too, so this event meets the diagnostic's comparable-read criterion.
The complete previous/failing entries and all timestamps are retained below.

This is evidence that the extra transition counted by raw unit 2 was not counted
by the 80-APB-cycle filtered unit 3, while normal RD markers were preserved.
It supports a short-pulse/transient hypothesis at the ESP32 RD input rather
than treating the extra raw edge as an established new frame marker. An 80-cycle
threshold at the observed 80 MHz APB is nominally 1 us. This is not a direct
pulse-width or voltage measurement, and one event does not establish repeatability,
electrical origin, whether the machine intentionally emits it, or the correct
production framing/filtering policy. Scope work remains on hold. No acquisition
rule, raw counter filter, STOP condition or resynchronization policy was changed.

New maxReopen values=94 us (run 1), 89 us (runs 2–10), versus 70–73 us in the
previous attract batch. The new range is 16–24 us above that earlier range's
endpoints, with a 6 us smallest observed margin to the unchanged 100 us limit.
The run-3 RD stop had maxReopen=89 us and last reopened=1 with zero DCLK edges
while CS high. No handover deadline failure occurred. This is measurable timing
perturbation associated with the added diagnostic reads/timestamps/copies and
code layout, despite unchanged fastReopen source. It should not be treated as
a timing-neutral production modification or a validated firmware fix.

Secondary CRC sequence comparison: run 3's final three content runs were
CD01A2CB x1 -> 52321B34 x12 -> 8A36DBBC x153. Passing runs 2, 6 and 9 each
continued through a matching three-signature sequence. There is only one RD
stop in this batch, so there is no multiple-stop suffix comparison here. CRC
matches are content signatures, not proof of all-frame pixel identity or named
Fish Tales scenes; the incomplete failing refresh has no validated pixel payload.

## 2026-11-17 — filtered validation and explicit recovery tests

User authorized opt-in filtered RD validation without recovery (A), then injected
validation-fault recovery at two row positions (B), with verified-device flashing
and bounded captures. Fish Tales remained in normal attract mode as reported by
the user; no game controls, wiring or oscilloscope were operated. Physical wiring
and electrical waveforms were not independently inspected. Retained level-shifted
J603/common-ground setup and pins: RD26/RCLK25/DCLK33/SDATA13, CS27 -> CS32.

Worktree `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence`, branch `experiment/esp32-attract-sequence-recovery`,
HEAD `415ef81657a8e3d2a3e776f7c29c53620bba6e26` plus existing uncommitted work.
No commits, branch changes, pushes, merges, GitHub changes or stale-worktree pruning.
Before modifications, preserved all modified/untracked files and previous comparison
firmware in `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/filtered_recovery_preserved_20261117_180142/prechange.zip`; saved the full diff and
`evidence_hashes.json`. Verified all 129 prior local evidence files unchanged
and the entire prior engineering-journal byte prefix intact. Existing environments
and their historical raw logs remain separate. Full source/config/binary snapshots
and SHA-256 values are retained in each new test directory's provenance.json.
All timestamps below are Europe/London (UTC +00:00).

### Implementation and validation

A: `ttgo_tdisplay_filtered_validate` uses the existing unit-3 80-APB-cycle filtered
counter for initial alignment and RD edge validation. Raw unit 2 and GPIO level
are observers. A filtered delta must be zero on slots 0–30 and one on slot 31,
with a stable filtered confirmation read. RCLK/DCLK/notifications, SPI ownership,
bit length, worker sequence, final continuity totals and the original 100 us
handover checks remain enforced; any validated mismatch stops A. Raw-only events
are recorded with row/slot/frame and ambiguity. Existing 16-event detail retention
is explicitly bounded; no event details were truncated in these tests.

B: `ttgo_tdisplay_filtered_recovery` injects once at slot 8;
`ttgo_tdisplay_filtered_recovery_slot20` is the same diagnostic compiled for slot 20.
This required three verified uploads in total: one A image, and two configurations
of diagnostic B for the requested two positions. Each fault occurs after 256
validated output refreshes, with the worker caught up, before accepting/publishing
the suspect refresh. The injected condition and genuine RCLK/DCLK/notification or
filtered RD failures enter the same fault/recovery block. Every event is labelled
injected or genuine. No genuine validation failure occurred in B's recorded runs.

Recovery closes CS, returns exactly the current partial descriptor through the
SPI result API (bounded 2 ms), discards its RX bytes, then resets/requeues only
that returned descriptor. It requires a new setup generation and a different
known armed descriptor, then seeks a new filtered RD marker with CS held high.
It never clears running counters and never frees a live DMA buffer or tears down
the SPI host. New sync/open checks still enforce the 100 us quiet-window deadline.
Every subsequent published refresh must pass 32 row checks, 4096-bit length and
ownership validation. Unknown ownership/alignment/deadline state stops safely.
The unchanged fastReopen source was compared directly with the pre-test snapshot.

The matching upstream ESP-IDF v4.4.4 driver was inspected:
https://github.com/espressif/esp-idf/blob/v4.4.4/components/driver/spi_slave.c .
Its ISR returns completed/partial descriptors and prepares the next descriptor,
including its own DMA workaround before post_setup_cb. The inspected source is
saved in each batch directory. Recovery therefore reclaims results and verifies
the next generation rather than resetting/freeing an active host.

The worker rejects suspect capture IDs and any buffer without 32 validated rows.
A complete PUB IDS dump maps every output sequence to its capture ID. Host audits
verify strict order, no suspect publication, no unexplained gaps, complete CRC/
pixel dumps, exactly one injected fault, valid timing arithmetic and output
continuing after recovery with only one startup and no subsequent boot/reset.
A recovery result is explicitly RECOVERY VALIDATED OUTPUT PASS, not an uninterrupted
4096-refresh stream pass. B's FINAL totals are validated output totals; partial
rows and dropped captures remain explicitly disclosed in separate records.

All 16 Python tests passed (including 12 pre-existing tests). New tests reject
suspect IDs, unreclaimed ownership, unexplained gaps and false timing arithmetic;
valid timing cases above 10 ms are accepted without clipping. All three diagnostic
build configurations passed with PLATFORMIO_SETTING_ENABLE_TELEMETRY=no. Final
combined source also rebuilt A successfully; no additional A flash was performed.
The A hardware runs used the exact source snapshot captured before adding B's
conditional loop/worker code. The final shared source retains the same A validation
logic with updated startup wording; per-upload snapshots distinguish revisions.
`git diff --check` passed.

Build sizes: A (as flashed) RAM=64412, flash=291329 bytes. B slot8/slot20 RAM=98244,
flash=293105 bytes. Toolchain: Python 3.12.2, PlatformIO Core 6.1.13,
espressif32 6.3.2, Arduino ESP32 2.0.9 / IDF 4.4.4, Xtensa GCC
8.4.0+2021r2-patch5, esptool 4.5.1. Existing older-Core notice remains informational.
PATH selected /Library/Frameworks/Python.framework/Versions/3.12/bin.

Each upload used scripts/upload.py --environment ENV --port
/dev/cu.usbserial-02073BE4 --confirm-upload. The allowlist includes these opt-in
configurations. Each upload checked CP2104 10C4:EA60 serial 02073BE4, verified flash
hashes and performed its normal uploader reset. lsof found neither serial alias
occupied before uploads/captures or afterward. Every acquisition command was:

```sh
python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --duration 55 --reset
```

Every capture ran the entire 55 seconds, preserved raw bytes and JSON sidecar,
confirmed startup/FINAL/SEQ END and port closure. One explicit helper RTS/EN reset
was requested per acquisition, DTR/GPIO0 deasserted; no ESP32 reset occurs inside
recovery. No bytes were receive-buffer purged. All raw evidence remains local and
ignored. Existing analyse_log.py summaries and new filtered/recovery audits are
saved alongside the manifests. Default sequence-analysis semantics are unchanged;
recovered results require explicit allow_recovery=True and the dedicated audit.

### A — filtering without recovery

| Run | Frames | Result | maxReopen us | Raw-only edges | Filtered markers correct |
|---:|---:|---|---:|---|---|
| 1 | 4096 | PASS | 81 | none | 4096/4096 |
| 2 | 4096 | PASS | 81 | none | 4096/4096 |
| 3 | 4096 | PASS | 81 | row 1416, slot 8, frame 45, ambiguity 0 | 4096/4096 |

A stopped after run 3, meeting the requested early stopping criterion. A natural
raw-only edge at row 1416 (zero-based), slot 8, candidate frame 45 (one-based)
was observed with raw/filtered deltas=1/0 and ambiguity=0. That same capture
completed all 4096 validated refreshes without recovery or another reset.
It checked 131072 rows, 16777216 DCLK edges and 4096 filtered markers;
workerError=0, staticDiff=0. A single event supports this bounded case, not
indefinite robustness or arbitrary short-pulse rejection.

A run 1:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180314_587536+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180314_587536+0000.json`
- Raw SHA-256: `dc49f6573c3499991cf809e68b16f890aa44a2440e1aae49f5b6064cfac788c5`
- Sidecar SHA-256: `3df96fae1459c8df404bd344ccffaebd59cffd53618f894f83b7f0c9955c70db`
- Window: 55.017 s; 114782 bytes; startup/reset/closure confirmed.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551477 us maxArmWait=81 us maxCSHigh=61 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=71 us observedReady=41 us directRead=0 cycles maxDirectRead=1813 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=41 us directRead=0 cycles maxDirectRead=1813 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=FD33234F lastCRC=FD33234F elapsed=8211 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=FD33234F lastCRC=4507F25E elapsed=33551451 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

A run 2:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180409_908988+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180409_908988+0000.json`
- Raw SHA-256: `ee4779dcde58a83fdf7ad86c6c09f4ab8764d9acd3662bad8174f6caf1db32bf`
- Sidecar SHA-256: `6ebc585354e35b827b6a758f7aafde7c4a04e83880465d426dc8ff815a44838b`
- Window: 55.014 s; 114791 bytes; startup/reset/closure confirmed.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551476 us maxArmWait=80 us maxCSHigh=61 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=71 us observedReady=41 us directRead=0 cycles maxDirectRead=1807 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=41 us reopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=41 us directRead=0 cycles maxDirectRead=1807 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=F17B957B lastCRC=F17B957B elapsed=8210 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=F17B957B lastCRC=00338E39 elapsed=33551450 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

A run 3:

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180505_203189+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180505_203189+0000.json`
- Raw SHA-256: `d13487d8bf625a0ea57078ce8fd16db856e8a95f76a15c0cce8edadae14a45b3`
- Sidecar SHA-256: `7fc4ca08a1b4d01ecbf60d05659b94965e5b939a575b7ea54bbf6d156878fc35`
- Window: 55.013 s; 115509 bytes; startup/reset/closure confirmed.

```text
Startup captured: yes
Complete 4096-frame passing test: yes
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551469 us maxArmWait=80 us maxCSHigh=61 us
Handover: lastArm=40 us lastReopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=71 us observedReady=40 us directRead=0 cycles maxDirectRead=17 cycles
Last deltas: RCLK=1 DCLK=128 RD=1 | staticDiff=0 workerError=0
RESULT: MOVING COUNTS/RD STREAM PASS - all 4096 buffer transactions checked
Saved final: frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RD=4096
Saved handover: arm=40 us reopen=0 us maxReopen=81 us reopened=0 DCLKwhileHigh=-1
Saved timing: callbackSeen=1 callback=35 us observed=40 us directRead=0 cycles maxDirectRead=17 cycles
Saved deltas: RCLK=1 DCLK=128 RD=1 staticDiff=0 workerError=0
First CRC report: V4c processed=1/4096 staticDiff=0 firstCRC=52321B34 lastCRC=52321B34 elapsed=8205 us
Last CRC report: V4c processed=4096/4096 staticDiff=0 firstCRC=52321B34 lastCRC=5F7CA39A elapsed=33551443 us
Last CRC report may precede the final frame; MOVING CRC changes are expected.
RD FILTER SUMMARY rows=131072 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=1 comparableDisagree=1 ambiguous=0 ambiguousMarkers=0 eventsSaved=1 eventsTotal=1
RD FILTER EVENT_PREV index=1415 anchor=0 raw=68 filtered=68 rawAfter=68 filteredAfter=68 rawDelta=0 filteredDelta=0 expected=0 level=0 ambiguous=0 rawStart=280171289 rawEnd=280171358 levelEnd=280171407 filteredStart=280171409 filteredEnd=280171477 settledStart=280171609 settledEnd=280171678 rawAfterEnd=280171747 isrCycles=280166619
RD FILTER EVENT index=1416 anchor=0 raw=69 filtered=68 rawAfter=69 filteredAfter=68 rawDelta=1 filteredDelta=0 expected=0 level=0 ambiguous=0 rawStart=280232708 rawEnd=280232777 levelEnd=280232826 filteredStart=280232828 filteredEnd=280232896 settledStart=280233028 settledEnd=280233097 rawAfterEnd=280233166 isrCycles=280228053
RD RAW_ONLY row=1416 slot=8 frame=45 rawDelta=1 filteredDelta=0 ambiguous=0
```

### B — controlled injected-failure recovery

All times below are measured, not capped at 10 ms. Capture endpoints are the
software timestamp immediately after CS closes at the end of a complete good
refresh. Validated timestamps are after descriptor/length checks. Worker
publication timestamps are immediately before releasing CRC/pixel history and
processed count; timestamp/fence overhead is not a physical output-pin measurement.
Gaps compare the last good refresh before the fault with the first good one after it.

| Fault slot | Fault to good capture end ms | Fault to validated ms | Capture gap ms | Fault to publication ms | Publication gap ms | maxReopen us |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 14.108 | 14.117 | 16.406 | 14.266 | 16.411 | 76 |
| 20 | 11.042 | 11.052 | 16.411 | 11.195 | 16.406 | 76 |

Both injected failures occurred in capture 257 after 256 good refreshes. Capture
257 is absent from every published output ID. The next complete good capture,
258, is output sequence 257. Output continues through capture 4097/output sequence
4096, yielding 3840 complete validated outputs after the discard. There are no
other missing, duplicated or reordered capture IDs. Neither run reset/rebooted
after its initial capture reset. All 4096 expected filtered markers validated.
No actual signal-loss/filtered-RD mismatch recovery was observed: the injected
failure tests the same code path and partial-DMA termination, not every possible
electrical or driver fault.

B8: raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180940_669658+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180940_669658+0000.json`

Raw SHA-256 `9329fa22835e5f206de250de305531ec63fbb6200698319bfa14fd66aa163913`

Sidecar SHA-256 `41f2915a35cc9f4fdddd059862d0aeb3a240f50cd8de39f2b313ba2e4a284fc9`

Capture window 55.013 s, 136449 bytes.

The driver reclaimed the suspect descriptor in 63 us; dropped length=1152 bits. New generation=258, max safe-alignment opening=53 us.

```text
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33559653 us maxArmWait=75 us maxCSHigh=57 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=76 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=35 us maxCallback=66 us observedReady=41 us directRead=0 cycles maxDirectRead=1805 cycles
RECOVERY TOTALS validatedRefreshes=4096 discarded=1 maxAlignmentOpen=53 deadline=100 countersNeverCleared=1
RECOVERY EVENT id=0 injected=1 cause=INJECTED validation failure candidate=257 frame=257 slot=8 rawDelta=0 filteredDelta=0 RCLKdelta=1 DCLKdelta=128 level=0 reclaimed=1 droppedBits=1152 aligned=1 generation=258
RECOVERY TIMING id=0 detectedUs=2904102 reclaimedUs=2904165 syncUs=2910000 lastGoodEndUs=2901804 firstGoodSequence=257 firstGoodCandidate=258 firstGoodEndUs=2918210 firstGoodValidatedUs=2918219 firstGoodPublishedUs=2918368 lastGoodPublishedUs=2901957 detectionToGoodUs=14108 goodGapUs=16406 detectionToPublishUs=14266 publicationGapUs=16411
RECOVERY ANCHOR id=0 RCLK=8994 DCLK=8288 rawRD=280 filteredRD=280 level=1
RESULT: RECOVERY VALIDATED OUTPUT PASS - discontinuities explicitly discarded and logged
RD FILTER SUMMARY rows=131081 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full host audit:

```json
{
  "log": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180940_669658+0000.txt",
  "sidecar": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_180940_669658+0000.json",
  "metadata": {
    "port": "/dev/cu.usbserial-02073BE4",
    "baud": 115200,
    "duration_seconds": 55.0,
    "reset_requested": true,
    "started": "2026-11-17T18:09:40.669692+00:00",
    "elapsed_seconds": 55.013,
    "bytes": 136449,
    "port_closed": true,
    "startup_captured": true,
    "boot_banner_captured": true
  },
  "sha256": "9329fa22835e5f206de250de305531ec63fbb6200698319bfa14fd66aa163913",
  "sidecar_sha256": "41f2915a35cc9f4fdddd059862d0aeb3a240f50cd8de39f2b313ba2e4a284fc9",
  "outcome": "RECOVERED_PASS",
  "frames": 4096,
  "events": [
    {
      "id": 0,
      "injected": 1,
      "candidate": 257,
      "frame": 257,
      "slot": 8,
      "rawDelta": 0,
      "filteredDelta": 0,
      "RCLKdelta": 1,
      "DCLKdelta": 128,
      "level": 0,
      "reclaimed": 1,
      "droppedBits": 1152,
      "aligned": 1,
      "generation": 258
    }
  ],
  "timings": [
    {
      "id": 0,
      "detectedUs": 2904102,
      "reclaimedUs": 2904165,
      "syncUs": 2910000,
      "lastGoodEndUs": 2901804,
      "firstGoodSequence": 257,
      "firstGoodCandidate": 258,
      "firstGoodEndUs": 2918210,
      "firstGoodValidatedUs": 2918219,
      "firstGoodPublishedUs": 2918368,
      "lastGoodPublishedUs": 2901957,
      "detectionToGoodUs": 14108,
      "goodGapUs": 16406,
      "detectionToPublishUs": 14266,
      "publicationGapUs": 16411
    }
  ],
  "maxReopen": 76,
  "maxAlignmentOpen": 53,
  "summary": {
    "rows": 131081,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "suspect_published": false,
  "continued_without_reset": true,
  "publication_ids_count": 4096,
  "last_candidate": 4097
}
```

B20: raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_181232_866418+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_181232_866418+0000.json`

Raw SHA-256 `1a66fad78aa4b7604406a81b2cc3baa15c239c42a1f4b275c8d3e1b1b04fce00`

Sidecar SHA-256 `403ae978e95ecbdc2247b49329b80e294d73d42c8e394845fc8fe6d0dad4eedf`

Capture window 55.015 s, 136437 bytes.

The driver reclaimed the suspect descriptor in 67 us; dropped length=2688 bits. New generation=258, max safe-alignment opening=53 us.

```text
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33559653 us maxArmWait=75 us maxCSHigh=57 us
Handover: lastArm=42 us lastReopen=0 us maxReopen=76 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
Timing: callbackSeen=1 callback=36 us maxCallback=66 us observedReady=42 us directRead=0 cycles maxDirectRead=22 cycles
RECOVERY TOTALS validatedRefreshes=4096 discarded=1 maxAlignmentOpen=53 deadline=100 countersNeverCleared=1
RECOVERY EVENT id=0 injected=1 cause=INJECTED validation failure candidate=257 frame=257 slot=20 rawDelta=0 filteredDelta=0 RCLKdelta=1 DCLKdelta=128 level=0 reclaimed=1 droppedBits=2688 aligned=1 generation=258
RECOVERY TIMING id=0 detectedUs=2903659 reclaimedUs=2903726 syncUs=2906486 lastGoodEndUs=2898290 firstGoodSequence=257 firstGoodCandidate=258 firstGoodEndUs=2914701 firstGoodValidatedUs=2914711 firstGoodPublishedUs=2914854 lastGoodPublishedUs=2898448 detectionToGoodUs=11042 goodGapUs=16411 detectionToPublishUs=11195 publicationGapUs=16406
RECOVERY ANCHOR id=0 RCLK=8980 DCLK=6496 rawRD=280 filteredRD=280 level=1
RESULT: RECOVERY VALIDATED OUTPUT PASS - discontinuities explicitly discarded and logged
RD FILTER SUMMARY rows=131093 markers=4096 rawMarkerOK=4096 filteredMarkerOK=4096 bothMarkerOK=4096 markerDisagree=0 disagree=0 comparableDisagree=0 ambiguous=0 ambiguousMarkers=0 eventsSaved=0 eventsTotal=0
```

Full host audit:

```json
{
  "log": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_181232_866418+0000.txt",
  "sidecar": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_181232_866418+0000.json",
  "metadata": {
    "port": "/dev/cu.usbserial-02073BE4",
    "baud": 115200,
    "duration_seconds": 55.0,
    "reset_requested": true,
    "started": "2026-11-17T18:12:32.866452+00:00",
    "elapsed_seconds": 55.015,
    "bytes": 136437,
    "port_closed": true,
    "startup_captured": true,
    "boot_banner_captured": true
  },
  "sha256": "1a66fad78aa4b7604406a81b2cc3baa15c239c42a1f4b275c8d3e1b1b04fce00",
  "sidecar_sha256": "403ae978e95ecbdc2247b49329b80e294d73d42c8e394845fc8fe6d0dad4eedf",
  "outcome": "RECOVERED_PASS",
  "frames": 4096,
  "events": [
    {
      "id": 0,
      "injected": 1,
      "candidate": 257,
      "frame": 257,
      "slot": 20,
      "rawDelta": 0,
      "filteredDelta": 0,
      "RCLKdelta": 1,
      "DCLKdelta": 128,
      "level": 0,
      "reclaimed": 1,
      "droppedBits": 2688,
      "aligned": 1,
      "generation": 258
    }
  ],
  "timings": [
    {
      "id": 0,
      "detectedUs": 2903659,
      "reclaimedUs": 2903726,
      "syncUs": 2906486,
      "lastGoodEndUs": 2898290,
      "firstGoodSequence": 257,
      "firstGoodCandidate": 258,
      "firstGoodEndUs": 2914701,
      "firstGoodValidatedUs": 2914711,
      "firstGoodPublishedUs": 2914854,
      "lastGoodPublishedUs": 2898448,
      "detectionToGoodUs": 11042,
      "goodGapUs": 16411,
      "detectionToPublishUs": 11195,
      "publicationGapUs": 16406
    }
  ],
  "maxReopen": 76,
  "maxAlignmentOpen": 53,
  "summary": {
    "rows": 131093,
    "markers": 4096,
    "rawMarkerOK": 4096,
    "filteredMarkerOK": 4096,
    "bothMarkerOK": 4096,
    "markerDisagree": 0,
    "disagree": 0,
    "comparableDisagree": 0,
    "ambiguous": 0,
    "ambiguousMarkers": 0,
    "eventsSaved": 0,
    "eventsTotal": 0
  },
  "suspect_published": false,
  "continued_without_reset": true,
  "publication_ids_count": 4096,
  "last_candidate": 4097
}
```

### Handover and interpretation

Worst observed normal handover was 81 us (A runs 1–3), versus the unchanged
100 us deadline: 19 us observed margin. Both B runs had maxReopen=76 us and
max safe alignment opening=53 us. These are software timings, not scope-derived
latencies. No deadline or continuity check was relaxed. Recovery deliberately
pauses acquisition and drops the suspect refresh; its >10 ms output gaps are
reported separately and are not disguised as 100 us handovers. The recovered
output is not an uninterrupted-stream baseline.

Filtering handled the observed raw-only edge without interruption in A. Recovery
safely excluded one injected suspect refresh at each tested position and resumed
complete validated publication without an ESP32 reset. Publication latencies were
14.266 ms and 11.195 ms, and publication gaps 16.411 ms and 16.406 ms: all exceed
10 ms. No faster-recovery claim is supported. Scope remains on hold; electrical
pulse width/source, animated pixel correctness and indefinite uptime are untested.

### Exact local evidence directories and source/configuration hashes

A: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/filtered_test_A_20261117_180231+0000`

Per-upload SHA-256 provenance:

```json
{
  "src/main.cpp": "34cfab12fecf38264b707525789c4549f924fbe9915e772c285031b747ae1a9d",
  "platformio.ini": "35b4f997966e7a6b6ebd46d165b6fe5667bf723bc2020424f0875582db4a20e6",
  "scripts/upload.py": "cc3ea020e015a1015877e7f4393e637448f730798c31f6ec10a7a092960b47ba",
  ".pio/build/ttgo_tdisplay_filtered_validate/firmware.bin": "47ed57c3e16f920aa04eae5b300d820b975a44360187b98cf453067ad9d2038b",
  ".pio/build/ttgo_tdisplay_filtered_validate/firmware.elf": "d80a9a0dc1a75e909885aed0835d6e9216c4995dc51937c4e8f6cf0c2ab480dd"
}
```
B8: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/filtered_test_B8_20261117_180855+0000`

Per-upload SHA-256 provenance:

```json
{
  "src/main.cpp": "a26cdef5791d7d4c3088c3da90197fa62a9c596a505be49a08cfa1a3e7e04a44",
  "platformio.ini": "35b4f997966e7a6b6ebd46d165b6fe5667bf723bc2020424f0875582db4a20e6",
  "scripts/upload.py": "cc3ea020e015a1015877e7f4393e637448f730798c31f6ec10a7a092960b47ba",
  "src/recovery_state.h": "020cc9c8adc602de55d19c2101ada6f8933255a1bb59ea050325201383b21bc3",
  "src/recovery_loop.h": "47265a1912621cbc3914bca7535be64f4919bcda0ac6ecc2b721ae4316d86f62",
  ".pio/build/ttgo_tdisplay_filtered_recovery/firmware.bin": "f6a24781ff57d89dd77607ef4a551b439d513ca8a8302addbd716994e80741d0",
  ".pio/build/ttgo_tdisplay_filtered_recovery/firmware.elf": "56a6bcb2d07dc7bb2b18bf553660dbd00b0c670c4f14298bcc9b3253cba1ca51"
}
```
B20: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/filtered_test_B20_20261117_181133+0000`

Per-upload SHA-256 provenance:

```json
{
  "src/main.cpp": "a26cdef5791d7d4c3088c3da90197fa62a9c596a505be49a08cfa1a3e7e04a44",
  "platformio.ini": "35b4f997966e7a6b6ebd46d165b6fe5667bf723bc2020424f0875582db4a20e6",
  "scripts/upload.py": "cc3ea020e015a1015877e7f4393e637448f730798c31f6ec10a7a092960b47ba",
  "src/recovery_state.h": "020cc9c8adc602de55d19c2101ada6f8933255a1bb59ea050325201383b21bc3",
  "src/recovery_loop.h": "47265a1912621cbc3914bca7535be64f4919bcda0ac6ecc2b721ae4316d86f62",
  ".pio/build/ttgo_tdisplay_filtered_recovery_slot20/firmware.bin": "72743d566464aaec1231487d72f035f3e8f49f0ea98f8514e058624f205da95d",
  ".pio/build/ttgo_tdisplay_filtered_recovery_slot20/firmware.elf": "9606230b8ed823f96d4d6165c58acb3ec561e0a047f66229ec25094426389991"
}
```

Documentation: docs/FILTERED_VALIDATION_RECOVERY.md. All build/upload output, complete raw dumps, manifests and host validation outputs remain local.

## 2026-11-17 — ST7789 DMD replica, grayscale CRCs and recovery hold

User authorized the new ttgo_tdisplay_dmd_replica variant, verified-device
flashing, local captures, and its opt-in existing fault-injection test. Worktree:
`/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence`, branch `experiment/esp32-attract-sequence-recovery`, HEAD
`415ef81657a8e3d2a3e776f7c29c53620bba6e26` plus existing local work.
No commits, branch changes, pushes, merges, GitHub changes or scope operations.
Fish Tales stayed in normal attract mode as reported by the user. Physical wiring
was not changed: level-shifted J603/common ground, RD26/RCLK25/DCLK33/SDATA13,
local CS27 -> CS32. All times are Europe/London (UTC +00:00).

Before changes, saved current modified/untracked files and previous recovery ELF/bin
in `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/replica_preserved_20261117_183619/prechange.zip`, plus full diff and evidence_hashes.json.
Verified all 208 prior evidence files unchanged and the old journal's
complete byte prefix intact. Existing diagnostic environments and full raw batches
were preserved. V1.1 source/config from commit 4b23094 were saved there as references.

### Implementation and bus verification

Added ttgo_tdisplay_dmd_replica and ttgo_tdisplay_dmd_replica_fault_test, extending
the hardware-tested filtered-RD/recovery code. Normal mode disables deliberate
injection; the test enables one labelled slot-8 validation failure after 256 good
refreshes, through the same ownership-reclamation/alignment path. The original
fastReopen source and 100 us deadline were compared and are unchanged. All row,
filtered-RD, DCLK, SPI ownership/length and worker checks remain active.

Reused V1.1 ST7789 setup: TFT MOSI19, SCLK18, CS5, DC16, RST23, BL4, 40 MHz,
135x240 panel, rotation 1, swapBytes=true. MISO explicitly disabled (-1).
RGB565 palette 0000/52AA/AD55/FFFF. Image is 128x32 at (56,51), scale 1x1,
centred with square pixels. The shade strip and status text are outside the ROI.

Capture stays on IDF SPI2_HOST (host enum 1). Installed TFT_eSPI 2.5.43 source
selects SPIClass(VSPI), Arduino port 3, physical SPI3; alternative HSPI/FSPI
selection is rejected and SPI_PORT==VSPI==3 is asserted. Saved runtime startup
logs confirm captureHost=1 SPI2, TFT SPI_PORT=3 VSPI/SPI3, TFT_DMA=0. The LCD uses
CPU pushImage, never initDMA. Relevant installed library source is retained in
TFT_source under each evidence directory; no capture DMA channel is reassigned.

The validated-buffer worker (core 0 priority 3) copies each completed binary
refresh into a bounded 12-slot pool before returning the original DMA buffer.
A lower-priority decoder sums three consecutive binary refreshes into 4096
row-major MSB-first uint8 intensities 0..3, following the V1.1 reference. It hashes
exactly those 4096 unscaled bytes with CRC32/IEEE before RGB565 conversion or text.
A 64-record nonblocking serial queue receives every complete image including
repeated CRCs; a separate newest-image LCD queue has capacity one. Decoder,
UART task and renderer run on core 0; none of their CRC/conversion/TFT/serial
operations occurs in the acquisition task or fastReopen path. Renderer skips,
serial queue losses and validated-binary slot drops have separate counters.
There is no allocation during acquisition/decoding/rendering; fixed work memory
is allocated and checked only at startup.

A gap increments the acquisition epoch immediately. The decoder owner clears its
partial group when the next validated epoch/candidate discontinuity arrives;
no partial group spans the gap. Stale queued old-epoch LCD images are skipped.
The last complete LCD image is held until three fresh complete validated refreshes
form a new image. Already completed pre-gap CRC records remain legitimate. An
in-flight valid LCD transfer may finish; hold measurements use completed draw
boundaries, not an asserted physical latch or optical brightness timing.

Errors counts validation faults once, Recoveries successful realignments, and
Filtered RD stable positive raw-minus-filtered edge deltas. Raw-only observations
and renderer/serial drops do not become capture Errors. The test increments Errors
once for its simulated fault and records injected=1, so genuine Errors=Errors-injected.
LCD status writes all three counters, separate drop counts and latest grayscale CRC.
Saved LCD STATUS values confirm what the software wrote, not an optical readback.

### Build and tests

All 17 Python tests passed, including all 16 existing tests. New tests compile
and run the actual portable C++ decoder with clang++, assert all four intensities
and distinct RGB565 shades, verify a brightness change changes CRC, compare CRC32
with Python zlib, and verify a gap clears a two-refresh partial while retaining
the last complete image. Host audits independently reconstruct the last ten
complete grayscale images per run from raw binary pixel payloads and verify
both CRCs and histograms. They check every numbered record/group boundary against
all 4096 published candidate IDs, complete raw/sequence dumps and hold arithmetic.
Legacy sequence-loader defaults remain unchanged; replica results require explicit
allow_replica=True. git diff --check passed.

Telemetry was disabled with PLATFORMIO_SETTING_ENABLE_TELEMETRY=no. Both builds
passed: normal RAM 116684 bytes / flash 320225 bytes; test RAM 116684 / flash
320477. Python 3.12.2, PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino ESP32
2.0.9 / IDF 4.4.4, Xtensa GCC 8.4.0+2021r2-patch5, TFT_eSPI 2.5.43, SPI 2.0.0.
PIO's existing older-Core notice and TFT_eSPI's unused-touch warning remain.
No touch hardware/functionality is used.

The first link exceeded the ESP32 static DRAM region by 8512 bytes; it was not
flashed. Its full log is preserved in the prechange directory. Fixed decoder and
RGB work buffers were moved to checked internal 8-bit heap allocations at startup,
allowing the build to fit without unbounded buffering or allocation in capture.

Three verified uploads: normal, fault-test, then the same normal image restored.
Each used scripts/upload.py --environment ENV --port /dev/cu.usbserial-02073BE4
--confirm-upload. The helper verified CP2104 10C4:EA60 serial 02073BE4 and flash
hashes; normal uploader resets are separate from the explicit capture resets.
The upload helper allowlist includes both opt-in environments. lsof verified both
serial aliases free before each upload/capture and after capture. Each raw capture
used the unchanged helper for 55 seconds with --reset, at 115200 baud; startup,
FINAL, full sequence dump, REPLICA END and closed-port metadata were verified.
No bytes were receive-buffer purged. No reset occurred within recovery.

These remain bounded 4096-refresh diagnostic runs (~33.55 s), followed by dumps
and idle while holding the final image. The board is finally restored to normal
replica mode, injection disabled; the last capture has completed and its image
is static by design. No indefinite-runtime claim is made.

### Hardware results

| Run | Validated refreshes | Gray images / CRC records | CRC lost | Binary drops | LCD drops | Errors / Recoveries / Filtered RD | maxReopen us |
|---|---:|---|---:|---:|---:|---|---:|
| normal | 4096 | 1365 / 1365 | 0 | 0 | 0 | 0 / 0 / 0 | 85 |
| fault | 4096 | 1365 / 1365 | 0 | 0 | 0 | 1 / 1 / 0 | 89 |
| restored | 4096 | 1365 / 1365 | 0 | 0 | 0 | 0 / 0 / 0 | 85 |

All 4095 complete grayscale images across the three runs had a received numbered,
timestamped CRC record, including repeated signatures. All were rendered in these
runs; the bounded architecture still decouples CRC coverage from optional redraw
skips. All incomplete groups emitted no image CRC. Each normal run ended with one
uncompleted binary refresh in its partial group; the fault-test cleared one partial
at the gap and ended with no remaining partial. No event/detail truncation or lost
CRC records were observed. All expected filtered RD markers agreed in these runs.

Worst handover=89 us versus the unchanged 100 us deadline (11 us observed margin).
The normal/restored runs had 85 us. These software timings are above the earlier
no-LCD recovery runs' 76 us but within the original limit; no deadline was relaxed.

### Grayscale grouping evidence and visual status

V1.1's three-equal-refresh sum is supported by captured Fish Tales periodicity.
In the first normal run, lag-1/2/3 changed-bit totals were 1286681/1388365/328554
with nearly equal sample counts; lag 3 was substantially more repeatable. In its
last nine refreshes, two distinct binary patterns repeated exactly every three
refreshes. All three grouping offsets produced CRC 7CD7A50D and histogram
OFF/L1/L2/FULL=2930/106/50/1010. Thus the static tail contains genuine distinct
intermediate levels, and three-refresh reconstruction is stable for all cyclic
phase offsets in that sampled static content. Phase comparison is saved in
phase_check.json. Transition groups can differ between offsets as content changes.

The user reported: "the brightness looks good. the image is currently static".
Explained that the held static image is expected after the bounded test completes.
This is positive brightness feedback for the displayed image, not a confirmed
comparison of every dim/bright attract scene. Absolute logical grayscale phase
through scene transitions, any dynamic flicker/ghosting, and independent physical
row/orientation matching were not confirmed by the user. They remain UNVERIFIED;
the LCD startup phase label deliberately remains unverified. No claim of universally
correct animated shades or a game-provided absolute grayscale phase marker is made.

### Fault injection: grayscale hold and resumed CRC stream

One labelled software validation failure was injected at capture 257, slot 8,
after 256 complete good refreshes. RCLK/DCLK deltas remained 1/128 and raw/filtered
RD deltas 0/0: this is deliberate validation injection, not a claimed electrical
edge. The suspect 1152-bit transaction was reclaimed and discarded; capture ID 257
is absent from all published IDs. Capture 258 became validated binary sequence 257;
output continued through capture 4097/sequence 4096 without an ESP32 reset.

Before the gap, complete grayscale image 85 ended at candidate 255; valid candidate
256 was only a partial next group. That partial was discarded. Image 86 used fresh
consecutive candidates 258,259,260 in epoch 1; it did not mix candidate 256 or the
suspect 257. The host audit verified this against publication IDs and every GRAY
record. Errors=1, Recoveries=1, injected=1, genuine faults=0, FilteredRD=0 were both
recorded and written by the LCD status task. No renderer or serial losses occurred.

Measured hold (software draw boundaries):

- Held image 85, CRC ED6224C7; first resumed image 86.
- Last completed old draw -> first new draw start: **38.881 ms**.
- Last completed old draw -> first new draw complete: **40.700 ms**.
- Fault detection -> first new grayscale draw start: **33.009 ms**.
- Fault detection -> first good binary refresh end: 14.089 ms;
  binary publication: 14.249 ms.
- Binary last-good -> first-good capture gap: 16.384 ms;
  binary publication gap: 16.379 ms.

Waiting for a new complete three-refresh group is reflected in the longer grayscale
hold; no <=10 ms claim is supported. The hold was verified by image IDs/CRCs and
render instrumentation, not with a scope or independent video measurement.

### Full local evidence and source provenance


normal: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/replica_normal_20261117_184258+0000`

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184435_703484+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184435_703484+0000.json`
- Raw SHA-256: `7d68a666cda8aa99bf243193b24d9c5c54dbad4239aa589aa989e574397b0ec3`
- Sidecar SHA-256: `711946da96a25953c238ddf82066d5f4140b192f84c7ef709c6bdb14e6e64581`
- Window: 55.019 s, 255394 bytes; startup and closure confirmed.

Key authoritative raw lines:

```text
DMD REPLICA enabled: captureHost=1 SPI2; TFT SPI_PORT=3 VSPI/SPI3; ST7789 240x135 rotation=1; origin=56,51 scale=1,1; TFT_DMA=0
GRAY CONFIG group=3 equal-refresh-sum intensity=0..3 row-major-MSB-first crc=CRC32_IEEE_4096_bytes phase=UNVERIFIED; queues binary=12 crc=64 lcd=1
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551450 us maxArmWait=84 us maxCSHigh=65 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=85 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
RESULT: REPLICA VALIDATED OUTPUT PASS - grayscale groups require consecutive validated refreshes
REPLICA SUMMARY grayBuilt=1365 crcEmitted=1365 crcLost=0 binaryDrops=0 rendererDrops=0 rendered=1365 Errors=0 Recoveries=0 FilteredRD=0 injected=0 partialDiscarded=0 partialRemaining=1 allFourImages=394 maxStableRun=115
LCD STATUS Errors=0 Recoveries=0 FilteredRD=0 image=1365 imageCRC=7CD7A50D latestCRC=7CD7A50D
GRAY PERIOD lag=1 samples=4095 changedBits=1286681
GRAY PERIOD lag=2 samples=4094 changedBits=1388365
GRAY PERIOD lag=3 samples=4093 changedBits=328554
GRAY PERIOD lag=6 samples=4090 changedBits=656756
```

Read-only host audit:

```json
{
  "log": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184435_703484+0000.txt",
  "sidecar": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184435_703484+0000.json",
  "metadata": {
    "port": "/dev/cu.usbserial-02073BE4",
    "baud": 115200,
    "duration_seconds": 55.0,
    "reset_requested": true,
    "started": "2026-11-17T18:44:35.703522+00:00",
    "elapsed_seconds": 55.019,
    "bytes": 255394,
    "port_closed": true,
    "startup_captured": true,
    "boot_banner_captured": true
  },
  "sha256": "7d68a666cda8aa99bf243193b24d9c5c54dbad4239aa589aa989e574397b0ec3",
  "sidecar_sha256": "711946da96a25953c238ddf82066d5f4140b192f84c7ef709c6bdb14e6e64581",
  "outcome": "REPLICA_PASS",
  "frames": 4096,
  "maxReopen": 85,
  "summary": {
    "grayBuilt": 1365,
    "crcEmitted": 1365,
    "crcLost": 0,
    "binaryDrops": 0,
    "rendererDrops": 0,
    "rendered": 1365,
    "Errors": 0,
    "Recoveries": 0,
    "FilteredRD": 0,
    "injected": 0,
    "partialDiscarded": 0,
    "partialRemaining": 1,
    "allFourImages": 394,
    "maxStableRun": 115
  },
  "crcCoverageComplete": true,
  "rawTailGrayImagesVerified": 10,
  "lcdStatus": {
    "Errors": 0,
    "Recoveries": 0,
    "FilteredRD": 0,
    "image": 1365,
    "imageCRC": 2094507277,
    "latestCRC": 2094507277
  },
  "holds": [],
  "recoveryEvents": [],
  "recoveryTimings": [],
  "periodicity": [
    {
      "lag": 1,
      "samples": 4095,
      "changedBits": 1286681
    },
    {
      "lag": 2,
      "samples": 4094,
      "changedBits": 1388365
    },
    {
      "lag": 3,
      "samples": 4093,
      "changedBits": 328554
    },
    {
      "lag": 6,
      "samples": 4090,
      "changedBits": 656756
    }
  ],
  "grouping": "three consecutive equal refresh sum; physical phase/brightness needs visual confirmation"
}
```

Per-upload source/config/firmware SHA-256 provenance:

```json
{
  "src/main.cpp": "169b2b776a45794a5df4dea4b21ce586626616e4193bf8eda2127378fec89d51",
  "platformio.ini": "6f7dcdd05160c728f00d737de4bcb64960736b1e6fa41c7bd24b2d39e36f124a",
  "scripts/upload.py": "4903890ffacf35f33121dd389761a2792298af4ba1433394f559418f465656d3",
  "src/grey_decoder.h": "5520cbdb146afb25a88d0f41c28af42210864bb3bd7b48a83abe7ad462c21fc9",
  "src/recovery_state.h": "020cc9c8adc602de55d19c2101ada6f8933255a1bb59ea050325201383b21bc3",
  "src/recovery_loop.h": "668f3eeb930872b7bf92c235065a6d9f8653775fa304bb4308e6ef386a1bff84",
  "src/replica_pipeline.h": "2fb556c9d6f760cadd7664a97e334b5e5064226bc4e3d41f010ba13fa8c02c06",
  ".pio/build/ttgo_tdisplay_dmd_replica/firmware.bin": "ba54ff13d4ea402191ba80f538aa1a3b170305a96d906d99d70548627af12005",
  ".pio/build/ttgo_tdisplay_dmd_replica/firmware.elf": "87f6039d51a1c5a0cb9d57d5f52d1c925d75a35ca75acb3e3d5416cc06434822"
}
```

fault: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/replica_fault_20261117_184650+0000`

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184751_211786+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184751_211786+0000.json`
- Raw SHA-256: `2eef150269b5a46147ff367d74391f761ab0ed5100db85be25c3de804249b977`
- Sidecar SHA-256: `8e28f4a37bf24bffb86feb33be6fbbbdbbfd79dc16d5598b495c76e4e8ce3bfd`
- Window: 55.018 s, 255380 bytes; startup and closure confirmed.

Key authoritative raw lines:

```text
DMD REPLICA enabled: captureHost=1 SPI2; TFT SPI_PORT=3 VSPI/SPI3; ST7789 240x135 rotation=1; origin=56,51 scale=1,1; TFT_DMA=0
GRAY CONFIG group=3 equal-refresh-sum intensity=0..3 row-major-MSB-first crc=CRC32_IEEE_4096_bytes phase=UNVERIFIED; queues binary=12 crc=64 lcd=1
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33559636 us maxArmWait=88 us maxCSHigh=70 us
Handover: lastArm=42 us lastReopen=0 us maxReopen=89 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
RECOVERY EVENT id=0 injected=1 cause=INJECTED validation failure candidate=257 frame=257 slot=8 rawDelta=0 filteredDelta=0 RCLKdelta=1 DCLKdelta=128 level=0 reclaimed=1 droppedBits=1152 aligned=1 generation=258
RECOVERY TIMING id=0 detectedUs=3502710 reclaimedUs=3502805 syncUs=3508616 lastGoodEndUs=3500415 firstGoodSequence=257 firstGoodCandidate=258 firstGoodEndUs=3516799 firstGoodValidatedUs=3516809 firstGoodPublishedUs=3516959 lastGoodPublishedUs=3500580 detectionToGoodUs=14089 goodGapUs=16384 detectionToPublishUs=14249 publicationGapUs=16379
RESULT: REPLICA VALIDATED OUTPUT PASS - grayscale groups require consecutive validated refreshes
REPLICA SUMMARY grayBuilt=1365 crcEmitted=1365 crcLost=0 binaryDrops=0 rendererDrops=0 rendered=1365 Errors=1 Recoveries=1 FilteredRD=0 injected=1 partialDiscarded=1 partialRemaining=0 allFourImages=367 maxStableRun=139
LCD STATUS Errors=1 Recoveries=1 FilteredRD=0 image=1365 imageCRC=7CA02063 latestCRC=7CA02063
GRAY HOLD id=0 detectedUs=3502710 heldN=85 heldCRC=ED6224C7 lastCompleteUs=3496838 firstNewN=86 drawStartUs=3535719 drawEndUs=3537538 holdToStartUs=38881 holdToCompleteUs=40700 detectionToDrawUs=33009
GRAY PERIOD lag=1 samples=4094 changedBits=353287
GRAY PERIOD lag=2 samples=4092 changedBits=439026
GRAY PERIOD lag=3 samples=4090 changedBits=265933
GRAY PERIOD lag=6 samples=4084 changedBits=531228
```

Read-only host audit:

```json
{
  "log": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184751_211786+0000.txt",
  "sidecar": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_184751_211786+0000.json",
  "metadata": {
    "port": "/dev/cu.usbserial-02073BE4",
    "baud": 115200,
    "duration_seconds": 55.0,
    "reset_requested": true,
    "started": "2026-11-17T18:47:51.211830+00:00",
    "elapsed_seconds": 55.018,
    "bytes": 255380,
    "port_closed": true,
    "startup_captured": true,
    "boot_banner_captured": true
  },
  "sha256": "2eef150269b5a46147ff367d74391f761ab0ed5100db85be25c3de804249b977",
  "sidecar_sha256": "8e28f4a37bf24bffb86feb33be6fbbbdbbfd79dc16d5598b495c76e4e8ce3bfd",
  "outcome": "REPLICA_PASS",
  "frames": 4096,
  "maxReopen": 89,
  "summary": {
    "grayBuilt": 1365,
    "crcEmitted": 1365,
    "crcLost": 0,
    "binaryDrops": 0,
    "rendererDrops": 0,
    "rendered": 1365,
    "Errors": 1,
    "Recoveries": 1,
    "FilteredRD": 0,
    "injected": 1,
    "partialDiscarded": 1,
    "partialRemaining": 0,
    "allFourImages": 367,
    "maxStableRun": 139
  },
  "crcCoverageComplete": true,
  "rawTailGrayImagesVerified": 10,
  "lcdStatus": {
    "Errors": 1,
    "Recoveries": 1,
    "FilteredRD": 0,
    "image": 1365,
    "imageCRC": 2090868835,
    "latestCRC": 2090868835
  },
  "holds": [
    {
      "id": 0,
      "detectedUs": 3502710,
      "heldN": 85,
      "heldCRC": 3982632135,
      "lastCompleteUs": 3496838,
      "firstNewN": 86,
      "drawStartUs": 3535719,
      "drawEndUs": 3537538,
      "holdToStartUs": 38881,
      "holdToCompleteUs": 40700,
      "detectionToDrawUs": 33009
    }
  ],
  "recoveryEvents": [
    {
      "id": 0,
      "injected": 1,
      "candidate": 257,
      "frame": 257,
      "slot": 8,
      "rawDelta": 0,
      "filteredDelta": 0,
      "RCLKdelta": 1,
      "DCLKdelta": 128,
      "level": 0,
      "reclaimed": 1,
      "droppedBits": 1152,
      "aligned": 1,
      "generation": 258
    }
  ],
  "recoveryTimings": [
    {
      "id": 0,
      "detectedUs": 3502710,
      "reclaimedUs": 3502805,
      "syncUs": 3508616,
      "lastGoodEndUs": 3500415,
      "firstGoodSequence": 257,
      "firstGoodCandidate": 258,
      "firstGoodEndUs": 3516799,
      "firstGoodValidatedUs": 3516809,
      "firstGoodPublishedUs": 3516959,
      "lastGoodPublishedUs": 3500580,
      "detectionToGoodUs": 14089,
      "goodGapUs": 16384,
      "detectionToPublishUs": 14249,
      "publicationGapUs": 16379
    }
  ],
  "periodicity": [
    {
      "lag": 1,
      "samples": 4094,
      "changedBits": 353287
    },
    {
      "lag": 2,
      "samples": 4092,
      "changedBits": 439026
    },
    {
      "lag": 3,
      "samples": 4090,
      "changedBits": 265933
    },
    {
      "lag": 6,
      "samples": 4084,
      "changedBits": 531228
    }
  ],
  "grouping": "three consecutive equal refresh sum; physical phase/brightness needs visual confirmation"
}
```

Per-upload source/config/firmware SHA-256 provenance:

```json
{
  "src/main.cpp": "169b2b776a45794a5df4dea4b21ce586626616e4193bf8eda2127378fec89d51",
  "platformio.ini": "6f7dcdd05160c728f00d737de4bcb64960736b1e6fa41c7bd24b2d39e36f124a",
  "scripts/upload.py": "4903890ffacf35f33121dd389761a2792298af4ba1433394f559418f465656d3",
  "src/grey_decoder.h": "5520cbdb146afb25a88d0f41c28af42210864bb3bd7b48a83abe7ad462c21fc9",
  "src/recovery_state.h": "020cc9c8adc602de55d19c2101ada6f8933255a1bb59ea050325201383b21bc3",
  "src/recovery_loop.h": "668f3eeb930872b7bf92c235065a6d9f8653775fa304bb4308e6ef386a1bff84",
  "src/replica_pipeline.h": "2fb556c9d6f760cadd7664a97e334b5e5064226bc4e3d41f010ba13fa8c02c06",
  ".pio/build/ttgo_tdisplay_dmd_replica_fault_test/firmware.bin": "1c06d26cde4b3a2286ef7ea2526c2a60f3f68295b84ddb499a3dd4126746ab81",
  ".pio/build/ttgo_tdisplay_dmd_replica_fault_test/firmware.elf": "94ee024e6004980c99a8696afd7585938baa85725143e68da2731ac62bb191a6"
}
```

restored: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/replica_restored_20261117_184956+0000`

- Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_185116_202747+0000.txt`
- Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_185116_202747+0000.json`
- Raw SHA-256: `e8d31ccac36287dccb4a11f500cc36b9858d71b2eea2d8784eeaca458da74434`
- Sidecar SHA-256: `8cb1d55b71857c7683f3b854dce44b6daba7e0e20c8e94de3a6964f68ba388f4`
- Window: 55.023 s, 255051 bytes; startup and closure confirmed.

Key authoritative raw lines:

```text
DMD REPLICA enabled: captureHost=1 SPI2; TFT SPI_PORT=3 VSPI/SPI3; ST7789 240x135 rotation=1; origin=56,51 scale=1,1; TFT_DMA=0
GRAY CONFIG group=3 equal-refresh-sum intensity=0..3 row-major-MSB-first crc=CRC32_IEEE_4096_bytes phase=UNVERIFIED; queues binary=12 crc=64 lcd=1
V4c FINAL frames=4096/4096 processed=4096 rows=131072 DCLK=16777216 RDedges=4096 elapsed=33551441 us maxArmWait=84 us maxCSHigh=65 us
Handover: lastArm=41 us lastReopen=0 us maxReopen=85 us reopened=0 DCLKwhileHigh=-1 deadline=100 us
RESULT: REPLICA VALIDATED OUTPUT PASS - grayscale groups require consecutive validated refreshes
REPLICA SUMMARY grayBuilt=1365 crcEmitted=1365 crcLost=0 binaryDrops=0 rendererDrops=0 rendered=1365 Errors=0 Recoveries=0 FilteredRD=0 injected=0 partialDiscarded=0 partialRemaining=1 allFourImages=262 maxStableRun=92
LCD STATUS Errors=0 Recoveries=0 FilteredRD=0 image=1365 imageCRC=898DED5E latestCRC=898DED5E
GRAY PERIOD lag=1 samples=4095 changedBits=1429235
GRAY PERIOD lag=2 samples=4094 changedBits=1502576
GRAY PERIOD lag=3 samples=4093 changedBits=238633
GRAY PERIOD lag=6 samples=4090 changedBits=476790
```

Read-only host audit:

```json
{
  "log": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_185116_202747+0000.txt",
  "sidecar": "/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/ttgo_serial_20261117_185116_202747+0000.json",
  "metadata": {
    "port": "/dev/cu.usbserial-02073BE4",
    "baud": 115200,
    "duration_seconds": 55.0,
    "reset_requested": true,
    "started": "2026-11-17T18:51:16.202780+00:00",
    "elapsed_seconds": 55.023,
    "bytes": 255051,
    "port_closed": true,
    "startup_captured": true,
    "boot_banner_captured": true
  },
  "sha256": "e8d31ccac36287dccb4a11f500cc36b9858d71b2eea2d8784eeaca458da74434",
  "sidecar_sha256": "8cb1d55b71857c7683f3b854dce44b6daba7e0e20c8e94de3a6964f68ba388f4",
  "outcome": "REPLICA_PASS",
  "frames": 4096,
  "maxReopen": 85,
  "summary": {
    "grayBuilt": 1365,
    "crcEmitted": 1365,
    "crcLost": 0,
    "binaryDrops": 0,
    "rendererDrops": 0,
    "rendered": 1365,
    "Errors": 0,
    "Recoveries": 0,
    "FilteredRD": 0,
    "injected": 0,
    "partialDiscarded": 0,
    "partialRemaining": 1,
    "allFourImages": 262,
    "maxStableRun": 92
  },
  "crcCoverageComplete": true,
  "rawTailGrayImagesVerified": 10,
  "lcdStatus": {
    "Errors": 0,
    "Recoveries": 0,
    "FilteredRD": 0,
    "image": 1365,
    "imageCRC": 2307779934,
    "latestCRC": 2307779934
  },
  "holds": [],
  "recoveryEvents": [],
  "recoveryTimings": [],
  "periodicity": [
    {
      "lag": 1,
      "samples": 4095,
      "changedBits": 1429235
    },
    {
      "lag": 2,
      "samples": 4094,
      "changedBits": 1502576
    },
    {
      "lag": 3,
      "samples": 4093,
      "changedBits": 238633
    },
    {
      "lag": 6,
      "samples": 4090,
      "changedBits": 476790
    }
  ],
  "grouping": "three consecutive equal refresh sum; physical phase/brightness needs visual confirmation"
}
```

Per-upload source/config/firmware SHA-256 provenance:

```json
{
  "src/main.cpp": "169b2b776a45794a5df4dea4b21ce586626616e4193bf8eda2127378fec89d51",
  "platformio.ini": "6f7dcdd05160c728f00d737de4bcb64960736b1e6fa41c7bd24b2d39e36f124a",
  "scripts/upload.py": "4903890ffacf35f33121dd389761a2792298af4ba1433394f559418f465656d3",
  "src/grey_decoder.h": "5520cbdb146afb25a88d0f41c28af42210864bb3bd7b48a83abe7ad462c21fc9",
  "src/recovery_state.h": "020cc9c8adc602de55d19c2101ada6f8933255a1bb59ea050325201383b21bc3",
  "src/recovery_loop.h": "668f3eeb930872b7bf92c235065a6d9f8653775fa304bb4308e6ef386a1bff84",
  "src/replica_pipeline.h": "2fb556c9d6f760cadd7664a97e334b5e5064226bc4e3d41f010ba13fa8c02c06",
  ".pio/build/ttgo_tdisplay_dmd_replica/firmware.bin": "ba54ff13d4ea402191ba80f538aa1a3b170305a96d906d99d70548627af12005",
  ".pio/build/ttgo_tdisplay_dmd_replica/firmware.elf": "87f6039d51a1c5a0cb9d57d5f52d1c925d75a35ca75acb3e3d5416cc06434822"
}
```

Documentation and implementation: docs/DMD_REPLICA.md, src/grey_decoder.h and src/replica_pipeline.h. Raw logs and sidecars remain local and ignored; existing journals/evidence preserved.

## 2026-11-23 Freezy export on Fish Tales (GMT)

Source/configuration before the change are in
`diagnostics/freezy_20261123/baseline.tar` with `baseline.sha256`. The two
flashed builds have manifests `run-921600.sha256` and `run.sha256` in the
same directory, with binaries and upload logs. PlatformIO Core 6.1.13,
espressif32 6.3.2, Arduino, esptool 4.5.1, Python 3.12.2 and pySerial 3.5.
USB adapter 10C4:EA60 serial 02073BE4. Firmware reported GPIO26 RD, GPIO25
RCLK, GPIO33 DCLK, GPIO13 SDATA and local CS jumper GPIO27 to GPIO32.
Physical wiring was inferred from the existing setup. Spot checks of
exported images show the Fish Tales logo, free-play messages and credits.

For each approved flash:

```sh
python3 scripts/upload.py --environment ttgo_tdisplay_dmd_replica_freezy --port /dev/cu.usbserial-02073BE4 --confirm-upload
```

The uploader reset via RTS. Each acquisition below requested an explicit
RTS reset with a 55-second serial capture. Raw files and JSON sidecars are
under `diagnostics/freezy_20261123/`, with checksums in `capture.sha256`.

| Raw log suffix | Capture command arguments to `python3 scripts/capture.py` | Measured result |
| --- | --- | --- |
| `115708_861933+0000.txt` | `--port /dev/cu.usbserial-02073BE4 --baud 921600 --duration 55 --reset` | 4096/4096 binary refreshes, 33,551,387 µs, max arm 85 µs, max CS high 66 µs. Corrupt serial packets and no usable export summary. |
| `115820_957714+0000.txt` | `--port /dev/cu.SLAB_USBtoUART --baud 921600 --duration 55 --reset` | 4096/4096 binary refreshes, 33,551,383 µs, max arm 85 µs, max CS high 66 µs. Corrupt serial packets and no usable export summary. |
| `115952_190944+0000.txt` | `--port /dev/cu.usbserial-02073BE4 --baud 460800 --duration 55 --reset` | 4096/4096 binary refreshes, 33,551,399 µs, max arm 83 µs, max CS high 64 µs. Corrupt serial packets before the host timeout fix. |
| `120046_723335+0000.txt` | `--port /dev/cu.usbserial-02073BE4 --baud 460800 --duration 55 --reset` | Exclusive-open lock refused while the earlier capture was closing. Zero bytes and no reset pulse. |
| `120056_769865+0000.txt` | `--port /dev/cu.usbserial-02073BE4 --baud 460800 --duration 55 --reset` | Fixed host read timeout. Startup captured, 1,535,194 raw bytes, port closed. |

The final run processed 4096/4096 binary refreshes in 33,551,398 µs and
reported REPLICA VALIDATED OUTPUT PASS. RCLK rows 131,072, DCLK edges
16,777,216 and RD edges 4096. Max arm 83 µs, max CS high 64 µs, max reopen
84 µs, max callback 70 µs. The decoder built and rendered 1365 complete
images with one binary refresh left in an incomplete group. Zero capture
errors, recoveries, input drops or renderer drops. The export queue dropped
58 images and reported zero UART send errors. All 1307 received images
matched the per-frame CRC, including final image ED6224C7. The early runs
used a serial read loop that reassigned the timeout. Inspection of pySerial
showed that the reassignment can briefly set the fallback serial speed on
macOS. Holding the timeout fixed produced intact transport at 460800.

`fish-tales-attract.txt` contains the first 18 seconds of the usable run,
bounded by sampled frame times. The 706 frames span 17.988 seconds with
27 one-frame export-queue gaps of about 49.15 ms. The recorded acquisition
times retain those gaps. The file was reread for format verification and
compared byte-for-byte with a second export from the preserved raw log.
The full gap list is in `export-report.txt`. Windows playback was unavailable
on this workstation.

## 2026-11-23 manual flash check (GMT)

At 12:54 the user reported a manual compile and flash. Attached with
`python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --baud 115200 --duration 16`.
No explicit reset was requested. A boot banner and V4c startup were observed
during the attach window. The build hash of the running firmware is unknown.
The finite 4096-refresh startup and per-second CRC reports identify the
baseline path. There were no WebSocket startup or status records.

Raw log `diagnostics/ttgo_serial_20261123_125424_701333+0000.txt`,
SHA-256 `f753185dceb8f97f34fb368dcfa278c181f995bb62b3902b383e38e8c0a32038`.
Last observed progress was 1721/4096 at 14,097,167 µs with staticDiff=0,
first CRC 67D75B8E and last CRC 57FF91FB. The port closed before a final
result. The running pattern and physical wiring were not independently verified.

Built `ttgo_tdisplay_dmd_replica_ws` with the saved local settings using
`sh scripts/build.sh ttgo_tdisplay_dmd_replica_ws`. Firmware SHA-256
`15408629127078c220a736eed0d503cee5d63e32dec16adfba2c9cb738e9d5c7`.

### Approved live Loki test

PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino esp32dev, TFT_eSPI
2.5.43, esptool 4.5.1. Used the WebSocket firmware hash above and
the non-secret source hashes in `diagnostics/ws_20261123/source.sha256`.
Wiring was inferred from the existing setup. Game mode was not independently
verified during this run.

```sh
python3 scripts/upload.py --environment ttgo_tdisplay_dmd_replica_ws --port /dev/cu.usbserial-02073BE4 --confirm-upload
python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --baud 115200 --duration 35 --reset
```

Upload verified flash contents and reset via RTS. Capture pulsed RTS,
recorded boot and application startup, and closed the port after 35.015 s.
Raw log `diagnostics/ttgo_serial_20261123_125637_486432+0000.txt` and
its JSON sidecar were preserved. Log SHA-256
`b804a108c4eb3d7aebe11a4d3a1c983b4103843310a702a91a4aa7b7dd6264f8`.

Wi-Fi joined Loki. At ws://192.0.2.1:8765/dmd the client reported
three attempts, two transport connection failures and zero connections
or frames sent. Two outbound frames were counted as offline drops.
The continuous capture independently stopped after seven validated
refreshes on the 100 µs handover/clock validation check at 1,511,506 µs.
Largest recorded reopen 71 µs and alignment 61 µs. Both complete
grayscale frames had CRC 51169014. Decoder input drops were zero and
renderer drops were one. The log gives no cause for the capture fault
beyond the validation check, and does not establish a link to Wi-Fi.

### 13:18 crash report follow-up (GMT)

Attached to the existing WebSocket build with
`python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --baud 115200 --duration 25`.
No explicit reset requested. The log began with a power-on reset banner and
application startup. Port closed after 25.015 s. The raw log and sidecar are
`diagnostics/ttgo_serial_20261123_131845_401768+0000.{txt,json}`.
Raw SHA-256 `cfdd424d339a0148031ce650bd389995f257c941561c3615ecac082b6516e8ac`.
Firmware configuration and hashes are those of the preceding live test.

Capture repeated the 100 µs handover/clock validation stop at 1,512,506 µs,
after 7 validated refreshes (max recorded reopen 71 µs, max alignment 62 µs).
Two grayscale frames both had CRC 24EC0FD7. One renderer drop and zero
decoder input drops. The console continued running, with no panic,
watchdog report, or second boot in this 25-second window. Loki and the
receiver were connected and dimensions had been sent (`wifi=1 ready=1`,
one connection). Two frames were completed and counted as offline drops
before the socket was ready. Zero frames were sent. The collapsed fatal
message leaves SPI readiness, dot clocks and the exact deadline failure
undistinguished. Game mode and physical wiring were not independently verified.

### 13:27 silent-input watchdog comparison (GMT)

User confirmed Fish Tales off and approved two uploads while TTGO USB power
remained connected. J603 stayed in the existing setup, without an independent
measurement of its idle levels. PlatformIO Core 6.1.13, espressif32 6.3.2,
Arduino esp32dev, esptool 4.5.1. No firmware edits. The SDK configuration has
the Core 1 interrupt watchdog enabled at 300 ms. Capture's 100 µs handover
check remains enabled. The two configurations are
`ttgo_tdisplay_dmd_replica_ws` and `ttgo_tdisplay_dmd_replica_continuous`.

Private archive `diagnostics/ws_20261123/fingerprint_8b1b55f9f23b0050/`
contains the exact ELF and app image, source and build hashes, upload logs,
and complete `addr2line.txt`. ELF SHA-256
`8b1b55f9f23b0050ed4cea669a61a614cbfacdc7f39010e5f326cac817938ed3`.
The packed app descriptor has the same SHA-256. The command used PlatformIO's
`xtensa-esp32-elf-addr2line -a -f -C -i -p -e firmware.elf` with the seven
reported addresses. EPC1 0x400e6b8f resolves to `uart_hal_write_txfifo`.
0x400814e6 and 0x40081542 resolve to `gpio_ll_get_intr_status_high` in
`gpio_intr_service`. 0x400814a3 resolves to `gpio_intr_service` entry.
Core 0 resolves to `cpu_ll_waiti` via `esp_pm_impl_waiti`,
`esp_vApplicationIdleHook`, and `prvIdleTask`.

Marker 20 prints and flushes UART. The task then raises priority, stores its
handle and installs the rising-edge interrupt for RCLK GPIO25 before marker
22 prints and flushes UART. The handler records the cycle count, notifies the
acquisition task and can request a yield. There is no application critical
section between markers. After marker 22 the inactive path yields 5 ms per
poll, samples PCNT, and briefly holds contMux to mark silence. RCLK is a plain
input and its ISR is armed before the code checks for clock activity. The
shared GPIO interrupt PCs identify neither a triggering pin nor the cause.

Each capture used
`python3 scripts/capture.py --port /dev/cu.usbserial-02073BE4 --baud 115200 --duration 25 --reset`
and saved its raw log and JSON sidecar in `diagnostics/`. No frames were
captured in any window and no live DMD test was run.

- A, original WebSocket image. `ttgo_serial_20261123_132730_647947+0000.txt`,
  SHA-256 `6fdb613b6bf2529f39913a78b4a98cdd53612dc5e9eecf2be6fb85234edc0a77`.
  11 reset banners, six explicit Core 1 watchdog panics with matching
  fingerprints, nine marker 20 lines, zero marker 22 lines. Early WAITING
  telemetry recurred across boots and did not demonstrate stable startup.
- B, WebSocket disabled. First upload via
  `python3 scripts/upload.py --environment ttgo_tdisplay_dmd_replica_continuous --port /dev/cu.usbserial-02073BE4 --confirm-upload`
  failed before writing (boot mode 0x13). User entered ROM download mode
  without unplugging USB. Verified the USB identity and identical partition
  tables, then used PlatformIO's esptool with
  `--chip esp32 --port /dev/cu.usbserial-02073BE4 --baud 115200 --before no_reset --after hard_reset write_flash -z 0x10000 diagnostics/ws_20261123/fingerprint_8b1b55f9f23b0050/b-off-firmware.bin`.
  `ttgo_serial_20261123_132930_962680+0000.txt`,
  SHA-256 `816b0194e67166d5622a8235328156599b744edcb3516f19bf7ea049d5d1013b`.
  One boot, marker 22 at 1439 ms and 23 WAITING reports through 23.667 s
  uptime, with zero frames, errors, losses, or decoder input drops.
- A2, restored original WebSocket image using
  `python3 scripts/upload.py --environment ttgo_tdisplay_dmd_replica_ws --port /dev/cu.usbserial-02073BE4 --confirm-upload`.
  Verified ELF and app binary byte-for-byte against the archive after upload.
  `ttgo_serial_20261123_133053_952411+0000.txt`,
  SHA-256 `bad44bff04da5ed804d5c01b55ead09f4fe1a4bd281f10c9bdfe58a24d096a66`.
  One boot, marker 22 at 1450 ms and 23 WAITING reports through 23.770 s
  uptime, with zero frames, errors, losses, or decoder input drops.
  Loki and the WebSocket handshake succeeded, with zero frames sent.

The watchdog fault was reproduced with WebSocket enabled in A and did not
recur with the identical image in A2. These runs establish that both builds
can remain in WAITING for the observed windows. They do not isolate the
dependency on networking, GPIO edge activity, or boot history.

### 13:41–13:44 shared handover diagnostic, Fish Tales off-to-on (GMT)

Both continuous environments were built with `sh scripts/build.sh` using
PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino esp32dev and esptool 4.5.1.
Before-change sources, new artifact/source hashes, matching private ELFs, and
the exact command runner are in `diagnostics/ws_handover_20261123/`. The
100 µs handover limit and watchdog configuration were retained. The terminal
transaction snapshot records final row deltas, the separate CS-high dot
audit when available, completion length and the cycle count relative to the
row ISR. It prints after CS is raised, the row ISR is detached and task
priority is restored. Existing recoverable row validation remains separate.

User confirmed Fish Tales off and USB held connected for each load. Wiring
was inferred from the existing setup. The first automatic WebSocket-off
upload failed before writing in boot mode 0x13. For both successful uploads
the user entered manual download mode. The runner verified USB identity and
equal partition tables, then used PlatformIO esptool with
`--chip esp32 --port /dev/cu.usbserial-02073BE4 --baud 115200 --before no_reset --after hard_reset write_flash -z 0x10000 IMAGE`.
Each run used `python3 scripts/capture_continuous.py --port /dev/cu.usbserial-02073BE4 --duration 180 --reset --stop-file diagnostics/ws_handover_20261123/MODE.stop`
with MODE off or on. Serial RTS reset was explicit. Boot and continuous
startup were captured in both logs. After observing WAITING with zero frames,
the user was signalled to switch Fish Tales on. Both ports closed cleanly.

- **WebSocket off**, `ttgo_tdisplay_dmd_replica_continuous`.
  Raw `diagnostics/ttgo_continuous_20261123_134109_644032+0000.txt`,
  SHA-256 `8ba820ecc113d09a1ee5e357cd93d011d315ce754b69731be8ef296a4ffbdb20`.
  ALIGNED at 30.138547 s, last active status at 60.664231 s, with 3726
  validated refreshes and 1242 grayscale frames. Max alignment 56 µs,
  max reopen 83 µs. Zero capture errors, losses, recoveries and queue
  drops. First grayscale CRC 10617B20, last status LCD CRC 898DED5E.
  No terminal snapshot.
- **WebSocket on**, `ttgo_tdisplay_dmd_replica_ws`.
  Raw `diagnostics/ttgo_continuous_20261123_134354_994165+0000.txt`,
  SHA-256 `8b5c0e8def87b538f50148b4c74adfa21a42798aaed8f8efc5dc6de8044ed710`.
  Loki and receiver were ready before power-on. ALIGNED at 28.459286 s
  with 64 µs alignment. Transaction 1, candidate 1 stopped on the SPI
  setup callback observed too late. Observation was at 26,451 cycles
  (110.2125 µs at 240 MHz) against the 100 µs limit. Final row expected
  and observed 1, dot expected and observed 128, SPI bits expected and
  observed 4096, SPI result ESP_OK. The CS-high dot audit was not reached.
  Zero refreshes published and zero grayscale frames or CRCs. The
  receiver stayed connected with zero frames sent and zero outbound drops.
  The log contained one snapshot, and no watchdog panic in the run.

The callback observation time measures when capture code observed setup
ready. It does not identify when the callback first executed or what caused
the delay. This comparison associates a deadline miss with the WS-on test
and does not isolate the mechanism.

### 13:48–13:56 handover timestamp comparison (GMT)

Both continuous environments were built with `sh scripts/build.sh` using
PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino esp32dev, esptool 4.5.1.
Private ELFs, images, source hashes and the exact upload/capture runner
are in `diagnostics/ws_timestamps_20261123/`. The runner verifies the
CP2104 and equal partition tables, then writes the app image with
PlatformIO's esptool `--before no_reset --after hard_reset write_flash -z 0x10000`
after the user puts the TTGO in ROM download mode. The watchdog and
100 µs handover limit remained enabled. No panic occurred in the six runs.

For the continuous build, the first generation change sampled by the
capture task is timestamped immediately after the read. A final sample is
taken at the timeout boundary if necessary. The existing callback entry
cycle write was reused without any new callback work. Deadline start is the
existing final row ISR stamp. Arduino setup and loop share Core 1, and
ESP-IDF runs the SPI ISR on the core that initialized the driver. The row
ISR is installed by that same loop task. The three timestamps therefore use
the same 32-bit CCOUNT timebase and are compared modulo 2^32. A missing
callback is marked invalid. Reporting occurs after CS is raised, the row
ISR detached and task priority restored.

Each boot used `python3 scripts/capture_continuous.py --port /dev/cu.usbserial-02073BE4 --duration 180 --reset --stop-file diagnostics/ws_timestamps_20261123/RUN.stop`.
The user kept TTGO USB connected and switched Fish Tales off and on upon
request. Wiring and game mode were not independently verified. In all
six runs we observed WAITING with zero frames before power-on, plus the
receiver handshake for WS-on. Captures ended cleanly after roughly ten
seconds from ALIGNED or two seconds after a terminal stop. The first off
serial attempt was stopped by the host watcher on overlapping upload and
capture reset banners, then repeated. The first on upload got no serial
data and wrote nothing. The user re-entered download mode for the retry.
Evidence for both attempts remains in diagnostics.

| Mode/run | Raw log suffix | Result | Callback entry / observed / difference (µs) |
| --- | --- | --- | --- |
| Off 1 | 134827_311426+0000 | 1309 refreshes, 436 grayscale, max reopen 77 µs, LCD CRC A85C340B | No failure |
| Off 2 | 135029_122372+0000 | 1322 refreshes, 440 grayscale, max reopen 76 µs, LCD CRC A7320CBC | No failure |
| Off 3 | 135108_382532+0000 | 1227 refreshes, 409 grayscale, max reopen 78 µs, LCD CRC 8A21E3DA | No failure |
| On 1 | 135414_615346+0000 | Late setup, transaction 1 | 103.992 / 114.050 / 10.058 |
| On 2 | 135511_317444+0000 | Late setup, transaction 1 | 103.004 / 112.388 / 9.383 |
| On 3 | 135621_828163+0000 | Late setup, transaction 1 | 103.979 / 113.363 / 9.383 |

On all three failures the final row delta 1 and dot delta 128 matched
expectations, and SPI completion supplied 4096/4096 bits. The deadline
branch preceded the CS-high DCLK audit. Nothing was published or sent, so
there are no grayscale CRCs for the on runs. The off runs reported no
capture errors or decoder input drops. Full raw log names, SHA-256 values,
state/CRC lines and absolute timestamp records are indexed in
`diagnostics/ws_timestamps_20261123/run-summary.txt`. The completed logs
and their sidecars are in diagnostics. The WebSocket-on build remains loaded.

Callback entry itself was beyond 100 µs every time. The entry-to-observation
interval includes callback execution and ISR/task return, so it is not a
pure polling delay. These tests do not distinguish SPI hardware readiness,
interrupt delivery, or driver work before invoking the callback.

## 2026-11-24 — Fish Tales LCD on/off with live WebSocket (GMT)

Source is the attract-sequence worktree at 334cd0b plus the LCD A/B working
tree changes. Both builds used PlatformIO Core 6.1.13, espressif32 6.3.2,
Arduino esp32dev and esptool 4.5.1. The same ignored Wi-Fi settings and
Windows Freezy receiver were used. Capture timing, watchdog and 100 µs
handover limit were retained. Wiring was inferred from the existing Fish
Tales J603 setup. User confirmed the game was off with USB powered before
each upload. Boot mode, WAITING and WebSocket readiness were verified
from the serial log before the power-on prompt.

Uploads used `python3 scripts/upload.py --environment ENV --port
/dev/cu.usbserial-02073BE4 --confirm-upload`, with CP2104 10C4:EA60
serial 02073BE4 verified. Both uploads verified flash data and reset via
RTS. Captures used `python3 scripts/capture_continuous.py --port
/dev/cu.usbserial-02073BE4 --duration SECONDS --reset --stop-file FILE` at
115200 baud with an explicit RTS/EN reset. A1 used 240 s and ended on the
stop file after the terminal snapshot. B1 used 420 s and closed on
a serial read error. Both raw captures and JSON sidecars were preserved.

| Item | SHA-256 |
| --- | --- |
| platformio.ini | ef458d9d983f225a10fb4d00928b33048844e8156ad75b6d264e1c9bdae9a665 |
| src/replica_pipeline.h | cbf8f74846fa2a91f3055a0aa40f0c5a0d52d13666580059cb7cf485c73a0de7 |
| src/continuous_state.h | 94603791b7a38ca5fc1c99e21a91df6692db139791c36542b8d0a7faa191dbf8 |
| src/main.cpp | 744a7c752e0393c7fce2414c08840a25a15caf98e5d2f928cbe83e60135dc054 |
| src/continuous_loop.h | 8938aa90b456454341f21561ec7e191cfe3802bf9b30596553e60bf599cab06f |
| A app, ttgo_tdisplay_dmd_replica_ws | 6a65f82ad91f24583fbf2dca351be71961d055a7fa75be17cafe446b46d9f65c |
| B app, ttgo_tdisplay_dmd_replica_ws_lcd_off | 793a05904b89ba1e93d80a2cdeca44c9e56c15ae66d83fda8054bac6fa175312 |

- **A1.** `diagnostics/ttgo_continuous_20261124_132856_257010+0000.txt`
  (SHA-256 `7120626da977afd1f841fe98aa02d1ef77bf0ab0795597b964d835b4ce028c3a`).
  ALIGNED at 18.795416 s, max alignment 64 µs. Transaction 1, candidate 1
  stopped with callback entry 100.204 µs and task observation 113.542 µs
  from deadline start (240 MHz CPU). Max successful reopen 0 because none
  completed. Final row/dots/bits 1/128/4096, SPI ESP_OK, CS-high dot audit
  unreached. Zero completed refreshes, grayscale images, CRC records,
  sent frames, reported recovery losses, or queue drops. WebSocket stayed
  connected through the final report. No 60-second attract window.
- **B1 initial attempt.** `diagnostics/ttgo_continuous_20261124_133037_728379+0000.txt`
  (SHA-256 `499f80d716857f3eb506ae1c08f788a714244bcbc6922d25909219af63dbc43d`).
  LCD off, WAITING, Wi-Fi and WebSocket ready, last status at 18.434979 s.
  The serial read failed with errno 6, Device not configured, at 19.605 s.
  The CP2104 port disappeared from macOS. No ALIGNED, transaction timing
  or terminal handover snapshot was recorded. Last telemetry reported
  zero refreshes, grayscale, sent frames, errors, losses and drops.
  No grayscale CRC. The firmware outcome after the transport loss is unknown.
- **B1 after USB restoration, pre-ready capture.** USB identity was verified
  again. Retained the flashed B image and used the same 420 s raw capture
  command with RTS reset and a new stop file. The port closed cleanly after
  13.690 s on request. Raw `diagnostics/ttgo_continuous_20261124_133800_071969+0000.txt`,
  SHA-256 `18ed512a333e85b43de9d6e7d69bf18232214bdceb8da277d6a096f91806d1dd`.
  DMD clocks appeared immediately after ESP32 setup, before WS readiness
  and before the host power-on cue. ALIGNED at 0.860457 s, max alignment
  53 µs. Seven refreshes passed, max successful reopen 71 µs. Transaction
  8 stopped with callback unobserved and final generation sample at
  24,007 cycles (100.029 µs from deadline start at 240 MHz). Row/dots/bits
  1/128/4096 and SPI ESP_OK. Two grayscale records with CRC 50ECE02F,
  no reported capture losses or log losses, zero WS sends and two WS
  offline drops. The receiver subsequently connected. This attempt does
  not meet the pre-power-on WS-ready condition for the A/B comparison.
- **B1, valid WS-ready power-on.** The user confirmed Fish Tales off. Kept
  the verified B image loaded and reset by RTS with the same 420 s capture
  command and a fresh stop file. The log showed LCD off, WAITING with zero
  frames, and WS ready before the power-on cue. Raw
  `diagnostics/ttgo_continuous_20261124_133844_140983+0000.txt`,
  SHA-256 `4f330fe4c776cf4c54c40c15485723ff7b0a4a63016809111d1b83bea569fb87`.
  ALIGNED at 17.468116 s, max alignment 56 µs. Transaction 1, candidate 1,
  callback entry 90.429 µs and task observation 99.821 µs from the final
  row ISR. The pre-CS-reopen deadline check stopped the run at 100.100 µs.
  Row/dots/bits 1/128/4096, SPI ESP_OK, CS-high dot audit 0. No successful
  reopen, grayscale image or CRC, WS send, reported capture loss, or queue
  drop. WS remained ready. Capture ended on the stop file after 24.130 s
  and closed the port. No 60-second attract window.
- **A2.** Raw `diagnostics/ttgo_continuous_20261124_134034_795444+0000.txt`, SHA-256
  `6086bf4a06d51e2cba9dc8d849802434d406a714928ace46b9ec8dff029daf7c`.
  Capture duration 22.787 s, RTS reset, port closed True.
  `DMD REPLICA enabled: LCD=ON; captureHost=1 SPI2; TFT SPI_PORT=3 VSPI/SPI3; ST7789 240x135 rotation=1; origin=56,51 scale=1,1; TFT_DMA=0`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  `CONT EVENT kind=ALIGNED us=15947559 episode=0 epoch=0 a=14606 b=2119 c=1 d=64`
  `CONT HANDOVER_FAIL transaction=1 candidate=1 reason="SPI setup callback observed too late" handoverCycles=27058 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=-1 csHighDotSampled=0 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=3827454536 callbackEntryCycle=3827478393 generationSampleCycle=3827481594 callbackSeen=1`
  `CONT STATUS us=21811120 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=64 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  Callback entry 99.404 µs, task sample 112.742 µs, failing handover 112.742 µs.
- **B2.** Raw `diagnostics/ttgo_continuous_20261124_134212_489932+0000.txt`, SHA-256
  `4957999842ca70b200019d9ae2ea0ed7c18dccacecaf141455a53872af1af1f4`.
  Capture duration 20.793 s, RTS reset, port closed True.
  `DMD REPLICA enabled: LCD=OFF; captureHost=1 SPI2`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  `CONT EVENT kind=ALIGNED us=14059086 episode=0 epoch=0 a=15376 b=2160 c=1 d=56`
  `CONT HANDOVER_FAIL transaction=1 candidate=1 reason="deadline exceeded before CS reopen" handoverCycles=24039 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=0 csHighDotSampled=1 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=3374284638 callbackEntryCycle=3374306356 generationSampleCycle=3374308610 callbackSeen=1`
  `CONT STATUS us=19416208 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=56 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  Callback entry 90.492 µs, task sample 99.883 µs, failing handover 100.162 µs.
- **A3.** Raw `diagnostics/ttgo_continuous_20261124_134344_336040+0000.txt`, SHA-256
  `53b9320c56644331d843d4ad766eebdccaeeb8fd04737b5042296012ed62453a`.
  Capture duration 53.414 s, RTS reset, port closed True.
  `DMD REPLICA enabled: LCD=ON; captureHost=1 SPI2; TFT SPI_PORT=3 VSPI/SPI3; ST7789 240x135 rotation=1; origin=56,51 scale=1,1; TFT_DMA=0`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  `CONT EVENT kind=ALIGNED us=46667484 episode=0 epoch=0 a=11826 b=2083 c=1 d=64`
  `CONT HANDOVER_FAIL transaction=1 candidate=1 reason="SPI setup callback observed too late" handoverCycles=27250 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=-1 csHighDotSampled=0 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=2610229421 callbackEntryCycle=2610253440 generationSampleCycle=2610256671 callbackSeen=1`
  `CONT STATUS us=52848133 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=64 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  Callback entry 100.079 µs, task sample 113.542 µs, failing handover 113.542 µs.
- **B3.** Raw `diagnostics/ttgo_continuous_20261124_134548_096648+0000.txt`, SHA-256
  `748db174458c8fe614f40ff17adfd72d809d64154ef2eaa4146d8b131c74d779`.
  Capture duration 22.095 s, RTS reset, port closed True.
  `DMD REPLICA enabled: LCD=OFF; captureHost=1 SPI2`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  `CONT EVENT kind=ALIGNED us=15303944 episode=0 epoch=0 a=11053 b=2112 c=1 d=56`
  `CONT HANDOVER_FAIL transaction=1 candidate=1 reason="deadline exceeded before CS reopen" handoverCycles=24009 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=0 csHighDotSampled=1 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=3673166506 callbackEntryCycle=3673188194 generationSampleCycle=3673190448 callbackSeen=1`
  `CONT STATUS us=20590969 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=56 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
  `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
  Callback entry 90.367 µs, task sample 99.758 µs, failing handover 100.037 µs.

The six valid trials alternated A1, B1, A2, B2, A3, B3, with WAITING and
WS ready before the power-on cue. A2 through B3 used the same upload helper
when switching variants and 420 s captures ended by a stop file. No successful
reopens, grayscale frames, image sends, recoverable capture errors or reported
record losses occurred in any valid trial. Terminal failures are separate
from the recoverable error counter. Each had final row/dot/bit counts
1/128/4096 and SPI ESP_OK. The three LCD-off attempts sampled zero CS-high
dots; the LCD-on failures stopped before that audit.

LCD off advanced callback entry by 8.9–9.8 µs and task observation by
12.9–13.8 µs across the adjacent pairs. Every A run stopped on late task
observation; every B run reached the pre-reopen deadline check and stopped
9–39 CPU cycles late (0.0375–0.1625 µs). Transaction 1 failed in all six.
There was no sustained capture window or live Windows frame to verify.
The transport-aborted B1 and the pre-WS-ready reset attempt are retained
separately. The next diagnostic is SPI queue-entry timing. No queue-entry
instrumentation was added for this comparison.

<!-- HANDOVER_ENTRY_20261124_BEGIN -->
## 2026-11-24 — LCD-off first-handover-entry marker (GMT)

Continued in the attract-sequence worktree at 334cd0b plus the preserved LCD A/B
working changes. The user approved `handover entry` immediately before fastReopen
after source inspection established there is no Core-1 queue call at transaction 1
after ALIGNED: eight descriptors are queued during setup; normal requeue runs on
Core 0 only after validation. These results are NOT queue-entry measurements.
No descriptor queueing, capture settings, task placement, watchdog or Freezy
configuration was changed. The v1.2a experiment and original V4c folder were untouched.

Baseline: ttgo_tdisplay_dmd_replica_ws_lcd_off. All six valid prior A/B logs were
hash-verified and archived with their sidecars, tracked working source/configuration,
working-tree patch and private prior app image under
`diagnostics/handover_entry_20261124_135725/baseline_private.zip`. Originals remain unchanged.
Private firmware images may contain the local Wi-Fi password and remain ignored.
No local credential file contents were printed or published.

Instrumentation: one conditional CCOUNT read immediately before fastReopen for
first handover. Store existing beforeWrite sample after the relevant decision;
no extra pre-reopen CCOUNT read. Snapshot publication is after handover/SPI checks,
using single-producer release/acquire; the existing Core-0 telemetry task prints
CONT FIRST_HANDOVER once. No new serial, allocation, or lock in the handover path.
The compiled fastReopen disassembly retains both >= budget checks and the
CS write between them; no function calls are present in that IRAM routine.

Comparability: setup/Arduino loop is checked on Core 1; SDK spi_slave.h states
the SPI ISR executes on the core calling spi_slave_initialize. The row ISR is
installed by the same loop task. Deadline, marker, callback entry and observation
all use the same rsr.ccount helper. Startup confirms Core 1 and 240 MHz. Intervals
use signed nearest modulo-2^32 differences over this sub-millisecond window,
divided by cyclesPerUs=240; missing samples are invalid, not zero-time events.
Negative entry-to-callback means callback entry PRECEDED handover entry.

Build and tests: Core 6.1.13, espressif32 6.3.2, Arduino 2.0.9, esp32dev, esptool
4.5.1. Instrumented LCD-off build PASS (RAM 68040, flash 882749 bytes). Wi-Fi-only
comparison build PASS (RAM 66180, flash 743465). Existing host suite: 24/24 PASS
before and after the client gate. Signed interval wrap/before-marker checks PASS.
Core 1 interrupt watchdog remains enabled, 300 ms; both 100 us deadline checks
are unchanged. Tool-version notice remains informational.

Wi-Fi-only environment: ttgo_tdisplay_dmd_replica_ws_lcd_off_wifi_only inherits
all LCD-off flags and adds DMD_WS_CLIENT_ENABLED=0. Only client creation is gated;
Wi-Fi association, sender task, queues, priority and core remain. Ready evidence
requires its disabled-client banner, wifi=1, ready=0, attempts=0, plus WAITING.
Connected trials require wifi=1 ready=1 plus WAITING before the power-on cue.
The user confirmed off/USB powered/Freezy running before each cycle and was cued
only after readiness. Both authorized uploads verified CP2104 10C4:EA60 serial
02073BE4 and flash hashes. Freezy configuration was left unchanged.

Capture command: scripts/capture_continuous.py --port /dev/cu.usbserial-02073BE4
--duration 420 --reset --stop-file UNIQUE, 115200 baud. Each failure retained
six further seconds; each first successful handover monitored at least 60 seconds
after the deferred snapshot before stop-file closure. All completed captures
include startup and report port_closed=true. Counters below are last periodic
samples, not synchronized terminal totals for runs that remain ACTIVE.

| Run | Deadline → entry cycles / us | Entry → callback cycles / us | Callback → observation cycles / us | Observation → pre-check cycles / us | Transaction 1 |
| --- | ---: | ---: | ---: | ---: | --- |
| connected1 | 24174 / 100.725000 | -2195 / -9.145833 | 3199 / 13.329167 | not reached | FAIL |
| connected2 | 23751 / 98.962500 | -2195 / -9.145833 | 3199 / 13.329167 | not reached | FAIL |
| connected3 | 25665 / 106.937500 | -3245 / -13.520833 | 4249 / 17.704167 | not reached | FAIL |
| wifi_only1 | 17297 / 72.070833 | -2194 / -9.141667 | 3197 / 13.320833 | 66 / 0.275000 | PASS |
| wifi_only2 | 17459 / 72.745833 | -2194 / -9.141667 | 3197 / 13.320833 | 66 / 0.275000 | PASS |
| wifi_only3 | 17312 / 72.133333 | -2194 / -9.141667 | 3197 / 13.320833 | 66 / 0.275000 | PASS |

Every recorded transaction 1 has row/dot/bit counts 1/128/4096 and SPI ESP_OK.
Connected runs did not reach the pre-reopen audit; CS-high dots were unsampled.
Wi-Fi-only successful handovers reached the audit with zero CS-high dots.

### connected1 — `ttgo_continuous_20261124_135950_507288+0000.txt`

SHA-256 `24a1ad8ea469bfd5b48a5eb6359bd2d5d7cdb5b6ce946cf23354c75d34c48959`; elapsed capture 37.23 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=30272041 episode=0 epoch=0 a=9751 b=2052 c=1 d=64`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=2970408464 handoverEntryCycle=2970432638 callbackEntryCycle=2970430443 generationSampleCycle=2970433642 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=36461916 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=64 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
Terminal: `CONT FATAL reason=SPI setup callback observed too late`

### connected2 — `ttgo_continuous_20261124_140059_877712+0000.txt`

SHA-256 `478e2af8deb0f276b1a07cf03432ceeaedf04625dbc7de89366c437c5ef3b2d7`; elapsed capture 37.764 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=30749298 episode=0 epoch=0 a=10575 b=2162 c=1 d=64`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=3084945335 handoverEntryCycle=3084969086 callbackEntryCycle=3084966891 generationSampleCycle=3084970090 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=36591934 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=0 maxAlignment=64 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
Terminal: `CONT FATAL reason=SPI setup callback observed too late`

### connected3 — `ttgo_continuous_20261124_140203_949291+0000.txt`

SHA-256 `b7a74a6c6334fff93e4b3bbb2db4fbc59d3fe5477a029960020c2ad0124ed4f5`; elapsed capture 49.365 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=42351131 episode=0 epoch=0 a=4878 b=2263 c=1 d=64`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=1574337225 handoverEntryCycle=1574362890 callbackEntryCycle=1574359645 generationSampleCycle=1574363894 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=48389920 state=STOPPED frames=0 gray=0 emitted=0 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=2 maxReopen=0 maxAlignment=64 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`
Terminal: `CONT FATAL reason=SPI setup callback observed too late`
One initial-marker ALIGN_RETRY preceded ALIGNED; attempts=2, transaction=1 candidate=1.

### wifi_only1 — `ttgo_continuous_20261124_140500_242656+0000.txt`

SHA-256 `861c36ddc81c2eaa88c81189baf21b9f0e5015a21407f1e4b9e54fb030d93c2e`; elapsed capture 97.056 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=36083761 episode=0 epoch=0 a=9617 b=2095 c=1 d=52`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=70364809 handoverEntryCycle=70382106 callbackEntryCycle=70379912 generationSampleCycle=70383109 finalPreReopenCycle=70383175 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=95905135 state=ACTIVE frames=7302 gray=2434 emitted=2433 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=0 attempts=1 maxReopen=76 maxAlignment=52 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=2435 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`

### wifi_only2 — `ttgo_continuous_20261124_141030_653004+0000.txt`

SHA-256 `e30007a30a671e44d1c633d890abe36a62b281a42684159c67be4f083538585c`; elapsed capture 114.428 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=53646936 episode=0 epoch=0 a=17254 b=2193 c=1 d=74`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=4285414435 handoverEntryCycle=4285431894 callbackEntryCycle=4285429700 generationSampleCycle=4285432897 finalPreReopenCycle=4285432963 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=113186918 state=ACTIVE frames=7268 gray=2422 emitted=2422 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=1 attempts=2 maxReopen=77 maxAlignment=74 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=2 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=2331 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`

### wifi_only3 — `ttgo_continuous_20261124_141520_236390+0000.txt`

SHA-256 `3c251a575641cc5c03002534359080f6a16a3bb9ff23b7191031bbd79cc66833`; elapsed capture 91.33 s.
ALIGNED: `CONT EVENT kind=ALIGNED us=30577576 episode=0 epoch=0 a=19726 b=2131 c=1 d=52`
First handover: `CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=3043333930 handoverEntryCycle=3043351242 callbackEntryCycle=3043349048 generationSampleCycle=3043352245 finalPreReopenCycle=3043352311 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0`
Last CONT: `CONT STATUS us=90765932 state=ACTIVE frames=7347 gray=2449 emitted=2449 crcLost=0 Errors=0 Losses=0 Recoveries=0 FilteredRD=2 attempts=1 maxReopen=76 maxAlignment=52 binaryDrops=0 rendererDrops=0 staleBinary=0 eventLost=0 partial=0 partialDiscarded=0 LCDn=0 LCDcrc=00000000`
Last WS: `WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=2253 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0`

### Interpretation and limits

All three connected instrumented trials stopped on late setup observation, with
zero validated refresh/grayscale/sent counts. These are genuine failures of the
instrumented run, not a timing-equivalent remeasurement of the uninstrumented
borderline LCD-off results. The marker, extra result storage and changed compiled
register/code layout can move a 9–39-cycle boundary. Instrumentation overhead
has not been separately calibrated, and cannot simply be subtracted.

Callback entry precedes the handover marker in every completed trial. Therefore
an unsigned entry-to-callback latency would be misleading. Compare deadline-to-
callback independently: the connected runs are approximately 89.82–93.42 us.
The first Wi-Fi-only callback is approximately 62.93 us. The additional connected
delay is already present by callback entry and hence by task handover entry.
The first two connected callback-to-observation spans are about 13.329 us versus
13.321 us in the first comparison; connected3 additionally has about 4.38 us in
its callback-to-observation span. Queue-entry/descriptor-dequeue latency, peripheral
readiness, interrupt pending/delivery, driver setup work and cache/scheduling
effects are NOT separated by these timestamps. No queue-entry interval is claimed.
Callback-to-observation includes callback completion and ISR/task return, not just
polling. Firmware variants can also differ in linked code/cache layout.

No connected trial reopened, so there was no connected 60-second/live-Windows
frame test. For client-disabled passes, zero sends/no live Windows updates are
expected; user display observations are recorded separately below.

Completed trial records currently: 6. Full records, host-test logs,
build/upload logs, source hashes, private app/ELF images, preserved runner and
compiled handover disassembly are under
`diagnostics/handover_entry_20261124_135725/`. `run-summary.json` indexes raw log paths, hashes,
readiness evidence, snapshots, intervals and capture sidecars. All are ignored.
No commit, push, merge or branch change was performed.

Windows observations: `{
  "wifi_only1": "User confirmed no new live frames (expected; client disabled).",
  "wifi_only2": "User confirmed no new live frames (expected; client disabled).",
  "wifi_only3": "User confirmed no new live frames (expected; client disabled)."
}`.

### Completed comparison counters and interpretation

All three connected trials failed transaction 1. All three client-disabled
Wi-Fi-associated trials completed >60 seconds from ALIGNED with ACTIVE final
periodic samples. No panic, watchdog timeout or serial transport error occurred.
Every capture released the serial port. No real WebSocket live-frame validation
was possible: connected captures stopped before producing an image, while the
comparison intentionally prevented client creation.

| Run | Last CONT frames | Gray built | CRC records emitted | Sent | Filtered RD | Max reopen us |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| connected1 | 0 | 0 | 0 | 0 | 0 | 0 |
| connected2 | 0 | 0 | 0 | 0 | 0 | 0 |
| connected3 | 0 | 0 | 0 | 0 | 0 | 0 |
| wifi_only1 | 7302 | 2434 | 2433 | 0 | 0 | 76 |
| wifi_only2 | 7268 | 2422 | 2422 | 0 | 1 | 77 |
| wifi_only3 | 7347 | 2449 | 2449 | 0 | 2 | 76 |

These are the last periodic samples, not an atomically synchronized final
counter dump. Different WS status times explain why offlineDrops need not equal
gray in the last CONT line. Wi-Fi-only offline drops are expected by design;
all recorded queue/stale/send drops were zero. FilteredRD=1 and 2 in comparison
runs 2 and 3 indicate handled extra RD edges, not capture discontinuities.
Wi-Fi-only run 2 had an initial-marker retry (attempts=2); no completed capture
frame was published before the recorded transaction-1 handover.

For the three Wi-Fi-only runs callback entry was 15103, 15265 and 15118 cycles
(62.929167, 63.604167, 62.991667 us) after deadline start. Connected callback
entry was 21979, 21556 and 22420 cycles (91.579167, 89.816667, 93.416667 us).
Matched connected-minus-Wi-Fi-only callback differences are 6876, 6291 and 7302
cycles (28.650000, 26.212500, 30.425000 us): the extra time is already present
before callback entry. Handover-entry differences are 6877, 6292 and 8353 cycles
(28.654167, 26.216667, 34.804167 us). Callback-to-observation adds only 2 cycles
(0.008333 us) in each of the first two pairs, but 1052 cycles (4.383333 us) in
pair 3. Observation-to-precheck is 66 cycles (0.275 us) in all passing runs;
that stage was unreached in all connected runs.

This comparison associates the additional delay with the live WebSocket-client
configuration, rather than Wi-Fi association alone. It does not prove that
network execution directly blocks SPI: the disabled variant also removes its
client/transport activity and changes linked code/cache layout. There is no
post-ALIGNED Core-1 spi_slave_queue_trans boundary here, so the data cannot
locate the delay relative to a queue call. Driver dequeue/setup instrumentation
or hardware/interrupt evidence would be needed to resolve that mechanism.
Wi-Fi-only is a successful timed capture comparison, not a live Freezy pass.

The default-enabled client-gate source was rebuilt without uploading. Both
.iram0.text (77319 bytes) and .flash.text (648643 bytes) match the tested
connected instrumented ELF byte-for-byte. This confirms the optional gate does
not change enabled runtime instruction code; it does not calibrate the original
handover-marker overhead relative to the prior uninstrumented LCD-off build.

The untouched prior LCD-off baseline app in the private archive hashes to
793a05904b89ba1e93d80a2cdeca44c9e56c15ae66d83fda8054bac6fa175312, matching
its prior journal entry. All six earlier A/B raw logs still match their hashes.
Capture_continuous.py, replica_pipeline.h and dmd_ws_protocol.h match the saved
working baseline. Existing onSetup/onRow bodies, buffer count, 100-us limit and
worker placement are unchanged.

Files changed by this follow-up: src/main.cpp (retain existing precheck sample),
src/continuous_loop.h (one first-handover entry marker and snapshot publication),
src/continuous_state.h (deferred one-shot record), src/dmd_ws_sender.h (optional
client gate), platformio.ini (comparison environment), scripts/upload.py
(comparison environment allowlist), docs/ENGINEERING_JOURNAL.md (this entry).
Pre-existing LCD A/B changes, including src/replica_pipeline.h, were retained.
Artifacts/runner/patches/logs/source hashes are ignored under the evidence directory.
No credentials, source from the separate v1.2a experiment, Freezy settings or
original development directories were edited. No commit, push or branch operation.
The TTGO remains loaded with the instrumented Wi-Fi-only/client-disabled LCD-off
image; it was not reflashed back after the comparison.
<!-- HANDOVER_ENTRY_20261124_END -->

## 2026-11-24 — Start WebSocket after ACTIVE (GMT)

Baseline is the working LCD-off, handover-entry instrumented source. The
`ttgo_tdisplay_dmd_replica_ws_phase_diag` environment inherits LCD off and
adds `DMD_WS_PHASE_DIAG`. No prior logs were modified. Wi-Fi associates
normally, and the client is inactive at boot. On serial at 115200, `c`
requests client startup after ten seconds of Wi-Fi-associated ACTIVE
capture. The existing networking task starts the client and sends the
dimensions message. Image offers and image sends stay gated. After ten
seconds ACTIVE and connected, `s` enables image traffic. Reconnection
returns to the idle gate before further image sends.

`WS PHASE` records transitions and `WS PHASE_MAX` reports cumulative maximum
handover cycles per phase. A sample is assigned to the phase read immediately
after the existing handover routine returns. A phase change during that call
can place a boundary sample in the newer phase. Terminal output preserves
the phase and the existing failure record. `CONT STATUS` and `WS STATUS`
retain cumulative error, loss, grayscale and sent counters. Capture and
network priorities, watchdog, first-handover instrumentation and 100 µs
deadline checks were retained.

Build command `sh scripts/build.sh ttgo_tdisplay_dmd_replica_ws_phase_diag`
passed with PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino esp32dev and
esptool 4.5.1. Static RAM 68,064 bytes and flash 883,901 bytes.
`python3 -m unittest discover -s scripts -p 'test_*.py'` passed all 24 tests.
Build, test and SHA-256 records are in `diagnostics/ws_phase_20261124/`.
Firmware changes are in `src/dmd_ws_sender.h`, `src/continuous_state.h`,
`src/continuous_loop.h`, `platformio.ini` and `scripts/upload.py`.

The existing LCD-off WebSocket and Wi-Fi-only environments also rebuilt
successfully. The CP2104 device path was present. Hardware trials are
pending bench confirmation with Fish Tales off, TTGO powered over USB,
and the same Windows Freezy receiver running. No diagnostic image was
uploaded and no serial trial logs were created during this preparation.

### Hardware runs

Uploaded with `python3 scripts/upload.py --environment
ttgo_tdisplay_dmd_replica_ws_phase_diag --port /dev/cu.usbserial-02073BE4
--confirm-upload`. Flash verified, CP2104 10C4:EA60 serial 02073BE4.
Each run used the same flashed image, an explicit RTS reset, and
`PYTHONPATH=scripts python3 capture_phase.py trialN` from the experiment
root with the saved runner. Raw capture at 115200, same Windows Freezy
receiver and LAN settings. Wiring inferred from the existing J603 setup.
Sidecars include serial command times, log hashes and port closure.
The user was cued to power on after LCD off, WAITING, Wi-Fi associated,
and zero WebSocket attempts were observed. Prior logs were preserved.

- Trial 1, `diagnostics/ws_phase_20261124/trial1_143150_708646+0000.txt`,
  SHA-256 `9422a918d7bd1189e8b7b8b88822e93b5394e4bf1679bf462d292f9bf1135d21`.
  Transaction 1 failed in WIFI_ONLY before ACTIVE. Callback entry 88.192 µs,
  task observation 105.663 µs, phase maximum 25,359 cycles (105.663 µs).
  Counts 1/128/4096 row/dots/bits, SPI ESP_OK, CS-high dot audit unreached.
  Zero grayscale frames, sends, reported recoverable errors, losses or
  dropped records. No serial phase commands issued.
- Trial 2, `diagnostics/ws_phase_20261124/trial2_143243_621671+0000.txt`,
  SHA-256 `13f84269a0fb7fa7621e0ae37b7beb0c7cdc46b83c07d46182562bc8532fe2db`.
  STARTED_GRAY at 50.120625 s, CONNECTING at 61.383089 s, CONNECTED_IDLE
  at 61.415816 s and STREAMING at 88.013088 s. The first fault was a
  row-31 validation event during CONNECTING (137 vs 128 dots) at 61.406119 s.
  Gray resumed at 61.440881 s. No terminal failure during connection or idle;
  sent stayed zero until streaming. The host sent `s` after a further stable
  idle window, after checking the recovered error. Worst handovers in
  WIFI_ONLY / CONNECTING / CONNECTED_IDLE / STREAMING were
  20,477 / 18,974 / 22,244 / 26,169 cycles (85.321 / 79.058 / 92.683 /
  109.038 µs). The first terminal failure was STREAMING, 23.548 s after
  enabling sends, transaction 7502/candidate 7503. Callback entry 99.479 µs,
  task observation 109.038 µs. Final 7501 refreshes, 2500 grayscale records,
  958 sends, two capture errors, one recovery, zero signal losses or record
  drops. The terminal record has 1/128/4096 row/dot/bit counts, SPI ESP_OK,
  and no CS-high dot audit. Window shorter than 60 s. The user confirmed
  live Fish Tales attract-mode frames on the Windows Freezy display.
- Trial 3, `diagnostics/ws_phase_20261124/trial3_143624_027106+0000.txt`,
  SHA-256 `152a4cac3cbb43f45525bfbb472b7c69c4b8d6e2571be962216451b67ee67590`.
  STARTED_GRAY at 17.986504 s, CONNECTING at 29.348074 s, CONNECTED_IDLE
  at 29.379264 s and STREAMING at 41.774081 s. The first fault was a
  row-31 validation event during CONNECTING (155 vs 128 dots) at 29.370348 s.
  Gray resumed at 29.405136 s. No terminal failure during connection or idle;
  sent stayed zero until streaming. Phase maximum cycles in order were
  21,032 / 20,537 / 17,363 / 24,186 (87.633 / 85.571 / 72.346 /
  100.775 µs). The terminal failure was STREAMING, 27.774 s after enabling
  sends, transaction 6296/candidate 6297. Callback entry 95.342 µs,
  task observation 100.775 µs, final row/dots/bits 1/128/4096 and SPI
  ESP_OK, CS-high dot audit unreached. Final 6295 refreshes, 2098 grayscale
  records, 1130 sends, two capture errors, one recovery, zero signal
  losses or record drops. Window shorter than 60 s. The user confirmed
  live Fish Tales attract-mode frames on the Windows Freezy display.

Delayed start allowed two of three trials to stream and neither sustained
60 seconds. A transaction-1 deadline failure also occurred with zero
client attempts, so active WebSocket transport is not required for every
failure in this diagnostic build. Both client starts coincided with
recoverable dot-count faults before connected idle. Both terminal streaming
failures had callback entry within budget and task observation outside it.
These observations do not isolate a causal mechanism. Each serial port
closed cleanly. The diagnostic image remains loaded.


## 2026-11-25 — verified Tasmota OFF/ON timing comparison (GMT)

Objective: compare radio OFF (A), Loki associated/client disabled (B), and
Loki associated/WebSocket connected idle before power-on (C), three valid
trials each, using the latest diagnostic. User authorized power switching,
reset/rearm, firmware implementation/build/upload and trials.

Inspected existing attract-sequence worktree on
experiment/esp32-attract-sequence-recovery, HEAD 334cd0b, plus pre-existing
modified timing/LCD/phase diagnostic files. Original V4c and v1.2a projects
were not substituted or modified. November 24 evidence already includes
three connected and three Wi-Fi-only first-handover tests, plus delayed
client-start tests (one WIFI_ONLY transaction-1 failure and two later
STREAMING failures). Those are different prerequisites/protocols; they do
not supply three trials of connected-idle-before-power-on here. No duplicate
manual comparison was added.

Preserved existing dirty source/config/helpers in
`diagnostics/power_compare_20261125/before-source.tgz`, with before.diff and
before-status.txt. Local private header and firmware can contain credentials;
all artifacts remain ignored and local. No Git commit, push, merge, branch
change or GitHub operation.

Implementation:
- Added scripts/power_compare.py and host tests. Default invocation is a
  read-only dry run. Tasmota curl requests use URL-encoded explicit Power OFF
  or Power ON, connect timeout 5 s, total timeout 10 s, subprocess bound 12 s.
  Every write gets a separate fresh Power query. A lost write response is
  followed by readback, never a blind retry. Unknown or mismatched state stops
  the batch. TOGGLE is never used. Relay requests/readbacks have Mac wall-clock
  and monotonic timestamps in relay-events.jsonl and per-trial events files.
- One new environment ttgo_tdisplay_dmd_replica_power_compare inherits the
  latest ws_phase_diag, adding DMD_POWER_COMPARE. The networking task accepts
  one A/B/C selection per reset, before Wi-Fi setup. A calls WiFi.mode(WIFI_OFF);
  B associates without creating a client; C starts the existing WebSocket
  client before capture and keeps image offers/sends gated. All modes share
  one compiled image, sender task/queue and priorities.
- Existing LCD OFF behaviour from the latest diagnostic is unchanged across
  modes. No further LCD-removal experiment was performed. Existing watchdog,
  100-us deadline, Core-1 callback/observation/first-handover instrumentation,
  acquisition loop, RD checks, pins and buffers were not changed for this test.
- Runner verifies CP2104 USB 10C4:EA60 serial 02073BE4 and lsof free port.
  Machine OFF is verified before upload, then before each trial. Serial is
  opened with DTR inactive, logging starts before explicit RTS/EN reset.
  A reader thread preserves raw bytes while HTTP commands execute. A fresh
  startup, WAITING_STARTUP, LCD OFF and selected mode/network status are
  required. OFF interval configurable, minimum/default 30 s; readiness bounded
  90 s, SIGNAL_RETURN 60 s, alignment 30 s, observation 30 s after ALIGNED or
  first terminal failure. Firmware failure after prerequisites counts as a
  valid failure; missing prerequisite stops without power-cycle retries.

Validation and commands (from experiments/esp32-dma-v4c):
```sh
export PATH=/Library/Frameworks/Python.framework/Versions/3.12/bin:$PATH
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_tdisplay_dmd_replica_power_compare
python3 scripts/power_compare.py --upload-environment ttgo_tdisplay_dmd_replica_power_compare --output diagnostics/power_compare_20261125/final-dry-run
python3 -u scripts/power_compare.py --live --upload-environment ttgo_tdisplay_dmd_replica_power_compare --output diagnostics/power_compare_20261125/live
```
Runner invokes the existing scripts/upload.py --environment
ttgo_tdisplay_dmd_replica_power_compare --port /dev/cu.usbserial-02073BE4
--confirm-upload after OFF readback. No install/upgrade or user Codex config
change. Python 3.12.2, PlatformIO Core 6.1.13, Espressif32 6.3.2, Arduino
ESP32 2.0.9, Xtensa 8.4.0+2021r2-patch5, esptool 4.5.1.
30 host tests passed before live use. Build PASS 11.580 s, RAM 68064 bytes,
flash 883937 bytes; known TFT_eSPI TOUCH_CS-not-defined warning only. Upload
PASS 56.843 s with hash verification and normal upload reset. Explicit fresh
RTS reset per trial followed; no additional manual reset. Dry runs queried
initial/final ON, performed no switching, serial access or upload.

Firmware/config/source hashes for the tested image:
- `src/main.cpp`: `dbdf69fe64b278f189d8b7bb01792e0ae9a24936390c4afb1a9a37c4de4d45bd`
- `src/continuous_loop.h`: `f85a5255e3314c4681a0c2515fc06256848a7e776e92f5593c190c955af02c66`
- `src/continuous_state.h`: `359fe6cf6c2ada532e4540b9a6a10cc4ef5660b74318cf8df24787c2537ba33f`
- `src/dmd_ws_sender.h`: `fdda9f5d32a674a73e845aabfc42f20386a945f36958447ee0812f43e02c411b`
- `src/replica_pipeline.h`: `cbf8f74846fa2a91f3055a0aa40f0c5a0d52d13666580059cb7cf485c73a0de7`
- `platformio.ini`: `bd3799520ae7d4f19e9423feacce2d62b67865840e6a2d747ecf907b7728418b`
- `scripts/power_compare.py`: `08626a59c67a44702a89368169ad93db38b1a18644a3eeb240ec7cade6c4dcc0`
- `diagnostics/power_compare_20261125/firmware.elf`: `5367883994678ff0d47a24bb0345e784ffcc370685010e00c925e8c749be4625`
- `diagnostics/power_compare_20261125/firmware.bin`: `6bcfe5dc6775c19f4e3247187622555bb210057c76fe1e1e4b35899057211a4d`

All source/config/helper hashes: diagnostics/power_compare_20261125/sha256.json.
Exact tested runner archived as tested-power_compare.py; final host-only fix
archived as final-power_compare.py.

Measured outcomes (callback/task times are deadline-relative Core-1 cycle
deltas modulo 2^32, divided by cyclesPerUs=240; not Mac HTTP latencies):

| Mode | Trial | Outcome | Failing transaction | Callback us | Task observation us | Worst handover us | Refreshes | Gray | Capture errors |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1 | OBSERVED | none | 79.367 | 88.737 | 89.071 | 3752 | 1250 | 0 |
| A | 2 | OBSERVED | none | 79.917 | 89.287 | 89.621 | 3743 | 1247 | 0 |
| A | 3 | OBSERVED | none | 78.817 | 88.188 | 88.521 | 3752 | 1250 | 0 |
| B | 1 | OBSERVED | none | 79.367 | 88.737 | 89.071 | 3770 | 1256 | 0 |
| B | 2 | INCOMPLETE | none | N/A | N/A | N/A | 0 | 0 | 0 |

### Power comparison A1

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A1_20261125_133440_196584+0000.txt`

JSON sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A1_20261125_133440_196584+0000.json`

Raw SHA-256: `04ab8198bbfcbc6a9c5af6da90931c6ca56f5ea361d913d1d28feed59ba7dbe0`

Confirmed OFF interval 30.090 s. Last periodic
status is 30.739244 s after ALIGNED.

```text
POWER_COMPARE selected=A radio=OFF client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=0 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29641576 episode=0 epoch=0 a=1 b=128 c=0 d=1
CONT EVENT kind=ALIGNED us=29650632 episode=0 epoch=0 a=11179 b=2048 c=1 d=58
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2821247048 handoverEntryCycle=2821267346 callbackEntryCycle=2821266096 generationSampleCycle=2821268345 finalPreReopenCycle=2821268411 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last status: {"us": "60389876", "state": "ACTIVE", "frames": "3752", "gray": "1250", "emitted": "1250", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "1", "attempts": "1", "maxReopen": "89", "maxAlignment": "58", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Power comparison A2

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A2_20261125_133542_378570+0000.txt`

JSON sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A2_20261125_133542_378570+0000.json`

Raw SHA-256: `d896c546c2107a38a77b89180c626c58c20314231724028ac18eff86eb073b7e`

Confirmed OFF interval 30.135 s. Last periodic
status is 30.664099 s after ALIGNED.

```text
POWER_COMPARE selected=A radio=OFF client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=0 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29656576 episode=0 epoch=0 a=13925 b=368 c=0 d=1
CONT EVENT kind=ALIGNED us=29685770 episode=0 epoch=0 a=13941 b=2416 c=1 d=52
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2829301693 handoverEntryCycle=2829322123 callbackEntryCycle=2829320873 generationSampleCycle=2829323122 finalPreReopenCycle=2829323188 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last status: {"us": "60349869", "state": "ACTIVE", "frames": "3743", "gray": "1247", "emitted": "1247", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "2", "maxReopen": "89", "maxAlignment": "52", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Power comparison A3

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A3_20261125_133644_470507+0000.txt`

JSON sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/A3_20261125_133644_470507+0000.json`

Raw SHA-256: `97cffd3e96eb5caca6527d3ede90bf39ef7904d1638033b032b831232f08c024`

Confirmed OFF interval 30.123 s. Last periodic
status is 30.740545 s after ALIGNED.

```text
POWER_COMPARE selected=A radio=OFF client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=0 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29651574 episode=0 epoch=0 a=3 b=336 c=0 d=1
CONT EVENT kind=ALIGNED us=29657325 episode=0 epoch=0 a=8825 b=2092 c=1 d=56
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2822984498 handoverEntryCycle=2823004664 callbackEntryCycle=2823003414 generationSampleCycle=2823005663 finalPreReopenCycle=2823005729 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last status: {"us": "60397870", "state": "ACTIVE", "frames": "3752", "gray": "1250", "emitted": "1250", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "1", "maxReopen": "88", "maxAlignment": "56", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Power comparison B1

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/B1_20261125_133746_500108+0000.txt`

JSON sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/B1_20261125_133746_500108+0000.json`

Raw SHA-256: `3581951498f1bf1fff2d1451dae0db1e3d0f96950227dc6cbacc0bb3092ea450`

Confirmed OFF interval 30.119 s. Last periodic
status is 30.886022 s after ALIGNED.

```text
POWER_COMPARE selected=B radio=ON client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29636567 episode=0 epoch=0 a=3 b=346 c=0 d=1
CONT EVENT kind=ALIGNED us=29641841 episode=0 epoch=0 a=11119 b=2048 c=1 d=60
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2818759374 handoverEntryCycle=2818779672 callbackEntryCycle=2818778422 generationSampleCycle=2818780671 finalPreReopenCycle=2818780737 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last status: {"us": "60527863", "state": "ACTIVE", "frames": "3770", "gray": "1256", "emitted": "1256", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "1", "maxReopen": "89", "maxAlignment": "60", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Power comparison B2

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/B2_20261125_133848_580097+0000.txt`

JSON sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/live/B2_20261125_133848_580097+0000.json`

Raw SHA-256: `b9acd4854f34dd46356d3fc98d3a7fabc0522fbd9ef1d4eae0dfd13ee31c26de`

OFF prerequisite panic before network readiness/power-on; no ON trial command.

```text
POWER_COMPARE selected=B radio=ON client=DISABLED frames=DISABLED wifiMode=0
Last status: {"us": "1021861", "state": "WAITING", "frames": "0", "gray": "0", "emitted": "0", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "0"}
```

### Stop condition, evidence limits and final state

A1/A2/A3 and B1 are four valid trials with no transaction-1 failure, no fatal,
zero capture errors/losses/record drops and ACTIVE final statuses. Counts are
last periodic samples rather than atomic end-of-window snapshots. First
accepted refresh is independently evidenced by the Core-1 FIRST_HANDOVER PASS
record and its cycle timestamps; SIGNAL_RETURN/ALIGNED retain existing Core-1
micros timestamps. Host serial receipt and command/readback timestamps are
separate and must not be used as microsecond capture timing.

B2 reported:
`Guru Meditation Error: Core  1 panic'ed (Interrupt wdt timeout on CPU1).`
It occurred during OFF/startup readiness (~1.02 s from ESP32 boot), before
Wi-Fi association was evidenced, WAITING_STARTUP was emitted, or the ON test
command was issued. Therefore B2 is INCOMPLETE, not a valid transaction-1
comparison or a verified B-mode capture failure. No failing transaction,
callback-entry/task observation, SIGNAL_RETURN or ALIGNED was recorded.
B3 and all C trials were not started after the missing prerequisite. The
Windows receiver was not tested; C is blocked by the interrupted comparison,
not proven unavailable. No repeat power cycling was used to chase readiness.

The readiness error path closed the UART too quickly and preserved only a
PARTIAL watchdog dump, ending after `PC : 0x40084cf8 PS`. The missing tail
and backtrace cannot be reconstructed. Matching ELF and app image remain
local in the evidence directory. Addr2line maps the saved PC to _xt_lowint1
in xtensa_vectors.S:1114; a single PC is insufficient to establish root cause.
No second acquisition was used to recreate the missing trace. Host runner
was subsequently fixed to drain terminal serial output for a bounded 3 s on
readiness errors, with a regression test; all 31 host tests passed. No firmware
change/rebuild/upload or live retry followed that host-only fix.

Initial relay ON. On incomplete B2, cleanup queried OFF, restored ON explicitly,
and fresh queries verified ON at 2026-11-25T13:38:50.662681+00:00 and again
after inspection. B2's short OFF interval ended only for restoration, not a
valid power-on trial. Actual final relay ON. TTGO remains USB-powered with
the tested single-image diagnostic; every trial closed its serial port and
final lsof found no holders. Machine normal attract mode was user-reported;
wiring/level shifters/common ground inferred unchanged, not physically inspected.

No conclusion about C or a causal radio/client effect is supported by this
incomplete comparison. New valid runs did not reproduce transaction 1; prior
November 24 failures remain separate evidence. Full live/results.json,
results.csv, raw .txt/.json sidecars, .events.jsonl serial receipt records,
relay-events.jsonl, console/build/upload/tests, source backup, matching ELF
and SHA-256 manifests are under diagnostics/power_compare_20261125/.


## 2026-11-25 — B2 retry 1, resumed power comparison (GMT)

User explicitly authorized one B2 retry using the same diagnostic image and
serial-drain fix; if complete, continue B3 and C1–C3. Startup panic must stop
the batch with a bounded full panic/reset-reason capture; post-ALIGNED
transaction-1 deadline failures in C count as results and do not stop later C
trials. Preserve original B2 and the four valid trials without overwriting.

Before hardware: verified all original trial log hashes and recorded hashes
of every original live evidence file in
diagnostics/power_compare_20261125/resume_B2_retry1/original-evidence-sha256.json.
Verified current firmware sources/configuration and preserved ELF/bin against
the initial tested-image SHA-256 manifest. No firmware build/edit/upload.
Same branch/worktree/HEAD and existing LCD OFF, watchdog, 100-us limit, timing
instrumentation, task/core/queue/pin configuration retained. TTGO remains USB
powered. Expected physical wiring unchanged, not re-inspected.

Original B2 complete-address decode against the preserved matching ELF is in
resume_B2_retry1/original-B2-decode.txt. Complete panic PC 0x40084cf8 resolves
to _xt_lowint1, xtensa_vectors.S:1114. Boot load addresses 0x3fff0030 and
0x40078000 and boot entry 0x400805e4 do not resolve in the application ELF;
boot load address 0x40080400 resolves to _init without source line. These boot
values are not panic stack frames. There is no complete Backtrace line or
stack pointer/return-register dump, and no post-panic reset reason. The dump
ends in the PS field. A resolved interrupt-vector PC alone does not establish
why the watchdog fired. Original raw data remains unchanged.

Host runner's drain fix retained and bounded drain increased from 3 to 15 s
to capture a recurring startup panic and subsequent reset reason where emitted.
31 hardware-free tests pass; fresh dry run queried ON and made no changes.
A separate saved orchestration calls the existing trial function with plan
B2 retry 1, B3, C1, C2, C3; it stops on any panic/incomplete prerequisite and
continues post-ALIGNED deadline failures. It restores the initial relay state
in finally. Every relay write gets a separate fresh readback; no TOGGLE.
Existing 30-s OFF minimum, 90-s readiness, 60-s signal-return, 30-s alignment
and 30-s post-ALIGNED observation are unchanged. C readiness requires TTGO
WS STATUS wifi=1 ready=1 before ON; images remain disabled.

Saved runner and orchestration are in resume_B2_retry1/. Command from experiment:
`python3 -u diagnostics/power_compare_20261125/resume_B2_retry1/resume_power_compare.py`.
Run evidence and measured outcomes will be appended below.

### B2 retry 1 resumption — completed results

The authorized resumption ran 2026-11-25T13:54:35.873994+00:00 to 2026-11-25T13:58:47.396806+00:00 (exact
start/finish and relay request/readback timestamps in live/results.json and
relay-events.jsonl). No firmware build, flash, source edit, GPIO/wiring change,
watchdog/deadline/LCD change, or Git operation occurred. Only the host terminal
drain bound changed, as recorded above. The flashed image remains
ttgo_tdisplay_dmd_replica_power_compare; preserved ELF SHA-256
5367883994678ff0d47a24bb0345e784ffcc370685010e00c925e8c749be4625.
Python 3.12.2 and existing PlatformIO/Xtensa tools as in the original entry.
The local runner and exact orchestration used are preserved in resume_B2_retry1/.

All original live evidence files, including B2 and A1/A2/A3/B1, match the
pre-resumption manifest after completion. All five new raw logs match their
sidecar hashes; each sidecar verifies port_closed=true and serial_error=null.
Preflight verified CP2104 10C4:EA60 serial 02073BE4 and free cu/tty aliases
for each trial. Each used serial logging open before an explicit RTS/EN reset,
DTR inactive, Fish Tales OFF throughout startup. Existing reset markers are
rst:0x1 (POWERON_RESET) and resetReason=1 in all five boots. No later reboot
or watchdog output was observed. Radio/client mode and fresh WAITING_STARTUP
were verified in each boot; all C logs show TTGO wifi=1 ready=1, connections=1,
sent=0 before the ON command, with URL ws://192.0.2.1:8765/dmd and ssid=Loki.

All trials had >=30 seconds confirmed OFF before their single ON test command.
C1/C2 terminal failures were after verified prerequisites and ALIGNED, so counted
as valid results and the next C trial proceeded, as explicitly authorized.

| Attempt | Outcome | Failing tx | Callback us | Task observation us | Worst handover us | Accepted refreshes | Gray | Errors counter | Validation faults |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 retry 1 | OBSERVED | none | 79.492 | 88.862 | 89.196 | 3755 | 1251 | 0 | 0 |
| B3 | OBSERVED | none | 78.817 | 88.188 | 88.521 | 3752 | 1250 | 0 | 0 |
| C1 | FATAL | 1 | 103.329 | 116.638 | 116.638 | 0 | 0 | 0 | 0 |
| C2 | FATAL | 1 | 102.779 | 116.088 | 116.088 | 0 | 0 | 0 | 0 |
| C3 | OBSERVED | none | 35.967 | 45.337 | 57.079 | 3758 | 1252 | 0 | 1 |

Timing is relative to the existing Core-1 deadlineStartCycle, using modulo-2^32
cycle subtraction and cyclesPerUs=240. Worst handover includes failed
observation time; it is not a successful CS-reopen duration for C1/C2, where
CS was never reopened. Reported periodic Errors=0 does not mean absence of a
terminal fatal or a validation fault before the first accepted image. Counters
are last periodic samples, not atomic end-of-window dumps. Mac relay/serial
receipt timestamps are separate from ESP32 microsecond/cycle measurements.

### B2 retry 1 — evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/B2_retry1_20261125_135436_219246+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/B2_retry1_20261125_135436_219246+0000.json`

SHA-256: `209cd6d049feab5159bce02cc8404dff0243657c258819f6250b27250405c121`

Confirmed OFF interval 30.107198 s.
Last periodic status 30.764661 s after first ALIGNED.

```text
POWER_COMPARE selected=B radio=ON client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29634715 episode=0 epoch=0 a=2 b=214 c=0 d=1
CONT EVENT kind=ALIGNED us=29642350 episode=0 epoch=0 a=12601 b=2076 c=1 d=60
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2819438575 handoverEntryCycle=2819458903 callbackEntryCycle=2819457653 generationSampleCycle=2819459902 finalPreReopenCycle=2819459968 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last CONT STATUS fields: {"us": "60407011", "state": "ACTIVE", "frames": "3755", "gray": "1251", "emitted": "1251", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "1", "attempts": "1", "maxReopen": "89", "maxAlignment": "60", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### B3 — evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/B3_20261125_135539_246862+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/B3_20261125_135539_246862+0000.json`

SHA-256: `88b0f0cd71f2c698e4bbb0cc57b9673a9cb8424c5f874e121d05150ed0e1acc7`

Confirmed OFF interval 30.098811 s.
Last periodic status 30.739594 s after first ALIGNED.

```text
POWER_COMPARE selected=B radio=ON client=DISABLED frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=0 attempts=0 connections=0 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29609715 episode=0 epoch=0 a=3 b=274 c=0 d=1
CONT EVENT kind=ALIGNED us=29616417 episode=0 epoch=0 a=15047 b=2082 c=1 d=60
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2813098419 handoverEntryCycle=2813118585 callbackEntryCycle=2813117335 generationSampleCycle=2813119584 finalPreReopenCycle=2813119650 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
Last CONT STATUS fields: {"us": "60356011", "state": "ACTIVE", "frames": "3752", "gray": "1250", "emitted": "1250", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "1", "maxReopen": "88", "maxAlignment": "60", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### C1 — evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C1_20261125_135641_266495+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C1_20261125_135641_266495+0000.json`

SHA-256: `fefc52515d25c1267717beb11c7290d9530ea1e6d9d40e1a9e807a5ef974ad36`

Confirmed OFF interval 30.154711 s.

```text
POWER_COMPARE selected=C radio=ON client=CONNECTED_IDLE frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29655299 episode=0 epoch=0 a=29494 b=305 c=0 d=1
CONT EVENT kind=ALIGNED us=29683445 episode=0 epoch=0 a=29510 b=2353 c=1 d=56
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=2829194956 handoverEntryCycle=2829221950 callbackEntryCycle=2829219755 generationSampleCycle=2829222949 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0
CONT HANDOVER_FAIL transaction=1 candidate=1 reason="SPI setup callback observed too late" handoverCycles=27993 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=-1 csHighDotSampled=0 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=2829194956 callbackEntryCycle=2829219755 generationSampleCycle=2829222949 callbackSeen=1
CONT EVENT kind=FATAL us=29724817 episode=0 epoch=0 a=0 b=0 c=0 d=0
CONT FATAL reason=SPI setup callback observed too late
Last CONT STATUS fields: {"us": "30421031", "state": "STOPPED", "frames": "0", "gray": "0", "emitted": "0", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "2", "maxReopen": "0", "maxAlignment": "56", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "0", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### C2 — evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C2_20261125_135713_413965+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C2_20261125_135713_413965+0000.json`

SHA-256: `b682839c07fcb0d4ae9eb26ef981448ea7a316f883d833b8ae32507dcca65182`

Confirmed OFF interval 30.096008 s.

```text
POWER_COMPARE selected=C radio=ON client=CONNECTED_IDLE frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29643704 episode=0 epoch=0 a=3 b=359 c=0 d=1
CONT EVENT kind=ALIGNED us=29649352 episode=0 epoch=0 a=19984 b=2070 c=1 d=60
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=2821104260 handoverEntryCycle=2821131122 callbackEntryCycle=2821128927 generationSampleCycle=2821132121 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0
CONT HANDOVER_FAIL transaction=1 candidate=1 reason="SPI setup callback observed too late" handoverCycles=27861 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=-1 csHighDotSampled=0 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=2821104260 callbackEntryCycle=2821128927 generationSampleCycle=2821132121 callbackSeen=1
CONT EVENT kind=FATAL us=29691096 episode=0 epoch=0 a=0 b=0 c=0 d=0
CONT FATAL reason=SPI setup callback observed too late
Last CONT STATUS fields: {"us": "30973000", "state": "STOPPED", "frames": "0", "gray": "0", "emitted": "0", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "1", "maxReopen": "0", "maxAlignment": "60", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "0", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### C3 — evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C3_20261125_135745_512474+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/power_compare_20261125/resume_B2_retry1/live/C3_20261125_135745_512474+0000.json`

SHA-256: `94d8a5ccae55cfe90fb38db72eee5eb100c35f5feac80f70f66c40eea98a444f`

Confirmed OFF interval 30.114821 s.
Last periodic status 30.801227 s after first ALIGNED.

```text
POWER_COMPARE selected=C radio=ON client=CONNECTED_IDLE frames=DISABLED wifiMode=0
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29663717 episode=0 epoch=0 a=2 b=256 c=0 d=1
CONT EVENT kind=ALIGNED us=29670787 episode=0 epoch=0 a=10560 b=2057 c=1 d=60
CONT FIRST_HANDOVER transaction=1 candidate=2 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2829783534 handoverEntryCycle=2829793416 callbackEntryCycle=2829792166 generationSampleCycle=2829794415 finalPreReopenCycle=2829794481 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
CONT EVENT kind=VALIDATION_FAULT us=29679129 episode=0 epoch=1 a=31 b=1 c=162 d=1
Last CONT STATUS fields: {"us": "60472014", "state": "ACTIVE", "frames": "3758", "gray": "1252", "emitted": "1252", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "2", "maxReopen": "57", "maxAlignment": "60", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Startup panic versus post-ALIGNED failures

The original B2 startup interrupt-watchdog remains one separate, incomplete
attempt. Its partial dump is preserved, with complete-address decode above.
It did not recur in B2 retry 1 or any later trial, so no new panic/backtrace
needed decoding and no post-panic reset reason exists in this resumption.
Do not infer that the startup issue is fixed from this single successful retry.

B2 retry 1 and B3 passed transaction 1 and completed the 30-second observation
windows with zero reported capture errors or validation faults. Together with
original B1 these provide three valid B trials; original A1–A3 remain three
valid A trials.

C1 and C2 reproduced transaction-1 deadline failures after ALIGNED, not startup
panics. Their reasons are SPI setup callback observed too late. Callback entry
was 103.329167/102.779167 us and task observation 116.637500/116.087500 us.
Both callback-entry times already exceeded 100 us; observations exceeded by
16.637500/16.087500 us. Both preserve row/dot/bit evidence 1/128/4096, SPI
ESP_OK, callbackSeen=1, reopened=0 and unreached CS-high dot audit. No refresh
or grayscale frame was accepted in either trial.

C3 did not have a transaction-1 deadline fatal and completed its observation
window. However, its first candidate had a genuine row-31 validation fault
(RCLK delta=1, DCLK=162 vs expected 128, filtered RD delta=1) at Core-1
us=29679129, after first ALIGNED at us=29670787. Existing recovery discarded
the first DMA candidate, observed SIGNAL_RETURN at us=29684701 and ALIGNED
again at us=29687102. The first accepted transaction is transaction=1,
candidate=2, with callback-entry 35.966667 us, task observation 45.337500 us.
Its different descriptor/retry path means these values are not the same
first-candidate comparison as C1/C2. No image had yet been accepted at the
validation fault, so the existing Errors/Losses/Recoveries counters remain
zero despite the recorded validation event. Full raw trace retains that event
and discarded-DMA evidence; it is not a clean fault-free run. Sent stayed
zero in every C trial, consistent with connected idle (image sending disabled).

Combined outcome: three valid trials per A/B/C are now available, plus original
incomplete B2. A and B had no transaction-1 deadline failures. C reproduced
transaction-1 deadline failures in 2/3 trials; C3 instead had the initial
validation fault followed by accepted capture. This is an observed mode
association under one image, not isolation of the underlying latency cause.
The unchanged LCD OFF baseline was used throughout; no LCD-removal comparison.

Initial relay ON. Runner's final fresh query verified ON; no restoration write
was necessary after successful C3 because relay already matched initial ON.
A subsequent independent bounded Power query also returned {"POWER":"ON"}.
Actual final relay state ON; serial port/aliases free on final lsof check.
TTGO remains Mac-USB powered with the same diagnostic image. No firmware
changes, uploads, additional power cycles, Git commits/pushes/merges or
GitHub changes were performed.

Local evidence: resume_B2_retry1/live/results.json and results.csv, raw logs
and sidecars, per-trial timestamped events, global relay-events.jsonl,
original-B2-decode.txt, verified-results.json, saved tested-runner.py and
orchestration, host-tests.log, final-relay-query.json and hashes. All ignored.


## 2026-11-25 — task-side descriptor lifecycle timing, connected idle (GMT)

### Authorization, preserved baseline and implementation

User's attached instructions explicitly authorized timing-only instrumentation,
validation/build/upload and three connected-idle OFF/ON trials, retaining
watchdog, 100-us deadline, LCD behaviour, pins/buffers/queues/priorities/core
placement, RD checks and recovery rules. A deliberate first-candidate discard
was explicitly out of scope; no such behaviour was implemented or run.

Continued existing experiment/esp32-attract-sequence-recovery worktree at HEAD
334cd0b plus preserved dirty work. No branch/ref/history/commit/push/PR/merge
changes. Prior source/config/scripts archived before edits in
diagnostics/descriptor_timing_20261125/before-source.tgz with before.diff and
before-status.txt. Prior matching ELF/bin copied as prior.elf/prior.bin;
original firmware images and prior trial raw logs were retained. New exact
tested source/scripts/config are in tested-source.tgz.

Lifecycle established from current source and the installed driver's public
spi_slave.h API contract:
- setup() on Core 1 initializes SPI and queues all eight original descriptors.
  The driver documents ISR affinity to the core calling spi_slave_initialize.
- onSetup publishes armed descriptor, callback-entry cycle and generation.
  Callback may execute before spi_slave_queue_trans returns.
- contOpen opens the currently armed descriptor at alignment. At row 31 CS is
  closed; fastReopen waits for the NEXT descriptor's setup generation/callback,
  then audits DCLK and reopens within the existing deadline.
- Completed descriptor is retrieved with spi_slave_get_trans_result only
  AFTER fastReopen. Core-0 worker requeues accepted completed buffers after
  pixel/CRC handling. Existing recovery retrieves/requeues suspect buffers
  on Core 1 and realigns. Handover entry is not queue entry.

Added src/descriptor_trace.h behind DMD_DESCRIPTOR_TRACE, a new environment
ttgo_tdisplay_dmd_replica_descriptor_trace extending power_compare, helper
upload allowlist, read-only scripts/analyse_descriptor_log.py and host tests.
The underlying onSetup, onRow and fastReopen function bodies are byte-identical
to the pre-edit source snapshot. No ISR instrumentation was added. Existing
callback cycle timestamps are reused with descriptor/generation identity.
Calls to existing queue/retrieval APIs are bracketed in task context; API
arguments, order and return decisions retained. Additional task-side records
follow contOpen and fastReopen (after CS decision), and preserve validation
fault/discard/retry paths. No validation condition, automatic resync or
experimental discard was added. Current LCD remains OFF; WebSocket stays
connected idle with image offers/sends disabled, same task priorities/core.

Storage is two append-only 48-entry arrays (one writer task context per core),
with release/acquire commit counts, lost-record counters, no dynamic memory,
no locks/printing in callbacks. Initial-candidate records freeze after first
accepted handover or fatal; first two worker requeue calls are retained.
Core-0 telemetry prints immutable records after a 200-ms defer. Records are
bounded, never overwritten; all three logs have zero lost records and an
explicit DESC TRACE end. Routine timeout polls are not recorded, to avoid
evicting successful descriptor retrieval evidence.

Record schema (DESC commonUs is shared esp_timer_get_time, 64-bit):
- QUEUE / GET_RESULT: descriptor is actual queued/returned pointer; generation
  and nextGeneration are global generations sampled before/after the call,
  not assertions of descriptor ownership. a/b=calling-core entry/return cycle,
  c=esp_err_t, d=common-clock call duration us. commonUs is call entry;
  commonUs+d is return. GET_RESULT retains successful retrievals only.
- STARTUP_ARMED: descriptor/generation plus a=existing callback-entry cycle.
- ALIGNED: current descriptor/generation/candidate/next accepted transaction,
  a=existing callback cycle; commonUs is post-open snapshot time.
- HANDOVER: descriptor/generation is COMPLETED; next/nextGeneration is NEXT
  armed descriptor/setup generation. a=deadline start, b=next callback entry,
  c=task observation, d=existing handover entry, e=pre-reopen cycle or zero
  when unreached. RESULT links returned/expected descriptor, SPI result,
  bits, ReopenError, reopened flag and post-write cycle when reached.
- VALIDATION_FAULT: a=slot, b=RCLK delta, c=DCLK delta, d=filtered-RD delta,
  e=notification count, with original candidate/current descriptor.
- DISCARD_RESULT / DISCARDED: reclaimed pointer, generation and bits/probe;
  DISCARDED links next armed descriptor/generation and c=its callback cycle.

Generic snapshots bracket the shared-clock read with calling-core cycles
anchorBefore/anchorAfter. Analysis maps a callback to a common-clock interval
only on the documented ISR core and a known-near callback snapshot: startup
armed before one possible cycle wrap, newly observed handover generation, or
new setup generation during discard. Includes the anchor bracket and 1-us
quantization. Reuses that callback mapping for later alignment, rather than
subtracting 29 seconds of wrapped cycle counts. Never subtracts Core-0 cycle
values from Core-1 values. Most recent successful queue instance is matched
by descriptor pointer and common-clock ordering, not by buffer slot alone.
Unmatched/ambiguous callback intervals are unavailable, not invented.

Descriptor idle definition used below: elapsed software time from matched
setup callback-entry to post-contOpen ALIGNED snapshot. This measures how
long the descriptor was armed before that snapshot; includes a few post-open
instructions and is NOT an electrical idle-time measurement. Also report
queue-return-to-alignment age and queue-entry-to-callback wait separately.

### Validation, toolchain and commands

35 host tests PASS, including same-core cycle wrap, cross-core rejection,
unknown-age rejection, descriptor matching, legitimate callback-before-queue-
return overlap, Tasmota ambiguity/readback and bounded serial drain.
Build PASS 7.981 s, RAM 75016 bytes, flash 886089 bytes, PlatformIO Core 6.1.13,
Python 3.12.2, espressif32 6.3.2, Arduino ESP32 2.0.9, Xtensa
8.4.0+2021r2-patch5, esptool 4.5.1. Existing TOUCH_CS-not-defined TFT warning;
PIO multiple-core/version notice informational. No packages upgraded.

```sh
export PATH=/Library/Frameworks/Python.framework/Versions/3.12/bin:$PATH
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_tdisplay_dmd_replica_descriptor_trace
python3 scripts/power_compare.py --modes C --upload-environment ttgo_tdisplay_dmd_replica_descriptor_trace --output diagnostics/descriptor_timing_20261125/dry-run
python3 -u scripts/power_compare.py --live --modes C --upload-environment ttgo_tdisplay_dmd_replica_descriptor_trace --output diagnostics/descriptor_timing_20261125/live
```

Runner uses existing verified upload helper, explicit port and --confirm-upload
while relay is verified OFF; upload PASS 56.781 s with verified flash hashes,
followed by normal upload reset. Exact raw log paths were then passed to the
new analyser, with per-log .descriptors.json and analysed-results.json retained.
An initial attempt to write an analyser summary under the worktree from the
sandbox was denied (PermissionError); read-only analysis to /private/tmp and
approved evidence writes succeeded. No acquisition was repeated for that error.

Dry run performed Power queries only and verified ON throughout. Live initial
relay ON; verified CP2104 USB 10C4:EA60 serial 02073BE4, free cu/tty aliases,
115200 baud. Each trial logs before explicit RTS/EN reset with DTR inactive;
TTGO USB power unchanged. Expected J603 level shifters/common ground/local
CS jumper and pins inferred unchanged, not physically re-inspected. Fish Tales
normal operation/attract mode per user, no machine diagnostic-pattern changes.
Fresh WAITING_STARTUP, Loki association and TTGO WS ready=1 were verified before
each ON, with at least 30 s confirmed OFF. Existing bounds remain readiness
90 s, signal-return 60 s, alignment 30 s, observation 30 s after ALIGNED or
first fatal. Startup panic/incomplete prerequisite stops batch; post-ALIGNED
deadline fatal counts and permits next trial. Host now retains a 15-s bounded
drain for either readiness or post-ON panic, stopping batch on panic. No panic
occurred, so there is no new watchdog trace to decode; matching ELF retained.

Tested hashes (full source/config/scripts manifest in sha256.json):
- `src/main.cpp`: `73b29f7b6d9e2fef3a99954c15291063e4b6d5a66a2ccbb6b1e5958b2bb5d81a`
- `src/continuous_loop.h`: `7246a4f5a098c906795358765c017c590a49d7baecb7b6b5d705e86013f18a8c`
- `src/continuous_state.h`: `aa98bde5eba31b84163269008a91ae65419a8f8d6fe34aaf7784bfe9505bbaa6`
- `src/descriptor_trace.h`: `4c27a2a17785e27cd9cbff167f655d75494160f481b4c4cc6ce50947906d7d66`
- `platformio.ini`: `703e0ef9fc21cd46dca7a6718bd7802beecf21f495dee41e4f72c2be0c496909`
- `scripts/power_compare.py`: `47dd3be5b173b2e242d31fd5adbb94a5d1c8fdb8e8427f83fb971b1717afb039`
- `scripts/analyse_descriptor_log.py`: `1294ebb01b2bc8378586d3f7211182d710fa5c6602e23577a872bc740dd7b55d`
- `diagnostics/descriptor_timing_20261125/firmware.elf`: `a5aeb653fba948e329abd7d28e7ab8726adad79ee398cf3eb38b4004d1cc407a`
- `diagnostics/descriptor_timing_20261125/firmware.bin`: `12514f35551f8c42de4bb1a6c11068790a603db1a738d9f4c2374a75bb931799`

### Measured outcomes

All times below are deadline-relative Core-1 us, except stated descriptor age.
Zero Errors is the existing periodic counter, not proof of no startup fault.

| Trial | Outcome | First handover candidate/tx | Callback us | Observation us | Reopen us | Worst us | Accepted refreshes | Gray | Errors counter | Validation faults |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C1 | FATAL | 1/1 | 86.804 | 100.146 | unreached | 100.146 | 0 | 0 | 0 | 0 |
| C2 | OBSERVED | 2/1 | 35.417 | 48.758 | 49.083 | 64.721 | 3769 | 1256 | 0 | 1 |
| C3 | OBSERVED | 2/1 | 35.842 | 49.183 | 49.508 | 68.783 | 3767 | 1255 | 0 | 1 |

### Descriptor trial C1

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C1_20261125_142631_588370+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C1_20261125_142631_588370+0000.json`

Descriptor analysis: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C1_20261125_142631_588370+0000.descriptors.json`

Raw SHA-256: `3b5605dcb57a50508c0a4d141290322bf4bfd5cbbdaa445652f4efb1ecde8165`

Confirmed OFF interval 30.114145 s; startup/readiness PASS;
port_closed=True, serial_error=None, panic=False.

Candidate 1 / transaction 1 aligned descriptor
3FFCB2E0 generation 1. Queue Core 1,
entry 743721 us, return 743815 us
(shared timer), duration 94 us.
Queue-return-to-alignment age 28917957 us.
Armed-to-alignment snapshot age [28917967.808333, 28917969.333333] us.

First handover identity/timing:
```json
{
  "candidate": 1,
  "transaction": 1,
  "core": 1,
  "completed": {
    "descriptor": "3FFCB2E0",
    "generation": 1,
    "callback_common_us_bounds": [
      743802.6666666666,
      743804.1916666667
    ],
    "callback_anchor": "STARTUP_ARMED",
    "queue_core": 1,
    "queue_entry_common_us": 743721,
    "queue_return_common_us": 743815,
    "queue_call_us": 94,
    "queue_entry_to_callback_us_bounds": [
      81.66666666662786,
      83.19166666665114
    ],
    "queue_return_to_callback_us_bounds": [
      -12.333333333372138,
      -10.808333333348855
    ]
  },
  "next": {
    "descriptor": "3FFCB30C",
    "generation": 2,
    "callback_common_us_bounds": [
      29671467.491666667,
      29671469.016666666
    ],
    "callback_anchor": "HANDOVER",
    "queue_core": 1,
    "queue_entry_common_us": 753331,
    "queue_return_common_us": 753340,
    "queue_call_us": 9,
    "queue_entry_to_callback_us_bounds": [
      28918136.491666667,
      28918138.016666666
    ],
    "queue_return_to_callback_us_bounds": [
      28918127.491666667,
      28918129.016666666
    ]
  },
  "deadline_start_cycle": 2824040961,
  "handover_entry_cycle": 2824063992,
  "callback_entry_cycle": 2824061794,
  "observation_cycle": 2824064996,
  "pre_reopen_cycle": 0,
  "handover_entry_us": 95.9625,
  "callback_entry_us": 86.80416666666666,
  "observation_us": 100.14583333333333,
  "pre_reopen_us": null,
  "callback_to_observation_us": 13.341666666666667,
  "result_descriptor": "3FFCB2E0",
  "spi_result": 0,
  "bits": 4096,
  "reopen_error": 1,
  "reopened": false,
  "reopen_us": null
}
```

Queue/retrieval boundaries (common timer us; calling-core cycles retained in raw):

| Kind | Core | Descriptor | Entry us | Return us | Duration us |
| --- | ---: | --- | ---: | ---: | ---: |
| QUEUE | 1 | 3FFCB2E0 | 743721 | 743815 | 94 |
| QUEUE | 1 | 3FFCB30C | 753331 | 753340 | 9 |
| QUEUE | 1 | 3FFCB338 | 762821 | 762829 | 8 |
| QUEUE | 1 | 3FFCB364 | 772313 | 772321 | 8 |
| QUEUE | 1 | 3FFCB390 | 781805 | 781813 | 8 |
| QUEUE | 1 | 3FFCB3BC | 791295 | 791303 | 8 |
| QUEUE | 1 | 3FFCB3E8 | 800785 | 800793 | 8 |
| QUEUE | 1 | 3FFCB414 | 810289 | 810297 | 8 |
| GET_RESULT | 1 | 3FFCB2E0 | 29671516 | 29671542 | 26 |

Original result evidence:
```text
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29654827 episode=0 epoch=0 a=2 b=288 c=0 d=1
CONT EVENT kind=ALIGNED us=29661777 episode=0 epoch=0 a=13202 b=2079 c=1 d=76
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=FAIL reason="SPI setup callback observed too late" cyclesPerUs=240 deadlineStartCycle=2824040961 handoverEntryCycle=2824063992 callbackEntryCycle=2824061794 generationSampleCycle=2824064996 finalPreReopenCycle=0 callbackSeen=1 preReopenReached=0 reopened=0 rowObserved=1 dotObserved=128 csHighDotObserved=-1 bitsObserved=4096 spiResult=0
CONT HANDOVER_FAIL transaction=1 candidate=1 reason="SPI setup callback observed too late" handoverCycles=24035 cyclesPerUs=240 limitUs=100 rowExpected=1 rowObserved=1 dotExpected=128 dotObserved=128 csHighDotExpected=0 csHighDotObserved=-1 csHighDotSampled=0 bitsExpected=4096 bitsObserved=4096 bitsKnown=1 spiResult=0 deadlineStartCycle=2824040961 callbackEntryCycle=2824061794 generationSampleCycle=2824064996 callbackSeen=1
CONT EVENT kind=FATAL us=29703549 episode=0 epoch=0 a=0 b=0 c=0 d=0
CONT FATAL reason=SPI setup callback observed too late
Last CONT STATUS: {"us": "30516195", "state": "STOPPED", "frames": "0", "gray": "0", "emitted": "0", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "1", "maxReopen": "0", "maxAlignment": "76", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "0", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Descriptor trial C2

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C2_20261125_142703_734960+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C2_20261125_142703_734960+0000.json`

Descriptor analysis: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C2_20261125_142703_734960+0000.descriptors.json`

Raw SHA-256: `6744e69040c43f7a911d789bb80fba2f516b3891d0fb0e4049d13d58868b59a5`

Confirmed OFF interval 30.160167 s; startup/readiness PASS;
port_closed=True, serial_error=None, panic=False.

Candidate 1 / transaction 1 aligned descriptor
3FFCB2E0 generation 1. Queue Core 1,
entry 743712 us, return 743806 us
(shared timer), duration 94 us.
Queue-return-to-alignment age 28977974 us.
Armed-to-alignment snapshot age [28977983.370833, 28977984.958333] us.
Candidate 2 / transaction 1 aligned descriptor
3FFCB30C generation 2. Queue Core 1,
entry 753323 us, return 753331 us
(shared timer), duration 8 us.
Queue-return-to-alignment age 28986883 us.
Armed-to-alignment snapshot age [8082.137500, 8083.758333] us.

First handover identity/timing:
```json
{
  "candidate": 2,
  "transaction": 1,
  "core": 1,
  "completed": {
    "descriptor": "3FFCB30C",
    "generation": 2,
    "callback_common_us_bounds": [
      29732130.241666667,
      29732131.8625
    ],
    "callback_anchor": "DISCARDED",
    "queue_core": 1,
    "queue_entry_common_us": 753323,
    "queue_return_common_us": 753331,
    "queue_call_us": 8,
    "queue_entry_to_callback_us_bounds": [
      28978807.241666667,
      28978808.8625
    ],
    "queue_return_to_callback_us_bounds": [
      28978799.241666667,
      28978800.8625
    ]
  },
  "next": {
    "descriptor": "3FFCB338",
    "generation": 3,
    "callback_common_us_bounds": [
      29748413.904166665,
      29748415.429166667
    ],
    "callback_anchor": "HANDOVER",
    "queue_core": 1,
    "queue_entry_common_us": 762812,
    "queue_return_common_us": 762821,
    "queue_call_us": 9,
    "queue_entry_to_callback_us_bounds": [
      28985601.904166665,
      28985603.429166667
    ],
    "queue_return_to_callback_us_bounds": [
      28985592.904166665,
      28985594.429166667
    ]
  },
  "deadline_start_cycle": 2842521036,
  "handover_entry_cycle": 2842531734,
  "callback_entry_cycle": 2842529536,
  "observation_cycle": 2842532738,
  "pre_reopen_cycle": 2842532802,
  "handover_entry_us": 44.575,
  "callback_entry_us": 35.416666666666664,
  "observation_us": 48.75833333333333,
  "pre_reopen_us": 49.025,
  "callback_to_observation_us": 13.341666666666667,
  "result_descriptor": "3FFCB30C",
  "spi_result": 0,
  "bits": 4096,
  "reopen_error": 0,
  "reopened": true,
  "reopen_us": 49.083333333333336
}
```

Queue/retrieval boundaries (common timer us; calling-core cycles retained in raw):

| Kind | Core | Descriptor | Entry us | Return us | Duration us |
| --- | ---: | --- | ---: | ---: | ---: |
| QUEUE | 1 | 3FFCB2E0 | 743712 | 743806 | 94 |
| QUEUE | 1 | 3FFCB30C | 753323 | 753331 | 8 |
| QUEUE | 1 | 3FFCB338 | 762812 | 762821 | 9 |
| QUEUE | 1 | 3FFCB364 | 772304 | 772312 | 8 |
| QUEUE | 1 | 3FFCB390 | 781796 | 781804 | 8 |
| QUEUE | 1 | 3FFCB3BC | 791287 | 791295 | 8 |
| QUEUE | 1 | 3FFCB3E8 | 800776 | 800785 | 9 |
| QUEUE | 1 | 3FFCB414 | 810273 | 810281 | 8 |
| GET_RESULT | 1 | 3FFCB2E0 | 29732247 | 29732279 | 32 |
| QUEUE | 1 | 3FFCB2E0 | 29732342 | 29732362 | 20 |
| GET_RESULT | 1 | 3FFCB30C | 29748451 | 29748453 | 2 |
| QUEUE | 0 | 3FFCB30C | 29748758 | 29748810 | 52 |
| QUEUE | 0 | 3FFCB338 | 29756770 | 29756782 | 12 |

Original result evidence:
```text
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29710818 episode=0 epoch=0 a=1 b=128 c=0 d=1
CONT EVENT kind=ALIGNED us=29721785 episode=0 epoch=0 a=11654 b=2049 c=1 d=77
CONT FIRST_HANDOVER transaction=1 candidate=2 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2842521036 handoverEntryCycle=2842531734 callbackEntryCycle=2842529536 generationSampleCycle=2842532738 finalPreReopenCycle=2842532802 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
CONT EVENT kind=WAITING_STARTUP_RETRY us=29732194 episode=0 epoch=1 a=0 b=0 c=0 d=0
CONT EVENT kind=VALIDATION_FAULT us=29732201 episode=0 epoch=1 a=31 b=1 c=137 d=1
CONT EVENT kind=DISCARDED_DMA us=29732396 episode=0 epoch=1 a=4096 b=0 c=2 d=0
DESC kind=VALIDATION_FAULT core=1 index=10 descriptor=3FFCB2E0 next=00000000 generation=1 nextGeneration=0 candidate=1 transaction=1 commonUs=29732148 anchorBefore=2838625395 anchorAfter=2838625521 a=31 b=1 c=137 d=1 e=1
Last CONT STATUS: {"us": "60620131", "state": "ACTIVE", "frames": "3769", "gray": "1256", "emitted": "1256", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "2", "maxReopen": "64", "maxAlignment": "77", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "1", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Descriptor trial C3

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C3_20261125_142805_961519+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C3_20261125_142805_961519+0000.json`

Descriptor analysis: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/descriptor_timing_20261125/live/C3_20261125_142805_961519+0000.descriptors.json`

Raw SHA-256: `63dbc806a8da30df6883ed305e5d801ba79dcf14ac10788c1e8db9bfc230c4e5`

Confirmed OFF interval 30.081905 s; startup/readiness PASS;
port_closed=True, serial_error=None, panic=False.

Candidate 1 / transaction 1 aligned descriptor
3FFCB2E0 generation 1. Queue Core 1,
entry 743715 us, return 743809 us
(shared timer), duration 94 us.
Queue-return-to-alignment age 28871950 us.
Armed-to-alignment snapshot age [28871960.370833, 28871961.895833] us.
Candidate 2 / transaction 1 aligned descriptor
3FFCB30C generation 2. Queue Core 1,
entry 753325 us, return 753333 us
(shared timer), duration 8 us.
Queue-return-to-alignment age 28878732 us.
Armed-to-alignment snapshot age [8084.762500, 8086.287500] us.

First handover identity/timing:
```json
{
  "candidate": 2,
  "transaction": 1,
  "core": 1,
  "completed": {
    "descriptor": "3FFCB30C",
    "generation": 2,
    "callback_common_us_bounds": [
      29623978.7125,
      29623980.2375
    ],
    "callback_anchor": "DISCARDED",
    "queue_core": 1,
    "queue_entry_common_us": 753325,
    "queue_return_common_us": 753333,
    "queue_call_us": 8,
    "queue_entry_to_callback_us_bounds": [
      28870653.7125,
      28870655.2375
    ],
    "queue_return_to_callback_us_bounds": [
      28870645.7125,
      28870647.2375
    ]
  },
  "next": {
    "descriptor": "3FFCB338",
    "generation": 3,
    "callback_common_us_bounds": [
      29640265.841666665,
      29640267.366666667
    ],
    "callback_anchor": "HANDOVER",
    "queue_core": 1,
    "queue_entry_common_us": 762815,
    "queue_return_common_us": 762823,
    "queue_call_us": 8,
    "queue_entry_to_callback_us_bounds": [
      28877450.841666665,
      28877452.366666667
    ],
    "queue_return_to_callback_us_bounds": [
      28877442.841666665,
      28877444.366666667
    ]
  },
  "deadline_start_cycle": 2816564599,
  "handover_entry_cycle": 2816575399,
  "callback_entry_cycle": 2816573201,
  "observation_cycle": 2816576403,
  "pre_reopen_cycle": 2816576467,
  "handover_entry_us": 45.0,
  "callback_entry_us": 35.84166666666667,
  "observation_us": 49.18333333333333,
  "pre_reopen_us": 49.45,
  "callback_to_observation_us": 13.341666666666667,
  "result_descriptor": "3FFCB30C",
  "spi_result": 0,
  "bits": 4096,
  "reopen_error": 0,
  "reopened": true,
  "reopen_us": 49.50833333333333
}
```

Queue/retrieval boundaries (common timer us; calling-core cycles retained in raw):

| Kind | Core | Descriptor | Entry us | Return us | Duration us |
| --- | ---: | --- | ---: | ---: | ---: |
| QUEUE | 1 | 3FFCB2E0 | 743715 | 743809 | 94 |
| QUEUE | 1 | 3FFCB30C | 753325 | 753333 | 8 |
| QUEUE | 1 | 3FFCB338 | 762815 | 762823 | 8 |
| QUEUE | 1 | 3FFCB364 | 772306 | 772315 | 9 |
| QUEUE | 1 | 3FFCB390 | 781799 | 781807 | 8 |
| QUEUE | 1 | 3FFCB3BC | 791289 | 791297 | 8 |
| QUEUE | 1 | 3FFCB3E8 | 800779 | 800787 | 8 |
| QUEUE | 1 | 3FFCB414 | 810275 | 810283 | 8 |
| GET_RESULT | 1 | 3FFCB2E0 | 29624095 | 29624127 | 32 |
| QUEUE | 1 | 3FFCB2E0 | 29624190 | 29624210 | 20 |
| GET_RESULT | 1 | 3FFCB30C | 29640302 | 29640304 | 2 |
| QUEUE | 0 | 3FFCB30C | 29640609 | 29640662 | 53 |
| QUEUE | 0 | 3FFCB338 | 29648620 | 29648632 | 12 |

Original result evidence:
```text
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29599821 episode=0 epoch=0 a=1 b=128 c=0 d=1
CONT EVENT kind=ALIGNED us=29615764 episode=0 epoch=0 a=19254 b=4175 c=2 d=77
CONT FIRST_HANDOVER transaction=1 candidate=2 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2816564599 handoverEntryCycle=2816575399 callbackEntryCycle=2816573201 generationSampleCycle=2816576403 finalPreReopenCycle=2816576467 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
CONT EVENT kind=WAITING_STARTUP_RETRY us=29624042 episode=0 epoch=1 a=0 b=0 c=0 d=0
CONT EVENT kind=VALIDATION_FAULT us=29624049 episode=0 epoch=1 a=31 b=1 c=135 d=1
CONT EVENT kind=DISCARDED_DMA us=29624240 episode=0 epoch=1 a=4096 b=0 c=2 d=0
DESC kind=VALIDATION_FAULT core=1 index=10 descriptor=3FFCB2E0 next=00000000 generation=1 nextGeneration=0 candidate=1 transaction=1 commonUs=29623996 anchorBefore=2812668424 anchorAfter=2812668550 a=31 b=1 c=135 d=1 e=1
Last CONT STATUS: {"us": "60495133", "state": "ACTIVE", "frames": "3767", "gray": "1255", "emitted": "1255", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "2", "maxReopen": "68", "maxAlignment": "77", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

### Interpretation, limitations and comparison to prior evidence

C1 failed accepted transaction 1/candidate 1, completing descriptor 3FFCB2E0
generation 1 and waiting for descriptor 3FFCB30C generation 2. Callback entry
86.804167 us was within deadline, but observation 100.145833 us was 35 cycles
late. No CS reopen/pre-reopen audit reached; 1/128/4096 row/dot/bits, SPI ESP_OK.
Original armed descriptor age at alignment was ~28.917969 s. The NEXT descriptor
had been queued at 0.753331 s and its callback occurred ~29.671468 s: the
~28.918137 s queue-to-callback interval includes intentional idle/earlier DMA
activity and must not be called driver queue-call latency. Initial descriptor
queue call itself was 94 us; other initial queue calls 8–9 us. Initial callback
occurred ~11–12 us BEFORE that queue call returned, a legitimate overlap.
Successful result retrieval was after handover and took 26 us, therefore cannot
explain the already late observation. No queue API call occurred in the
deadline-to-next-callback interval; the next descriptor was queued at startup.

C2/C3 first candidates both aligned descriptor 3FFCB2E0 generation 1 after
~28.978/28.872 s armed. Both had natural row-31 validation faults: DCLK 137/135
vs 128, RCLK=1, filtered RD=1, notifications=1. Existing recovery reclaimed
4096-bit DMA result, requeued the discarded descriptor on Core 1 and realigned
to descriptor 3FFCB30C generation 2. This descriptor had only been armed for
~8.083/~8.086 ms at the new alignment, despite still being ~29 seconds old
since queue return. Accepted transaction 1/candidate 2 then handed over to
3FFCB338 generation 3 with callback 35.416667/35.841667 us and successful
reopen 49.083333/49.508333 us. Both completed 30-second post-ALIGNED observation
windows; counters are last periodic samples, not atomic final dumps. Errors
remained 0 because the validation faults occurred before the first accepted
image; the actual fault/discard events are explicitly preserved above. No
intentional discard was added. No clean first-candidate success occurred in
this three-trial set.

All three measured next-callback-to-task-observation spans equal 3202 cycles
(13.341667 us). Handover marker is after callback by 2198 cycles, and then
observation follows 1004 cycles later. These are software points, not queue
entry or physical hardware-ready timestamps. The different total first- versus
retry-candidate timings are already present by callback entry. These data do
not separate driver dequeue/setup execution, interrupt pending/delivery,
callback return/task scheduling, cache effects or source waveform variation.
No direct SPI-ready/interrupt/dequeue probe was added. Core-0 worker requeue
latencies (first calls 52/53 us, next 12 us) are separate calls after accepted
handover; no later setup callback was retained for those queue instances, so
no worker-queue-to-callback interval is asserted.

Compared with the earlier same-day connected-idle trials (two failures with
callback ~103 us/observation ~116 us, one natural-discard success), this image
has one failure with ~86.8/100.15 us and two natural-discard successes. The
relative ordering supports investigating ARMED waiting time and the changed
initial-versus-recovery path rather than treating all queue age as the same.
It does not establish that descriptor age causes the failure or that a discard
is a fix. Added call wrappers/snapshots, static storage, call-site register/stack
and linked code/cache layout can alter execution despite identical callback
and fastReopen source. Record-bracket widths bound only the timer read; full
instrumentation overhead is not independently calibrated. No assumed overhead
was subtracted; old/new absolute latencies are not timing-equivalent controls.

All three trial startups/prerequisites verified; no watchdog/panic/new backtrace.
Initial relay ON. Runner final query and subsequent independent bounded Power
query verified ON. All ports closed; final lsof cu/tty aliases found no holder.
TTGO remains USB-powered with the instrumented diagnostic image. Original
firmware and historical evidence unchanged. Raw .txt, .json sidecars, descriptor
analyses, relay/serial event timestamps, exact source/tool/hash/build/upload/test
records and matched ELF/bin remain local under descriptor_timing_20261125/.

### Proposed controlled-discard comparison — REVIEW ONLY, NOT IMPLEMENTED

Prepare one runtime-selectable image with two explicit treatments, preserving
the instrumented baseline, connected-idle prerequisites, OFF interval, LCD,
watchdog and 100-us limit for accepted handovers. Alternate three trials per
treatment (six total), using the same reset/power procedure:
1. CONTROL: existing acquisition/recovery path, no deliberate discard. Retain
   natural first-candidate faults as results; do not exclude or retry them.
2. DISCARD_FIRST: exactly one clearly marked experimental first-candidate
   discard, using audited existing ownership-safe reclaim/realignment mechanics
   before any candidate is published. Record its descriptor/generation, clock/
   SPI length checks, reason and discarded byte/frame counts. Do not call this
   discarded candidate a passed deadline check. Require the next accepted
   candidate to meet every existing validation and 100-us handover check.

Before approval/implementation, specify the precise trigger and prove safe
CS/driver ownership/descriptor-generation handling. Stop on unsafe ownership
or missing prerequisites; never relax filtering/deadlines to force a result.
Compare candidate-1 faults, first accepted candidate, armed-to-alignment age,
next-callback/task/reopen timing and 30-second outcomes. A discard intervention
also changes descriptor identity, clock/CS history, interrupt/driver state and
recovery path: it is a test of that transition, not a pure isolation of idle
duration. If both variants fail or differ, waveform/driver-internal timing may
still be required. This proposal requires a separately authorized implementation
and live run. No behaviour-changing comparison was implemented or executed.


### Relay finishing-state preference — 2026-11-25T15:01:45.277282+00:00

User requested relay OFF by default. Sent explicit Power OFF with independent
fresh Power readback, then a second query confirmed OFF. Future tests should
finish with Fish Tales OFF unless the user explicitly specifies another final
state. This supersedes the earlier restore-initial preference for future work;
existing historical runner/evidence retains its original semantics and must
be configured or adapted to this preference before another live batch. No
Tasmota power-on configuration, firmware, serial connection or reset changed.


## 2026-11-25 — controlled first-candidate discard comparison: pre-implementation audit

User attached authorization covers one runtime-selectable image and six alternating
CONTROL/DISCARD_FIRST trials; final relay must be OFF. Preserve all prior evidence,
firmware and dirty work; no Git mutations/publication. Snapshots under
diagnostics/discard_compare_20261125/.

Safe trigger established before implementation: after candidate 1 passes every
existing row-31 clock/filtered-RD/notification check, CS is already HIGH and the
completed DMA candidate has not been published. DISCARD_FIRST consumes a one-shot
flag, records an explicit experimental-discard event, enters the existing waiting
state/epoch transition and schedules reclaim rather than calling fastReopen.
Neither frame/transaction publication nor a passing handover is credited.

Use existing contDiscard with experimental-only strict checks: successful get-result
must return the exact expected descriptor owned by this application, correct user
pointer, trans_len=4096 bits; wait at most existing 2 ms for exactly one setup
generation advance, require a different valid next descriptor with valid user.
Only then clear/reinitialize the application-owned reclaimed descriptor and queue
it. Require successful queue return. Keep CS HIGH until the existing genuine-clock
initialMarker and contOpen checks establish new alignment. Do not manufacture
alignment, clear PCNT or lower deadlines. Bound the experimental pending-reclaim
phase to 50 ms; disable zero-clock probing for this experimental reclaim. Any
unsafe pointer/generation/length/queue result or bounded-reclaim timeout is fatal
and ends the host batch. All normal recovery decisions remain unchanged.

Natural candidate-1 validation fault, timeout or dirty failed alignment suppresses
the experimental trigger; retain its original recovery and never discard another
candidate to obtain the intended treatment. CONTROL shares this image and takes
its original path. Variant acknowledgement is required before host power-on.
No deliberate-discard implementation or hardware action preceded this audit entry.

### Controlled-discard implementation and validation

Implemented one environment ttgo_tdisplay_dmd_replica_discard_compare, inheriting
the descriptor-trace/power-compare diagnostic, adding DMD_DISCARD_COMPARE.
Added portable discard_policy.h, runtime state/reporting, scripts/compare_discard.py
and exact-policy host tests. C selects CONTROL, D selects DISCARD_FIRST; both
map to network mode C (Loki/WebSocket connected idle, image sends disabled).
Variant acknowledgement is required before host power-on. Selection is immutable
for that boot. The two treatments share a single image.

The trigger is after all existing candidate-1 row-31 validation, with CS already
HIGH, before fastReopen. The explicit experimental candidate is never credited
a passed handover, accepted sequence or worker publication. The one-shot policy
excludes candidate 1 from publication after triggering. Natural candidate-1
validation failure, RCLK timeout or dirty failed alignment takes precedence,
records its disposition and suppresses deliberate discard of later candidates.
Strict experimental checks and 50-ms pending-reclaim bound implement the audit
above; only experimental reclaim suppresses zero-clock probing. Normal recovery
conditions and API arguments/order remain unchanged. Ownership/publication
failures stop the host batch even if ALIGNED was already printed.

Callbacks onSetup/onRow and fastReopen bodies match preserved source byte-for-byte.
Watchdog, 100-us deadline, LCD OFF, pins, SPI mode/driver configuration, original
buffer count/size, queue depth, priorities/core placement and network workload
unchanged. New source control branch and logging can still alter instruction/
cache/register timing; the current image is the control for this experiment.
No inference of calibrated instrumentation overhead is made.

The runner reuses power_compare.trial, verified Tasmota control and 15-s panic
drain. It explicitly observes 30 s from receipt of the first accepted-handover
PASS record (conservative later software receipt), rather than first ALIGNED.
First acceptance is bounded to 30 s after alignment; other bounds remain
readiness 90 s, signal 60 s, alignment 30 s; confirmed OFF minimum 30 s.
Planned order CONTROL1, DISCARD_FIRST1, CONTROL2, DISCARD_FIRST2, CONTROL3,
DISCARD_FIRST3; no replacement of natural-fault trials. Final policy is OFF
regardless of initial state; cleanup sends explicit OFF and performs fresh
readbacks. No TOGGLE, unbounded HTTP waits or blind write retries.

40 host tests PASS. Tests compile/execute the exact portable firmware policy
for variant parsing, one-shot eligibility, natural-fault precedence, discarded
candidate publication prohibition, strict completion/next-generation ownership
checks including wrap; host tests cover order, final OFF commands and batch
continuation for valid deadline failures versus ownership/panic stopping.
Final build PASS 3.695 s; RAM 75048 bytes, flash 887753 bytes. Python 3.12.2,
PlatformIO Core 6.1.13, espressif32 6.3.2, Arduino ESP32 2.0.9, Xtensa
8.4.0+2021r2-patch5, esptool 4.5.1, host clang++ for portable policy tests.
Existing TFT TOUCH_CS-not-defined warning in the full compile only; incremental
final compile had no new warnings/errors. Initial preparation-script path error
(TypeError joining strings) prevented installation of the new environment;
first build returned UnknownEnvNamesError. Corrected before hardware, preserved
initial-build-failure.log. No flash or trial occurred on that failed preparation.

Commands from experiments/esp32-dma-v4c:
```sh
export PATH=/Library/Frameworks/Python.framework/Versions/3.12/bin:$PATH
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_tdisplay_dmd_replica_discard_compare
python3 scripts/compare_discard.py --output diagnostics/discard_compare_20261125/dry-run --elf diagnostics/discard_compare_20261125/firmware.elf
python3 -u scripts/compare_discard.py --live --upload --output diagnostics/discard_compare_20261125/live --elf diagnostics/discard_compare_20261125/firmware.elf
```
Dry run queried OFF and made no switching/serial/reset/upload action. Live
verified CP2104 10C4:EA60 serial 02073BE4, free serial aliases and OFF before
normal scripts/upload.py --environment ttgo_tdisplay_dmd_replica_discard_compare
--port /dev/cu.usbserial-02073BE4 --confirm-upload. Upload succeeded in 56.721 s
with flash verification and normal upload reset; logging-before-RTS reset
performed separately for each attempted trial, DTR inactive, 115200 baud.
TTGO remains Mac-USB powered. Expected J603 level shifters, common ground and
27->32 jumper inferred unchanged, not physically re-inspected. No machine
diagnostic-pattern or Freezy receiver setting changes.

Tested SHA-256 values (all source/config/helper hashes in sha256.json):
- `src/main.cpp`: `455519b4f1fd17e2b005cb7c8c68b7a3b10bf77aefe552f039b656a9102bdfc9`
- `src/continuous_loop.h`: `4aa1754073ad3a23935f8e0c78f90dc1dc89253eff87e560f8d7fab2355b0ab6`
- `src/discard_policy.h`: `eb11d328d8bbc6f180fc4e27b5285067d281529751af8aa44913569582fb847a`
- `src/discard_runtime.h`: `b4540c014ed33356f5c4409dedfa07b4b749703ab358ad17896e9b574da88a84`
- `src/dmd_ws_sender.h`: `4debe208e15fa0fbf573aa6066326a041416ad4e40363890f56ac6c4c3394b99`
- `src/descriptor_trace.h`: `2fab2606ba5aba38231e0b78fe839ea5e4c952cb37c375678117bf9acb9dbbdc`
- `platformio.ini`: `6e45e93117e2d8dba8fa15ca2409fcdb135d3c530baa48cd16f6056163ee1193`
- `scripts/power_compare.py`: `e2d4de5b4fbb00e7821b749ef2101b9aad14e82e4a895609946ddcdfeb346b4c`
- `scripts/compare_discard.py`: `a6aaf047b638cb1999a7bd4e1936d4126f111bd923bc4d2c7b5aa4a4cfd4917a`
- `diagnostics/discard_compare_20261125/firmware.elf`: `7e7eb6e0089995866c24c1740c8476c6932ba6f8e681008f30a6748ee86ab520`
- `diagnostics/discard_compare_20261125/firmware.bin`: `e33509a1f1a1c952d546111fda64ce182615614ce3abc0211942c1633c8695fa`

### Actual trials: batch ended on startup panic

| Assigned trial | Startup/readiness | Actual path | Outcome | Candidate/tx | Callback us | Observation us | Reopen/worst us | Accepted/gray | Errors counter | Natural validation faults |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: |
| CONTROL1 | PASS | normal, no discard | 30-s observation complete | 1/1 | 75.541667 | 96.945833 | 97.270833/97.270833 | 3767/1255 | 0 | 0 |
| DISCARD_FIRST1 | FAILED before readiness | no trigger, no ON test command | INCOMPLETE startup interrupt watchdog | none | N/A | N/A | N/A | 0/0 | 0 (not a passing test) | none recorded |

CONTROL2/DISCARD_FIRST2/CONTROL3/DISCARD_FIRST3 were not started. No retry or
extra power cycling followed the startup panic. Exactly one valid power-on
trial and one incomplete startup attempt, not six completed comparisons.

### CONTROL1 evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/discard_compare_20261125/live/CONTROL1_20261125_151136_238372+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/discard_compare_20261125/live/CONTROL1_20261125_151136_238372+0000.json`

Raw SHA-256: `1e6e6dad7d505c81beeea8c49c302a35e96918725a577b2eb43a5c63124d6ebc`

port_closed=True, serial_error=None,
outcome=OBSERVED, panic=False.
Confirmed OFF interval 30.184468 s.

```text
DISCARD_COMPARE variant=CONTROL command=C
WS STATUS wifi=1 ready=1 attempts=1 connections=1 reconnects=0 sent=0 offlineDrops=0 queueDrops=0 staleDrops=0 sendDrops=0 dimensionErrors=0 startErrors=0
CONT EVENT kind=SIGNAL_RETURN us=29731834 episode=0 epoch=0 a=1 b=128 c=0 d=1
CONT EVENT kind=ALIGNED us=29741067 episode=0 epoch=0 a=6745 b=2054 c=1 d=64
CONT FIRST_HANDOVER transaction=1 candidate=1 outcome=PASS reason="handover passed" cyclesPerUs=240 deadlineStartCycle=2843081134 handoverEntryCycle=2843103397 callbackEntryCycle=2843099264 generationSampleCycle=2843104401 finalPreReopenCycle=2843104465 callbackSeen=1 preReopenReached=1 reopened=1 rowObserved=1 dotObserved=128 csHighDotObserved=0 bitsObserved=4096 spiResult=0
DISCARD SUMMARY fields: {"variant": "CONTROL", "disposition": "CONTROL", "deliberate": "0", "reclaimed": "0", "discardedCandidates": "0", "discardedBytes": "0"}
Last periodic status: {"us": "60602125", "state": "ACTIVE", "frames": "3767", "gray": "1255", "emitted": "1255", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "1", "attempts": "1", "maxReopen": "97", "maxAlignment": "64", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "2", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```
### DISCARD_FIRST1 evidence

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/discard_compare_20261125/live/DISCARD_FIRST1_20261125_151238_357731+0000.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/discard_compare_20261125/live/DISCARD_FIRST1_20261125_151238_357731+0000.json`

Raw SHA-256: `4925f4af6d20c7517b112a34c60ba26861738d76e90b4bd095701ae3c30ab353`

port_closed=True, serial_error=None,
outcome=INCOMPLETE, panic=True.

```text
DISCARD_COMPARE variant=DISCARD_FIRST command=D
Last periodic status: {"us": "13392152", "state": "WAITING", "frames": "0", "gray": "0", "emitted": "0", "crcLost": "0", "Errors": "0", "Losses": "0", "Recoveries": "0", "FilteredRD": "0", "attempts": "0", "maxReopen": "0", "maxAlignment": "0", "binaryDrops": "0", "rendererDrops": "0", "staleBinary": "0", "eventLost": "0", "partial": "0", "partialDiscarded": "0", "LCDn": "0", "LCDcrc": "00000000"}
```

CONTROL1 completed descriptor 3FFCB2FC generation
1 and handed over to 3FFCB328
generation 2. Armed-to-alignment snapshot age
[28997079.283333, 28997080.808333] us (~28.997080 s). Definition remains matched
setup callback to post-contOpen ALIGNED snapshot, not physical electrical idle.
Queue-return-to-alignment age 28997075 us.
First descriptor queue call 88 us, next descriptor queue call 8 us; successful
completion retrieval happened after handover. Detailed queue/retrieval boundaries,
calling cores, descriptor ages and reopen fields in CONTROL1 .descriptors.json.
Callback/observation/reopen measured relative to Core-1 deadline start, modulo
cycle arithmetic at 240 cycles/us; no cross-core cycle subtraction. Observation
was 96.945833 us; reopen 97.270833 us, margin 2.729167 us. First candidate
passed naturally with no validation fault/discard. Final counts are last periodic
samples rather than atomic final counts.

DISCARD_FIRST1 selected its assigned variant successfully, but during OFF
startup at ~1.02 s reported:
```text
Guru Meditation Error: Core  1 panic'ed (Interrupt wdt timeout on CPU1).
Core  1 was running in ISR context:
PC: 0x40081534
Backtrace: 0x40081531:0x3ffbf59c |<-CORRUPTED
```
No ready WS STATUS, SIGNAL_RETURN, ALIGNED, experiment trigger, reclaim or
accepted refresh was recorded in that attempt. No trial Power ON command was
sent; raw/event verification confirms this. Its zero counters are not evidence
of a clean run. The raw file includes complete emitted register dumps, the
explicitly corrupted Core-1 backtrace, valid-looking Core-0 backtrace, automatic
reboot and subsequent startup because serial remained open for the bounded
15-s drain. Do not confuse the post-reboot WAITING/status with readiness of the
original selected boot: no variant command was resent and no second test ran.

### Panic decoding and reset evidence

Matching ELF SHA-256
7e7eb6e0089995866c24c1740c8476c6932ba6f8e681008f30a6748ee86ab520
matches dump prefix `ELF file SHA256: 7e7eb6e008999586`.
Raw-matched decode is DISCARD_FIRST1_20261125_151238_357731+0000.decode.txt:
- Core-1 PC 0x40081534 -> gpio_intr_service, gpio.c:445.
- Core-1 backtrace PC 0x40081531 -> gpio_ll_clear_intr_status_high,
  gpio_ll.h:269, inlined in gpio_intr_service, gpio.c:443.
- Core-0 PC 0x40166b9e and backtrace 0x40166b9b -> esp_pm_impl_waiti /
  cpu_ll_waiti; 0x400e3db5 -> esp_vApplicationIdleHook; 0x4008d150 -> prvIdleTask.
- Supplemental EPC1 0x400e5247 -> uart_hal_write_txfifo, uart_hal_iram.c:35;
  A0 0x40084d4c -> _xt_lowint1, xtensa_vectors.S:1114. These register mappings
  do not reconstruct a valid Core-1 call chain.

Automatic restart emitted rst:0xc (SW_CPU_RESET), followed by firmware
resetReason=5, which the installed esp_system.h enum defines as
ESP_RST_INT_WDT. Initial explicit-reset boot was rst:0x1 / resetReason=1.
The retained trace resolves the sampled location in GPIO interrupt service
but the corrupted Core-1 stack prevents a reliable deeper caller chain. It
does not prove which signal/interrupt activity starved progress or establish
a cause in Wi-Fi, the selected treatment, UART or the discard implementation.
The deliberate-discard code had not been reached. A startup GPIO interrupt
problem merits investigation before resuming, without treating symbol
resolution as electrical waveform evidence.

### Conclusion and final relay

Comparison is INCOMPLETE: CONTROL has one valid completed trial; DISCARD_FIRST
has no valid power-on trial and no executed deliberate-discard transition.
There is no evidence here to conclude the controlled transition improved or
worsened capture. CONTROL1 also shows a ~29-s armed descriptor can pass in
this image; long armed duration alone is not a demonstrated deterministic
failure condition. Timing differs from prior images, so do not pool outcomes
as matched controls. The contemplated discard still changes descriptor identity,
CS/clock/interrupt history and recovery state as well as armed duration; it
would not isolate descriptor-age causality even if subsequent comparison passes.

Initial relay OFF. On batch stop, cleanup explicitly issued Power OFF and two
fresh queries confirmed OFF, independent of initial-state restoration. A later
bounded independent Power query also returned {"POWER":"OFF"}. All serial
ports/aliases free at final lsof check, no monitor left open. Actual final relay
OFF. TTGO remains USB-powered with the new diagnostic image. No additional
trial, reset, flash, firmware change or power cycle was performed after the
panic. No branch/commit/push/merge/PR or GitHub change. Prior images verified
against original hashes; original logs/evidence retained.

All local evidence under diagnostics/discard_compare_20261125/: before/tested
source snapshots, prior/new ELF/bin, hashes, build/tests/dry run/upload/console,
trial .txt/.json/.events.jsonl/.descriptors.json, results.json/results.csv,
panic decode, supplemental decode and final relay query. Raw files remain ignored.


### Startup GPIO attempt interrupted by power cut

User confirmed a power cut during preparation/upload. Initial upload log stops
at 44 percent with no verified success; no completed startup trial exists.
Recovery process inventory found no remaining runner/uploader. Explicit OFF
command and fresh readbacks verified final relay OFF. Preserve all interrupted
output directories. Treat any future run as a new batch with fresh OFF hold,
USB/port verification and full verified diagnostic upload before observations.
Prior successful firmware/source and historical evidence remain separate.


## 2026-11-25 — clean restart of OFF-only startup GPIO diagnostic

Power-cut-interrupted attempts retained separately. User authorized clean restart.
43 host tests and normal startup_gpio build passed; same diagnostic source/image
as prepared before interruption. Full upload completed successfully before trials.
Image extends descriptor_trace, not discard_compare; deliberate discard inactive.
No watchdog/interrupt trigger/filter/pull/deadline/buffer/priority mitigation.
ISR disassembly retained: added inline counter and first-eight read-only MMIO
snapshots, no added calls; existing notify/yield retained. Ordinary GPIO status
reads do not clear bits; W1TC/W1TS registers never written by instrumentation.
Core-1 snapshots before/after GPIO/SPI setup and interrupt attachment; deferred
Core-0 reporting. Actual driver disassembly and prior panic decode retained in
diagnostics/startup_gpio_20261125/. Prior PC resolves GPIO service/high status
clear; corrupted Core-1 backtrace does not identify source pin.

Command: PATH-selected Python 3.12.2 / PlatformIO 6.1.13;
`python3 -u scripts/startup_gpio.py --live --upload --output diagnostics/startup_gpio_restart_20261125/live --elf diagnostics/startup_gpio_20261125/firmware.elf`.
Environment ttgo_tdisplay_dmd_replica_startup_gpio, espressif32 6.3.2, Arduino
ESP32 2.0.9. Original build RAM 76648, flash 887709 bytes. Matching ELF/bin,
source/configuration hashes and source snapshot retained in startup_gpio_20261125.
Fresh CP2104 10C4:EA60 serial 02073BE4 verification, free port, explicit OFF
write/readback, >=30-s OFF hold even before upload. Each log opened before
one explicit RTS/EN reset, DTR/GPIO0 inactive. Fish Tales never commanded ON.

### Startup trial 1: NO_PANIC_OBSERVED

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup1_20261125_184128.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup1_20261125_184128.json`

SHA-256 `6508609b682f9b70cbab5364f7d2adac2c8b7e4d3f15f41bc0d8d91e786ee99c`. Confirmed OFF before reset 89.477 s.
30-second window; port_closed=True, serial_error=None.
Maximum reported RCLK entries 0.

```text
CONTINUOUS REPLICA enabled: no refresh limit; mode=MOVING core=1 CPU=240 MHz resetReason=1
GPIO_STAGE stage=POST_ATTACH core=1 commonUs=1106213 cycle=263364637 rows=0 enabled=0002000000 status0=00000000 status1=00000000 app0=00000000 app1=00000000 pro0=00000000 pro1=00000000 input0=08EDCAA9 input1=00000001
GPIO_CONFIG stage=POST_ATTACH pin=13 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=25 raw=00002080 type=1 enable=1
GPIO_CONFIG stage=POST_ATTACH pin=26 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=27 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=32 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=33 raw=00000000 type=0 enable=0
```
### Startup trial 2: NO_PANIC_OBSERVED

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup2_20261125_184159.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup2_20261125_184159.json`

SHA-256 `a04d68518a990a53e8a5bab3ac7e0652b3b5627336104fb5245be5abc49d5a88`. Confirmed OFF before reset 119.972 s.
30-second window; port_closed=True, serial_error=None.
Maximum reported RCLK entries 0.

```text
CONTINUOUS REPLICA enabled: no refresh limit; mode=MOVING core=1 CPU=240 MHz resetReason=1
GPIO_STAGE stage=POST_ATTACH core=1 commonUs=1106347 cycle=263396506 rows=0 enabled=0002000000 status0=00000000 status1=00000000 app0=00000000 app1=00000000 pro0=00000000 pro1=00000000 input0=08EDCAA9 input1=00000001
GPIO_CONFIG stage=POST_ATTACH pin=13 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=25 raw=00002080 type=1 enable=1
GPIO_CONFIG stage=POST_ATTACH pin=26 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=27 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=32 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=33 raw=00000000 type=0 enable=0
```
### Startup trial 3: NO_PANIC_OBSERVED

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup3_20261125_184229.txt`

Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_restart_20261125/live/startup3_20261125_184229.json`

SHA-256 `faafaca82b6b0fde81c8afc62c4180c3a0087ecb8cfdc7c7a948f67800ffdc24`. Confirmed OFF before reset 150.467 s.
30-second window; port_closed=True, serial_error=None.
Maximum reported RCLK entries 0.

```text
CONTINUOUS REPLICA enabled: no refresh limit; mode=MOVING core=1 CPU=240 MHz resetReason=1
GPIO_STAGE stage=POST_ATTACH core=1 commonUs=1106343 cycle=263395368 rows=0 enabled=0002000000 status0=00000000 status1=00000000 app0=00000000 app1=00000000 pro0=00000000 pro1=00000000 input0=08EDCAA9 input1=00000001
GPIO_CONFIG stage=POST_ATTACH pin=13 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=25 raw=00002080 type=1 enable=1
GPIO_CONFIG stage=POST_ATTACH pin=26 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=27 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=32 raw=00000000 type=0 enable=0
GPIO_CONFIG stage=POST_ATTACH pin=33 raw=00000000 type=0 enable=0
```

All three: no panic, no RCLK user-handler entry, no pending status in sampled
GPIO records. Only GPIO25 enabled, raw config 0x2080: rising type=1, APP/Core1
enable=1; GPIO13/26/27/32/33 disabled. Enabled mask 0x02000000. Thus no observed
interrupt storm during these settled-OFF windows. This does not establish the
prior watchdog cause or prove a fix. Status snapshots can miss brief pending
events; if SDK service never reaches onRow or UART/task reporting stalls, the
user counter/log cannot fully characterize that activity. DRAM samples do not
survive reset unless printed. Instrumentation and extra UART output shift startup
timing; overhead is not calibrated. No SDK handler was modified.

Wi-Fi associated (wifi=1), but WebSocket never became ready: ready=0, connections=0,
with connection attempts recorded. No networking-ready prerequisite was used
to suppress startup panic classification. These runs therefore do not establish
behaviour with the prior connected-idle state. No new panic required decoding.
Initial/final relay OFF; cleanup sent explicit OFF with independent queries;
additional query returned OFF. Port released. No Git branch/commit/push/PR changes.

Smallest next reviewable experiment: verify the existing receiver is available,
then repeat the same OFF-only image and timing with TTGO-confirmed connected-idle
network state, retaining a panic regardless of readiness. Do not change GPIO
configuration or add filtering. This separates a known unfulfilled condition
before proposing hardware/interrupt mitigations. A later separate comparison of
short versus settled OFF intervals may be useful, but requires new power-cycle
authorization and is not performed here.


## 2026-11-25 — OFF-only startup GPIO repeat with receiver running

User confirmed receiving PC/dmdext WebSocket receiver running and explicitly
authorized three new 30-second OFF-only startup trials. Existing startup GPIO
image reused, no build/flash/firmware changes. Verified src/main.cpp, startup_gpio.h,
platformio.ini and startup_gpio.py match preserved startup diagnostic hashes.
Command: Python 3.12.2 `scripts/startup_gpio.py --live --output
diagnostics/startup_gpio_receiver_on_20261125 --elf
diagnostics/startup_gpio_20261125/firmware.elf`.
Fresh explicit Power OFF/readback, >=30-s confirmed OFF hold, USB CP2104
10C4:EA60 serial 02073BE4 verification/free port per trial, raw logging before
one explicit RTS/EN reset each; GPIO0 inactive. No Power ON issued.

Trial 1: NO_PANIC_OBSERVED; 30 seconds; confirmed OFF before reset
30.234 s; TTGO wifi=1 ready=1; zero RCLK entries,
zero pending status in all periodic snapshots; port_closed=True.
Raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup1_20261125_185248.txt`
Sidecar `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup1_20261125_185248.json`
SHA-256 `4003e8651646898d93a49ed28e8569b548f664549cd7aca905ee56029769da73`.

Trial 2: NO_PANIC_OBSERVED; 30 seconds; confirmed OFF before reset
60.629 s; TTGO wifi=1 ready=1; zero RCLK entries,
zero pending status in all periodic snapshots; port_closed=True.
Raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup2_20261125_185318.txt`
Sidecar `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup2_20261125_185318.json`
SHA-256 `f5f794937650eb8abc88354ef0314625e04264c335fff3d14bd320b362908b6d`.

Trial 3: NO_PANIC_OBSERVED; 30 seconds; confirmed OFF before reset
90.981 s; TTGO wifi=1 ready=1; zero RCLK entries,
zero pending status in all periodic snapshots; port_closed=True.
Raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup3_20261125_185349.txt`
Sidecar `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/startup_gpio_receiver_on_20261125/startup3_20261125_185349.json`
SHA-256 `0cb008c0074a95d551cadeef77d12b16181f57f2feafecc463ff26c752b6a7ea`.

All three POST_ATTACH snapshots show only GPIO25 enabled for rising-edge
interrupts on APP/Core1 (raw 0x2080, type=1, enable=1); relevant GPIO13/26/27/32/33
disabled. No panic/unexpected reboot; no new panic decode required. WebSocket
ready in all three boots, image sends remain disabled. Thus the missing receiver
condition from the earlier batch is resolved, but the prior watchdog did not
reproduce even with connected-idle networking during settled-OFF startup.
This does not prove the fault fixed or exclude transient interrupts outside
sampled status windows. Counter only covers the user RCLK handler, not SDK
service paths that never dispatch it. Instrumentation/UART overhead remains
uncalibrated; source waveforms are not measured.

Initial/final relay OFF; cleanup explicitly set OFF with fresh readbacks. All
ports released. Existing evidence retained, no Git mutations/publication.
Smallest next separately authorized comparison: hold this same image/network
state constant and compare long-settled OFF with startup shortly after a
verified ON-to-OFF transition, capturing the turn-off transient and fresh boot.
This needs new machine-power-cycle authorization; not performed here. It would
test a condition absent from both quiet OFF-only batches before GPIO mitigation.


## 2026-11-25 — ON-to-OFF transition comparison: stopped before first test reset

User authorized six alternating SETTLED/RECENT trials, same startup GPIO image,
60-s ON exposure and >=30-s versus ~1-s OFF-to-reset delays, final OFF.
Custom saved runner attaches without an explicit reset, continuously captures
serial, requires TTGO WS ready before ON, and preserves preparation activity.
Opening a port may pulse control lines; initial captured resetReason=1 is not
an intentionally commanded test reset. No firmware changes/upload.

SETTLED1 reached WebSocket readiness, ON confirmed 2026-11-25T18:57:17.279719+00:00, then OFF
confirmed 2026-11-25T18:58:17.502861+00:00 after the 60-s exposure. A watchdog occurred during
the OFF settling wait, BEFORE any explicit test reset. Thus this is a power-off
transition/preparation failure, not a completed settled-startup trial or a
settled-versus-recent comparison. No explicit test reset was issued. First panic
stopped the batch; the fixed 15-s drain captured several automatic watchdog
reboots without host reselection/reset. Remaining five trials not started.

Raw: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/off_transition_20261125/SETTLED1_20261125_185710.txt`
Sidecar: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/off_transition_20261125/SETTLED1_20261125_185710.json`
SHA-256 `f297cd27b277b14c4f49e1d2c237cafb0467eb0730012322f04d1b58303940fe`. Port closed=True.
Decode: `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/off_transition_20261125/SETTLED1_20261125_185710.decode.txt`.
Matching preserved ELF SHA-256
37860c90cfcfa539982366496f8c1ef27358748c319ac0b99b6cc7d76386c30c;
all four printed ELF hashes match its prefix. Initial panic PCs resolve to
_xt_lowint1; EPC1 resolves uart_hal_write_txfifo. Subsequent automatic-reboot
panics also sample gpio_intr_service/high-status clearing. Core-0 PCs resolve
to idle/esp_pm_impl_waiti. Corrupted backtraces cannot establish a complete
Core-1 caller chain or electrical source. Reset reason 5 after automatic reboots
confirms interrupt watchdog. Counter values after a reboot belong to that new
boot and must not be compared directly with pre-power-off counts.

Observation strengthens association with recent ON-to-OFF transition: panic
reproduced without an explicit ESP32 reset after OFF, unlike quiet settled-OFF
batches. It does not identify the source pin, prove interrupt storm, or establish
that reset timing alone is causal. No mitigation implemented. Next reviewable
step is analyse pre-OFF versus first-panic GPIO records and correlate source
waveforms around turn-off, before further power cycles or changing interrupts.

Initial OFF, cleanup explicitly commanded and verified OFF. No additional
power cycle, trial, upload or explicit reset after first panic. Raw relay/serial
events, runner, console and matching diagnostic ELF remain local. No GitHub
changes.


### Read-only analysis of first power-off panic

Analysed raw SETTLED1_20261125_185710.txt and its host serial/relay event
sidecars, restricted to BEFORE the first Guru Meditation; later reboot counters
were excluded. No port opened, reset or power command in this analysis.

Last five handler-rate samples: 3906.2, 3906.4, 3906.6, 3907.0, 3906.7 entries/s,
consistent with the active 128x32 stream row rate, not an observed rate surge.
Last GPIO_RATE at ESP commonUs=66636217: rows=235637, deltaRows=4102 over
1050004 us, all raw/app pending status zero. Instantaneous levels: SDATA13=1,
RCLK25=1, RD26=0, CS_OUT27=0, CS_IN32=0, DCLK33=1. These are an active-stream
snapshot and do not establish sustained OFF levels or electrical pulse shape.
Only GPIO25 had been enabled for rising-edge Core-1 GPIO interrupts in the
initial POST_ATTACH snapshot; configuration was not resampled at power-off.

Core-1 events: WAITING_OUTAGE us=66646962; SIGNAL_LOSS us=66646969;
DISCARDED_DMA us=66647062, bits=410 (partial transaction), probe=0, generation=7361.
Thus the existing signal-loss path ran, reclaimed a partial DMA transaction,
and then the interrupt watchdog occurred. No further GPIO_RATE before panic:
there is no measured post-loss handler rate, so an interrupt storm remains
unproven rather than excluded. The first eight ISR snapshots were consumed
near initial signal return and do not sample the power-off transition.

Mac times: Power OFF command started 18:58:17.350337 GMT, fresh OFF query
completed ~18:58:17.502861; first panic line RECEIVED 18:58:18.274760, ~0.924 s
after command start and ~0.772 s after verified readback. These are host receipt
intervals including UART buffering/transport; not ESP exception-entry timing.
No explicit test reset occurred. Last CONT before loss ACTIVE frames=7348,
gray=2449, Errors/Losses/Recoveries=0; final emitted GRAY n=2453 includes
candidates7357..7359. Status/GRAY are asynchronous, not an atomic final counter.

Consequence: the evidence locates the failure AFTER detected signal loss and
partial-DMA reclaim, but lacks GPIO activity observations in the final gap.
Smallest next proposed measurement is retain a bounded rolling ISR history
(or arm a short post-loss sampling window) and capture read-only GPIO status/
configuration immediately after signal loss/reclaim, with all normal checks/
watchdog/interrupt enables unchanged. Deferred output must avoid adding UART
work in the ISR; retained evidence across panic may require separately reviewed
reset-retained storage. External RD/RCLK/DCLK/CS waveforms would be stronger
electrical evidence. No mitigation or additional hardware test implemented.


## 2026-11-25 — rolling signal-loss GPIO diagnostic prepared, no hardware run

User requested the proposed missing-interval diagnostic. Preserved current
source/config/scripts and prior ELF/bin under diagnostics/gpio_loss_window_20261125.
New environment ttgo_tdisplay_dmd_replica_gpio_loss_window extends startup_gpio,
not discard_compare. Added continuously rolling last-16 RCLK handler snapshots
(cycle/status/input0/input1). At first silent signal loss, after existing CS HIGH
write, freeze the pre-loss ring and capture the first 16 further handler entries.
Read-only full GPIO snapshots also taken at signal loss and successful reclaim.
Counter/configuration/recovery/watchdog/deadline settings unchanged. Core-0
report defers until 16 post-loss entries or 100 ms have elapsed. No ISR printing,
allocation, locks, GPIO configuration/status writes or added driver calls.

43 existing host tests pass; build PASS 9.425 s, flash 888413 bytes. Matching
ELF/bin and source/config hashes saved locally. Existing tests do not constitute
a dedicated concurrency/overhead validation of the new ring; review/inspection
was used for single-Core-1 ISR producer, Core-1 task freeze and acquire/release
Core-0 deferred reader. Storage is DRAM only; unprinted evidence can be lost at
panic/reset or UART starvation. This is not reset-retained crash storage and
that limitation must remain explicit in any live result. Ring measures only
onRow dispatch, not SDK service activity which never invokes onRow. Additional
MMIO accesses every row alter timing; overhead uncalibrated.

No upload, reset, port open or relay action performed. Proposed live scope for
explicit approval: upload this image, one connected-idle 60-s machine-ON exposure,
then OFF while logging continuously, no explicit ESP reset after OFF; observe
up to 30 s or first panic plus bounded 15-s drain, finish verified OFF. Do not
resume the six-trial comparison.


### Rolling-loss-window hardware test — 2026-11-25

User explicitly authorized upload and ONE connected-idle 60-s ON exposure,
then OFF without ESP reset; stop first panic plus 15-s drain, finish OFF.
Matching new image uploaded successfully via verified CP2104 helper; raw logging
attached without an explicit reset and receiver readiness verified before ON.
ON confirmed 2026-11-25T19:08:36.590002+00:00, OFF confirmed 2026-11-25T19:09:36.830295+00:00. No explicit reset after
OFF. Watchdog reproduced; test stopped, fixed drain retained automatic reboots.

Raw `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/gpio_loss_window_20261125/live/TRANSITION1_20261125_190829.txt`
Sidecar `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/gpio_loss_window_20261125/live/TRANSITION1_20261125_190829.json`
Decode `/Users/michaellewis/Documents/PlatformIO/Projects/Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/gpio_loss_window_20261125/live/TRANSITION1_20261125_190829.decode.txt`
SHA-256 `3ebbb2a8c963178d8ede8d052f9b7d867ec8944efb09710c93a914b2e3a9e431`. Printed ELF hash matches preserved new ELF.
Port closed=True; actual final relay OFF.

New direct observations before FIRST panic: pre-loss ring has 16 handler
entries spaced exactly 61434 Core-1 cycles (255.975 us at 240 MHz; ~3906.6/s).
Post-loss first 16 entries spaced exactly 600 cycles (2.5 us; ~400000/s),
~102.4x faster. All retained handler samples have GPIO.status=0x02000000
(GPIO25), and input0 toggles GPIO25 in multiple samples. The full enabled
mask at SIGNAL_LOSS and AFTER_RECLAIM remained 0x02000000; GPIO25 rising type1
and Core1 enable1 unchanged. Read-only task snapshots at both points showed
zero pending status, illustrating that sparse task reads missed the later burst.

SIGNAL_LOSS snapshot commonUs=66647685; AFTER_RECLAIM=66647938. Loss-window
anchor commonUs=66647673; first post-loss ISR cycle 3116293513 versus loss
snapshot cycle3109081768: ~30.049 ms later, using same-core cycle subtraction.
Retained ring spans only the first 37.5 us of the burst, not its entire duration.
This is direct evidence of rapid RCLK user-handler dispatch, unlike previous
zero/pending task snapshots. It supports an interrupt-storm hypothesis but
does not prove physical pulse frequency: service/retriggering, input waveform
noise and electrical power-down behaviour still require discrimination.
The MMIO sampling overhead could itself limit spacing; do not interpret the
2.5-us interval as calibrated electrical DCLK/RCLK edge timing.

No mitigation, watchdog/deadline/filter/interrupt configuration change.
DRAM window successfully printed before panic here; unprinted later activity
remains unavailable. Reboot samples belong to new boots, not pre-panic window.
Next separately reviewable test: correlate level-shifted GPIO25/RCLK and source
power-down waveform with the burst; inspect whether input transitions or
pending-service behaviour explains dispatch. Any filtering, masking, pull or
handler-yield change remains a separate experiment. Prior firmware/evidence
preserved, no six-trial comparison resumed, no GitHub changes.

## 2026-11-27 — Fish Tales live WebSocket with corrected wiring (GMT)

The user reported the corrected pins were in place. The firmware pin
assignments remained RD=26, RCLK=25, DCLK=33, SDATA=13, and local CS
jumper GPIO27 to GPIO32. The Mac confirmed HTTP 101 from the same Windows
Freezy receiver at 192.0.2.1:8765/dmd before uploading. Built with
`sh scripts/build.sh ttgo_tdisplay_dmd_replica_ws_phase_diag`, then uploaded
with the same environment via `scripts/upload.py --port
/dev/cu.usbserial-02073BE4 --confirm-upload` with verified CP2104 identity.
Build and source/app hashes, upload and relay logs, runner scripts, raw
capture and metadata are in `diagnostics/ws_correct_pins_20261127/`.
The run used `PYTHONPATH=scripts python3 capture_phase.py trial1` with
115200 baud and RTS reset. Readback verified initial OFF, ON at
09:41:06.655571, and final OFF. Serial closed before final OFF, so the
power-down interval was outside this capture.

Raw `diagnostics/ws_correct_pins_20261127/trial1_094059_341249+0000.txt`,
SHA-256 `891aaebe589beea37b0d84c71a75eb75892c6b77c3c8f331e06dc89362038cd3`.
LCD off, Wi-Fi up with zero client attempts before power-on. First gray at
6.796579 s; CONNECTING 18.354182 s, CONNECTED_IDLE 18.414951 s,
STREAMING 30.920203 s. One recoverable row-31 dot mismatch during connection
(137 vs 128), gray resumed at 18.428109 s. User confirmed live attract-mode
frames on Windows. Final ACTIVE telemetry at 93.460239 s gives 62.540036 s
after sends enabled. Latest counters: 10,581 refreshes, 3,526 grayscale
records, 2,443 WebSocket sends (5-second report cadence), one capture
error/recovery, zero signal losses, record losses, or reported send drops,
and no terminal deadline failure. Phase maxima Wi-Fi only / connecting /
connected idle / streaming: 20,583 / 23,262 / 19,376 / 22,774 cycles at
240 MHz (85.763 / 96.925 / 80.733 / 94.892 µs). One successful timed window.

## 2026-11-27 — Windows idle display startup check (GMT)

Freezy returned HTTP 101 before verified CP2104 upload of
`ttgo_tdisplay_dmd_replica_ws_idle_display` using the standard upload
helper. Prior corrected J603 GPIO wiring was assumed. Build hashes,
upload and relay evidence, raw captures and sidecars are in
`diagnostics/ws_idle_display_20261127/`. Upload log `upload.lC3DG8`.

At 11:01:08, attached at 115200 baud with no requested reset while the relay
was ON. Raw `attach_110108_992990+0000.txt`, SHA-256
`b636048c7aa85a8204cfc42cbb9187e81dfb3e5c7a155f46f229a2402b719577`.
The capture includes a power-on boot banner; serial attachment may affect
control lines. The TTGO reached 17 refreshes, five grayscale frames,
one validation error/recovery, zero signal losses, one stale binary and
79 µs maximum successful reopen. Transaction 18/candidate 19 stopped
when the callback was not observed, at 24,014 cycles (100.058 µs at
240 MHz). Final row/dot/bits 1/128/4096, SPI ESP_OK; no CS-high dot audit.
Wi-Fi associated, zero WebSocket attempts or sends. No serial commands.

User authorized relay OFF, RTS reset with Fish Tales off, then ON once
ready. The capture helper used 115200 baud, same J603 setup and an explicit
RTS reset with the relay verified OFF. Raw `restart_110146_846544+0000.txt`,
SHA-256 `c09955f1aaa8a0a3dfcbc0f3425099b4eabf5c41785199bff54ff93bf3949d9b`.
Fifteen Core-1 interrupt watchdog messages across boots. Continuous
startup entered but did not reach marker 22 or Wi-Fi ready. Zero observed
capture frames, no send commands or DMD output. Closed both captures
cleanly. Did not issue ON during the controlled restart because startup
never reached readiness. Final relay readback OFF. Animation and
live-to-idle transition remain unverified with this image.

### Restore and retest the successful streaming image — 2026-11-27 (GMT)

Reconstructed the pre-animation source by reversing the animation patch in
a private copy. All recorded baseline source/config hashes matched. The
rebuild at the original project path reproduced the successful app SHA-256
`9c264cfae04ba42eb892c4f7f6bde046c419489177ceccf387f865b7d5beaf16`,
verified again after the upload. Current animation source/config restored
byte-for-byte after the build and upload. Freezy answered HTTP 101 and the
Tasmota relay read OFF before upload. Used the verified upload helper with
`ttgo_tdisplay_dmd_replica_ws_phase_diag`, CP2104 serial 02073BE4,
and initialized a 115200 baud capture with RTS reset. Saved commands,
build, upload and relay evidence under `diagnostics/ws_restore_20261127/`.

Raw `baseline_110947_029409+0000.txt`, SHA-256
`5aa859c8156e8d27637569d04d64ced8b24b12c7595c6502a74086183cf3fb0d`.
J603 wiring assumed the same corrected setup. Twelve Core-1 interrupt
watchdog messages with Fish Tales off. Startup reached marker 20 but did
not reach marker 22 or Wi-Fi ready. Zero observed refreshes or gray frames;
no CRC, handover result or WebSocket send evidence. Power-on and the live
window were blocked by boot readiness. Zero serial commands. Port closed
and final relay verified OFF. The prior image remains flashed. The same
off-state watchdog occurs on the byte-identical prior image and the
animation image, so the animation is not required to reproduce it.

### Rigol GPIO25 reset correlation — 2026-11-27 (GMT)

User authorized testing with the probes left in place. The prior probe
mapping identifies Rigol DS1054Z CH1 as level-shifted RCLK/GPIO25 and CH4
as level-shifted DCLK/GPIO33. Relay verified OFF before and after. Used
the existing LAN scope helper, verified CP2104, 115200 baud and explicit
RTS reset, with the previously restored phase diagnostic image (recorded
app SHA-256 9c264cfae04ba42eb892c4f7f6bde046c419489177ceccf387f865b7d5beaf16).
No flash, wiring or machine-power changes. Raw waveforms, SCPI preambles,
host timestamps, scripts, serial bytes and hashes are preserved under
`diagnostics/gpio25_scope_reset_20261127/`.

The `forced/` run verified WAIT then forced the Rigol's 6 s single shot
at 0.5 s/div. Host RTS assertion/release were recorded roughly 0.2/0.3 s
after the force command. EN was not probed, so alignment is approximate.
The 6 s record has 3,000,000 samples per channel at 2 µs intervals. At
1.5 V offline threshold, CH1 had 893,010 rising crossings and CH4 893,097.
Crossings were present in every 0.5 s bin, including the pretrigger part.
An independent completed off-state record under `retry/` had 630,859
CH1 and 630,860 CH4 rising crossings. Those long records undersample the
fast waveform and the counts are not physical edge-rate estimates.

The subsequent 24 ms CH1 capture at 8 ns intervals had 816,043 rising
crossings at each of 0.8, 1.5 and 2.5 V. Adjacent sampled crossings were
24 or 32 ns apart, about 34 million observed crossings/s over the window.
This is scope-observed activity, not the ESP interrupt rate. Probe
grounding, pickup and common coupling remain possible. The high-resolution
CH4 download timed out; the paired long records were saved. Failed arming
attempts and the other serial-only reset attempt are included.

The paired serial log reached continuous setup marker 20 and produced
four Core-1 interrupt watchdog messages without marker 22, Wi-Fi ready,
valid refreshes, grayscale CRC or WebSocket sends. Port closed. The
off-state scope evidence supports electrical activity contributing to
the watchdog. It does not locate the physical source or establish why
the earlier successful boot differed.

## 2026-12-08 — Development reconciliation

Archived the unpublished diagnostic source, test helpers and journal changes
on the reconciliation branch. Host tests and compile-only checks passed.
The original Freezy, GPIO, timing and power evidence remains under the
original worktree's diagnostics directory. See the
[reconciliation report](../../../docs/DEVELOPMENT_RECONCILIATION_2026-12-08.md)
for build configurations, evidence and remaining cabinet validation.
