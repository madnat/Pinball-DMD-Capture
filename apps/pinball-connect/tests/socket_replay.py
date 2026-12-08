"""Explicit localhost integration check with a private continuous recording."""

import asyncio
import socket
import sys
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

import uvicorn
from websockets.asyncio.client import connect

from pinball_connect.ingest import Device, DeviceStream
from pinball_connect.main import SUBPROTOCOL, create_app
from pinball_connect.replay import samples
from pinball_connect.wire import MAX_RECORD, Kind, Record, decode, encode


async def wait_for(predicate):
    async with asyncio.timeout(10):
        while not predicate():
            await asyncio.sleep(0.001)


async def exercise(path):
    frames = list(samples(path))
    assert len(frames) > 2, "use a recording with at least three samples"
    tokens = {uuid4(): uuid4().hex for _ in range(2)}
    devices = {uid: Device(sha256(token.encode("ascii")).digest(), DeviceStream(uuid4()))
               for uid, token in tokens.items()}
    sender_ids = list(devices)
    configuration = uvicorn.Config(
        create_app(devices), ws="websockets-sansio", ws_max_size=MAX_RECORD,
        ws_per_message_deflate=False, log_level="warning",
    )
    server = uvicorn.Server(configuration)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        uri = f"ws://127.0.0.1:{listener.getsockname()[1]}/api/v1/capture/ws"
        serve = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            await wait_for(lambda: server.started)
            async with asyncio.TaskGroup() as tasks:
                first = tasks.create_task(replay(uri, sender_ids[0], devices[sender_ids[0]], tokens[sender_ids[0]], frames, True))
                second = tasks.create_task(replay(uri, sender_ids[1], devices[sender_ids[1]], tokens[sender_ids[1]], frames, False))
            print(f"Verified {first.result()} + {second.result()} recorded frames over two sockets")
        finally:
            server.should_exit = True
            await serve


async def replay(uri, uid, device, token, frames, reconnect):
    boot, capture = uuid4(), uuid4()
    tx = highest = verified = 0
    groups = (frames[:len(frames) // 2], frames[len(frames) // 2:]) if reconnect else (frames,)
    stream = device.stream
    for session, group in enumerate(groups):
        dropped_tx = tx + 1 if session else None
        tx += int(bool(session))

        def record(kind, uptime=0, frame=0, **body):
            nonlocal tx
            tx += 1
            return encode(Record(kind, uid, boot, capture, tx, uptime, frame, body))

        headers = {"Authorization": f"Bearer {token}", "X-Pinball-Device": str(uid)}
        async with connect(uri, subprotocols=[SUBPROTOCOL], additional_headers=headers) as client:
            await client.send(encode(Record(Kind.HELLO, uid, boot, capture, 0, group[0].elapsed_us, body={
                "firmware": "recording-replay", "formats": [1], "max_record_bytes": MAX_RECORD,
                "last_generated_tx": str(tx), "last_generated_frame": str(group[0].frame),
            })))
            accepted = decode(await client.recv())
            assert accepted.kind == Kind.ACCEPT
            assert accepted.body["receiver_highest_tx"] == (str(highest) if highest else None)
            assert stream.preview is None
            await client.send(record(
                Kind.STATE, group[0].elapsed_us, capture_state="running", signal="present",
                reason=None, last_generated_tx=str(tx + 1), last_generated_frame=str(group[0].frame),
            ))
            if dropped_tx is not None:
                await client.send(record(
                    Kind.GAP, group[0].elapsed_us, reason="disconnect", first_frame=None,
                    last_frame=None, lost_frames=None, first_tx=str(dropped_tx),
                    last_tx=str(dropped_tx), lost_records="1",
                ))
                await wait_for(lambda: stream.highest_tx == tx)
                assert stream.tx_loss.total == 1 and stream.preview is None
            for sample in group:
                tx += 1
                frame = Record(Kind.FULL, uid, boot, capture, tx, sample.elapsed_us, sample.frame, sample.pixels)
                await client.send(encode(frame))
                await wait_for(lambda: stream.highest_tx >= tx)
                assert stream.preview == frame
                verified += 1
            highest = tx
        await wait_for(lambda: stream.owner is None)
    assert stream.tx_loss.total == int(reconnect)
    assert stream.frame_loss.total == frames[-1].frame - len(frames)
    return verified


if __name__ == "__main__":
    asyncio.run(exercise(Path(sys.argv[1])))
