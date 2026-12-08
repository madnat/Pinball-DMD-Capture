# Engineering journal

## 26 November 2026 — separate live mirror application built

User requested an app to mirror the physical DMD to the now-working dmdext receiver. Prepared separate project from the existing attract-sequence V4c source. Enabled continuous capture, filtered validation, genuine-fault recovery and WebSocket export; disabled LCD rendering. Added an identifying startup banner and new build environment. No capture, decoder, network algorithm, watchdog or deadline change. Updated copied upload helper to accept/default to the new environment. Original investigation and pattern app preserved.

Receiver target is dmdext 2.5.1 SNAPSHOT r21, reported working by user after 2.5.0 crashed with a zero-size frame. Compatibility is based on the same sender packet format; no new hardware capture or PC display verification has been performed with this image.

43 host tests PASS; PlatformIO Core 6.1.13 build PASS in 6.66 s. Static RAM 68040 bytes; flash 882841 bytes. Preserved binary, matching ELF, source provenance and SHA-256 hashes locally in diagnostics. Host tests do not establish hardware timing reliability.

Known OFF/startup and signal-loss interrupt watchdog remains unresolved, as do occasional first-transaction deadline failures. Three-refresh grayscale reconstruction phase remains unverified. Live mirror should be evaluated as an experimental capture app.

No upload, serial access, reset, relay change or GitHub action performed for this request. Machine state was not queried; no claim of verified final relay state. Prior pattern firmware remains installed.

## 26 November 2026 — first live mirror test

User authorized live testing. Verified CP2104 10C4:EA60 serial 02073BE4, both serial aliases free, receiver HTTP endpoint responding, initial relay OFF. Upload passed in 56.11 s, image hash verified by esptool. Upload rebuilt the image; preserved the actual uploaded firmware and matching ELF separately as diagnostics/live-upload-firmware.bin and .elf with hashes.

One explicit serial reset. Fresh WAITING_STARTUP and WS STATUS wifi=1 ready=1 before power-on, with at least 30 seconds confirmed OFF. Power ON readback 13:50:16.091731 UTC. SIGNAL_RETURN us=29632707 and ALIGNED us=29642096. Candidate 1 / transaction 1 failed: SPI setup callback observed too late. Callback deadline-relative 94.554167 us; task observation / handover 117.600 us, over the 100 us deadline. Reopen not reached; maxReopen=0 therefore does not represent a successful handover. Accepted refreshes=0, gray=0, WebSocket sent=0. No watchdog panic observed. The PC connection was ready, but this test did not verify live display output.

Preserved raw live_mirror_20261126_134945.txt and JSON sidecar. SHA-256 00f824cc946d1db1c7625b275dd3658cfbf04173d47b831ed405262af7370b82. Existing continuous analyser rejected the fatal capture with exact error `ValueError: reset, crash or fatal capture stop in test`; manually extracted failure evidence is in matching .analysis.json/.txt.

Runner alignment-marker detection was corrected after launch (event=ALIGNED versus actual kind=ALIGNED). The launched trial stopped on its independent FATAL detector, so that defect did not change this outcome; no repeat trial was performed. Serial drained for 15 s before OFF and 15 s afterward. Final OFF readback 13:50:31.355920 UTC; port closed true at 13:50:46.421709. Firmware remains installed, no GitHub changes.

## 26 November 2026 — staged streaming startup trial

Implemented startup gate: connect and send dimensions, then suppress image delivery until eight valid consecutive grayscale images in one epoch/connection (~200 ms). Settling images discarded, no added replay buffer. Decoder epoch and connection changes restart settling. Capture deadline, watchdog, LCD-off behaviour and capture algorithms unchanged. Added host test covering threshold, recovery epoch and connection resets. 44 host tests passed; build succeeded in 6.86 s. Preserved prior image and source, new matching ELF/bin, source hashes and upload/build logs under diagnostics/staged_start.

One authorized live trial. Initial OFF, USB CP2104 10C4:EA60 serial 02073BE4 verified free, receiver reachable. Fresh staged banner, WAITING and TTGO WS-ready verified. At least 30 seconds OFF before ON. ALIGNED then candidate 1 / transaction 1 fatal: SPI setup callback observed too late. Callback 91.241667 us; task observation 104.570833 us versus 100 us. Reopen not reached, maxReopen=0; accepted refreshes=0, grayscale=0, sent=0. Streaming gate never opened. No watchdog panic. Delayed frame transmission did not resolve this first-handover failure; active network background and capture timing remain unisolated. No repeat power cycles.

