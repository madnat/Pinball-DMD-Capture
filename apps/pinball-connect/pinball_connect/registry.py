"""SQLite provisioning registry. Only associations and credential digests are stored."""

import json
import sqlite3
from contextlib import closing
from hashlib import sha256
from uuid import UUID

from .ingest import Device, DeviceStream


def configured_devices(path):
    if path is None:
        return []
    result = []
    devices, tokens = set(), set()
    for uid, item in json.loads(path.read_text()).items():
        device, machine = UUID(uid), UUID(item["machine_uid"])
        token = item["token"].encode("ascii")
        digest = sha256(token).digest()
        if (not device.int or not machine.int or device in devices or digest in tokens
                or len(token) < 32 or not all(33 <= char <= 126 for char in token)):
            raise ValueError("invalid or duplicate device provisioning")
        devices.add(device)
        tokens.add(digest)
        result.append((device, machine, token.decode("ascii")))
    return result


def provisioning(path):
    return [(str(device), str(machine), sha256(token.encode("ascii")).digest())
            for device, machine, token in configured_devices(path)]


def load_devices(database, source):
    rows = provisioning(source)
    with closing(sqlite3.connect(database)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.execute("""CREATE TABLE device (
                    device_uid TEXT PRIMARY KEY NOT NULL,
                    machine_uid TEXT NOT NULL,
                    token_digest BLOB NOT NULL UNIQUE CHECK (length(token_digest) = 32)
                ) STRICT""")
                db.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise ValueError(f"unsupported device registry schema: {version}")
            db.executemany("""INSERT INTO device VALUES (?, ?, ?)
                ON CONFLICT(device_uid) DO UPDATE SET
                    machine_uid = excluded.machine_uid,
                    token_digest = excluded.token_digest
                WHERE device.machine_uid != excluded.machine_uid
                   OR device.token_digest != excluded.token_digest""", rows)
            loaded = db.execute("SELECT device_uid, machine_uid, token_digest FROM device ORDER BY device_uid").fetchall()
    return {UUID(uid): Device(digest, DeviceStream(UUID(machine))) for uid, machine, digest in loaded}
