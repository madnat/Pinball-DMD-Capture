# PC-006 draft addendum — full-frame reference protocol

Approved for the simulator pass. This defines wire version 1.0 under
[PC-006](../../../docs/pinball-connect/PC-006_Recogniser_Interface_Contract.md)
and [PC-005](../../../docs/pinball-connect/PC-005_Development_Roadmap.md) at
`fc5ca6af41e14febce63bfa22b1ff3446dbb1322`. The version is independent of
product document revisions. Production transport selection remains subject to validation.

## Common record

One complete record per message. All binary integers are unsigned big-endian.
UUIDs are 16 bytes in canonical text order, without GUID byte swapping.
Byte offsets are zero-based. Nil UUID denotes an absent capture epoch only.

| Offset | Bytes | Value |
|---:|---:|---|
| 0 | 4 | ASCII `PCAP` |
| 4 | 1 | Major, 1 |
| 5 | 1 | Minor, 0 |
| 6 | 1 | Type, 1 HELLO, 2 ACCEPT, 3 STATE, 4 DIAGNOSTICS, 5 HEARTBEAT, 6 FULL, 7 GAP |
| 7 | 1 | Flags, zero |
| 8 | 2 | Header length, 88 |
| 10 | 2 | Reserved, zero |
| 12 | 4 | Body length, excluding header and CRC trailer |
| 16 | 16 | Persistent device UUID |
| 32 | 16 | Boot UUID |
| 48 | 16 | Capture UUID or nil where permitted |
| 64 | 8 | Transmit record sequence |
| 72 | 8 | Boot-relative monotonic uptime in µs. For FULL, time of validated capture. For device control records, time of creation. Zero in ACCEPT. |
| 80 | 8 | Frame sequence, FULL only. Zero otherwise. |
| 88 | Variable | Body |
| 88 + body length | 4 | Packet CRC over every byte from magic through the end of the body, excluding the trailer |

Validate WebSocket reassembly size and total message length before body parsing.
Ceiling is 2,140 bytes (88 + 2,048 + 4), controls at most 2,048 bytes.
Disable compression for this reference transport. Reject unknown types, version
other than 1.0, nonzero reserved bits, invalid type lengths, trailing bytes and
CRC mismatch. A later version must explicitly negotiate extension support.

Both CRCs are CRC-32/ISO-HDLC (reflected polynomial `EDB88320`, init and
final XOR `FFFFFFFF`). The check vector `123456789` is `CBF43926`. The image
CRC covers exact pixel bytes. CRC provides integrity checking. Authentication
and transport trust are handled separately.

## FULL body

| Body offset | Bytes | Value |
|---:|---:|---|
| 0 | 1 | Format 1, mono1 row-major, MSB first |
| 1 | 1 | Quality 1, validated |
| 2 | 2 | Width, 128 |
| 4 | 2 | Height, 32 |
| 6 | 2 | Pixel length, 512 |
| 8 | 4 | Image CRC |
| 12 | 512 | Pixels |

Body length 524, total 616 bytes. Pixel `(x,y)` is byte
`16*y + x//8`, mask `0x80 >> (x%8)`, with origin at top left.
Gray2 packing, unsupported images, repeat encodings, batches and cumulative
receipt ACKs are reserved for later review. Represent a known acquisition
discontinuity with STATE/GAP and a fresh capture epoch when re-aligning.

## Control bodies

Each body is a single strict UTF-8 JSON object. Reject BOM, duplicate keys,
unknown fields, invalid UTF-8 and incorrect field types. Whitespace and key
order are free. Integer counter and sequence fields are canonical decimal
strings (`0` or nonzero-leading digits, in uint64 range) to preserve precision.
Numbers used for limits and format IDs are ordinary JSON integers. Fields are
required unless specified nullable. No floating values. IDs in binary headers
are authoritative.