Raw /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/staged_mirror_20261126_135723.txt; sidecar /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/staged_mirror_20261126_135723.json; SHA-256 f4c8e0dbc75e978f83312548b2d6e1f05554b7b82e02a9d837dcdf0dbfa2385d. Existing analyser rejected fatal capture: ValueError: reset, crash or fatal capture stop in test. Failure trace and manual cycle-derived analysis in matching .analysis.json. Final relay OFF verified, serial closed=True. New staged firmware remains installed. No GitHub changes.

## 26 November 2026 — capture first, radio later trial

User authorized comparison. Explicit WIFI_OFF at startup, then Core-0 Wi-Fi initialization only after eight valid grayscale images in one capture epoch. Connection-specific settling gate retained. No capture algorithm, watchdog, deadline or LCD setting change. Existing StreamGate tests cover the same threshold/epoch transitions; all 44 tests pass. Build PASS 3.83 s, authorized upload PASS; prior firmware/source and new matching ELF/bin plus SHA-256 manifests preserved under diagnostics/radio_late.

Verified free CP2104 identity 10C4:EA60 serial 02073BE4, initial relay OFF and receiver endpoint reachable. One reset, fresh wifiMode=0 boot marker and WAITING, >=30 s confirmed OFF, one ON transition. First handover PASSED: callback 71.054167 us, task observation 84.375000 us, final pre-reopen 84.650000 us. Eight valid gray images generated before radio request us=29838445. Validation fault at us=29855038 (+16.593 ms): row slot9, 132 DCLK edges. Recovery reclaimed partial DMA and realigned. Transaction33 candidate34 then fatal: SPI setup callback not observed by deadline; callbackSeen=0, handover100.075 us. Deferred FATAL event us=29957292 (+118.847 ms after radio request), not calibrated exception-entry timestamp.

Final status frames32 gray10 Errors1 Recoveries1 maxReopen84, sent0. Gray9/10 emitted after FATAL from recovered epoch; asynchronous counters do not imply ten uninterrupted pre-fatal images. Wi-Fi/WS readiness observed after capture stopped. No watchdog panic and no image streaming. This moves failure beyond first handover in one trial and identifies network-startup transition for controlled follow-up; it does not prove causality or repeatability.

Raw /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/radio_late_20261126_140135.txt; sidecar /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/radio_late_20261126_140135.json; SHA-256 7dbabddecf9164d1dab1e7a2a3ebaf53706b1abf5c20766fceabe0bad528d49c. Matching .analysis.json contains full failure snapshot and limitations. Existing analyser rejected fatal log with `ValueError: reset, crash or fatal capture stop in test`; manual cycle analysis used. Serial drained before and after OFF. Final relay verified OFF, port_closed=True. No repeated cycles, firmware remains installed, no GitHub changes.

## 26 November 2026 — 60-second isolation sequence, stopped at Wi-Fi transition

User authorized OFF baseline, Wi-Fi-only, idle WebSocket, streaming progression, each 60 s, stopping first fault. Added explicit serial w/c/s control; no automatic radio start. Capture deadline, watchdog and LCD-off unchanged. 44 existing host tests pass; build PASS 3.83 s; upload PASS. Prior and matching current image/ELF, source hashes, build/upload/runner logs under diagnostics/partition_stages.

Initial OFF, receiver HTTP reachable, CP2104 10C4:EA60 serial02073BE4 free. One reset, fresh wifiMode0 and WAITING; >=30 s OFF then one ON. Host baseline observed 60.018 s and last periodic snapshot ACTIVE frames7234 gray2411 Errors0 maxReopen80 us. HOWEVER first validation fault was recorded at ESP us89699362, 60.094445 s after ALIGNED us29604917, BEFORE Wi-Fi command us89710295 by 10.933 ms. Row slot6 DCLK131 versus128. WAITING_OUTAGE snapshot frames7336 gray2445. The host processed the deferred validation record during transition, after already writing w. Firmware accepted w despite the prior fault. Thus the original sidecar's host-stage passed label must not be described as a clean fault-free pre-network run. Original raw log/sidecar retained unchanged; this correction and the .analysis.json are authoritative interpretation.

Radio request us89710382; another validation fault row slot24 DCLK159, recovery, then fatal transaction7347 candidate7349: SPI setup callback not observed by deadline, callbackSeen0, handover100.070833 us. Final asynchronous status frames7346 gray2448 Errors2 Recoveries2 maxReopen80; network eventually associated after stop, WebSocket connections0 and sent0. No watchdog. Wi-Fi transition aborted; idle WebSocket and streaming not attempted. No repeat power cycle. Baseline fault before radio prevents attributing entire failure to networking. Next useful control is a longer dedicated radio-off run with no transition; future transition gating should reject commands after any capture fault independently of deferred host logs.

