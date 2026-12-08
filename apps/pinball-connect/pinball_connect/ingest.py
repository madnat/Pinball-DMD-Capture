"""In-memory, ordered receiver state for provisioned Capture devices."""

from collections import OrderedDict
from dataclasses import dataclass, field
from time import monotonic
from uuid import UUID

from .raw_preview import RawPreview
from .wire import Kind, Record, check, nullable

HISTORY = 256
STALE_SECONDS = 15


@dataclass
class Loss:
    ranges: list[tuple[int, int]] = field(default_factory=list)
    total: int = 0
    compacted_through: int = 0
    uncertain: bool = False

    def contains(self, index):
        return any(first <= index <= last for first, last in self.ranges)

    def add(self, start, end):
        if start > end:
            return
        if start <= self.compacted_through:
            self.uncertain = True
            start = self.compacted_through + 1
            if start > end:
                return
        merged = []
        for first, last in sorted([*self.ranges, (start, end)]):
            if merged and first <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(last, merged[-1][1]))
            else:
                merged.append((first, last))
        self.total += sum(b - a + 1 for a, b in merged) - sum(b - a + 1 for a, b in self.ranges)
        if len(merged) > HISTORY:
            self.compacted_through = merged.pop(0)[1]
        self.ranges = merged


@dataclass
class DeviceStream:
    machine: UUID
    owner: object | None = None
    last_seen: float = 0.0
    boot: UUID | None = None
    capture: UUID | None = None
    retired_boots: set[UUID] = field(default_factory=set)
    retired_captures: set[UUID] = field(default_factory=set)
    recent: OrderedDict = field(default_factory=OrderedDict)
    highest_tx: int = 0
    highest_frame: int = 0
    frame_uptime: int = 0
    generated_tx: int = 0
    generated_frame: int = 0
    tx_loss: Loss = field(default_factory=Loss)
    frame_loss: Loss = field(default_factory=Loss)
    preview: Record | None = None
    capture_state: str = "waiting"
    signal: str = "unknown"
    diagnostics: dict | None = None
    duplicates: int = 0
    invalid: int = 0
    crc_failures: int = 0
    accepted_frames: int = 0
    reconnects: int = 0
    preview_at: float = 0.0
    stale: bool = False
    needs_state: bool = True
    history_unknown: bool = False
    initial_tx_unknown: bool = False
    initial_frame_unknown: bool = False
    queue_measurement: object | None = None
    queue_high_water: int = 0
    queue_overflows: int = 0
    raw_preview: RawPreview | None = None

    @property
    def receiver_queue_peak(self):
        active = self.queue_measurement
        return max(self.queue_high_water, active.high_water if active is not None else 0)

    @property
    def pending_tx(self):
        return max(0, self.generated_tx - self.highest_tx)

    @property
    def pending_frames(self):
        return max(0, self.generated_frame - self.highest_frame)

    def use_capture(self, capture):
        if capture == self.capture:
            return
        check(capture not in self.retired_captures, "retired capture")
        if self.capture is not None:
            check(len(self.retired_captures) < HISTORY, "capture history capacity reached")
            self.retired_captures.add(self.capture)
        self.capture = capture
        self.highest_frame = self.frame_uptime = self.generated_frame = 0
        self.frame_loss = Loss()
        self.preview = None

    def connect(self, hello, owner):
        if self.owner is not None and monotonic() - self.last_seen < STALE_SECONDS:
            raise PermissionError("device already connected")
        if hello.boot != self.boot:
            check(hello.boot not in self.retired_boots, "retired boot")
            if self.boot is not None:
                check(len(self.retired_boots) < HISTORY, "boot history capacity reached")
                self.retired_boots.add(self.boot)
            self.boot = hello.boot
            self.capture = None
            self.retired_captures.clear()
            self.highest_tx = self.generated_tx = 0
            self.highest_frame = self.frame_uptime = self.generated_frame = 0
            self.recent.clear()
            self.tx_loss = Loss()
            self.frame_loss = Loss()
            self.diagnostics = None
        check(hello.capture not in self.retired_captures, "retired capture")
        if isinstance(hello.body, dict):
            if not self.highest_tx and int(hello.body["last_generated_tx"]):
                self.history_unknown = True
                self.initial_tx_unknown = self.initial_frame_unknown = True
            self.generated_tx = max(self.generated_tx, int(hello.body["last_generated_tx"]))
            if hello.capture == self.capture:
                self.generated_frame = max(self.generated_frame, nullable(hello.body["last_generated_frame"]) or 0)
        self.reconnects += int(self.last_seen > 0)
        self.stale = False
        self.raw_preview = None
        self.owner = owner
        self.last_seen = monotonic()
        self.preview = None
        self.capture_state, self.signal = "waiting", "unknown"
        self.needs_state = True
        return self.highest_tx or None

    def disconnect(self, owner):
        if self.owner is owner:
            self.queue_high_water = self.receiver_queue_peak
            if self.queue_measurement is not None:
                self.queue_overflows += int(self.queue_measurement.overflowed)
            self.queue_measurement = None
            self.owner = None
            self.raw_preview = None
            self.tx_loss.uncertain |= self.pending_tx > 0
            self.frame_loss.uncertain |= self.pending_frames > 0
            self.preview = None
            self.capture_state, self.signal = "waiting", "unknown"

    def apply(self, record, raw):
        check(record.boot == self.boot, "boot changed without handshake")
        check(record.kind not in (Kind.HELLO, Kind.ACCEPT), "unexpected handshake")
        if record.tx <= self.highest_tx:
            if record.tx in self.recent:
                check(self.recent[record.tx] == raw, "conflicting duplicate")
                self.duplicates += 1
            return False

        body = record.body
        if record.kind == Kind.STATE:
            self.use_capture(record.capture)
            self.needs_state = False
            self.capture_state, self.signal = body["capture_state"], body["signal"]
            if self.capture_state in ("waiting", "stopped") or self.signal == "absent":
                self.preview = None
        elif record.kind == Kind.FULL:
            check(not self.needs_state and record.capture == self.capture, "frame epoch not announced")
            check(self.capture_state in ("running", "degraded") and self.signal != "absent",
                  "capture is not active")
            check(record.frame > self.highest_frame
                  and (not self.highest_frame or record.uptime_us > self.frame_uptime), "nonmonotonic frame")
            check(not self.frame_loss.contains(record.frame), "frame declared lost")
            if not self.initial_frame_unknown:
                self.frame_loss.add(self.highest_frame + 1, record.frame - 1)
            self.initial_frame_unknown = False
            self.highest_frame, self.frame_uptime = record.frame, record.uptime_us
            self.generated_frame = max(self.generated_frame, record.frame)
            self.preview = record
            self.preview_at = monotonic()
            self.accepted_frames += 1
        elif record.kind == Kind.GAP:
            first, last = nullable(body["first_tx"]), nullable(body["last_tx"])
            check(last is None or last < record.tx, "gap covers current or future transmit sequence")
            # Ordered reception has already accounted for skipped transmit IDs.
            if first is not None:
                for accepted in self.recent:
                    check(not first <= accepted <= last, "gap overlaps accepted record")
            if first is None and nullable(body["lost_records"]):
                self.tx_loss.uncertain = True
            if record.capture == self.capture:
                first, last = nullable(body["first_frame"]), nullable(body["last_frame"])
                if first is not None:
                    check(not first <= self.highest_frame <= last, "gap overlaps latest frame")
                    self.frame_loss.add(first, last)
                elif nullable(body["lost_frames"]):
                    self.frame_loss.uncertain = True
        else:
            check(record.capture == self.capture, "control epoch not announced")
            if record.kind == Kind.DIAGNOSTICS:
                self.diagnostics = body

        if not self.initial_tx_unknown:
            self.tx_loss.add(self.highest_tx + 1, record.tx - 1)
        self.initial_tx_unknown = False
        self.highest_tx = record.tx
        self.generated_tx = max(self.generated_tx, record.tx)
        if isinstance(body, dict) and "last_generated_tx" in body:
            self.generated_tx = max(self.generated_tx, int(body["last_generated_tx"]))
            self.generated_frame = max(self.generated_frame, nullable(body["last_generated_frame"]) or 0)
        self.recent[record.tx] = raw
        if len(self.recent) > HISTORY:
            self.recent.popitem(last=False)
        return True


@dataclass(frozen=True)
class Device:
    token_digest: bytes
    stream: DeviceStream
