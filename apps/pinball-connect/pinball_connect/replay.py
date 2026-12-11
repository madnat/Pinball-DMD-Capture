"""Read-only adapter for continuous timestamped Fish Tales mono1 clips."""

from dataclasses import dataclass
from struct import Struct
from zlib import crc32

LEGACY = Struct(">QI4sIII512s")


@dataclass(frozen=True)
class Sample:
    received_ns: int
    frame: int
    elapsed_us: int
    pixels: bytes


def samples(path):
    previous_frame = previous_time = 0
    with path.open("rb") as source:
        while raw := source.read(LEGACY.size):
            if len(raw) != LEGACY.size:
                raise ValueError("truncated Fish Tales record")
            receipt, length, magic, frame, elapsed, expected_crc, pixels = LEGACY.unpack(raw)
            if length != 528 or magic != b"DMD\0" or crc32(pixels) != expected_crc:
                raise ValueError("invalid Fish Tales record")
            if frame <= previous_frame or (previous_frame and elapsed <= previous_time):
                raise ValueError("recording crosses a capture reset; use a continuous clip")
            previous_frame, previous_time = frame, elapsed
            yield Sample(receipt, frame, elapsed, pixels)
