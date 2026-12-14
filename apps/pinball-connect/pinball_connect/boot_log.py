"""Bounded D1 startup telemetry, independent of the first image."""
import hmac
import json
import sqlite3
import struct
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from uuid import UUID

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

SCHEMA = 0x444D4401
TRACE = struct.Struct("<26I72s")
SIZE = 4 + 5 * TRACE.size
EVENTS = ("Reset", "Capture hardware ready", "Wi-Fi started", "IP acquired",
          "WebSocket attempt", "WebSocket connected", "J603 row clock",
          "J603 RD aligned", "First frame", "Capture stopped",
          "WebSocket lost", "Watchdog restart")
RESETS = ("Unknown", "Power on", "External", "Software", "Panic", "Interrupt watchdog",
          "Task watchdog", "Other watchdog", "Deep sleep", "Brownout", "SDIO")


def decode(data):
    if len(data) != SIZE or struct.unpack_from("<I", data)[0] != SCHEMA:
        raise ValueError
    boots = {}
    for slot in range(5):
        schema, number, *values, reason = TRACE.unpack_from(data, 4 + slot * TRACE.size)
        if not schema and not number:
            continue
        if schema != SCHEMA or not number or number % 5 != slot or values[0] == 0xffffffff:
            raise ValueError
        events = {}
        for i, name in enumerate(EVENTS):
            ms, value = values[i*2:i*2+2]
            if ms == 0xffffffff:
                continue
            detail = ""
            if i == 0:
                detail = RESETS[value] if value < len(RESETS) else "Unknown"
            if i == 9:
                detail = reason.split(b"\0")[0].decode("ascii")
            events[name] = dict(ms=ms, value=value, detail=detail)
        boots[number] = events
    if not boots:
        raise ValueError
    return boots


def mount(app, devices, database):
    cache = {}
    if database and database != ":memory:":
        with closing(sqlite3.connect(database)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS d1_boot_log (uid TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            for uid, payload in db.execute("SELECT uid, payload FROM d1_boot_log"):
                if UUID(uid) in devices:
                    cache[UUID(uid)] = json.loads(payload)

    @app.get("/api/v1/devices/{uid}/boots")
    async def history(uid: UUID):
        if uid not in devices:
            raise HTTPException(404)
        return JSONResponse(cache.get(uid, {"boots": []}), headers={"Cache-Control": "no-store"})

    @app.post("/api/v1/devices/{uid}/boots")
    async def upload(uid: UUID, request: Request):
        device = devices.get(uid)
        auth = request.headers.get("authorization", "").encode("latin1")
        if (not device or not auth.startswith(b"Bearer ") or
                not hmac.compare_digest(sha256(auth[7:]).digest(), device.token_digest)):
            raise HTTPException(403)
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > SIZE:
                raise HTTPException(413)
            data.extend(chunk)
        try:
            incoming = decode(data)
        except ValueError:
            raise HTTPException(400) from None
        # Earlier uploads may include milestones after the last safe flash checkpoint.
        old = {b["id"]: b["events"] for b in cache.get(uid, {}).get("boots", [])}
        rows = []
        for number, events in sorted(incoming.items(), reverse=True):
            previous = old.get(number, {})
            if previous.get("Reset") == events["Reset"]:
                events = previous | events
            rows.append(dict(id=number, events=events))
        result = dict(received=datetime.now(timezone.utc).isoformat(), boots=rows)
        if database and database != ":memory:":
            with closing(sqlite3.connect(database)) as db, db:
                db.execute("INSERT OR REPLACE INTO d1_boot_log VALUES (?,?)", (str(uid), json.dumps(result)))
        cache[uid] = result
        return {"boots": len(rows)}
