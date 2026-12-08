# Pinball Connect Core

Pinball Connect Core serves a local FastAPI liveness endpoint and accepts
authenticated PC-006 v1.0 full-frame records at `/api/v1/capture/ws`.
The [approved wire addendum](protocol/PC-006_WIRE_DRAFT.md) specifies the
binary and control formats. The [recording inventory](RECORDING_INVENTORY.md)
identifies the local replay inputs. Compose persists device-to-machine
associations and credential hashes in SQLite. The browser dashboard at `/`
shows the selected device’s latest 128×32 mono1 frame and diagnostics.
Receiver counters, watermarks and previews are process-local.

## Run locally with Python 3.12

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python protocol/check_vectors.py
.venv/bin/python -m pinball_connect
```

Open [the local dashboard](http://127.0.0.1:8000/) or run
`curl -fsS http://127.0.0.1:8000/health` in another terminal.

## Run with Compose

```sh
docker compose config --quiet
docker compose up --build --wait
curl -fsS http://127.0.0.1:8000/health
docker compose down
```

The service listens on the container interface. Compose publishes it to
127.0.0.1 on the host. Set `PINBALL_CONNECT_PORT` for a different host port.
Only set `PINBALL_CONNECT_BIND` deliberately. The health endpoint checks
process liveness. The named `registry` volume is mounted at
`/var/lib/pinball-connect`. `docker compose down` preserves it and
`docker compose down --volumes` deletes it. Frames and receiver state
are never written to the registry.

## Provision a local Capture simulator

Set `PINBALL_CONNECT_DEVICES_FILE` to an absolute JSON path outside the
repository. Use an object keyed by device UUID with `machine_uid` and a
unique `token` of at least 32 printable ASCII characters without spaces.
Generate tokens with `python -c 'import secrets; print(secrets.token_hex(32))'`.
For a persistent direct run set `PINBALL_CONNECT_DB` to a writable SQLite
path. Without that setting, direct runs use a temporary in-memory registry.

For Compose import, mount the file read-only and set the environment variable
to the container path. For example, use this local override alongside
`compose.yaml`:

```yaml
services:
  core:
    environment:
      PINBALL_CONNECT_DEVICES_FILE: /run/pinball-devices.json
    volumes:
      - /absolute/path/to/devices.json:/run/pinball-devices.json:ro
```

Make the file readable by the container user (UID 10001) and protect it on the
host. Start with `docker compose -f compose.yaml -f /path/to/override.yaml up --build --wait`.
Import is an atomic upsert by device UUID. Reimporting the same file leaves
the stored rows unchanged. Explicit fields update a matching device, and
omitted devices stay registered. Core stores a SHA-256 digest of each token.
After import, the named volume suffices to start a replacement container
without the override. An empty registry rejects all Capture upgrades.

A Capture client offers `pinball-capture.v1` and sends `X-Pinball-Device`
and `Authorization: Bearer <token>` on upgrade, followed by binary HELLO.
Run the app through its module entry point or the Dockerfile to enforce
the 2,140-byte WebSocket message-size limit and disable compression at reassembly.
The receiver admits up to 128 queued complete messages per socket. Overflow
closes that socket with code 1013 and increments its dashboard counter.
This module runs one server worker.

After a Core restart, a sender continuing its previous sequences receives
a null receiver watermark. The preview waits for STATE followed by a fresh,
verified FULL. Historical continuity stays unknown. The initial observed
sequences establish the new receiver baseline, and later gaps are counted
against it. Raw-frame retention remains disabled.

## Verify a recorded replay on real sockets

From this directory, pass the local continuous clip to the integration check.

```sh
PYTHONPATH=. .venv/bin/python tests/socket_replay.py   /path/to/fishtales_v01_frames_20261130_090358_250773Z.bin
```

The harness launches an ephemeral loopback receiver, provisions two distinct
devices and verifies every decoded frame against the recording. One device
reconnects after skipping a transmit sequence, reports the gap and resumes
with a full frame. Replay runs as quickly as per-frame verification allows.
The legacy samples preserve their source sequence and elapsed times, so
missing source indices reflect sampling. They are separate from transmit
loss. This is a correctness check and makes no throughput claim.

## Dashboard acceptance and load test

The viewer requests one latest snapshot at a time. It waits 100 ms after
each response for mono1 and 20 ms during connected RAW replay. The server keeps one live preview per device and no viewer
backlog. The local dashboard exposes device identifiers, diagnostics and
current pixels. Keep it on loopback unless an authenticated access boundary
protects it.

Install the optional browser test driver with
`.venv/bin/python -m pip install playwright==1.65.3`. With Docker running
and desktop Chrome installed, run the Compose harness with the two private
recordings. It automatically provisions temporary test devices, starts
Chrome headlessly and tears down its Compose project. Use `--chrome` to
supply a different compatible Chromium executable.

```sh
PYTHONPATH=. .venv/bin/python tests/compose_dashboard.py \
  /path/to/fishtales_v01_frames_20261130_090358_250773Z.bin \
  /path/to/fishtales_v01_frames_20261130_092727_993812Z.bin --duration 1800
```

## WPC-Emu RAW Replay

Run from `apps/pinball-connect` with the Python environment above. Provision
a simulator using the same JSON file for Core and replay. Keep the file
outside the repository and readable only by your user. For a disposable
local device, generate one in a new temporary directory:

