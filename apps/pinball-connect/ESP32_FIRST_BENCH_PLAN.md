# First ESP32 bench qualification — NET-01 and NET-04

Draft for review. No ESP32 firmware has been changed, built or flashed for
this procedure. Use separate approval and a disposable bench worktree before
making any firmware or hardware changes. Keep the approved PC-006 encoding,
existing experiments and known working firmware snapshots intact.

References: [PC-005 NET matrix](../../docs/pinball-connect/PC-005_Development_Roadmap.md#4c-controlled-network-transport-comparison-net),
[PC-003 architecture and resource gates](../../docs/pinball-connect/PC-003_Technical_Architecture.md),
[approved PC-006 wire profile](protocol/PC-006_WIRE_DRAFT.md),
[known D1 wiring and acquisition](../../docs/PINBALL_RECOGNISER_CURRENT_STATE.md),
[existing TTGO timing evidence](../../docs/DEVELOPMENT_RECONCILIATION_2026-12-08.md),
and [Core simulator evidence](DASHBOARD_VALIDATION.md).

## Fixed setup

- Start with one dedicated original dual-core ESP32 D1-class bench unit
  and the known 128×32 physical mono1 acquisition path. Identify the exact
  board, build commit/toolchain/config hashes and wiring in the run log.
  Confirm input levels, common ground and supply stability before attaching
  the capture board. Keep the source interface read-only. Use the same unit,
  wiring, supply, probe loading, CPU frequency, SPI settings, DMA buffers,
  core affinity and instrumentation in all three arms.
- Use a repeatable bench signal generator or a captured signal fixture
  capable of replaying the same DMD electrical timing. A host-side file
  replay alone does not exercise DMA, RD or RCLK. Freeze the source workload
  and expected ordered mono1 pixel bytes, CRCs and frame count in a
  checksummed manifest. Include fixed asymmetric markers, repeated frames
  and alternating physical bitplanes. Retain nominal ~122 physical
  frames/s and include the measured short-RCLK timing case as a separately
  labelled workload. Keep source start trigger and duration identical.
- Pin AP, channel, distance, RSSI range and power-save settings. Keep AP
  and link conditions identical for both Wi-Fi arms, and isolate other
  wireless traffic. Record Core image, broker absence, negotiated PC-006
  bounds and the chosen trust/TLS configuration. Run Core on a wired host.
  Record any concurrent viewer or instrumentation traffic.
- Use a common acquisition build with three modes where practical. Keep
  capture validation and telemetry overhead comparable and measure the
  instrumentation overhead. Any later test build must allow capture to
  start independently of Core or MQTT. Existing D1 MQTT startup gating and
  earlier TTGO grayscale WebSocket builds are historical references.

## Test arms and order

| Arm | Radio and network | Acquisition and observation |
|---|---|---|
| NET-01 A — capture-only | Wi-Fi and Bluetooth off, no sockets | Acquire and validate every physical frame. Maintain local counts and timing summaries independent of transport. |
| NET-01 B — idle Wi-Fi | Same station/AP association and Wi-Fi settings as NET-04. No Capture WebSocket, MQTT or application traffic. | Same capture and instrumentation. Capture both association transient and steady idle windows separately. |
| NET-04 C — individual FULL | Same Wi-Fi association as B. One direct authenticated Capture WebSocket to Core. | Same acquisition code and workload. Send one PC-006 FULL per validated physical frame at source cadence. Use a separate bounded network worker with device-side queue/age settings logged. |

Proposed first run: one short smoke run, then three 120-second steady
windows per arm with the same frame manifest. Rotate arm order between
repetitions (ABC, BCA, CAB). Save boot and association evidence separately
so failed startup cannot disappear from the steady results. Run the
short-RCLK workload after the nominal trials and label any deliberate gap
or network injection as a distinct scenario. Do not introduce batching,
repeat suppression, optional receipt ACKs or local expansion in this first
comparison.

## Measurement and verdict

| Measure | Collection method |
|---|---|
| DMA handover and continuity | Use identical in-firmware cycle-counter bins around the critical completion-to-next-arm window. Record p50/p95/p99 and maximum, number over the agreed deadline, and minimum timing margin. Correlate with logic-analyser markers and RD/RCLK/DCLK/CS traces on representative bursts and any breach. Verify the exact window and deadline against the chosen acquisition build. The V4c 100 µs value is historical, so adopt it only if applicable to this path. Count missed rows, phase/counter mismatches, DMA errors, CRC failures, dropped captures and overruns. |
| Watchdogs and startup | Collect reset reason, serial boot logs, task/interrupt watchdog counts, first valid capture time and reconnect attempts. Correlate failures with supply and source timing. Keep log publishing off the acquisition path and preserve incomplete trials. |
| Resource headroom | Record per-core CPU/runtime counters and idle time, static RAM/flash from each build, minimum free heap and largest free block by useful capability (including DMA), task stack high-water/minimum free stack, and queue/outbox capacity, high-water, overruns and reconnect peaks. Capture startup, steady and disconnect values separately. Use low-rate or end-of-run snapshots, with logging overhead measured. |
| Verified Core receipt | Compare source manifest, device-generated frame/record watermarks, sender admissions/writes, and Core-validated FULL records by device/boot/capture/frame sequence. Use a bench-only per-record validation digest or streaming verifier against expected pixels and CRC, rather than persisting raw frames. Record accepted and rejected counts, gaps, duplicates and final watermarks. A TCP write is not a verified receipt. Use a shared trigger or explicitly correlated clocks for one-way latency, and report correlation uncertainty; otherwise report stage-local times. |
| Loss and recovery | Separate acquisition omissions from network queue drops, Core overflow, and unknown intervals. Record exact GAP ranges when identifiable, highest validated receipt and fresh-FULL recovery time. If running a later outage trial, verify capture continues and Core clears then restores the preview. |

Agree numerical go/no-go margins from NET-01 before running C. Stop a
trial on watchdog/reset, sustained handover deadline failure, out-of-spec
input or power, or a loss of acquisition continuity. Preserve the trace
and repeat the associated control before assigning blame. For this first
comparison require no added acquisition errors, no unexplained loss,
verified receiver delivery consistent with the manifest, and preserved
timing/memory margins. Report each arm and run independently. This test
does not select the production transport or qualify NET-10 endurance.
