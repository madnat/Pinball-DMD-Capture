from hashlib import sha256
from contextlib import ExitStack
from pathlib import Path
from time import sleep
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from pinball_connect.ingest import Device, DeviceStream
from pinball_connect.main import SUBPROTOCOL, create_app
from pinball_connect.wire import Kind, Record, decode, encode

ROUTE = "/api/v1/capture/ws"
TOKEN = b"test-only-token-01234567890123456789"


def marks(tx, frame=None):
    return {"last_generated_tx": str(tx), "last_generated_frame": str(frame) if frame else None}


def start(socket, device, boot, epoch, tx=0, frame=None, max_size=2140):
    socket.send_bytes(encode(Record(Kind.HELLO, device, boot, epoch, 0, 1, body={
        **marks(tx, frame), "firmware": "test-simulator", "formats": [1],
        "max_record_bytes": max_size,
    })))
    return decode(socket.receive_bytes())


def connect(client, device, token=TOKEN):
    return client.websocket_connect(
        ROUTE, subprotocols=[SUBPROTOCOL],
        headers={"x-pinball-device": str(device), "Authorization": f"Bearer {token.decode()}"},
    )


def state(device, boot, epoch, tx, frame=None):
    return Record(Kind.STATE, device, boot, epoch, tx, 1, body={
        **marks(tx, frame), "capture_state": "running", "signal": "present", "reason": None,
    })


def full(device, boot, epoch, tx, frame, pixels=None, elapsed=None):
    return Record(Kind.FULL, device, boot, epoch, tx, elapsed or (2**32 + frame), frame,
                  pixels if pixels is not None else bytes([frame % 256]) * 512)


def send(socket, record):
    socket.send_bytes(encode(record))


def sync(socket, stream, tx):
    # Sending and then closing a socket synchronizes all earlier ASGI messages.
    socket.close()
    for _ in range(100):
        if stream.highest_tx == tx and stream.owner is None:
            return
        sleep(0.005)
    assert stream.highest_tx == tx and stream.owner is None


def test_golden_wire_bytes():
    raw = bytes.fromhex((Path(__file__).parents[1] / "protocol/synthetic_mono1.hex").read_text())
    decoded = decode(raw)
    assert decoded.device == UUID("00112233-4455-4677-8899-aabbccddeeff")
    assert decoded.uptime_us == 4294979641
    assert (decoded.tx, decoded.frame) == (42, 7)
    assert encode(decoded) == raw


def test_two_devices_reconnect_and_count_gaps_once():
    a, b, boot, epoch = (uuid4() for _ in range(4))
    other = TOKEN + b"2"
    stream_a, stream_b = DeviceStream(uuid4()), DeviceStream(uuid4())
    devices = {a: Device(sha256(TOKEN).digest(), stream_a), b: Device(sha256(other).digest(), stream_b)}
    with TestClient(create_app(devices)) as client, ExitStack() as stack:
        second = stack.enter_context(connect(client, b, other))
        assert start(second, b, boot, epoch).kind == Kind.ACCEPT
        send(second, state(b, boot, epoch, 1))
        send(second, full(b, boot, epoch, 2, 1))
        with connect(client, a) as first:
            assert start(first, a, boot, epoch).body["receiver_highest_tx"] is None
            send(first, state(a, boot, epoch, 1))
            frame = full(a, boot, epoch, 2, 1)
            send(first, frame)
            send(first, frame)
            sync(first, stream_a, 2)
        assert stream_a.duplicates == 1
        assert stream_a.preview is None
        with connect(client, a) as first:
            assert start(first, a, boot, epoch, 3, 2).body["receiver_highest_tx"] == "2"
            send(first, state(a, boot, epoch, 4, 3))
            send(first, Record(Kind.GAP, a, boot, epoch, 5, 2, body={
                "reason": "disconnect", "first_frame": "2", "last_frame": "2",
                "first_tx": "3", "last_tx": "3", "lost_frames": "1", "lost_records": "1",
            }))
            send(first, full(a, boot, epoch, 6, 3))
            sync(first, stream_a, 6)
        send(second, full(b, boot, epoch, 3, 2))
        sync(second, stream_b, 3)
    assert stream_a.tx_loss.ranges == [(3, 3)]
    assert stream_a.frame_loss.ranges == [(2, 2)]
    assert stream_a.tx_loss.total == stream_a.frame_loss.total == 1
    assert stream_b.tx_loss.total == stream_b.frame_loss.total == 0


def test_socket_policy_and_oversized_record():
    uid, boot, epoch = uuid4(), uuid4(), uuid4()
    stream = DeviceStream(uuid4())
    with TestClient(create_app({uid: Device(sha256(TOKEN).digest(), stream)})) as client:
        with pytest.raises(WebSocketDisconnect) as rejected:
            with connect(client, uid, b"wrong"):
                pytest.fail("invalid credential accepted")
        assert rejected.value.code == 1008
        with connect(client, uid) as owner:
            assert start(owner, uid, boot, epoch, max_size=616).body["max_record_bytes"] == 616
            with connect(client, uid) as duplicate:
                with pytest.raises(WebSocketDisconnect) as rejected:
                    start(duplicate, uid, boot, epoch)
                assert rejected.value.code == 1008
            owner.send_bytes(bytes(617))
            with pytest.raises(WebSocketDisconnect) as rejected:
                owner.receive_bytes()
            assert rejected.value.code == 1009


def test_epoch_change_and_conflicting_duplicate():
    device, boot, old, new = (uuid4() for _ in range(4))
    stream = DeviceStream(uuid4())
    stream.connect(Record(Kind.HELLO, device, boot, old, 0, 0), object())
    for record in (state(device, boot, old, 1), full(device, boot, old, 2, 1),
                   state(device, boot, new, 3), full(device, boot, new, 4, 1)):
        stream.apply(record, encode(record))
    assert stream.preview.capture == new
    for record, reason in (
        (full(device, boot, old, 5, 2), "epoch not announced"),
        (full(device, boot, new, 4, 1, bytes(512)), "conflicting duplicate"),
    ):
        with pytest.raises(ValueError, match=reason):
            stream.apply(record, encode(record))
    assert stream.preview.capture == new