```sh
replay_config=$(mktemp -d)
.venv/bin/python - "$replay_config/devices.json" <<'PY'
import json
import os
import secrets
import sys
from uuid import uuid4

device = str(uuid4())
with open(sys.argv[1], "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as output:
    json.dump({device: {"machine_uid": str(uuid4()), "token": secrets.token_hex(32)}}, output)
print(f"Device UUID: {device}")
print(f"Provisioning file: {sys.argv[1]}")
PY
export PINBALL_CONNECT_DEVICES_FILE="$replay_config/devices.json"
.venv/bin/python -m pinball_connect
```

In a second terminal, set `PINBALL_CONNECT_DEVICES_FILE` to the printed
provisioning path, then launch the desktop UI. The UI uses Tkinter, which
requires a Python installation with Tcl/Tk and a desktop session.

```sh
.venv/bin/python -m pinball_connect.replay_app --gui
```

Choose a RAW file and simulator device. The preview displays the sum of the
three plane bits as four shades. Start advances the preview with the
recording, and Stop closes the Capture session. The status and progress
show the current connection and planes sent. While replay is running,
[the Core dashboard](http://127.0.0.1:8000/) shows the latest complete
four-shade image. Core clears that preview on disconnect and keeps its counters.

Play the same recording from the CLI:

```sh
.venv/bin/python -m pinball_connect.replay_app --raw "$HOME/Downloads/wpc-emu-dump (2).raw"
```

Use `--device UUID` when the file provisions more than one device.
`--url ws://127.0.0.1:8000/api/v1/capture/ws` is the default Capture endpoint.
`--devices-file` overrides the environment variable. Game title and ROM
revision are optional local metadata in both interfaces. The CLI accepts
`--game-title` and `--rom-revision`. The metadata stays out of the PC-006
stream and has no effect on replay or identity.

The [WPC-Emu exporter](https://github.com/neophob/wpc-emu/blob/main/client/scripts/lib/pin2DmdExport.js)
writes an eight-byte header followed by 1,540-byte records. Each record
starts with a little-endian emulator timestamp in milliseconds, followed
by three 512-byte planes. Replay validates the complete file before
connecting. Empty files, invalid headers, partial records, and backwards
timestamps (including counter wrap) produce errors. Each plane's bits are
reversed within each byte to match PC-006 mono1. File order and row order
are preserved. The emulator's [DMD renderer](https://github.com/neophob/wpc-emu/blob/59975d8a01883031b4ea153f8c1b24a27c7ad62d/lib/boards/elements/output-dmd-display.js#L196-L220)
walks scanlines in order, uses [bit masks from 0x01 to 0x80](https://github.com/neophob/wpc-emu/blob/59975d8a01883031b4ea153f8c1b24a27c7ad62d/lib/boards/elements/bitmagic.js)
within each byte, and sums the three planes for preview. Each plane gets its
own authenticated FULL record with its own source sequence, transmit sequence,
and codec-generated CRCs.

The first record begins at zero. Replay schedules each group's planes at
the group timestamp and one-third and two-thirds of the interval to the
next group, capped at 8 ms and 16 ms after the group start. This keeps a
long recorded hold from delaying completion of the new image. Plane
timestamps are floored to whole microseconds, with a minimum increment of
1 µs for equal timestamps and the final group.
The scheduler uses absolute monotonic deadlines. The host can send closely
spaced deadlines back to back. This is simulated timing. The RAW file
supplies one time per group, and the sampled Fish Tales fixtures provide
no within-group timing reference for these exports.

The sender sends a heartbeat during long gaps. On a transient established
socket failure observed during transmission, replay pauses, attempts one
reconnect with the same boot and capture IDs, and announces STATE. A known
receiver watermark bounds any transmit GAP. Replay resends the pending
plane if the watermark does not cover its original transmission and
continues with FULL frames. Progress counts sent planes. Core's dashboard
counters show receiver acceptance.

### Four-shade simulator dashboard

RAW replay opts in on each authenticated Capture connection with the
`X-Pinball-Simulator-Preview: wpc-emu-raw-v1` HTTP upgrade header. This
local simulator convention defines RAW record *n*, starting at zero, as
source frames `3n+1`, `3n+2`, and `3n+3` in the same capture epoch.
The header describes how the simulator numbered the planes. The approved
PC-006 v1.0 record format stays unchanged and carries mono1 only. It has
no group field and reserves gray2 for later review.

Core feeds the dashboard compositor after successful PC-006 validation.
The compositor starts only on the first plane of a group and waits for
all three contiguous source planes. A STATE, GAP, transmit sequence gap,
source sequence gap, or reconnect clears the current group and image. The
dashboard waits for a complete triplet after a discontinuity and otherwise
holds the last complete image while the next group arrives. A completed
image expires after the preview freshness interval and clears on disconnect.

The dashboard snapshot still exposes the latest verified mono1 FULL in
`preview`. For a selected RAW replay, `simulator_preview` separately
carries 4,096 base64-encoded shade indices (one byte per pixel, row-major,
values 0–3), the matching desktop palette and the source sequence of the
third plane. The desktop shows a RAW image at the start of its group.
The dashboard shows the same pixels once Core accepts the third plane.
Live ESP32 connections continue to display mono1. Physical plane grouping
and grayscale reconstruction for live input would require acquisition
evidence and an agreed contract.

To include the optional Canvas pixel comparison in the RAW socket test,
install Playwright as described above and run:

```sh
PINBALL_TEST_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  .venv/bin/python -m pytest -q tests/test_raw_replay.py
```
