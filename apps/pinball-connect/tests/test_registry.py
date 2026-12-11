import json
import sqlite3
from hashlib import sha256
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from pinball_connect.main import create_app
from pinball_connect.registry import load_devices

from test_ingest import connect, full, send, start, state


def provision(path, uid, machine, token):
    path.write_text(json.dumps({str(uid): {"machine_uid": str(machine), "token": token.decode()}}))


def test_idempotent_import_and_atomic_collision(tmp_path):
    database, source = (tmp_path / name for name in ("devices.db", "provisioning.json"))
    device, machine = uuid4(), uuid4()
    token = b"fixture-token-only-0123456789abcdef"
    provision(source, device, machine, token)
    for _ in range(2):
        devices = load_devices(database, source)
        assert list(devices) == [device]
        assert devices[device].stream.machine == machine
        assert devices[device].token_digest == sha256(token).digest()

    other = uuid4()
    provision(source, other, machine, token)
    with pytest.raises(sqlite3.IntegrityError):
        load_devices(database, source)
    assert list(load_devices(database, None)) == [device]

    reassigned = uuid4()
    provision(source, device, reassigned, token)
    load_devices(database, source)
    source.unlink()
    persisted = load_devices(database, None)
    assert list(persisted) == [device] and persisted[device].stream.machine == reassigned
    assert token not in database.read_bytes()


def test_restart_same_epoch_remains_unknown_until_and_after_full(tmp_path):
    database, source = (tmp_path / name for name in ("devices.db", "provisioning.json"))
    device, machine, boot, epoch = (uuid4() for _ in range(4))
    token = b"fixture-token-only-0123456789abcdef"
    provision(source, device, machine, token)
    initial = load_devices(database, source)
    with TestClient(create_app(initial)) as client, connect(client, device, token) as socket:
        start(socket, device, boot, epoch)
        send(socket, state(device, boot, epoch, 1))
        send(socket, full(device, boot, epoch, 2, 1))
        socket.send_bytes(b"invalid record")
        with pytest.raises(WebSocketDisconnect):
            socket.receive_bytes()
    assert initial[device].stream.accepted_frames == 1

    source.unlink()
    restarted = load_devices(database, None)
    stream = restarted[device].stream
    with TestClient(create_app(restarted)) as client:
        with connect(client, device, token) as socket:
            assert start(socket, device, boot, epoch, tx=2, frame=1).body["receiver_highest_tx"] is None
            send(socket, full(device, boot, epoch, 3, 2))
            with pytest.raises(WebSocketDisconnect) as closed:
                socket.receive_bytes()
            assert closed.value.code == 1002
        assert stream.preview is None and stream.history_unknown

        with connect(client, device, token) as socket:
            start(socket, device, boot, epoch, tx=3, frame=2)
            send(socket, state(device, boot, epoch, 4, 2))
            # The protocol close synchronizes the preceding STATE in this test.
            socket.send_bytes(b"invalid record")
            with pytest.raises(WebSocketDisconnect):
                socket.receive_bytes()
        assert stream.preview is None and stream.history_unknown

        with connect(client, device, token) as socket:
            assert start(socket, device, boot, epoch, tx=4, frame=2).body["receiver_highest_tx"] == "4"
            send(socket, state(device, boot, epoch, 5, 2))
            frame = full(device, boot, epoch, 6, 3)
            send(socket, frame)
            socket.send_bytes(b"invalid record")
            with pytest.raises(WebSocketDisconnect):
                socket.receive_bytes()
        assert stream.accepted_frames == 1
        assert stream.history_unknown and stream.tx_loss.total == stream.frame_loss.total == 0
