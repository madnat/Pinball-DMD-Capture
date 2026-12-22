# Engineering journal — from four DMD signals to a grayscale frame

**22 December 2026 · Design review · PC-006 v1.1**

This entry documents the yellow ESP32-C6 capture board as implemented in [7ce9d84](https://github.com/madnat/Pinball-DMD-Capture/tree/7ce9d84ec9482fe62b0e9209f8ea746cfec29213/experiments/three-board-bench). The blue C6 supplies test signals. The third ESP32 receives images and handles Wi-Fi. A daughterboard developer can start at [Receiving PC-006](#receiving-pc-006).

**The capture board identifies a compatible signal family.** It can tell a 33-row Whitestar-like scan from a 32-row long-delay scan. Data East and Sega can share the latter signature. There is no manufacturer or game ID on this link. The dashboard knows the emulator schedule separately and uses it to check the detector.

```mermaid
flowchart LR
    A["DMD source"] -->|"DOTCLK + SDATA"| B["PARLIO and DMA"]
    A -->|"DOTCLK + RCLK + RDATA"| C["Counters and timing"]
    B --> D["Locate complete scans"]
    C --> D
    D --> E["Lock family and reconstruct intensity"]
    E -->|"PC-006 over UART"| F["ESP32 daughterboard"]
    F -->|"TCP port 6006"| G["Pinball Core"]
```

## Entry 1 — What the four wires carry

These are the connections used between 3.3 V development boards. On the bench, connect matching GPIO numbers on blue and yellow and join their grounds. Ground is required in addition to the four signals. Each board has separate USB power. The pin numbers below describe the bench, not a cabinet ribbon connector. Establish connector pinout, signal levels, polarity and suitable input conditioning before attaching cabinet hardware.

| Yellow C6 input | Signal | How the receiver uses it |
|---|---|---|
| GPIO18 | DOTCLK, also DCLK | Rising edges count dot positions. Falling edges sample the pixel bit on GPIO19. |
| GPIO19 | SDATA | One serial bit per dot clock. The first received bit occupies bit 7 of a captured byte. |
| GPIO20 | RDATA | A rising edge marks the start of a candidate scan. The high interval also selects which hardware counters advance. |
| GPIO21 | RCLK | Rising edges count physical rows. Callback times provide the first-row delay and the spacing between rows. |

GPIO22 is outside the four-wire input. No column latch, blanking or brightness-enable signal is sampled. The reconstruction therefore depends on the observed row and plane layout. A **scan** runs from one RDATA rise to the next. A **frame** is a complete grayscale image. Some families need three scans for one frame.

### Starting and keeping the data aligned

1. Arm the yellow C6 while the source clocks are quiet. The bench starts the emulator first and resets the receiver during the emulator's startup wait. Check the initial counters and `origin_valid=1`. If activity invalidates the origin, provide a quiet interval and reset the receiver. Ordinary loss-of-lock recovery cannot establish a missing startup origin.
2. The parallel I/O peripheral (PARLIO) uses external DOTCLK and a one-bit data path. Direct memory access (DMA) continuously fills a 3,072-byte ring. The completion interrupt copies each 1,536-byte chunk into a pool of eight buffers. The worker retains 16,384 bytes of recent input. A chunk may contain parts of several scans.
3. For consecutive markers A and B, subtract their cumulative dot and row counts. Wait until DMA has supplied the data through B. With byte-aligned A, the scan begins at byte `A.dots / 8` and spans `(B.dots - A.dots) / 8` bytes in the circular history. For example, 8,448 clocks occupy 1,056 bytes even when a DMA boundary falls in the middle.
4. Check consecutive marker numbers, byte alignment, history availability, exact dot count and timing. A failed check abandons the partial image. When already locked, the receiver emits a gap and returns to waiting. A queue or counter fault also invalidates pending work. Keep missing data visible to the consumer.

See [start_capture, on_partial and consume](c6/main/main.cpp) and [buffer constants](c6/main/lab_core.h).

## Entry 2 — Why Whitestar needed hardware counting

The [Playboy recording](https://github.com/PPUC/dmdreader/tree/ab3d4fa3a55b0efd048340f65c4df3b297cff03b/logicanalyzer) has a row rise about 1 µs after the marker. In the strict emulator waveform, the first dot follows at 3.25 µs. By the time software read the live counters it could already be looking at the next scan. Giving the emulator more time hid the problem.

The current receiver assigns **two pulse counters to DOTCLK and two to RCLK**. RDATA gates each pair in hardware.

| Event | Counters that have stopped | Receiver action |
|---|---|---|
| RDATA falls | High-phase dots and rows | Save both cumulative high counts and measure marker width. |
| RDATA rises | Low-phase dots and rows | Add each frozen low count to its previously saved high count. Save these totals at the boundary. |
| Next scan starts | High-phase pair advances again | New edges cannot change the completed low counts or the saved high values. |

The change in the saved high-phase row count gives the number of row rises **during** RDATA high. Each frozen pair must be read before its gate reopens. The method protects edge counts from interrupt delay. It does not give hardware timestamps. A 1 µs programmed lead produced 6–7 µs callback delays on the test receiver. Use a logic analyser for electrical edge timing.

[Boundary simulation](boundary_test.cpp) exercises 80 callback delays. [Waveform checks](check_wave.cpp) decode the generated samples and compare their bits to the synthetic image library.

## Entry 3 — How the board selects a family

Count rows and dots before attaching a name. The firmware assumes width 192 for 64 rows and 128 otherwise. Divide the dot count by width times physical rows to estimate passes, then require an exact product. All times below are in microseconds. Bracketed intervals include the lower bound and exclude the upper bound.

| Published family | Rows | Dots per scan | Passes per row | Additional decision | Output |
|---|---:|---:|---:|---|---|
| DE16 | 16 | 4,096 | 2 | Small Data East geometry | 128×16 |
| GTS3 | 32 | 4,096 | 1 | Scan time [2,000, 5,200) | 128×32 |
| WPC | 32 | 4,096 | 1 | Scan time [6,600, 13,500) | 128×32 |
| LONG32 | 32 | 8,192 | 2 | No overlap, first row 575–760 after marker | 128×32 |
| EVEN | 33 | 8,448 | 2 | One overlap, first row at most 100 after marker | 128×32 |
| SAM | 32 | 16,384 | 4 | Four-pass layout | 128×32 |
| SEGA64 | 64 | 24,576 | 2 | Large display geometry | 192×64 |

Both LONG32 and EVEN require RDATA high for 320–470 µs inclusive. The first-row windows include their endpoints. The Rocky and Playboy recordings both had roughly 389 µs high pulses. Width alone cannot separate them. Rocky's first row was about 648 µs after the marker, after RDATA had fallen. Playboy's first row was inside the high pulse.

**Worked decision.** Suppose the deltas are 33 rows and 8,448 dots. There are 256 dots per physical row, or two passes of 128. A 389 µs marker, one overlapping row rise and a 6 µs callback delay satisfy EVEN. The decoder consumes all 1,056 input bytes and reconstructs the first 32 row pairs. The last 32 bytes represent the emulator's spare row. Its physical placement still needs confirmation on cabinets.

### Lock, confidence and release

- On initial acquisition or a family change, hold three consecutive compatible scans. On confirmation, open a new acquisition epoch and process the held scans in order. Lock time runs from the first candidate marker to that decision and includes DMA delivery.
- [The interval classifier](c6/main/fingerprint.h) also checks the typical interval after removing the longest. It casts a separate timing vote. The phase and geometry tests in [consume](c6/main/main.cpp) select the two-pass family. Core's 97 agreeing votes per 100 scans is a bench pass criterion, not a prerequisite for lock.
- A single extra idle RCLK at a source handoff has a narrow exception. The existing lock must be DE16, WPC or GTS3, with 4,096 dots, a marker shorter than 80 µs, no overlap and consistent row counts. The expected last row must already have all the data. Its elapsed time must fit the family window above, or [6,000, 10,000) for DE16. This allows evaluation before the idle edge.
- After more than one second without a published frame, the capture task releases the lock and clears pending scan state. Realistic mode inserts two seconds between profiles. Stress changes profiles immediately and sends three malformed startup scans.

## Entry 4 — Convert electrical scans to a common image

For a row with multiple passes, each pass contributes one width of consecutive bits. For pixel x of row y and pass z, read bit `(y × passes + z) × width + x`, MSB first. Apply these bench mappings in wire order.

| Family | Pixel conversion to levels 0–3 |
|---|---|
| DE16 | First bit plus twice the second bit |
| LONG32, EVEN, SEGA64 | Twice the first bit plus the second bit |
| SAM | Weight bits by 2, 4, 1, 5. Add 2 to the sum and divide by 4 using integer division. |
| WPC, GTS3 | Sum corresponding bits across three successive one-pass scans. Retain each source plane CRC. |

The frame timestamp is the first contributing marker's receiver uptime. The frame keeps its native dimensions. The daughterboard needs no family-specific brightness reconstruction. The mappings describe the tested synthetic layouts. Cabinet-specific brightness, plane order and unused rows remain validation work.

## Receiving PC-006

**Integration contract for daughterboard documentation.** Use the decoded image header for rendering. Use the STATE record for source context. The family label is optional diagnostic information. A consumer can display a valid frame without recognising the family name.

### 1. Connect the serial link

| Capture C6 | Daughterboard | Function |
|---|---|---|
| Yellow TXD, GPIO16, UART0 TX | GPIO18, UART1 RX on the tested ESP32 | One-way data |
| GND | GND | Signal reference |

Use a free receive input on a replacement board and update its UART pin assignment. The bench uses 3.3 V logic, **2,000,000 baud, 8 data bits, no parity, 1 stop bit**, no hardware flow control. No return wire, requests, acknowledgements or retransmission handshake are required. The two GPIO18 pins have different functions on different boards. Never connect the bridge RX to the yellow board's DOTCLK.

The [reference bridge](bridge/main/main.cpp) uses a 32 KiB UART receive buffer, a FIFO threshold of 32 bytes and reads up to 512 bytes at a time. A read can split one record or contain several. Keep parsing independent of Wi-Fi, display refresh and storage.

### 2. Find record boundaries

UART carries `COBS(decoded record) + 00`. Consistent Overhead Byte Stuffing (COBS) removes internal zero bytes. The capture board also writes a zero at startup. Ignore empty delimiters. Allocate up to **3,210 bytes including the delimiter** for an encoded record and **3,196 bytes** for a decoded one. A streaming decoder can write directly into the decoded buffer.

```text
For each UART byte
    On a UART overrun or framing error, discard through the next zero
    While discarding, resume with an empty buffer only after that zero
    On a nonzero byte, append it unless this would exceed 3,209 bytes
    On overflow, discard through the next zero and count an error
    On zero with a nonempty buffer, COBS-decode once, then clear the buffer
    Reject malformed COBS, invalid lengths or failed CRCs before using the record
```

For each COBS code byte c, copy the following c−1 bytes. Insert a zero only if c is less than 255 and another code follows. Reject any run extending beyond the encoded input or decoded capacity. See [unframe](core/codec.py) for the complete reference. After a damaged record, break animation continuity. The next valid complete image can stand alone once its epoch is known.

### 3. Validate the record envelope

All offsets below are **zero-based from the decoded record**. All multibyte integers are unsigned, big-endian. Read fields explicitly to avoid compiler padding and alignment differences.

| Offset | Bytes | Meaning and validation |
|---:|---:|---|
| 0 | 4 | ASCII PCAP, hex 50 43 41 50 |
| 4 | 2 | Major 1, minor 1 |
| 6 | 1 | Kind 3 through 7 |
| 7 | 1 | FULL allows 0 or 1. Controls require 0. |
| 8 | 2 | Header size 88 |
| 10 | 2 | Reserved, zero |
| 12 | 4 | Payload length N, at most 3,104 for an image or 2,048 for a control |
| 16 | 16 | Device ID, stable for the capture board |
| 32 | 16 | Boot ID, changes on restart |
| 48 | 16 | Acquisition epoch ID, zero while waiting |
| 64 | 8 | Record number across all kinds in this boot |
| 72 | 8 | Capture board uptime in µs |
| 80 | 8 | Image sequence within the epoch, zero on controls |
| 88 | N | Payload |
| 88 + N | 4 | CRC-32 over exactly the preceding 88 + N bytes |

First require 92–3,196 decoded bytes. Bound N before doing arithmetic, then require the exact length `92 + N`. Verify the record CRC before accepting any identity, counters or pixels. Use CRC-32/ISO-HDLC, the result of Python `zlib.crc32(data)`. The check value for ASCII `123456789` is `CBF43926`. Neither the COBS representation nor its delimiter participates in the CRC.

### 4. Track state and continuity

| Kind | Meaning | Receiver action |
|---:|---|---|
| 3 | STATE | Establish the device and boot. On running, track the current nonzero epoch. On waiting, clear frame continuity. |
| 4 | DIAGNOSTICS | Record checked frames, capture errors, local drops and queue watermarks. |
| 5 | HEARTBEAT | Update liveness. Do not synthesize a frame. |
| 6 | FULL | Validate and decode a complete image using the next section. |
| 7 | GAP | End any recognition streak and log the reason. Loss counts may be unknown. |

Controls are UTF-8 JSON. Counters inside the JSON are decimal strings or null where allowed. The binary header counters are integers. An illustrative acquisition STATE payload is shown below.

```json
{"last_generated_tx":"42","last_generated_frame":"0","capture_state":"running","signal":"present","reason":"EVEN|40051|0|5"}
```

This means EVEN, 40,051 µs acquisition, zero rejected startup probes and five idle releases. Later two-pass STATE reports use the longer field order in [the wire reference](PROTOCOL.md). A reason can also be idle, a rejection diagnostic or null. Do not rely on a fixed number of fields for all records.

Recommended consumer behaviour follows [Core's stream reader](core/stream.py).

1. On startup or a new device/boot pair, wait for a valid STATE. Discard incomplete prior images and clear sequence tracking. Starting midstream can require waiting for a periodic STATE.
2. Track record numbers across all kinds. Ignore duplicates and backwards records. A forward jump indicates missing records. Log it and break continuity. A control record consumes a record number without advancing the frame sequence.
3. On a new running epoch, reset frame tracking and dimensions. Repeated STATE reports for the same epoch preserve the streak. Normal frame numbering starts at 1. A late join can start higher and should be marked as a boundary.
4. Within an epoch require matching dimensions, increasing image sequence and increasing **image** timestamps. A newly acquired image can predate its announcing STATE because acquisition buffers scans. Do not enforce timestamp order across control and image kinds.
5. After a gap, accept the next valid full image in a known running epoch as a new start. A record jump and an image jump can describe the same loss. Report missing images separately from gap indicators.

The bridge currently validates records and forwards them. Core performs the stricter epoch and sequence checks above. A standalone daughterboard that performs recognition should implement those checks locally. The reference bridge clears UART synchronisation after 6.5 seconds without bytes. The sender normally refreshes STATE and heartbeat after five seconds without a STATE and diagnostics around every ten seconds. These intervals are separate from the one-second image lock timeout.

### 5. Decode a FULL payload

| Absolute offset | Bytes | Field |
|---:|---:|---|
| 88 | 1 | Pixel format 2 |
| 89 | 1 | Quantisation code 1 |
| 90 | 2 | Width W |
| 92 | 2 | Height H |
| 94 | 2 | Packed length P |
| 96 | 4 | CRC of P packed pixel bytes |
| 100 | 4 | CRC of W × H unpacked intensity bytes |
| 104 | 4 | CRC of W × H shape bytes, 0 for dark and 1 for any lit level |
| 108, 112, 116 | 4 each | Three input-plane CRCs when flag bit 0 is set. Otherwise require all three to be zero. |
| 120 | P | Row-major pixels, left to right, four per byte, no row padding |

Whitelist the three dimension pairs before allocating memory. Require `P = W × H / 4` and `N = 32 + P`. The final four bytes after the pixels are the enclosing record CRC. The maximum decoded size includes that CRC.

| Dimensions | Packed bytes P | Payload N | Decoded record | Unpacked pixels |
|---|---:|---:|---:|---:|
| 128×16 | 512 | 544 | 636 | 2,048 |
| 128×32 | 1,024 | 1,056 | 1,148 | 4,096 |
| 192×64 | 3,072 | 3,104 | 3,196 | 12,288 |

For example, a 128×32 FULL payload and a Whitestar input scan both occupy 1,056 bytes. The payload consists of 32 bytes of metadata plus 1,024 packed grayscale bytes. The scan consists of 33 physical row pairs. Never interpret the payload as a raw scan.

```c
// raw is a validated decoded FULL record. W and H are already checked.
for (size_t i = 0; i < (size_t)W * H; ++i) {
    unsigned shift = 6u - 2u * (i % 4u);
    gray[i] = (raw[120 + i / 4] >> shift) & 3u;
}
```

A pixel byte of hex 1B expands to levels 0, 1, 2, 3. Pixel (x, y) is at `gray[y * W + x]`. Check packed, grayscale and shape CRCs independently. Keep the original intensity bytes intact for display. A consumer can calculate shape CRC incrementally without another full-frame buffer. Plane CRCs describe input data the daughterboard generally cannot reconstruct from the grayscale image.

For exact scene lookup, [Core](core/recognition.py) uses width, height and grayscale CRC to select a candidate, then compares intensity bytes. Shape CRC ignores differences between lit levels. No animation identifier is transmitted. Core recognises motion from four consecutive library matches and resets the streak at a boundary.

### 6. Forward or consume

The existing [Wi-Fi bridge](bridge/main/wifi.hpp) sends complete decoded records over one TCP connection on port 6006, preserving the header, payload and CRC. There is no UART delimiter on TCP. Read exactly 88 bytes, check the header and bounded N, then read exactly N + 4 more. Reconnect and re-establish STATE if framing is lost. Do not assume a single socket read supplies a complete record.

At 2 Mbaud with 8N1, the line budget is 200,000 bytes/s. A maximum 3,210-byte UART record occupies up to 16.05 ms. At 40 full 192×64 frames/s that is up to 128,400 bytes/s before controls. Budget for bursts and sink stalls. Keep the UART reader separate from the network or display task. The tested bridge allocated 24 record slots. Its USB console reports queue peak, waits, exhaustion, send errors, disconnect flushes and UART faults. The capture board's own network counters are placeholders. Use the bridge and downstream sequence checks to diagnose forwarding loss.

## Acceptance test for a new daughterboard

Generate the portable fixture from this experiment directory. It contains six 100-image sequences. The hardware sweep uses eight 100-image profiles. The following test selects the first FULL in each of the first three fixture epochs. It does not open a serial port.

```sh
python3 core/fixture.py
PYTHONPATH=core python3 - <<'PY'
from pathlib import Path
from codec import unframe, decode
records = Path('core/bench.cobs').read_bytes().split(bytes([0]))
for index in (1, 102, 203):
    raw = unframe(records[index] + bytes([0]))
    image = decode(raw)
    print(image['width'], image['height'], len(raw),
          raw[96:108].hex(), raw[-4:].hex())
PY
```

| Fixture image | Decoded bytes | Packed, gray and shape CRCs in order | Record CRC |
|---|---:|---|---|
| 128×16 | 636 | b05c05ae b24c5705 60aa7849 | 77f2125c |
| 128×32 | 1,148 | f455e742 0a55bf5b 08d7d930 | 24f720bd |
| 192×64 | 3,196 | 1ef383cc 1ed0cd29 fc10088a | 6ab085fd |

These record CRCs apply only to the fixed fixture IDs, counters and timestamps. For the same live pixels, the image CRCs can match while the enclosing record CRC differs.

- Feed the fixture in arbitrary fragments, including one byte per read. Expect 600 images, six boundaries and zero invalid records. Verify the largest image with no buffer overrun.
- Corrupt one byte, remove a delimiter and inject an oversized run in separate tests. No damaged record may reach rendering or recognition. Verify recovery at a later valid record and a broken animation streak.
- Test duplicate records, a skipped image, a new boot, a late join and a size change. Reject a size change within the same epoch. Accept it after a new running STATE.
- On the bench compare the yellow USB stream, daughterboard UART counters and Core results. A complete Realistic sweep should give seven idle releases. Stress should reject three startup probes and make immediate transitions. Both expect 800 matched images and no unexplained losses.

See the [bench journal](JOURNAL.md) for measured results and [setup guide](README.md) for reproduction. The remaining review questions are cabinet signal conditioning, real plane weights, the physical spare-row position and behaviour on recordings outside the current families.
