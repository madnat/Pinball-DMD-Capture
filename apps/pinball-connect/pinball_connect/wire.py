"""Transport-independent PC-006 v1.0 records."""

import json
import re
from dataclasses import dataclass
from enum import IntEnum
from struct import Struct
from uuid import UUID
from zlib import crc32

HEADER = Struct(">4sBBBBHHI16s16s16sQQQ")
IMAGE = Struct(">BBHHHI")
SUBPROTOCOL = "pinball-capture.v1"
MAX_RECORD = 2140
FULL_SIZE = 616
UINT64_MAX = (1 << 64) - 1


class Kind(IntEnum):
    HELLO = 1
    ACCEPT = 2
    STATE = 3
    DIAGNOSTICS = 4
    HEARTBEAT = 5
    FULL = 6
    GAP = 7


class WireError(ValueError):
    pass


class CRCError(WireError):
    pass


class Oversized(WireError):
    pass


@dataclass(frozen=True)
class Record:
    kind: Kind
    device: UUID
    boot: UUID
    capture: UUID | None
    tx: int
    uptime_us: int
    frame: int = 0
    body: dict | bytes = b""


def check(condition, reason):
    if not condition:
        raise WireError(reason)


def decimal(value):
    check(isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,19}", value), "invalid counter")
    result = int(value)
    check(result <= UINT64_MAX, "counter overflow")
    return result


def nullable(value):
    return None if value is None else decimal(value)


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate control key")
        result[key] = value
    return result


def ascii_string(value, limit):
    return isinstance(value, str) and 1 <= len(value) <= limit and all(" " <= c <= "~" for c in value)


def control(record):
    kind, body = record.kind, record.body
    check(isinstance(body, dict), "expected control object")
    watermarks = {"last_generated_tx", "last_generated_frame"}
    queue = {"checked_frames", "capture_errors", "network_drops", "local_drops",
             "queue_depth", "queue_capacity", "queue_high_water", "reconnects"}
    ranges = {"first_frame", "last_frame", "first_tx", "last_tx", "lost_frames", "lost_records"}
    fields = {
        Kind.HELLO: watermarks | {"firmware", "formats", "max_record_bytes"},
        Kind.ACCEPT: {"format", "max_record_bytes", "heartbeat_ms", "stale_ms", "receiver_highest_tx"},
        Kind.STATE: watermarks | {"capture_state", "signal", "reason"},
        Kind.DIAGNOSTICS: watermarks | queue,
        Kind.HEARTBEAT: watermarks,
        Kind.GAP: ranges | {"reason"},
    }
    check(body.keys() == fields[kind], "invalid control fields")
    if watermarks <= body.keys():
        check(decimal(body["last_generated_tx"]) >= record.tx, "transmit watermark below record")
        frame = nullable(body["last_generated_frame"])
        check(record.capture is not None or frame is None, "frame watermark without epoch")
    if kind in (Kind.HELLO, Kind.ACCEPT):
        size = body["max_record_bytes"]
        check(type(size) is int and FULL_SIZE <= size <= MAX_RECORD, "invalid record limit")
    if kind == Kind.HELLO:
        formats = body["formats"]
        check(isinstance(formats, list) and len(formats) == 1
              and type(formats[0]) is int and formats[0] == 1, "invalid formats")
        check(ascii_string(body["firmware"], 64), "invalid firmware name")
    if kind == Kind.ACCEPT:
        for field, value in (("format", 1), ("heartbeat_ms", 5000), ("stale_ms", 15000)):
            check(type(body[field]) is int and body[field] == value, "invalid acceptance")
        nullable(body["receiver_highest_tx"])
    if kind == Kind.STATE:
        check(body["capture_state"] in ("waiting", "running", "degraded", "stopped"), "invalid capture state")
        check(body["signal"] in ("present", "absent", "unknown"), "invalid signal state")
        reason = body["reason"]
        check(reason is None or ascii_string(reason, 128), "invalid state reason")
    if kind == Kind.DIAGNOSTICS:
        for field in queue - {"local_drops"}:
            decimal(body[field])
        nullable(body["local_drops"])
        check(decimal(body["queue_depth"]) <= decimal(body["queue_high_water"])
              <= decimal(body["queue_capacity"]), "invalid queue watermarks")
    if kind == Kind.GAP:
        check(body["reason"] in ("capture_discontinuity", "queue_overflow", "disconnect"), "invalid gap reason")
        for scope, count_key in (("frame", "lost_frames"), ("tx", "lost_records")):
            first, last, count = (nullable(body[key]) for key in (f"first_{scope}", f"last_{scope}", count_key))
            check((first is None and last is None)
                  or (first is not None and last is not None and 0 < first <= last
                      and count == last - first + 1), "invalid gap range")
            if scope == "frame" and record.capture is None:
                check(first is None and count is None, "frame gap without epoch")


