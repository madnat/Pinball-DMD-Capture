"""Authenticated PC-006 Capture sender shared by replay and acceptance tests."""

import asyncio
from uuid import uuid4

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed

from .raw import scheduled_groups
from .raw_preview import PREVIEW_HEADER, RAW_PREVIEW
from .wire import MAX_RECORD, SUBPROTOCOL, Kind, Record, check, decode, encode


class CaptureSender:
    def __init__(self, url, uid, token, firmware="wpc-emu-raw-replay"):
        self.url, self.uid, self.token, self.firmware = url, uid, token, firmware
        self.boot, self.capture = uuid4(), uuid4()
        self.tx = self.frame = 0
        self.socket = None
        self.raw_preview = False
        self.write_high_water = 0

    def watermarks(self, tx):
        return {
            "last_generated_tx": str(tx),
            "last_generated_frame": str(self.frame) if self.frame else None,
        }

    async def handshake(self):
        headers = {"X-Pinball-Device": str(self.uid), "Authorization": f"Bearer {self.token}"}
        if self.raw_preview:
            headers[PREVIEW_HEADER] = RAW_PREVIEW
        self.socket = await connect(
            self.url, subprotocols=[SUBPROTOCOL], compression=None, max_size=MAX_RECORD,
            additional_headers=headers,
            open_timeout=5, close_timeout=2,
        )
        await self.socket.send(encode(Record(Kind.HELLO, self.uid, self.boot, self.capture, 0, 0, body={
            "firmware": self.firmware, "formats": [1], "max_record_bytes": MAX_RECORD,
            **self.watermarks(self.tx),
        })))
        response = await asyncio.wait_for(self.socket.recv(), 5)
        check(isinstance(response, bytes), "expected binary Capture ACCEPT")
        accepted = decode(response)
        check(self.socket.subprotocol == SUBPROTOCOL and accepted.kind == Kind.ACCEPT
              and (accepted.device, accepted.boot, accepted.capture) == (self.uid, self.boot, self.capture),
              "invalid Capture ACCEPT")
        return accepted.body["receiver_highest_tx"]

    async def send(self, kind, body, uptime=0, frame=0):
        self.tx += 1
        self.frame = max(frame, self.frame)
        await self.socket.send(encode(Record(kind, self.uid, self.boot, self.capture, self.tx, uptime, frame, body)))
        self.write_high_water = max(self.write_high_water, self.socket.transport.get_write_buffer_size())

    async def state(self, uptime=0):
        await self.send(Kind.STATE, {
            "capture_state": "running", "signal": "present", "reason": None,
            **self.watermarks(self.tx + 1),
        }, uptime)

    async def recover(self, uptime):
        """Reannounce the epoch and account for missing transmit records."""
        prior_tx = self.tx
        highest = await self.handshake()
        await self.state(uptime)
        if highest is not None and int(highest) < prior_tx:
            await self.send(Kind.GAP, {
                "reason": "disconnect", "first_frame": None, "last_frame": None, "lost_frames": None,
                "first_tx": str(int(highest) + 1), "last_tx": str(prior_tx),
                "lost_records": str(prior_tx - int(highest)),
            }, uptime)
        return int(highest or 0)

    async def close(self):
        if self.socket is not None:
            await self.socket.close()


async def replay_raw(sender, groups, status, preview=lambda group: None):
    """Replay on a monotonic clock. A transient disconnect pauses the timeline."""
    sender.raw_preview = True
    loop = asyncio.get_running_loop()
    try:
        status("Connecting", 0)
        await sender.handshake()
        await sender.state()
        start = loop.time()
        next_heartbeat = start + 5
        sent = 0

        async def transmit(kind, body, uptime, frame=0):
            nonlocal start, next_heartbeat
            prior_tx = sender.tx + 1
            try:
                await sender.send(kind, body, uptime, frame)
            except ConnectionClosed as error:
                if error.rcvd is not None and error.rcvd.code not in (1001, 1011, 1012, 1013):
                    raise
                status("Reconnecting", sent)
                paused = loop.time()
                await sender.close()
                await asyncio.sleep(0.5)
                highest = await sender.recover(uptime)
                elapsed = loop.time() - paused
                start += elapsed
                next_heartbeat += elapsed
                if frame and highest < prior_tx:
                    await sender.send(kind, body, uptime, frame)
                status("Connected", sent)

        status("Connected", sent)
        for group, times in scheduled_groups(groups):
            for index, (pixels, uptime) in enumerate(zip(group.planes, times)):
                while next_heartbeat < start + uptime / 1_000_000:
                    await asyncio.sleep(max(0, next_heartbeat - loop.time()))
                    heartbeat_us = int((next_heartbeat - start) * 1_000_000)
                    await transmit(Kind.HEARTBEAT, sender.watermarks(sender.tx + 1), heartbeat_us)
                    next_heartbeat += 5
                await asyncio.sleep(max(0, start + uptime / 1_000_000 - loop.time()))
                if index == 0:
                    preview(group)
                await transmit(Kind.FULL, pixels, uptime, sent + 1)
                next_heartbeat = loop.time() + 5
                sent += 1
                status("Connected", sent)
        await sender.close()
        if sender.socket.close_code != 1000:
            raise RuntimeError(f"Capture socket closed with code {sender.socket.close_code}")
        status("Finished", sent)
    finally:
        await sender.close()
