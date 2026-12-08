"""Local dashboard compositor for explicitly identified WPC-Emu RAW senders."""

from .raw import sum_planes
from .wire import Kind

PREVIEW_HEADER = "X-Pinball-Simulator-Preview"
RAW_PREVIEW = "wpc-emu-raw-v1"


class RawPreview:
    def __init__(self):
        self.reset()

    def reset(self):
        self.planes = []
        self.last_frame = 0
        self.image = None

    def accept(self, record, previous_tx, received_at):
        # Called only after Core accepted the record, in this socket's generation.
        if record.kind in (Kind.STATE, Kind.GAP) or record.tx != previous_tx + 1:
            self.reset()
        if record.kind != Kind.FULL:
            return
        if self.last_frame and record.frame != self.last_frame + 1:
            self.reset()
        self.last_frame = record.frame
        plane = (record.frame - 1) % 3
        if plane == 0:
            self.planes.clear()
        if len(self.planes) != plane:
            return
        self.planes.append(record.body)
        if plane == 2:
            self.image = (record, received_at, sum_planes(self.planes))
            self.planes.clear()