def encode(record: Record) -> bytes:
    if record.kind == Kind.FULL:
        pixels = record.body
        check(isinstance(pixels, bytes) and len(pixels) == 512, "invalid pixels")
        body = IMAGE.pack(1, 1, 128, 32, 512, crc32(pixels)) + pixels
    else:
        control(record)
        body = json.dumps(record.body, separators=(",", ":"), allow_nan=False).encode("utf-8")
    header = HEADER.pack(
        b"PCAP", 1, 0, record.kind, 0, HEADER.size, 0, len(body),
        record.device.bytes, record.boot.bytes,
        record.capture.bytes if record.capture else bytes(16),
        record.tx, record.uptime_us, record.frame,
    )
    packet = header + body
    message = packet + crc32(packet).to_bytes(4, "big")
    decode(message)
    return message


def decode(message: bytes, limit: int = MAX_RECORD) -> Record:
    if len(message) > limit:
        raise Oversized("message exceeds negotiated bound")
    check(len(message) >= HEADER.size + 4, "truncated record")
    magic, major, minor, kind_id, flags, size, reserved, length, device, boot, capture, tx, uptime, frame = HEADER.unpack_from(message)
    check((magic, major, minor, flags, size, reserved) == (b"PCAP", 1, 0, 0, HEADER.size, 0), "invalid header")
    try:
        kind = Kind(kind_id)
    except ValueError as exc:
        raise WireError("unknown record type") from exc
    check(length == len(message) - size - 4, "record length mismatch")
    if crc32(message[:-4]) != int.from_bytes(message[-4:], "big"):
        raise CRCError("packet CRC mismatch")
    device, boot, capture = (UUID(bytes=value) for value in (device, boot, capture))
    check(device.int != 0 and boot.int != 0, "nil device or boot UUID")
    capture = capture if capture.int else None
    check((tx == 0) == (kind in (Kind.HELLO, Kind.ACCEPT)), "invalid transmit sequence")
    check(kind != Kind.ACCEPT or uptime == 0, "nonzero acceptance uptime")
    body = message[size:-4]
    if kind == Kind.FULL:
        check(capture is not None and frame > 0, "missing frame identity")
        check(length == FULL_SIZE - HEADER.size - 4, "invalid FULL length")
        fmt, quality, width, height, count, expected = IMAGE.unpack_from(body)
        check((fmt, quality, width, height, count) == (1, 1, 128, 32, 512), "invalid image layout")
        body = body[IMAGE.size:]
        if crc32(body) != expected:
            raise CRCError("image CRC mismatch")
    else:
        check(frame == 0, "control record has a frame sequence")
        try:
            body = json.loads(body.decode("utf-8"), object_pairs_hook=unique_fields)
        except (UnicodeError, ValueError, RecursionError) as exc:
            raise WireError("invalid control JSON") from exc
    record = Record(kind, device, boot, capture, tx, uptime, frame, body)
    if kind != Kind.FULL:
        control(record)
    return record