Raw /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/partition_stages_20261126_140849.txt; sidecar /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/partition_stages_20261126_140849.json; SHA-256 fee03b7b832f163a79d922e2fa23c3e6e3f19b1eab9457edf7dbe936fd42121a. Full relevant trace and manual analysis in matching .analysis.json; standard analyser error `ValueError: reset, crash or fatal capture stop in test`. Serial drain retained, final relay verified OFF, port_closed=True. Firmware remains installed; no GitHub changes.

## 26 November 2026 — scoped long baseline blocked before capture

User requested continued testing with probes fitted. Prepared a Wi-Fi-off 120-second baseline runner using existing stage-control image, fresh serial reset, active CS probe switching check and scope timeout trigger CH3 high >150 us. No firmware changes or upload. CP2104 identity verified free, relay OFF. Attempt at 14:36:40 UTC failed in scope identification query with TimeoutError: timed out; serial was never opened and no TTGO reset or machine ON command occurred. Scope settings/CS verification/acquisition did not begin. Cleanup independently queried OFF. Sidecar diagnostics/probed_baseline_20261126_143640.json records incomplete attempt; no raw serial file exists and sha256 is null.

Do not count this as a capture trial or new probe verification. Earlier probe check confirmed RCLK/DCLK relationship, RD transition, CS steady high only; active CS remains unverified. Scope TCP communication must recover before correlated testing.

## 26 November 2026 — scope recovered; baseline unable to align

After user scope power cycle, IDN responded. Preparation attempt 14:39:31 was interrupted before machine ON to restore four-channel 10x/DC configuration lost on restart. Its raw log/sidecar retained (probed_baseline_20261126_143931). Main attempt 14:40:20 used existing firmware, no flash, one reset and confirmed 30 s OFF then one ON. Fresh Wi-Fi-off startup verified. Signal detected repeatedly but no ALIGNED within 45 s, ending incomplete with exact error RuntimeError: Signal/alignment timeout. Zero accepted refreshes/gray; no FATAL or watchdog observed. 1301 alignment attempts in final status. Retry codes {'1': 1301}. CS verification and 120-second baseline were never reached. Scope final trigger TD (running, no single shot armed), no waveform saved: no synchronized event or active CS connectivity claim.

Raw /Users/michaellewis/Documents/ChatGPT/Pinball DMD Capture/ttgo_dmd_mirror/diagnostics/probed_baseline_20261126_144020.txt; sidecar preserved; SHA-256 e3eefe71155c6e9b16066fad9b16f23046f8504651525ef0f2de810e81d3a23e. Matching .analysis.json records limitations. Scope helper now restores channel settings and runner continues serial draining in parallel during bounded waveform downloads. Final relay OFF verified; serial closed. No further power cycles attempted. Next action should verify RD/RCLK alignment signal path and existing connections; this result does not establish probes caused the failure.

## 26 November 2026 — simultaneous marker waveform check

User authorized one brief ON acquisition with unchanged probes/wiring. Rigol setup CH1RCLK/GPIO25, CH2RD/GPIO26, CH4DCLK/GPIO33; channel10x/DC, timebase2ms/div. One ON exposure10s, STOP froze24ms record, relay verified OFF before downloads and again in cleanup. No serial/reset/flash. Three3M-sample raw records (8ns/sample), preambles and SHA-256 in diagnostics/marker_scope_20261126_144408/scope.json; relay events/results in results.json.

RCLK93 rising edges, median255.976us period. All92complete RCLK intervals have128DCLK rises at1.5V; DCLK burst median rise interval1us. CH2RD mostly near3.3V, only two full low excursions at1.5V:216ns and232ns, rising edges6row periods apart. Not a regular32-row marker in this record. At2.5V threshold,3549upward crossings versus2at1.5V, showing substantial near-threshold disturbance. Do not equate these thresholds to actual ESP GPIO switching. Min/max excursions include potential probe/ground artifacts.

This is consistent with the missing initial marker but does not prove the signal atGPIO26, identify bad continuity, or establish probe correctness. Physical probe position/grounding, wiring, shifter or source can explain anomaly. Existing RD filter80APB cycles (~1us at80MHz) makes the observed submicrosecond full excursions a plausible rejected marker; no synchronizedPCNT trace establishes that mechanism. Next physical verification: RD J603pin3 through shifter toGPIO26 and before/after comparison; no further power cycling or wiring changes performed. Actual final relay OFF.

## 26 November 2026 — RD before/after comparison

User reconnected CH2 to claimed J603pin3/5V RD input and CH3 to claimed paired3.3V output/GPIO26; CH1RCLK andCH4DCLK retained. One brief ON acquisition, no TTGO reset/serial/flash. Initial relay OFF; 24ms frozen record, 3M samples/channel8ns, OFF before downloads, finalOFF verified. CH2 scale2V/div offset-2.5V, other channels1V/div offset-1.5V,10x/DC; setting readbacks in results.json.

