"""Decode WPC-Emu RAW v1 exports into PC-006 mono1 planes."""

from dataclasses import dataclass
from struct import Struct

HEADER = bytes.fromhex("52 41 57 00 01 80 20 03")
RECORD = Struct("<I512s512s512s")
MAX_PLANE_SPACING_US = 8_000
SHADE_PALETTE = ("#100b08", "#71310e", "#c35c16", "#ff9b36")
REVERSE_BITS = bytes(int(f"{value:08b}"[::-1], 2) for value in range(256))


@dataclass(frozen=True)
class Group:
    elapsed_us: int
    planes: tuple[bytes, bytes, bytes]

    def shades(self):
        return sum_planes(self.planes)


def sum_planes(planes):
    return bytes(
        ((a >> bit) & 1) + ((b >> bit) & 1) + ((c >> bit) & 1)
        for a, b, c in zip(*planes)
        for bit in range(7, -1, -1)
    )


def decode_raw(data):
    if not data.startswith(HEADER):
        raise ValueError("Invalid WPC-Emu RAW v1 header")
    body = memoryview(data)[len(HEADER):]
    if not body:
        raise ValueError("RAW recording has no image groups")
    if len(body) % RECORD.size:
        raise ValueError(f"Truncated RAW record {len(body) // RECORD.size + 1}")

    first = previous = RECORD.unpack_from(body)[0]
    groups = []
    for index, (timestamp, *planes) in enumerate(RECORD.iter_unpack(body), 1):
        if timestamp < previous:
            raise ValueError(f"RAW timestamp goes backwards at record {index}: {previous} → {timestamp} ms")
        groups.append(Group((timestamp - first) * 1000, tuple(p.translate(REVERSE_BITS) for p in planes)))
        previous = timestamp
    return groups


def scheduled_groups(groups):
    """Schedule planes before the next group without stretching across long holds."""
    previous = -1
    for index, group in enumerate(groups):
        interval = groups[index + 1].elapsed_us - group.elapsed_us if index + 1 < len(groups) else 0
        times = []
        for plane in range(3):
            previous = max(previous + 1, group.elapsed_us + min(interval * plane // 3, plane * MAX_PLANE_SPACING_US))
            times.append(previous)
        yield group, times
