"""Bench listener for the TTGO mirror's gray2Planes WebSocket stream."""

import argparse
import asyncio
import json
import struct
import urllib.request
from pathlib import Path
from uuid import UUID

from pinball_connect.simulator import CaptureSender
from pinball_connect.wire import Kind
from websockets.asyncio.server import serve


DIMENSIONS = b"dimensions\0" + struct.pack("<II", 128, 32)
FRAME = b"gray2Planes\0"
PLANE_BYTES = 512
HEADER_BYTES = len(FRAME) + 4
REVERSE_BITS = bytes(int(f"{value:08b}"[::-1], 2) for value in range(256))

def preview_planes(packet):
    low = packet[HEADER_BYTES:HEADER_BYTES + PLANE_BYTES]
    high = packet[HEADER_BYTES + PLANE_BYTES:]
    # Three cumulative planes reconstruct min(shade, 1), then the second
    # and third levels when Core adds the three binary planes.
    return (
        bytes(lo | hi for lo, hi in zip(low, high)).translate(REVERSE_BITS),
        high.translate(REVERSE_BITS),
        bytes(lo & hi for lo, hi in zip(low, high)).translate(REVERSE_BITS),
    )


def upload_history(device, token, packet):
    request = urllib.request.Request(
        f"http://127.0.0.1:8000/api/v1/devices/{UUID(device)}/boots",
        data=packet, headers={"Authorization": f"Bearer {token}",
                              "Content-Type": "application/octet-stream"})
    with urllib.request.urlopen(request, timeout=3) as response:
        print("Core accepted boot history:", json.load(response)["boots"], flush=True)


async def run(bind, devices_path):
    (device, settings), = json.loads(devices_path.read_text()).items()

    async def forward(socket):
        if socket.request.path != "/dmd":
            await socket.close(code=1008, reason="Expected /dmd")
            return
        sender = CaptureSender(
            "ws://127.0.0.1:8000/api/v1/capture/ws",
            UUID(device), settings["token"], firmware="d1-mirror-bench-bridge",
        )
        sender.raw_preview = True
        frames = 0
        last_uptime = 0
        try:
            if await asyncio.wait_for(socket.recv(), timeout=5) != DIMENSIONS:
                await socket.close(code=1003, reason="Expected 128x32 dimensions")
                return
            print(f"Mirror connected from {socket.remote_address}", flush=True)
            async for packet in socket:
                if isinstance(packet, bytes) and packet.startswith(struct.pack("<I", 0x444D4401)):
                    # Await Core before consuming queued images, including on reconnect.
                    await asyncio.to_thread(upload_history, device, settings["token"], packet)
                    continue
                if isinstance(packet, str) and packet.startswith("D1 STATUS ") and len(packet) < 256:
                    print(f"{socket.remote_address}: {packet!r}", flush=True)
                    continue
                if (not isinstance(packet, bytes) or not packet.startswith(FRAME)
                        or len(packet) != HEADER_BYTES + 2 * PLANE_BYTES):
                    await socket.close(code=1003, reason="Invalid gray2Planes frame")
                    return
                if frames == 0:
                    await sender.handshake()
                    await sender.state()
                    start = asyncio.get_running_loop().time()
                uptime = int((asyncio.get_running_loop().time() - start) * 1_000_000)
                uptime = max(uptime, last_uptime + 1)
                for index, plane in enumerate(preview_planes(packet)):
                    await sender.send(Kind.FULL, plane, uptime + index, frames * 3 + index + 1)
                last_uptime = uptime + 2
                frames += 1
                if frames == 1 or frames % 120 == 0:
                    print(f"Frames forwarded to Core: {frames}", flush=True)
        finally:
            await sender.close()
            print(f"Mirror connection closed after {frames} frames", flush=True)

    async with serve(forward, bind, 8765, compression=None, max_size=2048,
                     max_queue=16, ping_interval=None):
        print(f"Mirror ingress listening on ws://{bind}:8765/dmd", flush=True)
        await asyncio.Future()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bind", required=True)
    parser.add_argument("--devices", required=True, type=Path)
    args = parser.parse_args()
    asyncio.run(run(args.bind, args.devices))