First download savedCH1 then timed out; no extra ON cycle. Read-only reconnect IDN and triggerSTOP verified. RecoveredCH2/3/4 from same frozen record using50k-sample transfers and15s socket timeouts. Complete .bin files, preambles and SHA-256 saved under diagnostics/rd_shifter_compare_20261126_145012. Original results.json retains download timeout; recovery.json records completion; scope.json now contains all four complete records.

CH1RCLK93rises median255.976us. All92complete rows have128DCLK rises. CH2 input high~5.0-5.1V,93narrowlowpulses (~240ns), everyrow, tightly coincident withRCLK (nearest offset min/median/max {'min': -8, 'median': 0, 'max': 0} ns). CH3 output high~3.3V,3rising crossings at1.5V, lowwidths224/56/160ns, including16ns high glitch; no matching pulse train. Thus nominal input/output waveforms do not track, BUT nominalRD input itself resembles RCLK, not regular32-row frame marker. Cannot attribute to shifter alone: verify actual physical points/pairing, J603pin1/orientation and RD/RCLK continuity first, with machine andUSB off. No inference that user wiring is definitely wrong. Detailed thresholds/intervals and limits in analysis-rd.json. No physical wiring modifications by agent.

## 26 November 2026 — corrected RD wiring/probe repeat

User confirmed pins had been swapped and requested repeat after correction. Reused same before/after scope-only procedure: CH1RCLK3.3V, CH2RD5Vinput, CH3RD3.3Voutput/GPIO26, CH4DCLK. One10sON interval, STOP freezes24ms/3M samples per channel8ns/sample; verifiedOFF before download and cleanup. All4raw waveforms downloaded successfully without recovery. No serial, reset, firmware upload or GitHub changes.

RD now correct at both measurement points:3rising/falling marker pulses,8191.184-8191.192us period; each high for~255.97us. Both complete marker intervals have32RCLK rises. Input/output matching edges differ0-8ns at selected2.5Vinput/1.5Voutput thresholds; sample/channel-skew-limited, not calibrated delay. RCLK median255.976us, all92complete rows contain128DCLK rising edges. This resolves prior anomalous RD waveform in corrected configuration, but does not establish long-runcapture reliability or fix earlier deadline/watchdog failures. Overshoot/undershoot still visible, potentially probing artifacts.

Data diagnostics/rd_shifter_compare_20261126_145818: rd_compare_CH1..4.bin; scope.json contains preambles/hashes; results.json contains relay events/settings; analysis-rd.json includes timing/limitations. Final relayOFF independently verified, no serial open. Next firmware experiment is Wi-Fi-off baseline with correctedconnections, not another wiring diagnosis unless symptoms recur.

### RCLK on both sides of the level shifter with Fish Tales off — 2026-11-27

User confirmed probes in place. CH1 at the 3.3 V RCLK output / ESP32 GPIO25,
CH2 on the same shifter channel's 5 V input from J603 pin 5. Rigol DS1054Z,
10× DC. Tasmota read OFF before and after. CP2104 identity verified; serial
115200 and one explicit RTS reset. No upload or relay switching. Baseline
image was assumed to remain the previously restored WebSocket phase image.
Raw captures, preambles, hashes, commands and serial bytes are in
`diagnostics/rclk_shifter_off_20261127.k2hhq8/`.

The forced single shot ran for 6 s, with 3M samples per channel and 2 µs
sample spacing. It covered the host-timed RTS reset without a measured EN
edge. At a 1.5 V analysis threshold, CH1/CH2 had 452,182/445,943 rising
crossings. The later simultaneous 24 ms capture at 8 ns spacing had
845,349/817,621 crossings; 817,620 CH1 crossings had a CH2 crossing within
one sample (96.7%). Typical sampled CH1 crossing spacings were 24 or 32 ns.
Scope-reported min/max CH1 −1.249/4.324 V and CH2 0.289/2.984 V. These
amplitudes may include probe or ground effects. The 1.5 V threshold is
for waveform comparison, independent of GPIO or shifter logic thresholds.
Crossing counts in the long record are undersampled.

Serial SHA-256
`d1366967287d9ba59ed04c2625d29c23a2d2cbe3b45c93ae85e034a787b9c40b`.
One explicit Core-1 interrupt-watchdog panic, no marker 22. No valid
refreshes, grayscale CRC or WebSocket frames recorded. Port closed.
Activity is visible on both measured nodes with closely matching timing.
This does not identify the source or direction of coupling. The two-node
capture does not establish that normal clocks originate on the unpowered
WPC controller.

### PCNT qualification before enabling the GPIO25 interrupt — 2026-11-27 (GMT)

