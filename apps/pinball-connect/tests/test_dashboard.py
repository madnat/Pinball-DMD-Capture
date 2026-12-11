from hashlib import sha256
from time import monotonic, sleep
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from pinball_connect.ingest import Device, DeviceStream, STALE_SECONDS
from pinball_connect.main import create_app
from pinball_connect.wire import encode

from test_ingest import connect, full, send, start, state


def test_dashboard_latest_only_and_counters():
    uid, other, boot, epoch = (uuid4() for _ in range(4))
    stream, peer = DeviceStream(uuid4()), DeviceStream(uuid4())
    token = b"dashboard-test-only-token-123456789"
    devices = {uid: Device(sha256(token).digest(), stream), other: Device(sha256(token + b"2").digest(), peer)}
    with TestClient(create_app(devices)) as client:
        assert client.get("/").status_code == 200
        with connect(client, uid, token) as socket:
            start(socket, uid, boot, epoch)
            send(socket, state(uid, boot, epoch, 1))
            send(socket, full(uid, boot, epoch, 2, 1))
            send(socket, full(uid, boot, epoch, 4, 3))
            stream_state = client.get("/api/v1/dashboard", params={"device": str(uid)})
            for _ in range(100):
                preview = stream_state.json()["preview"]
                if preview and preview["frame_seq"] == "3":
                    break
                sleep(0.005)
                stream_state = client.get("/api/v1/dashboard", params={"device": str(uid)})
            assert stream_state.headers["cache-control"] == "no-store"
            data = stream_state.json()
            assert data["preview"]["frame_seq"] == "3"
            assert data["simulator_preview"] is None
            assert data["devices"][0]["preview_mode"] == "mono1"
            assert data["devices"][0]["accepted_frames"] == 2
            assert data["devices"][0]["tx_gaps"] == data["devices"][0]["frame_gaps"] == 1
            assert data["devices"][1]["accepted_frames"] == 0
            assert client.get("/api/v1/dashboard", params={"device": str(other)}).json()["preview"] is None

            raw = encode(full(uid, boot, epoch, 5, 4))
            damaged = raw[:-1] + bytes([raw[-1] ^ 1])
            socket.send_bytes(damaged)
            with pytest.raises(WebSocketDisconnect) as closed:
                socket.receive_bytes()
            assert closed.value.code == 1002
        data = client.get("/api/v1/dashboard", params={"device": str(uid)}).json()
        assert data["devices"][0]["crc_failures"] == 1
        assert data["devices"][0]["connection"] == "disconnected"
        assert data["preview"] is None

        stream.owner = object()
        stream.last_seen = monotonic() - STALE_SECONDS - 1
        data = client.get("/api/v1/dashboard", params={"device": str(uid)}).json()
        assert data["devices"][0]["connection"] == "stale"
        assert data["preview"] is None
