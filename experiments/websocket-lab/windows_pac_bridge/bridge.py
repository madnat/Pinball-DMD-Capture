"""Receive TTGO DMD frames and submit Gray2 pixels to the Freezy Windows DLL."""

import argparse
import asyncio
import ctypes
import logging
import os
from pathlib import Path
import re
import struct
import sys

from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

WIDTH, HEIGHT = 128, 32
PLANE_BYTES = WIDTH * HEIGHT // 8
DIMENSIONS = b"dimensions\0" + struct.pack("<II", WIDTH, HEIGHT)
FRAME_PREFIX = b"gray2Planes\0"
FRAME_HEADER = len(FRAME_PREFIX) + 4
FRAME_BYTES = FRAME_HEADER + 2 * PLANE_BYTES
LOG = logging.getLogger("pac-bridge")


def unpack_gray2(data: bytes) -> bytes:
    if len(data) != FRAME_BYTES or not data.startswith(FRAME_PREFIX):
        raise ValueError("expected a 1,040-byte gray2Planes message")
    low = data[FRAME_HEADER:FRAME_HEADER + PLANE_BYTES]
    high = data[FRAME_HEADER + PLANE_BYTES:]
    return bytes(
        ((lo >> bit) & 1) | (((hi >> bit) & 1) << 1)
        for lo, hi in zip(low, high)
        for bit in range(8)
    )


class PinMameOptions(ctypes.Structure):
    # 19 consecutive int32 fields per LibDmd/DmdDevice/PMOptions.cs at 80265a4.
    _fields_ = [
        (name, ctypes.c_int32)
        for name in (
            "Red Green Blue Perc66 Perc33 Perc0 DmdOnly Compact Antialias Colorize "
            "Red66 Green66 Blue66 Red33 Green33 Blue33 Red0 Green0 Blue0"
        ).split()
    ]


class FreezyDisplay:
    def __init__(self, directory: Path, ini: Path, rom: str):
        if sys.platform != "win32" or ctypes.sizeof(ctypes.c_void_p) != 8:
            raise RuntimeError("Freezy requires 64-bit Python on Windows")
        dll_path = directory / "DmdDevice64.dll"
        if not dll_path.is_file():
            raise FileNotFoundError(dll_path)
        if not ini.is_file():
            raise FileNotFoundError(ini)
        if not any((directory / "altcolor" / rom).glob("*.pac")):
            raise FileNotFoundError(f"Place the PAC in {directory / 'altcolor' / rom}")
        self.directory = directory
        self.ini = ini
        self.rom = rom
        self.dll = None

    def render(self, pixels: bytes) -> None:
        if self.dll is None:
            self.open()
        # Freezy copies this buffer before Render_4_Shades returns.
        buffer = (ctypes.c_uint8 * (WIDTH * HEIGHT)).from_buffer_copy(pixels)
        self.dll.Render_4_Shades(WIDTH, HEIGHT, buffer)

    def open(self) -> None:
        os.environ["DMDDEVICE_CONFIG"] = str(self.ini)
        # Keep the directory registered for native dependencies loaded later.
        search_path = os.add_dll_directory(str(self.directory))
        try:
            dll = ctypes.CDLL(str(self.directory / "DmdDevice64.dll"))
            dll.Open.argtypes = []
            dll.Open.restype = ctypes.c_int
            dll.Close.argtypes = []
            dll.Close.restype = ctypes.c_int32
            dll.PM_GameSettings.argtypes = [
                ctypes.c_char_p, ctypes.c_uint64, ctypes.POINTER(PinMameOptions),
            ]
            dll.PM_GameSettings.restype = None
            dll.Render_4_Shades.argtypes = [
                ctypes.c_uint16, ctypes.c_uint16, ctypes.POINTER(ctypes.c_uint8),
            ]
            dll.Render_4_Shades.restype = None
            if dll.Open() != 1:
                raise RuntimeError("Freezy Open() failed")
            try:
                options = PinMameOptions(Red=255, Green=69, Blue=0, Perc66=66, Perc33=33, Colorize=1)
                dll.PM_GameSettings(self.rom.encode("ascii"), 0, ctypes.byref(options))
            except BaseException:
                dll.Close()
                raise
        except BaseException:
            search_path.close()
            raise
        self.dll = dll
        self.search_path = search_path
        LOG.info("Freezy initialized for %s; check its log for PAC loading", self.rom)

    def close(self) -> None:
        if self.dll is not None:
            try:
                self.dll.Close()
            finally:
                self.search_path.close()


class Receiver:
    def __init__(self, render):
        self.render = render
        self.active = False

    async def receive(self, connection) -> None:
        if connection.request.path != "/dmd":
            await connection.close(1008, "use /dmd")
            return
        if self.active:
            await connection.close(1008, "DMD source already connected")
            return
        self.active = True
        count = 0
        try:
            async with asyncio.timeout(5):
                dimensions = await connection.recv()
            if dimensions != DIMENSIONS:
                await connection.close(1003, "expected binary 128x32 dimensions")
                return
            LOG.info("128x32 source connected from %s", connection.remote_address)
            async for message in connection:
                try:
                    if not isinstance(message, bytes):
                        raise ValueError("expected a binary WebSocket message")
                    pixels = unpack_gray2(message)
                except ValueError as error:
                    await connection.close(1003, str(error))
                    return
                self.render(pixels)
                count += 1
                if count == 1 or count % 200 == 0:
                    LOG.info("Submitted %d frames to Freezy", count)
        except TimeoutError:
            await connection.close(1008, "dimensions timeout")
        except ConnectionClosed as error:
            LOG.info("Source disconnected: %s", error)
        finally:
            self.active = False
            LOG.info("Source session ended after %d frames", count)


async def listen(bind: str, port: int, display: FreezyDisplay) -> None:
    receiver = Receiver(display.render)
    async with serve(receiver.receive, bind, port, max_size=FRAME_BYTES, max_queue=4,
                     compression=None, ping_interval=None):
        LOG.info("Listening on ws://%s:%d/dmd", bind, port)
        await asyncio.Future()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freezy-dir", type=Path, required=True)
    parser.add_argument("--ini", type=Path, help="defaults to DmdDevice.ini in the Freezy folder")
    parser.add_argument("--rom", default="ft_l5")
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.rom):
        parser.error("--rom must be a ROM folder name")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    directory = args.freezy_dir.resolve()
    ini = args.ini.resolve() if args.ini else directory / "DmdDevice.ini"
    display = FreezyDisplay(directory, ini, args.rom)
    try:
        asyncio.run(listen(args.bind, args.port, display))
    except KeyboardInterrupt:
        pass
    finally:
        display.close()


if __name__ == "__main__":
    main()