Added opt-in `ttgo_dmd_mirror_rclk_qualify`. It polls existing PCNT
counters with the row interrupt detached, requiring four consecutive
roughly 5 ms windows consistent with 256 µs rows, 128 dots per row and
a filtered RD marker. The current alignment checks remain authoritative.
Wait/recovery and failed alignment disarm the interrupt. The raw counters
are modulo 30,000, so qualification reduces false starts and cannot rule
out aliasing at high noise rates. Watchdog, SPI handover code and 100 µs
deadline retained. This mirror build uses its existing radio-off startup
and manual network stages, unlike the earlier always-associated phase
diagnostic. One experiment, no causal comparison of Wi-Fi state.

`sh scripts/build.sh ttgo_dmd_mirror_rclk_qualify` passed, 68,080 B RAM,
884,089 B flash. All 44 host tests passed. Source/app hashes, exact prior
app, upload log, runner, raw 115200 baud capture and JSON sidecar are in
`diagnostics/rclk_qualify_20261127.m3gfAD/`. Verified upload with
CP2104 serial 02073BE4, receiver TCP preflight and relay OFF. Used saved
runner with explicit RTS reset and verified relay readbacks. Scope probes
and corrected wiring assumed unchanged. Raw
`rclk_qualify_20261127_115822.txt`, SHA-256
`f1fab578ab434aa665295845badde4fd0e010b09b7e3f0da4b3f7b8aa13deb87`.

Thirty seconds relay OFF, one observed boot, marker 22 and continuing
WAITING, zero capture attempts, zero watchdog. Verified ON at 11:58:53.273.
Qualification at 29.622440 s firmware uptime, final window 19 rows,
2480 dots, four windows and two accumulated filtered markers. Aligned
at 29.631520 s. First handover passed. After 10 s radio-off capture,
last periodic report before transition had 1174 refreshes, 391 grayscale,
max successful reopen 83 µs, max alignment 56 µs and zero errors/losses.
First grayscale CRC 81FB8CF9.

Wi-Fi enable accepted at 39.667086 s. First fault was row slot 31,
132 vs 128 dots at 39.674406 s; the interrupt disarmed and subsequently
requalified and realigned. Transaction 1233 / candidate 1234 failed
with callback unobserved at 24,020 cycles (100.083 µs at 240 MHz), row/
dots/bits 1/128/4096, SPI ESP_OK and no CS-high dot audit. Final 1232
refreshes, 410 grayscale, one recoverable error, one loss, one recovery,
zero record drops and zero WebSocket attempts or sends. Wi-Fi associated
after capture stopped. Terminal failure stopped the test. Relay verified
OFF at 11:59:18.741; capture drained 15 s with no watchdog observed and
serial closed. Power-off thus occurred after capture had already stopped.
No live Windows display or active-capture power-off result. The opt-in
image remains flashed.

### Repeat streaming trial with GPIO25 qualification — 2026-11-27 (GMT)

Reused flashed `ttgo_dmd_mirror_rclk_qualify` (recorded app SHA-256
6d293a2a0e8931dc5105cf724a2bcd0f0bea83a236786486cc4ec49cec43197d).
No firmware changes or upload. Same presumed probes and J603 setup,
receiver TCP preflight, verified CP2104, 115200 baud, explicit RTS reset.
Reused the saved runner with a new output directory. Raw
`diagnostics/rclk_qualify_repeat_20261127.zOzRk7/rclk_qualify_20261127_120135.txt`,
SHA-256 `09c437cdf8da2eb820117220bfbaeb7b3a5c94de1da03586d39763dd5c4e5445`.
Runner and JSON relay/command timeline are in that directory.

30 s OFF waiting passed. Verified ON at 12:02:06.146, qualified after
four windows (last 19 rows, 2486 dots, three accumulated RD markers).
10 s radio-off capture passed. Wi-Fi start at 39.725946 s was followed
by row-31 validation failure (211 dots) at 39.740064 s. Capture
requalified and recovered, then transaction 1237/candidate 1238 failed
with callback unobserved at 24,009 cycles or 100.0375 µs, SPI ESP_OK,
row/dot/bits 1/128/4096. Final 1236 refreshes, 411 grayscale, max
successful reopen 86 µs, one recoverable error, one loss, one recovery,
zero record drops. Wi-Fi later associated but zero client attempts/sends.
No watchdog observed. Ended test on failure, final relay OFF and port
closed. A second run ties failure to the interval after Wi-Fi startup
command without establishing the mechanism.

### Wi-Fi associated before Fish Tales power-on — 2026-11-27 (GMT)

