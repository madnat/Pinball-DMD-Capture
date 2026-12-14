import asyncio
import hmac
import os
from hashlib import sha256
from pathlib import Path
from time import monotonic
from uuid import UUID

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .dashboard import snapshot
from . import boot_log

from .ingest import STALE_SECONDS
from .raw_preview import PREVIEW_HEADER, RAW_PREVIEW, RawPreview
from .receiver_queue import QUEUE_EXTENSION
from .registry import load_devices
from .wire import SUBPROTOCOL, MAX_RECORD, CRCError, Kind, Oversized, Record, WireError, check, decode, encode


async def receive(socket, timeout, limit=MAX_RECORD):
    message = await asyncio.wait_for(socket.receive(), timeout)
    if message["type"] == "websocket.disconnect":
        raise WebSocketDisconnect(message["code"])
    raw = message.get("bytes")
    check(raw is not None, "binary records required")
    return raw, decode(raw, limit)


def create_app(devices=None):
    app = FastAPI(title="Pinball Connect Core")
    database = os.getenv("PINBALL_CONNECT_DB") if devices is None else None
    if devices is None:
        path = os.getenv("PINBALL_CONNECT_DEVICES_FILE")
        devices = load_devices(os.getenv("PINBALL_CONNECT_DB", ":memory:"), Path(path) if path else None)

    boot_log.mount(app, devices, database)
    assets = Path(__file__).with_name("static")
    app.mount("/assets", StaticFiles(directory=assets), name="dashboard-assets")

    @app.get("/", include_in_schema=False)
    async def dashboard():
        return FileResponse(assets / "index.html")

    @app.get("/api/v1/dashboard")
    async def dashboard_snapshot(device: UUID | None = None):
        return JSONResponse(snapshot(devices, device), headers={"Cache-Control": "no-store"})

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.websocket("/api/v1/capture/ws")
    async def capture(socket: WebSocket):
        try:
            uid = UUID(socket.headers.get("x-pinball-device", ""))
        except ValueError:
            uid = None
        device = devices.get(uid)
        auth = socket.headers.get("authorization", "").encode("latin-1")
        if (device is None or not auth.startswith(b"Bearer ")
                or not hmac.compare_digest(sha256(auth[7:]).digest(), device.token_digest)
                or SUBPROTOCOL not in socket.scope["subprotocols"]):
            await socket.close(code=1008)
            return

        await socket.accept(subprotocol=SUBPROTOCOL)
        stream, owner = device.stream, object()
        try:
            _, hello = await receive(socket, 5)
            check(hello.kind == Kind.HELLO, "expected HELLO")
            if hello.device != uid:
                raise PermissionError("credential does not match HELLO")
            highest = stream.connect(hello, owner)
            if socket.headers.get(PREVIEW_HEADER) == RAW_PREVIEW:
                stream.raw_preview = RawPreview()
            stream.queue_high_water = stream.receiver_queue_peak
            stream.queue_measurement = socket.scope.get("extensions", {}).get(QUEUE_EXTENSION)
            limit = hello.body["max_record_bytes"]
            accept = Record(Kind.ACCEPT, uid, hello.boot, hello.capture, 0, 0, body={
                "format": 1, "max_record_bytes": limit, "heartbeat_ms": 5000,
                "stale_ms": 15000, "receiver_highest_tx": str(highest) if highest else None,
            })
            await asyncio.wait_for(socket.send_bytes(encode(accept)), 5)
            while stream.owner is owner:
                remaining = STALE_SECONDS - (monotonic() - stream.last_seen)
                if remaining <= 0:
                    raise TimeoutError
                raw, record = await receive(socket, remaining, limit)
                if stream.owner is not owner or record.device != uid:
                    raise PermissionError("connection ownership lost")
                previous_tx = stream.highest_tx
                if stream.apply(record, raw):
                    stream.last_seen = monotonic()
                    if stream.raw_preview is not None:
                        stream.raw_preview.accept(record, previous_tx, stream.last_seen)
        except WebSocketDisconnect:
            pass
        except TimeoutError:
            if stream.owner is owner:
                stream.stale = True
            await socket.close(code=1008)
        except PermissionError:
            await socket.close(code=1008)
        except Oversized:
            stream.invalid += 1
            await socket.close(code=1009)
        except CRCError:
            stream.crc_failures += 1
            stream.invalid += 1
            await socket.close(code=1002)
        except WireError:
            stream.invalid += 1
            await socket.close(code=1002)
        finally:
            stream.disconnect(owner)

    return app


app = create_app()
