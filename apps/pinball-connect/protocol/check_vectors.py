"""Executable, draft-only conformance vectors. No dependency on the ASGI service."""

from pathlib import Path
from struct import Struct
from zlib import crc32

HEADER = Struct(">4sBBBBHHI16s16s16sQQQ")
FULL = Struct(">BBHHHI")
ZERO_UUID = bytes(16)


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def verify_full(message: bytes) -> tuple[tuple, bytes]:
    require(92 <= len(message) <= 2140, "message bounds")
    header = HEADER.unpack_from(message)
    magic, major, minor, kind, flags, size, reserved, body_size = header[:8]
    require(magic == b"PCAP", "magic")
    require((major, minor) == (1, 0), "version")
    require(kind == 6, "record type")
    require((flags, size, reserved) == (0, 88, 0), "header")
    require(body_size == 524 and len(message) == size + body_size + 4, "length")
    require(crc32(message[:-4]) == int.from_bytes(message[-4:], "big"), "packet CRC")
    require(all(uid != ZERO_UUID for uid in header[8:11]), "identifier")
    require(header[11] > 0 and header[13] > 0, "sequence")
    format_id, quality, width, height, pixel_length, expected_crc = FULL.unpack_from(message, size)
    require(format_id == 1, "format")
    require(quality == 1, "quality")
    require((width, height, pixel_length) == (128, 32, 512), "dimensions or pixel length")
    pixels = message[size + FULL.size:-4]
    require(crc32(pixels) == expected_crc, "image CRC")
    return header, pixels


def patched(message: bytes, offset: int, value: bytes) -> bytes:
    packet = message[:offset] + value + message[offset + len(value):-4]
    return packet + crc32(packet).to_bytes(4, "big")


def check() -> int:
    message = bytes.fromhex(Path(__file__).with_name("synthetic_mono1.hex").read_text())
    header, pixels = verify_full(message)
    require(header[8].hex() == "00112233445546778899aabbccddeeff", "golden device UUID")
    require(header[9].hex() == "102132435465476898a9bacbdcedfe0f", "golden boot UUID")
    require(header[10].hex() == "2031425364754869a8b9cadbecfd0e1f", "golden capture UUID")
    require(header[11:] == (42, 4294979641, 7), "golden counters")
    require(crc32(b"123456789") == 0xCBF43926, "CRC check value")
    require(crc32(pixels) == 0x94BEE8EF, "golden image CRC")
    require(message[-4:].hex() == "baf2b451", "golden packet CRC")
    lit = {
        (x, y)
        for y in range(32)
        for x in range(128)
        if pixels[16 * y + x // 8] & (0x80 >> (x % 8))
    }
    require(lit == {(0, 0), (9, 0), (127, 1), (3, 31)}, "pixel orientation")

    bad_records = [
        ("message bounds", message + bytes(1600)),
        ("message bounds", message[:87]),
        ("length", message[:-1]),
        ("length", message + b"\0"),
        ("length", patched(message, 12, (523).to_bytes(4, "big"))),
        ("magic", patched(message, 0, b"XXXX")),
        ("version", patched(message, 4, b"\x02")),
        ("record type", patched(message, 6, b"\xff")),
        ("header", patched(message, 10, b"\x01")),
        ("identifier", patched(message, 48, ZERO_UUID)),
        ("sequence", patched(message, 64, bytes(8))),
        ("format", patched(message, 88, b"\x02")),
        ("quality", patched(message, 89, b"\x00")),
        ("dimensions or pixel length", patched(message, 94, b"\x01\xff")),
        ("image CRC", patched(message, 100, b"\x00")),
        ("packet CRC", message[:-1] + bytes([message[-1] ^ 1])),
    ]
    for expected, invalid in bad_records:
        try:
            verify_full(invalid)
        except ValueError as error:
            require(str(error) == expected, f"expected {expected}; got {error}")
        else:
            raise ValueError(f"accepted malformed record: {expected}")
    return len(bad_records)


if __name__ == "__main__":
    print(f"Synthetic FULL, CRC check value and {check()} malformed records passed")