Added opt-in `ttgo_dmd_mirror_rclk_wifi_first` with the same GPIO25 PCNT
qualification and manual WebSocket connection and send gates. Existing
radio-off environment retained. Build with `sh scripts/build.sh
ttgo_dmd_mirror_rclk_wifi_first` passed, 68,080 B RAM and 883,917 B flash.
All 44 host tests passed. Verified Freezy TCP, relay OFF and CP2104 identity
before upload. Verified upload and matching app SHA-256
`0fafe5ffca85bbc0f40c1520f85735c1437e40e6b7cad585f3eec68220623d08`.
Saved runner, build hashes and upload log in
`diagnostics/rclk_wifi_first_20261127.rZET8K/`. Runner used RTS reset
and 115200 baud, same presumed J603/probe configuration.

Raw `rclk_qualify_20261127_120919.txt`, SHA-256
`3257faf8977004d8d6535517eb95e443172faaecba4ca73bba99d19fc35a23f3`.
Stable WAITING and Wi-Fi associated with zero WebSocket attempts during
30 s relay OFF. Verified ON at 12:09:49.518. GPIO25 qualified, aligned
and passed transaction 1. Ten seconds of Wi-Fi-associated capture passed.
Connection command accepted at 39.757880 s, followed 21.029 ms later by
row-31 dot count 151 vs 128. Requalified and aligned, then terminal
transaction 1232/candidate 1233 at 28,044 cycles (116.850 µs). Callback
entry 95.667 µs, observation 116.850 µs, 1/128/4096 row/dots/bits,
SPI ESP_OK. Final 1231 refreshes, 410 gray, CRC 7AEF9A3F first and
F60DD9FB last, one validation error, one loss, zero completed gray
recoveries and zero record drops. Worst successful reopen 96 µs,
max alignment 60 µs. Freezy became ready after the stop, zero sends.
No watchdog observed. Stopped before the connected-idle or streaming
window. Verified OFF and closed serial. Wi-Fi-first image remains flashed.

### Single-switch startup simulation — 2026-11-27 (GMT)

Added opt-in `ttgo_dmd_mirror_ws_before_capture`. Wi-Fi and Freezy start
automatically. GPIO25 stays disarmed and the four-window PCNT qualification
requires WebSocket readiness. The existing eight-gray-frame settling gate
controls sends. No idle animation, watchdog or 100 µs deadline change.
Build passed with 68,080 B RAM and 883,949 B flash; all 44 host tests passed.
Verified receiver TCP and relay OFF, uploaded via scripts/upload.py with
CP2104 serial 02073BE4 and verified app SHA-256
`e6059269e8cc3e1f934e9b07cf4bf1ed23dcde027cabc0a4944b2a362323bcb3`.
Build hashes, commands, upload, raw 115200 serial, and JSON sidecar are in
`diagnostics/ws_before_capture_20261127.kaaXWo/`.

Presumed same corrected J603 and probe setup. USB remained powered; held
RTS reset until relay ON was verified at 12:17:29.084, then released reset.
This simulates boot order, not power supply ramp. The raw log is
`ws_before_capture_20261127_121728.txt`, SHA-256
`83e55bf0180c944c7b91d4b5da9e95d05a76636fa3cf7a89d7a3e295e1666d99`.
WebSocket readiness permitted qualification at 3.264483 s, then alignment
at 3.266395 s (60 µs max alignment). Transaction 1 failed. Callback entry
86.854 µs, handover routine entry 107.313 µs, task observation 111.492 µs
from the deadline start at 240 MHz. Row/dot/bit counts 1/128/4096, SPI
ESP_OK, CS-high audit unreached. No successful reopen, grayscale CRC,
capture recovery loss or image sends. No watchdog observed during the
trial. Held TTGO in reset for relay OFF, released afterward, and closed
serial. Final relay OFF. Image remains flashed; no live display result.

### Final-row timing during single-switch simulation — 2026-11-27 (GMT)

Opt-in `ttgo_dmd_mirror_final_row_timing` adds same-core cycle reads at
notification return, settle completion and snapshot boundaries on the
final row. Existing CS-close and handover-entry samples complete the
record. First-handovers are reported by the telemetry task; terminal
samples are printed after capture stops. The checks, abort semantics,
100 µs budget and watchdog remain in place. Instrumentation adds reads
and changes the image layout, so it may perturb timing.

`sh scripts/build.sh ttgo_dmd_mirror_final_row_timing` passed, 68,104 B RAM,
884,469 B flash; 44 host tests passed. Receiver TCP and relay OFF verified
before CP2104 upload. Matching app SHA-256
`5ed33feed0765ac39a238850614e124a8dfe53e71fb1d14045b33cc8e0cd42d1`.
Both runs used the preserved runners at 115200, held RTS through verified
relay ON and released reset after power-on. Probes and J603 wiring assumed
unchanged. Ended both with RTS held over power-off, released afterward,
verified OFF and closed serial. Build, upload and samples are in
`diagnostics/final_row_timing_20261127.vPJ0Aw/`.