| Type | Sender | Exact body fields |
|---|---|---|
| HELLO | Capture | `firmware` (1–64 printable ASCII bytes), `formats` ([1] for this profile), `max_record_bytes` (616–2140), `last_generated_tx` (decimal), `last_generated_frame` (decimal, nullable) |
| ACCEPT | Core | `format` (1), `max_record_bytes` (minimum of offered and server cap), `heartbeat_ms` (5000), `stale_ms` (15000), `receiver_highest_tx` (decimal, nullable, same boot and known receiver generation only) |
| STATE | Capture | `capture_state` (waiting/running/degraded/stopped), `signal` (present/absent/unknown), `reason` (1–128 printable ASCII bytes or null), `last_generated_tx`, `last_generated_frame` (same types as HELLO) |
| DIAGNOSTICS | Capture | `checked_frames`, `capture_errors`, `network_drops`, `local_drops` (nullable), `queue_depth`, `queue_capacity`, `queue_high_water`, `reconnects` (decimal), `last_generated_tx`, `last_generated_frame` (as in HELLO) |
| HEARTBEAT | Capture | `last_generated_tx`, `last_generated_frame` (as in HELLO) |
| GAP | Capture | `reason` (capture_discontinuity/queue_overflow/disconnect), `first_frame`, `last_frame`, `first_tx`, `last_tx`, `lost_frames`, `lost_records` (decimal or null) |

Range pairs are both known or both null, inclusive and ordered. A known range
requires a matching count. A known count may accompany an unknown range.
Frame fields refer to the capture UUID in the header and are null with a nil
capture UUID. Transmit fields refer to the device/boot. Counter snapshots are
per boot. Queue high-water is at least depth and at most capacity. The
generated transmit watermark is the highest allocated stream sequence at
snapshot time, including the current stream control record when applicable.
Allow in-flight records to arrive before classifying tail loss.

## Sequence, negotiation and reconnect

- Capture proposes WebSocket path `/api/v1/capture/ws` with subprotocol
  `pinball-capture.v1`. Authenticate a provisioned credential during upgrade
  and bind it to the device UUID. Use TLS beyond the loopback development
  boundary. Keep the device/machine association server-side.
- HELLO is the first message within 5 s. ACCEPT echoes its IDs and negotiates
  limits. Both use transmit sequence zero, outside the streaming sequence.
  Valid binary records only after acceptance. All later device records
  allocate a transmit sequence from 1 per boot, before queue insertion.
  A new capture epoch starts frame sequence at 1 and binds a fixed format
  and dimensions. Device uptime persists across capture epochs within the
  boot. FULL requires non-nil capture UUID and increments the frame
  index for each source frame, even if pixels match. Announce a new epoch
  with STATE before sending its first FULL. A delayed frame cannot switch
  the active epoch. FULL uptime must increase with frame sequence in its
  epoch. Control timestamps and frame timestamps use different sampling
  points and need not be ordered by transmit sequence. Uint64 counters
  never wrap in an epoch. A device reboot starts a new boot UUID.
- Server serializes connection ownership per device. Reject a second healthy
  socket. Allow replacement after verified close or 15 s without validated
  application traffic, invalidating the predecessor's connection generation.
  Propose 5 s control heartbeat during silence and diagnostics every 10 s.
  Authentication or binding failure closes with 1008, protocol errors with
  1002, oversized messages with 1009. These are prototype limits.
- On reconnect, preserve same-boot sequence and exchange watermarks. Send
  STATE for the current epoch and promptly send a fresh FULL if capture is
  active. Reconnect with jittered exponential backoff, nominally 0.5–30 s.
  Bound sender queue by count and age; discard stale backlog and report
  unrecoverable ranges with GAP or a later diagnostic snapshot. ACCEPT's
  watermark is a hint and carries no acknowledgement or durability promise.
  After server restart any lost receiver watermark is unknown.
- Maintain an ordered live stream, and a proposed bounded 256-record
  duplicate verification window per active boot. Compare complete bytes for
  a repeated transmit sequence in that window. Count identical retries once
  and quarantine conflicts. Frames outside the window or from a retired
  epoch cannot update live state. A sequence gap marks missing transmit
  records, without equating all missing records to lost physical frames.
  Reconcile declared and inferred ranges without double counting.
  Only a verified FULL restores the preview after reconnect or realignment.
  Disconnection changes connectivity and freshness; machine power stays
  unknown without independent evidence.

## Simulator baseline decisions

Approve or revise the 88-byte header, CRC trailer plus image CRC, binary UUID
representation and strict 1.0 profile. Confirm the split between binary frame
and bounded JSON control bodies, including exact schemas and decimal strings.
Confirm counter and watermark interpretation across reboot, re-alignment and
server restart, plus duplicate ownership and recovery rules. Review message
size and timing limits, the retry window and transport trust boundary before
implementation. Gate future transport selection on NET-01–10.

Run `python protocol/check_vectors.py` from the app root. The frozen synthetic
hex record marks asymmetric pixels and carries a timestamp above 32 bits.
Malformation cases include correct packet CRCs around invalid metadata or
pixels, so packet integrity alone cannot make a record valid.
