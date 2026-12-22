# PC-006 v1.1 bench stream

[Capture engineering journal and daughterboard integration guide](CAPTURE-ENGINEERING-JOURNAL.md)

The yellow C6 writes UART0 at 2,000,000 baud, 8N1. Each record uses COBS and ends in zero. The ESP32 validates the record and forwards the decoded bytes over TCP port 6006. Read 88 header bytes then payload length plus four bytes. TCP segmentation is independent of record boundaries. All integers are unsigned and big endian.

| Offset | Bytes | Meaning |
|---:|---:|---|
| 0 | 4 | PCAP magic |
| 4 | 2 | Major 1, minor 1 |
| 6 | 1 | Kind 3 state, 4 diagnostics, 5 heartbeat, 6 full image, 7 gap |
| 7 | 1 | Bit 0 indicates three plane CRCs |
| 8 | 4 | Header size 88 as u16, then reserved zero u16 |
| 12 | 4 | Payload length, at most 3104 |
| 16 | 48 | Device, boot and acquisition epoch IDs, 16 bytes each |
| 64 | 8 | Record number |
| 72 | 8 | Device uptime in microseconds |
| 80 | 8 | Image sequence within epoch, zero for controls |
| 88 | variable | Image or UTF-8 JSON control |
| 88 + length | 4 | CRC-32 of header and payload |

Full images begin with bytes 2 and 1 for format and quantisation, then width, height and packed length as u16. Six u32 CRCs follow for packed pixels, unpacked grayscale, binary shape and three optional input planes. Absent plane CRCs are zero. Use the same CRC-32 as Python zlib.crc32. Four row-major pixels occupy each byte, first pixel in bits 7–6. Grayscale bytes are 0 through 3. Shape bytes are 1 for nonzero intensity and 0 otherwise. Supported dimensions are 128×16, 128×32 and 192×64.

State reason strings carry bench telemetry. At acquisition the fields separated by vertical bars are family, lock time in µs, rejected startup probes and idle releases. Two-pass reports carry family, normal and maximum row time, physical rows, agreeing votes, samples, callback delay, marker width, overlapping rising row clocks and rejected probes. Control schema validation is shared with the earlier wire version. See [link.hpp](c6/main/link.hpp), [stream.py](core/stream.py) and [models.py](core/models.py).

Core matches each frame by size and grayscale CRC and confirms the bytes against the synthetic library. A contiguous sequence of four matches confirms motion. A gap, new epoch or unexpected image interrupts the streak. These identifiers cover the test pattern library only.