- `ws_before_capture_20261127_122137.txt`, SHA-256
  `0fabb913277b0a3c5d054219cec80fda36a067bb591bf4958183f06c0a830a79`.
  First alignment had a row-31 mismatch (132 dots). The runner began its
  stop/drain sequence on that event, and firmware realigned and streamed
  during the drain. Last active counters 1798 refreshes/599 gray, max
  successful reopen 55 µs; last WebSocket report 549 sends, zero drops.
  No terminal firmware stop recorded.
- `ws_before_capture_20261127_122217.txt`, SHA-256
  `abad188636f64a6f520658a0e71d58999adae5723ed58b26fb0d39bd9477c3e3`.
  Repeat runner recorded recoverable validation faults without stopping.
  First alignment had a row-31 mismatch (129 dots), then realigned.
  Completed the harness's 60 s streaming window, with live Fish Tales
  frames confirmed by the user. Last active counters 7715 refreshes,
  2571 gray, max successful reopen 79 µs, max alignment 60 µs, last
  WebSocket report 2379 sends, zero drops or reconnects. Startup
  mismatch preceded first image and was separate from the error counter.
  No terminal handover failure or watchdog observed.

For both first completed handovers (candidate 2), notification was at
8.875 µs from the final-row ISR. Settle took 10.500/10.075 µs, CS-close
to snapshot entry 18.142 µs in both (includes the acquisition timestamp
call and intervening activity), snapshot 2.588 µs, snapshot end to
handover entry 4.925 µs. Handover entry 45.075/44.650 µs; observed
ready 49.258/48.833 µs. Callback occurred after CS close and before
snapshot entry. These passing traces do not reproduce or explain the
prior 107.313 µs handover entry. Instrumented image remains flashed.

### Extended streaming attempt, leave Fish Tales on — 2026-11-27 (GMT)

Used the previously flashed final-row timing image (recorded app SHA-256
5ed33feed0765ac39a238850614e124a8dfe53e71fb1d14045b33cc8e0cd42d1),
same presumed probe and J603 setup, Freezy TCP reachable, verified
CP2104 and 115200 baud. No upload or code change. Target was five
minutes after sending began. Runner/metadata in
`diagnostics/extended_stream_20261127.96nGC5/`. First attempt held
RTS through one verified Fish Tales power-on. Two further attempts
used RTS resets only with the relay left ON. Final relay ON and serial
port closed on all three.

Raw logs `extended_stream_20261127_122557.txt` (SHA-256
45f5da82a9f8b6de827937287f6439ea0808013610ee66617808834d5bdbd0be),
`extended_stream_20261127_122614.txt` (SHA-256
931bfa43260f2dbb09e9d26e5c6115532f894993bfb8ca12aa95afdd2d0340e4),
`extended_stream_20261127_122631.txt` (SHA-256
be028a5f855aeb7ef73d32fdd8beeb64cf8161c3b5047a75c0955209512c75a8).
All three qualified and aligned, then stopped on transaction 1/candidate 1.
Callback entry 122.279/122.279/122.829 µs, task observation
135.646/135.646/136.258 µs. CS close to snapshot start consumed
105.079/105.079/105.142 µs versus 18.142 µs in the earlier passing
candidate-2 records. Notification return 8.875 µs in each, snapshot
2.588 µs and snapshot end to handover entry 4.925 µs. The long interval
includes the sample of acquisition time and any interrupt/preemption;
it cannot attribute the delay to one routine. Final row/dot/bits
1/128/4096 and SPI ESP_OK; no CS-high audit. No successful reopen,
valid grayscale/CRC or send; no extended or gameplay sample.

### Acquisition timestamp timing — 2026-11-27 (GMT)

Opt-in `ttgo_dmd_mirror_timestamp_timing` adds a Core-1 cycle read
immediately after the existing acquisition `micros()` call. The
existing CS-close cycle sample precedes the call. No handover or
watchdog criteria changed. Build and all 44 host tests passed.
Freezy TCP reachable and relay ON before verified CP2104 upload.
App SHA-256
`8f5e53e244277b209f1418fa210cbb8838e849133825bbcb4b10a20eb1fb16e2`.
Saved build logs, source hashes, upload and RTS runner in
`diagnostics/acquisition_timestamp_timing_20261127.ZEQkkz/`.
Same presumed J603/probe setup, 115200 serial, explicit RTS reset
with Fish Tales on. No relay switching; final relay ON, port closed.

Raw `timestamp_timing_20261127_123038.txt`, SHA-256
`381c6be9195fe6411e60b52b97d07c7829023ad4d35f5fce81664e6fc418ce07`.
Transaction 1/candidate 1 failed. CS close to timestamp return
22,384 cycles (93.267 µs), timestamp return to snapshot start
12 cycles (0.050 µs). Callback entered during that first interval,
110.554 µs after the deadline start; capture task sampled readiness
119.963 µs after deadline start against 100 µs. Counts 1/128/4096,
SPI ESP_OK, CS-high audit unreached. No successful reopen, accepted
grayscale/CRC or sends. The measured call interval includes any
intervening ISR or preemption. It does not measure time spent
executing the timestamp routine itself.

