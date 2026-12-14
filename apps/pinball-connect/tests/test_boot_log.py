from hashlib import sha256
from uuid import uuid4
import struct

from fastapi.testclient import TestClient
from pinball_connect.boot_log import TRACE, SCHEMA, SIZE
from pinball_connect.ingest import Device, DeviceStream
from pinball_connect.main import create_app


def packet(ids, stopped=False):
    data = bytearray(SIZE)
    struct.pack_into("<I", data, 0, SCHEMA)
    for n in ids:
        events = [500, 1] + [0xffffffff, 0] * 11
        if stopped:
            events[18:20] = [1234, 7]
        TRACE.pack_into(data, 4 + n % 5 * TRACE.size, SCHEMA, n, *events, b"handover")
    return bytes(data)


def test_upload_without_frame():
    uid = uuid4()
    client = TestClient(create_app({uid: Device(sha256(b"secret").digest(), DeviceStream(uuid4()))}))
    path = f"/api/v1/devices/{uid}/boots"
    assert client.post(path, content=packet([9])).status_code == 403
    client.headers.update({"Authorization": "Bearer secret"})
    assert client.post(path, content=b"bad").status_code == 400
    assert client.post(path, content=bytes(SIZE+1)).status_code == 413
    assert client.post(path, content=packet(range(5,10), True)).is_success
    assert client.post(path, content=packet(range(6,11))).is_success
    boots = client.get(path).json()["boots"]
    assert [row["id"] for row in boots] == [10,9,8,7,6]
    assert boots[1]["events"]["Capture stopped"]["detail"] == "handover"
    assert "Capture stopped" not in boots[0]["events"]


def test_restart_preserves_history_without_images(tmp_path, monkeypatch):
    import json
    uid = uuid4()
    token = "a" * 32
    source = tmp_path / "source.json"
    source.write_text(json.dumps({str(uid): {"token": token, "machine_uid": str(uuid4())}}))
    monkeypatch.setenv("PINBALL_CONNECT_DB", str(tmp_path / "devices.sqlite"))
    monkeypatch.setenv("PINBALL_CONNECT_DEVICES_FILE", str(source))
    path = f"/api/v1/devices/{uid}/boots"
    with TestClient(create_app()) as client:
        assert client.post(path, headers={"Authorization": "Bearer " + token},
                           content=packet([5], True)).is_success
    monkeypatch.delenv("PINBALL_CONNECT_DEVICES_FILE")
    with TestClient(create_app()) as client:
        assert client.get(path).json()["boots"][0]["events"]["Capture stopped"]["value"] == 7
        assert client.get("/api/v1/dashboard").json()["devices"][0]["accepted_frames"] == 0
