# Compose dashboard validation

Run on 8 December 2026 from the local `feature/pinball-connect-baseline`
worktree. Host was Apple M1 with 16 GiB RAM, macOS 27.2.1. Docker reported
ARM64, 8 vCPUs and 7.748 GiB available to the container. The run used one
Core worker, one headless Chrome viewer, and local WebSocket clients.
See the [README](README.md#dashboard-acceptance-and-load-test) for the command.

## Recorded playback

Core accepted all 4,103 and 4,094 frames from the two continuous Fish Tales
clips in the harness command. These are sampled mono1 recordings and were
replayed faster than their original sample cadence with original frame
sequences and capture timestamps. Browser checks compared all 4,096 Canvas
pixels for the selected frames against source bytes, covering orientation,
device selection and a post-reconnect frame. The first device's preview
cleared on disconnect, stayed blank through the gap report, and returned
with a fresh FULL. It had one deliberately skipped transmit record and one
reconnect. The second device delivered a fresh frame while the first was
offline and recorded no transmit gap or reconnect. Receiver source sequence
gaps matched the intentional sampling in both recordings.

## Eight-device synthetic run

| Metric | Result |
|---|---|
| Duration and rate | 19.993 s, approximately 122 mono1 frames/s per device |
| Expected and accepted | 2,440 per device, all eight devices. 19,520 expected, 19,520 accepted. |
| Unexplained gaps and CRC failures | 0 source gaps, 0 transmit gaps, 0 CRC failures |
| Attribution | 0 errors in 720 sampled selected-device previews, plus all eight final payload checks |
| Core container CPU | 18.01% mean, 22.39% sampled peak. Docker reports 100% per logical CPU. |
| Core container memory | 40.13–43.34 MiB across 11 Docker statistics samples |
| Queue high-water | Sender userspace write buffer sampled after each send peaked at 0 B. Core retains one latest frame per device. The browser issues at most one snapshot request at a time. Uvicorn and kernel queue peaks were uninstrumented. |
| Dashboard latency | Estimated upper bound p50 8.57 ms, p95 15.78 ms, p99 21.13 ms across 190 distinct Canvas updates |

Each synthetic frame embeds a stream tag and frame sequence in its pixels.
The harness compared those bytes against the selected device and reported
sequence. Dashboard latency combines the server's age for the selected
frame when producing its snapshot with the browser's elapsed time from
request start through Canvas write. This deliberately includes the request
leg and estimates ingest-to-Canvas for displayed frames. It excludes
device capture and network ingest time, physical display refresh and frames
superseded between polls. Docker statistics describe the Core container;
the simulator and browser run on the host.

## Restart and follow-up

After restarting the Compose service, Core reloaded the same device-to-machine
association from the mounted provisioning file. The dashboard cleared its
preview and counters, and the next authenticated handshake returned an
unknown previous receiver watermark. A durable receiver checkpoint, a
managed SQLite device registry, and continuity across process restarts
remain open. Transport saturation and receiver queue peaks, long soaks,
AMD64 and cabinet networking remain unqualified.

Seven pytest tests and the golden FULL plus 16 malformed vectors passed.
Pytest emitted the existing Starlette test-client deprecation warning.
The harness removed the test container and network after the run.

## Persistent registry and 30-minute qualification

Run from this application directory with Docker running and the optional
browser test dependency installed as described in the README.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python protocol/check_vectors.py
clips=../../../../ESP32_DMA_Investigation_V4c/diagnostics
PYTHONPATH=. .venv/bin/python tests/compose_dashboard.py \
  "$clips/fishtales_v01_frames_20261130_090358_250773Z.bin" \
  "$clips/fishtales_v01_frames_20261130_092727_993812Z.bin" --duration 1800
```

The harness first replays both complete recordings and checks Canvas pixels,
stream selection and reconnect recovery. It then sends eight independently
tagged synthetic streams at a target of 122 frames/s each. Halfway through,
one device disconnects for 122 source-frame slots. It resumes the same boot
and capture epoch and sends a GAP for those source and transmit sequences.
The harness checks the accepted count, gaps and reconnect count for each
device, samples selected-device pixel tags during the run, and checks the
final payload of each stream.

The fast browser polls the selected reconnecting device. A second browser
tab views a peer device and delays every outgoing snapshot request by
500 ms. Browser latency is the same displayed-frame ingest-to-Canvas
upper-bound estimate as above. The slow-tab estimate includes the injected
delay even when the server can select a fresher frame after the request
arrives. Docker statistics sample the Core container. The receiver
high-water measures complete ASGI messages waiting per device connection,
sampled immediately after Uvicorn's pinned WebSocket transport enqueues a
message. It does not cover fragmented message buffers, TCP/kernel buffers,
Docker forwarding, or internal browser queues. There is no additional
receiver application queue or viewer frame backlog.

The named test volume is preserved across forced container replacement.
The replacement starts without the provisioning file mounted or configured.
The same device, boot and capture reconnect, HELLO receives a null receiver
watermark, and the preview remains blank until a verified FULL. The first
observed sequences establish a new baseline with prior continuity visibly
unknown. SQLite stores the association and a credential digest. Raw pixels,
receiver counters and receiver checkpoints are process-local. The isolated
project and its test-only volume are removed after the run.

### 30-minute results

Completed 8 December 2026 on the same Apple M1 host with 16 GiB RAM and
macOS 27.2.1. Docker reported ARM64, 8 vCPUs and 7.748 GiB available.
The paced send interval was 1,799.994 seconds.

| Metric | Result |
|---|---|
| Scheduled source slots | 219,600 per device, 1,756,800 total |
| Expected after deliberate outage / accepted | 1,756,678 / 1,756,678. The reconnecting device accepted 219,478 and each of its seven peers accepted 219,600. |
| Explicit loss | 122 source frames and their 122 transmit records in one declared outage. These are two counters for the same loss. |
| Unexplained loss and CRC failures | 0 / 0 |
| Peer isolation and attribution | Each peer advanced 38–39 accepted frames between approximately 0.3 s receiver snapshots during the disconnect. All peers had zero gaps and reconnects. 0 attribution errors in 63,956 sampled previews plus eight final payload checks. |
| Core CPU | 20.17% mean, 27.96% sampled peak (100% represents one logical CPU) |
| Core memory | 39.40 MiB first, 50.61 MiB last, 39.40–59.97 MiB sampled range. First- and last-quarter medians 47.18 and 50.57 MiB. 897 Docker samples. |
| Receiver queue | Per-device high-water in sender order was 52, 54, 39, 49, 52, 51, 42 and 38 complete messages. Sender userspace write buffers were 0 B when sampled after send. |
| Fast browser | 16,906 displayed-frame samples. Estimated latency upper bounds of 7.76 ms p50, 16.83 ms p95, 35.20 ms p99. |
| Slow browser | 2,941 displayed-frame samples, 530.55 ms estimated p95 upper bound, peak one delayed request in flight. |

Both Fish Tales recordings completed with all 4,103 and 4,094 frames
accepted. Exact Canvas pixel comparisons verified selection, orientation
and reconnect recovery. Container replacement passed with the import
file removed from the replacement configuration. A read-only SQLite
inspection during the run found ten associations and only 32-byte
credential digests in schema version 1. SQLite integrity check returned
`ok`.

Nine pytest tests, the golden FULL and all 16 malformed vectors passed.
Pytest still reports the Starlette test-client deprecation warning.
The temporary containers, network and registry volume were removed.
Remaining gaps include durable receiver continuity across restarts,
qualification under saturation and longer soaks, and measurement of the
lower-level queues listed above. The approved PC-006 wire codec, ESP32
firmware and previous experiments were left intact.

## Bounded receiver and extended overload run

The preceding 30-minute run measured Uvicorn's complete-message queue
without a Pinball Connect capacity check. This pass caps it at **128
complete data messages per Capture socket** before admission to ASGI.
The existing 2,140-byte record ceiling still applies. At capacity, the
next message causes close code 1013 (`receiver queue full`) and an
overflow diagnostic. Core counts queued messages it validates before the
disconnect event. The affected sender reconnects on the same boot/capture
epoch, reconciles the accepted watermark, declares its unsent or unaccepted
ranges and sends a fresh verified FULL. The Core preview remains cleared
in the interim.

Reproduce from the app directory with Docker, Chrome, and the optional
Playwright dependency installed. A quick trial can add
`--clip-limit 101 --duration 12 --overload`. The extended command is:

```sh
clips=../../../../ESP32_DMA_Investigation_V4c/diagnostics
PYTHONPATH=. .venv/bin/python tests/compose_dashboard.py \
  "$clips/fishtales_v01_frames_20261130_090358_250773Z.bin" \
  "$clips/fishtales_v01_frames_20261130_092727_993812Z.bin" \
  --duration 2400 --overload
```

Eight independent streams target 122 mono1 frames/s each. At the midpoint,
the harness sends 384 valid FULL records from one device in a coalesced
WebSocket write instead of pacing those records. The seven peers keep their
normal pacing. The harness measures time from burst launch and from the
client observing close 1013 to the first HTTP snapshot with the exact fresh
FULL payload, using one host clock. This includes the polling and reconnect
work and does not measure cabinet capture or browser display paint.

Queue depth comes from Uvicorn's complete-message ASGI receive queue
immediately after each data-message enqueue. Terminal disconnect events
can follow the capped data messages. Sender userspace write-buffer depth is
sampled after send. Core has no separate application ingress queue and
retains one latest image for the dashboard. The browser holds at most one
snapshot request. WebSocket fragment reassembly, TCP/kernel buffers, Docker
forwarding, lower-level sender queues and browser-internal queues remain
unmeasured. Docker stats samples Core CPU and working-set memory throughout.

The proposed hardware work, subject to separate approval, is in the
[NET-01 and NET-04 first bench draft](ESP32_FIRST_BENCH_PLAN.md).

### Extended results

Completed 8 December 2026 on Apple M1, 16 GiB macOS 27.2.1. Docker
reported ARM64, 8 vCPUs and 7.748 GiB available. The send interval was
2,399.995 seconds. One fast Chrome tab and one tab with a 500 ms snapshot
delay were active.

| Metric | Result |
|---|---|
| Scheduled / expected after explicit loss / accepted | 2,342,400 / 2,342,368 / 2,342,368 |
| Overload and recovery | Queue reached 128/128 on the targeted socket. Client saw 1013. Core recorded one overflow and one reconnect. A verified fresh FULL restored preview 42.84 ms after burst launch and 20.26 ms after the client observed the close. |
| Explicit / unexplained loss | 32 source frames and their 32 transmit records / 0. The two gap counters measure the same missing frames. |
| Peer isolation | Affected device accepted 292,768. All seven peers accepted 292,800 each with zero gaps, overflows or reconnects. |
| Attribution and integrity | 0 attribution errors in 85,320 sampled previews and eight final payload checks. 0 CRC failures on the load streams. |
| Receiver queue high-water | 128, 29, 28, 29, 29, 28, 29, 29 complete messages in sender order. Sender userspace write buffers were 0 B when sampled after sends. |
| Core CPU and memory | 20.06% mean CPU, 29.66% sampled peak. Memory started at 38.56 MiB, ended at 50.55 MiB, and ranged up to 61.33 MiB. First- and last-quarter medians were 48.91 and 50.12 MiB across 1,197 total samples. |
| Dashboard estimate | Fast viewer p50 8.06 ms, p95 17.27 ms, p99 30.41 ms across 22,590 updates. Slow viewer p95 528.15 ms across 3,923 updates, with at most one delayed request in flight. |

A separate 11.993-second Compose trial also hit 128 and closed the
targeted socket with 1013. That burst left 86 explicitly lost
frames and took 12.08 ms from observed close to verified preview.
Each peer still accepted all 1,464 frames. Burst losses depend on how
much data the receiver validates between transport reads. They are
reconciled against its accepted watermark rather than inferred from the
configured queue cap.

The complete Fish Tales regression accepted 4,103 and 4,094 frames with
exact Canvas orientation, selection and reconnect recovery. Container
replacement and the persisted association passed again. Nine pytest tests,
the golden FULL and all 16 malformed vectors passed. Pytest still reports
the Starlette test-client deprecation warning. The isolated containers,
network and test registry volume were removed. Cabinet DMA timing and
radio interference remain unmeasured in these synthetic and loopback runs.

## WPC-Emu RAW replay

On 8 December 2026, the local CLI replayed `wpc-emu-dump (2).raw` from
Downloads through a provisioned device on loopback Core. The 738 groups
covered 71.860 seconds of emulator time. Core accepted all 2,214
mono1 FULLs, ending at frame sequence 2,214 and transmit sequence 2,215
(including the initial STATE), with zero CRC failures, invalid records,
transmit gaps or frame gaps. Headless Chrome compared all 4,096 Canvas
pixels of 12 displayed planes to the source dump using its LSB-first
bits. A separate desktop UI smoke test loaded and previewed that file,
started replay, stopped, restarted and closed. Core accepted six planes
across those two starts.

The focused socket test checks both CRC fields and exact payload and
sequence on every synthetic plane. A forced server close tests
same-boot recovery, including STATE, GAP and the next FULL. Full legacy
socket checks verified both Fish Tales recordings on two devices each.
The short Compose regression ran with `--clip-limit 101 --duration 12
--overload` and passed Canvas orientation, overload recovery and registry
persistence. The [replay instructions](README.md#wpc-emu-raw-replay)
describe the simulated intra-group cadence. The runs provide no cabinet
timing measurement.