### Defer the acquisition timestamp until after reopen — 2026-11-27 (GMT)

Opt-in `ttgo_dmd_mirror_timestamp_deferred` saves the existing CS-close
cycle count and moves the microsecond timestamp outside the handover.
After a successful reopen and validation it estimates the original CS
close time by subtracting the elapsed cycles from a nearby microsecond
clock sample. Interrupts between those two clock reads can affect the
estimate. None of the three runs reached timestamp reconstruction.
Watchdog, alignment, counter snapshot and 100 µs deadline retained.

Built via `sh scripts/build.sh ttgo_dmd_mirror_timestamp_deferred`,
68,104 B RAM, 884,445 B flash; 44 host tests passed. Freezy TCP reachable,
relay ON and CP2104 verified before standard upload. Verified app hash
`89cb9d5b53feede27794a6312293cddec1277e27df78ea3c2d46f69672cbcb39`.
Three RTS-only starts, 115200 baud, presumed unchanged J603/probes;
no relay switching. Raw logs, SHA-256 values in JSON sidecars, build
hashes, upload and repeat runner in
`diagnostics/timestamp_deferred_20261127.XGNjwI/`.

| Raw log suffix | Snapshot time (µs) | Callback entry (µs) | Handover entry (µs) | Observation (µs) | Failure (µs) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 123504 | 75.200 | 91.217 | 95.771 | 99.929 | 100.200 |
| 123507 | 75.200 | 92.567 | 97.121 | 101.279 | 101.279 |
| 123510 | 75.200 | 91.092 | 95.646 | 99.804 | 100.075 |

All three reached transaction 1/candidate 1, row/dots/bits 1/128/4096
and SPI ESP_OK. CS close to snapshot start was 12 cycles (0.050 µs).
SPI callback ran during the snapshot interval in each trial. First and
third failed at the pre-reopen deadline with zero CS-high dots; second
failed at task observation before the CS-high audit. No watchdog,
successful reopen, validated grayscale, CRC or frames sent. All ports
closed and relay verified ON. This variant moved the long interval to
the counter snapshot and improved measured deadline margin relative to
the prior 119.963 µs failure. It did not produce a streaming pass or
establish how much of the interval the SPI ISR consumed. Image remains
flashed.

### SPI driver interrupt entry timing — 2026-11-27 (GMT)

Opt-in `ttgo_dmd_mirror_spi_isr_timing` inherits deferred acquisition
timestamping and wraps the SDK SPI2 interrupt handler registered during
SPI slave initialization. Records CCOUNT immediately before calling
the original handler and pairs that sample with the setup callback
generation. The marker follows the CPU vector and SDK dispatch; it
does not timestamp peripheral assertion. Callback and handler stamps
reported by the deferred first/terminal records. Wrapper and sampling
add work and may alter layout and timing. No 100 µs deadline or watchdog
change.

`sh scripts/build.sh ttgo_dmd_mirror_spi_isr_timing` passed (68,128 B RAM,
884,997 B flash), along with 44 host tests. Verified Freezy TCP, relay
ON, and CP2104 before the standard upload. App SHA-256
`1ad343baffeca44f3632f55e7cf03c1c98cf5673d54322cb8f30ea0a369b6614`.
One RTS-only start at 115200, same assumed wiring/probes, no machine
power cycle. Raw `spi_isr_timing_20261127_124332.txt`, SHA-256
`213fe278d6d738ed6c6e7e607991e1a909aadf2c82487d617c730696186788fe`.
Raw log, runner, build hashes, upload and metadata under
`diagnostics/spi_isr_timing_20261127.6S5vUl/`.

First transaction/candidate 1 passed. From final-row ISR, driver marker
20.842 µs, setup callback 59.304 µs, handover entry 63.938 µs,
task observation 68.096 µs and final pre-reopen 68.363 µs. Driver
marker to callback 38.463 µs. CS close to driver marker 1.425 µs.
Snapshot wall interval 43.475 µs included the original SPI handler.
Row/dot/bits 1/128/4096, zero CS-high dots, SPI ESP_OK. This record
describes a passing handover; no failing pair was captured.

Completed 60 s streaming. User confirmed live Fish Tales frames in
Freezy. Last active/WS reports 7722 refreshes, 2574 grayscale,
2382 sends, worst successful reopen 68 µs at displayed integer
resolution, max alignment 60 µs, zero capture errors, losses,
send drops or reconnects. No terminal failure or watchdog. Serial
closed without reset and relay verified ON. Image remains flashed.
