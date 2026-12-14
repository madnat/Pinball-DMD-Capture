import asyncio
import os
import socket
from base64 import b64decode
from contextlib import AsyncExitStack
from hashlib import sha256
from struct import pack
from uuid import uuid4
from zlib import crc32

import httpx
import pytest
import uvicorn
from websockets.exceptions import InvalidStatus

from pinball_connect.ingest import Device, DeviceStream
from pinball_connect.main import create_app
from pinball_connect.raw import decode_raw, scheduled_groups
from pinball_connect.receiver_queue import MeasuredWebSocket
from pinball_connect.simulator import CaptureSender, replay_raw
from pinball_connect.wire import MAX_RECORD, Kind, decode

HEADER = bytes.fromhex("52 41 57 00 01 80 20 03")
DOTS = (
    {(0, 0), (8, 2), (109, 30)},
    {(0, 0), (8, 2), (14, 5)},
    {(0, 0), (127, 31)},
)


def plane(dots, msb=False):
    pixels = bytearray(512)
    for x, y in dots:
        pixels[y * 16 + x // 8] |= 1 << (7 - x % 8 if msb else x % 8)
    return bytes(pixels)


def raw(*timestamps):
    payload = b"".join(plane(dots) for dots in DOTS)
    return HEADER + b"".join(pack("<I", timestamp) + payload for timestamp in timestamps)


def test_long_hold_preserves_group_starts_without_delaying_planes():
    groups = decode_raw(raw(100, 5_089, 5_114))
    assert [times for _, times in scheduled_groups(groups)] == [
        [0, 8000, 16000], [4_989_000, 4_997_000, 5_005_000], [5_014_000, 5_014_001, 5_014_002],
    ]


def test_orientation_shades_and_pacing():
    groups = decode_raw(raw(900, 900, 903))
    assert [g.elapsed_us for g in groups] == [0, 0, 3000]
    assert groups[0].planes == tuple(plane(dots, msb=True) for dots in DOTS)
    shades = groups[0].shades()
    assert (shades[0], shades[2 * 128 + 8], shades[-1], shades[7]) == (3, 2, 1, 0)
    assert [times for _, times in scheduled_groups(groups)] == [
        [0, 1, 2], [3, 1000, 2000], [3000, 3001, 3002],
    ]


@pytest.mark.parametrize(("data", "error"), [
    (b"RAW", "header"),
    (HEADER[:-1] + b"\x02" + raw(10)[8:], "header"),
    (HEADER, "no image groups"),
    (raw(20, 21)[:-1], "Truncated RAW record 2"),
    (raw(20, 19), "goes backwards at record 2"),
    (raw(0xffffffff, 0), "goes backwards at record 2"),
])
def test_invalid_raw(data, error):
    with pytest.raises(ValueError, match=error):
        decode_raw(data)


@pytest.mark.parametrize("disconnect", [False, True])
def test_authenticated_raw_replay(disconnect):
    asyncio.run(exercise(disconnect))


async def exercise(disconnect):
    uid = uuid4()
    token = uuid4().hex
    stream = DeviceStream(uuid4())
    core = create_app({uid: Device(sha256(token.encode()).digest(), stream)})
    interrupted = False

    async def app(scope, receive, send):
        async def receive_with_disconnect():
            nonlocal interrupted
            if disconnect and stream.highest_frame == 1 and not interrupted:
                interrupted = True
                await send({"type": "websocket.close", "code": 1012})
                return {"type": "websocket.disconnect", "code": 1012}
            return await receive()

        await core(scope, receive_with_disconnect if scope["type"] == "websocket" else receive, send)
    server = uvicorn.Server(uvicorn.Config(
        app, ws=MeasuredWebSocket, ws_max_size=MAX_RECORD,
        ws_per_message_deflate=False, log_level="warning",
    ))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        uri = f"ws://127.0.0.1:{listener.getsockname()[1]}/api/v1/capture/ws"
        server_task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            async with asyncio.timeout(5):
                while not server.started:
                    await asyncio.sleep(0.001)

                wrong = CaptureSender(uri, uid, "wrong")
                with pytest.raises(InvalidStatus) as failed:
                    await wrong.handshake()
                assert failed.value.response.status_code == 403

                groups = decode_raw(raw(1200, 1500))
                class ReplaySender(CaptureSender):
                    async def send(self, kind, body, uptime=0, frame=0):
                        await super().send(kind, body, uptime, frame)
                        if disconnect and frame == 1:
                            await self.socket.wait_closed()

                sender = ReplaySender(uri, uid, token)
                progress = []

                def preview(group):
                    if group is groups[1]:
                        image = stream.raw_preview.image
                        if disconnect:
                            assert image is None
                        else:
                            assert image[0].frame == 3 and image[2] == groups[0].shades()

                await replay_raw(sender, groups, lambda state, count: progress.append((state, count)), preview)
                assert progress[-1] == ("Finished", 6)
                assert stream.accepted_frames == stream.highest_frame == 6
                assert stream.highest_tx == (10 if disconnect else 7)
                assert stream.crc_failures == stream.invalid == stream.frame_loss.total == 0
                assert stream.tx_loss.total == int(disconnect)
                assert stream.reconnects == int(disconnect)
                records = [decode(packet) for packet in stream.recent.values()]
                if disconnect:
                    assert ("Reconnecting", 1) in progress
                    assert [record.kind for record in records[2:5]] == [Kind.STATE, Kind.GAP, Kind.FULL]
                    assert records[3].body["first_tx"] == records[3].body["last_tx"] == "3"
                frames = [record for record in records if record.kind == Kind.FULL]
                assert [frame.frame for frame in frames] == list(range(1, 7))
                assert [frame.uptime_us for frame in frames] == [0, 8000, 16000, 300000, 300001, 300002]
                for frame, dots in zip(frames, DOTS * 2):
                    assert frame.kind == Kind.FULL and frame.device == uid
                    assert frame.body == plane(dots, msb=True)
                    packet = stream.recent[frame.tx]
                    assert packet[96:100] == pack(">I", crc32(frame.body))
                    assert packet[-4:] == pack(">I", crc32(packet[:-4]))
        finally:
            server.should_exit = True
            await server_task


def test_dashboard_raw_groups():
    asyncio.run(check_dashboard_groups())


async def check_dashboard_groups():
    uid, machine = uuid4(), uuid4()
    token = uuid4().hex
    stream = DeviceStream(machine)
    core = create_app({uid: Device(sha256(token.encode()).digest(), stream)})
    server = uvicorn.Server(uvicorn.Config(core, ws=MeasuredWebSocket, log_level="warning"))
    first = decode_raw(raw(10))[0]
    second_dots = tuple({(127 - x, 31 - y) for x, y in dots} for dots in DOTS)
    second = decode_raw(HEADER + pack("<I", 20) + b"".join(plane(dots) for dots in second_dots))[0]

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        addr = f"127.0.0.1:{listener.getsockname()[1]}"
        sender = CaptureSender(f"ws://{addr}/api/v1/capture/ws", uid, token)
        sender.raw_preview = True
        server_task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            async with asyncio.timeout(15), AsyncExitStack() as stack:
                while not server.started:
                    await asyncio.sleep(0.001)
                http = await stack.enter_async_context(httpx.AsyncClient(base_url=f"http://{addr}"))
                page = None
                if chrome := os.getenv("PINBALL_TEST_CHROME"):
                    from playwright.async_api import async_playwright

                    driver = await stack.enter_async_context(async_playwright())
                    browser = await driver.chromium.launch(executable_path=chrome)
                    stack.push_async_callback(browser.close)
                    page = await browser.new_page()
                    await page.goto(f"http://{addr}/")

                async def snapshot(tx):
                    while True:
                        response = await http.get("/api/v1/dashboard", params={"device": str(uid)})
                        data = response.json()
                        if int(data["devices"][0]["highest_tx"]) == tx:
                            return data
                        await asyncio.sleep(0.005)

                async def send_frame(seq, group):
                    await sender.send(Kind.FULL, group.planes[(seq - 1) % 3], seq, seq)
                    return await snapshot(sender.tx)

                async def assert_image(data, seq, group, dots):
                    simulator = data["simulator_preview"]
                    assert simulator["frame_seq"] == str(seq)
                    expected = bytes(sum((x, y) in plane_dots for plane_dots in dots)
                                     for y in range(32) for x in range(128))
                    assert set(expected) == {0, 1, 2, 3}
                    assert b64decode(simulator["pixels"]) == group.shades() == expected
                    assert b64decode(data["preview"]["pixels"]) == group.planes[2]
                    if page:
                        await page.wait_for_function(
                            "seq => document.querySelector('#dmd').dataset.frame === seq", arg=str(seq),
                        )
                        actual = await page.locator("#dmd").evaluate("""canvas => {
                            const {width, height} = canvas;
                            const pitch = width / 128;
                            const rgba = canvas.getContext('2d').getImageData(0, 0, width, height).data;
                            return {
                                centers: Array.from({length: 4096}, (_, i) => {
                                    const x = (i % 128) * pitch + Math.floor(pitch / 2);
                                    const y = Math.floor(i / 128) * pitch + Math.floor(pitch / 2);
                                    return Array.from(rgba.slice(4 * (y * width + x), 4 * (y * width + x) + 4));
                                }),
                                gap: Array.from(rgba.slice(0, 4)),
                            };
                        }""")
                        rgb = [(40, 20, 13), (136, 52, 14), (204, 80, 17), (255, 120, 28)]
                        assert actual["centers"] == [[*rgb[level], 255] for level in expected]
                        assert actual["gap"] == [16, 8, 5, 255]

                await sender.handshake()
                await sender.state()
                for seq in (1, 2):
                    assert (await send_frame(seq, first))["simulator_preview"] is None
                await assert_image(await send_frame(3, first), 3, first, DOTS)

                await send_frame(4, first)
                sender.tx += 1  # Missing transmit record in the middle of the triplet.
                assert (await send_frame(5, first))["simulator_preview"] is None
                assert (await send_frame(6, first))["simulator_preview"] is None
                if page:
                    await page.get_by_text("Waiting for a complete RAW image").wait_for()
                for seq in (7, 8, 9):
                    data = await send_frame(seq, second)
                await assert_image(data, 9, second, second_dots)

                await send_frame(10, first)
                await sender.send(Kind.GAP, {
                    "reason": "capture_discontinuity", "first_frame": None, "last_frame": None,
                    "lost_frames": None, "first_tx": None, "last_tx": None, "lost_records": None,
                }, 10)
                assert (await snapshot(sender.tx))["simulator_preview"] is None
                assert (await send_frame(11, first))["simulator_preview"] is None
                assert (await send_frame(12, first))["simulator_preview"] is None
                await send_frame(13, first)
                await sender.close()
                while stream.owner is not None:
                    await asyncio.sleep(0.001)
                await sender.recover(13)
                assert (await send_frame(14, first))["simulator_preview"] is None
                assert (await send_frame(15, first))["simulator_preview"] is None

                # A missing source plane also invalidates an otherwise continuous transmit sequence.
                await send_frame(16, first)
                assert (await send_frame(18, first))["simulator_preview"] is None
                for seq in (19, 20, 21):
                    data = await send_frame(seq, second)
                await assert_image(data, 21, second, second_dots)
                assert stream.accepted_frames == 20
                assert stream.highest_frame == 21
                assert stream.crc_failures == stream.invalid == 0
        finally:
            await sender.close()
            server.should_exit = True
            await server_task
