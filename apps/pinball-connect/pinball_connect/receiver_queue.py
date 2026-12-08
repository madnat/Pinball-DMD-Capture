"""Sample Uvicorn's complete-message ASGI receive queue."""

from dataclasses import dataclass

from uvicorn.protocols.websockets.websockets_sansio_impl import WebSocketsSansIOProtocol

QUEUE_EXTENSION = "pinball.receiver_queue"
RECEIVER_QUEUE_CAPACITY = 128


@dataclass
class QueueMeasurement:
    queue: object
    high_water: int = 0
    overflowed: bool = False

    @property
    def depth(self):
        return self.queue.qsize()


class MeasuredWebSocket(WebSocketsSansIOProtocol):
    def send_receive_event_to_app(self):
        if self.close_sent:
            self.frames = []
            return
        extensions = self.scope.setdefault("extensions", {})
        stats = extensions.get(QUEUE_EXTENSION)
        if stats is None:
            stats = extensions[QUEUE_EXTENSION] = QueueMeasurement(self.queue)
        if stats.depth >= RECEIVER_QUEUE_CAPACITY:
            self.frames = []
            stats.overflowed = True
            self.conn.send_close(1013, "receiver queue full")
            self.handle_parser_exception()
            return
        super().send_receive_event_to_app()
        stats.high_water = max(stats.high_water, stats.depth)
