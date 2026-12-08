"""Read-only dashboard snapshots of the latest mono1 frame and optional RAW image."""

from base64 import b64encode
from time import monotonic

from .ingest import STALE_SECONDS
from .raw import SHADE_PALETTE
from .raw_preview import RAW_PREVIEW
from .receiver_queue import RECEIVER_QUEUE_CAPACITY


def snapshot(devices, selected):
    now = monotonic()
    summaries = []
    preview = simulator_preview = None
    for uid, device in devices.items():
        stream = device.stream
        age = max(0.0, now - stream.last_seen) if stream.last_seen else None
        connection = "disconnected"
        if stream.stale or (stream.owner is not None and age >= STALE_SECONDS):
            connection = "stale"
        elif stream.owner is not None:
            connection = "connected"
        frame = stream.preview
        preview_age = max(0.0, now - stream.preview_at) if frame is not None else None
        fresh = connection == "connected" and preview_age is not None and preview_age < STALE_SECONDS
        freshness = "live" if fresh else "stale" if preview_age is not None else "waiting"
        summaries.append({
            "device_uid": str(uid),
            "machine_uid": str(stream.machine),
            "connection": connection,
            "freshness": freshness,
            "preview_mode": RAW_PREVIEW if stream.raw_preview is not None else "mono1",
            "last_seen_ms": round(age * 1000, 3) if age is not None else None,
            "accepted_frames": stream.accepted_frames,
            "crc_failures": stream.crc_failures,
            "tx_gaps": stream.tx_loss.total,
            "frame_gaps": stream.frame_loss.total,
            "uncertain": stream.history_unknown or stream.tx_loss.uncertain or stream.frame_loss.uncertain,
            "history_unknown": stream.history_unknown,
            "receiver_queue_depth": stream.queue_measurement.depth if stream.queue_measurement else None,
            "receiver_queue_high_water": stream.receiver_queue_peak,
            "receiver_queue_capacity": RECEIVER_QUEUE_CAPACITY if stream.queue_measurement else None,
            "receiver_queue_overflows": stream.queue_overflows + int(
                stream.queue_measurement is not None and stream.queue_measurement.overflowed
            ),
            "highest_tx": str(stream.highest_tx),
            "highest_frame": str(stream.highest_frame),
            "reconnects": stream.reconnects,
            "invalid_records": stream.invalid,
            "duplicates": stream.duplicates,
        })
        if uid == selected and fresh:
            preview = {
                "device_uid": str(uid),
                "frame_seq": str(frame.frame),
                "uptime_us": str(frame.uptime_us),
                "received_age_ms": round(preview_age * 1000, 3),
                "pixels": b64encode(frame.body).decode("ascii"),
            }
        if uid == selected and connection == "connected" and stream.raw_preview and stream.raw_preview.image:
            last_plane, received_at, shades = stream.raw_preview.image
            age = now - received_at
            if age < STALE_SECONDS:
                simulator_preview = {
                    "format": RAW_PREVIEW,
                    "device_uid": str(uid),
                    "frame_seq": str(last_plane.frame),
                    "received_age_ms": round(age * 1000, 3),
                    "pixels": b64encode(shades).decode("ascii"),
                    "palette": SHADE_PALETTE,
                }
    return {"devices": summaries, "preview": preview, "simulator_preview": simulator_preview}
