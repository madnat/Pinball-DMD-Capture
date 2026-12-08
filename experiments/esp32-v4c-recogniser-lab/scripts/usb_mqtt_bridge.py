"""Relay checked V4c UART records as MQTT DMD frames."""
import argparse
from datetime import datetime, timezone
import getpass
import json
from pathlib import Path
import struct
import threading
import time
import zlib

from scripts.capture import collect
from scripts.upload import verify_device

MAGIC = bytes.fromhex("FAD94D21")
PAYLOAD_BYTES = 528
ROOT = Path(__file__).resolve().parents[1]


class BridgeRecorder:
    """Keep the incoming bytes and separate CRC-checked frames from serial text."""

    def __init__(self, raw, serial_log, publish, publish_event=None):
        self.raw = raw
        self.serial_log = serial_log
        self.publish = publish
        self.pending = bytearray()
        self.event_line = bytearray()
        self.publish_event = publish_event
        self.events = 0
        self.invalid_events = 0
        self.sequences = []
        self.invalid = 0

    def write(self, data):
        self.raw.write(data)
        self.pending.extend(data)
        while self.pending:
            start = self.pending.find(MAGIC)
            if start < 0:
                safe = max(0, len(self.pending) - len(MAGIC) + 1)
                self.write_text(self.pending[:safe])
                del self.pending[:safe]
                break
            self.write_text(self.pending[:start])
            del self.pending[:start]
            size = len(MAGIC) + PAYLOAD_BYTES
            if len(self.pending) < size:
                break
            payload = bytes(self.pending[len(MAGIC):size])
            sequence, _, crc = struct.unpack_from(">III", payload, 4)
            if payload[:4] != b"DMD\0" or not sequence or zlib.crc32(payload[16:]) != crc:
                self.invalid += 1
                self.write_text(self.pending[:1])
                del self.pending[:1]
                continue
            del self.pending[:size]
            self.sequences.append(sequence)
            self.publish(payload)

    def write_text(self, data):
        self.serial_log.write(data)
        if self.publish_event is None:
            return
        self.event_line.extend(data)
        while (end := self.event_line.find(b"\n")) >= 0:
            line = bytes(self.event_line[:end]).strip()
            del self.event_line[:end+1]
            if not line.startswith(b"DMD_EVT "):
                continue
            try:
                payload = json.loads(line[8:])
                if not isinstance(payload, dict) or payload.get("version") != "0.1":
                    raise ValueError("unknown recognizer version")
                kind = payload["type"]
                if not isinstance(kind, str):
                    raise ValueError("invalid event type")
                expected = {"version", "type", "sequence", "elapsed_us", "ball"}
                if kind == "score":
                    expected.add("score")
                elif kind not in {"game_start", "ball_lock", "multiball", "extra_ball", "video_mode"}:
                    raise ValueError("unknown event type")
                if set(payload) != expected or any(type(payload[key]) is not int
                        or payload[key] < 0 for key in expected - {"version", "type"}):
                    raise ValueError("invalid event fields")
                if not payload["sequence"] or payload["ball"] > 3:
                    raise ValueError("invalid event sequence or ball")
            except (ValueError, UnicodeDecodeError, KeyError):
                self.invalid_events += 1
                continue
            self.events += 1
            self.publish_event(json.dumps(payload, separators=(",", ":")))
        if len(self.event_line) > 4096:
            self.event_line.clear()

    def flush(self):
        self.raw.flush()
        self.serial_log.flush()

    def finish(self):
        self.write_text(self.pending)
        self.pending.clear()
        self.flush()


def run(args, password):
    import paho.mqtt.client as mqtt
    from serial import Serial
    from serial.tools import list_ports

    verify_device(args.serial_port, list_ports.comports())
    client = mqtt.Client(protocol=mqtt.MQTTv311)
    client.max_queued_messages_set(2048)
    if args.username:
        client.username_pw_set(args.username, password)
    connected = threading.Event()
    connection_results = []
    events_topic = getattr(args, "events_topic", None)

    def on_connect(client, userdata, flags, result):
        connection_results.append(result)
        connected.set()

    client.on_connect = on_connect
    client.connect(args.host, args.port, keepalive=20)
    client.loop_start()
    directory = ROOT / "diagnostics"
    directory.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%fZ")
    base = directory / f"v4c-usb-bridge-{stamp}"
    published = []
    enqueue_errors = 0
    interrupted = False
    serial_error = None

    def publish(topic, payload):
        nonlocal enqueue_errors
        info = client.publish(topic, payload, qos=1, retain=False)
        if info.rc == mqtt.MQTT_ERR_SUCCESS:
            published.append(info)
        else:
            enqueue_errors += 1

    try:
        if not connected.wait(7) or connection_results[0] != 0:
            raise RuntimeError("MQTT connection failed")
        port = Serial(port=None, baudrate=args.baud, timeout=.2, exclusive=True)
        port.port, port.dtr, port.rts = args.serial_port, False, False
        print(f"Recording serial to {base}.raw and forwarding to {args.topic}", flush=True)
        with base.with_suffix(".raw").open("xb") as raw, base.with_suffix(".txt").open("xb") as log:
            recorder = BridgeRecorder(
                raw, log, lambda payload: publish(args.topic, payload),
                (lambda payload: publish(events_topic, payload)) if events_topic else None,
            )
            try:
                collect(port, recorder, args.duration, reset=True)
            except KeyboardInterrupt:
                interrupted = True
            except Exception as error:
                serial_error = f"{type(error).__name__}: {error}"
            finally:
                recorder.finish()
        deadline = time.monotonic() + 5
        for info in published:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            info.wait_for_publish(remaining)
        sequences = recorder.sequences
        metadata = {
            "serial_port": args.serial_port, "baud": args.baud, "reset_requested": True,
            "port_closed": not port.is_open, "topic": args.topic,
            "serial_error": serial_error, "duration_seconds": args.duration,
            "serial_frames": len(sequences), "invalid_serial_records": recorder.invalid,
            "events_topic": events_topic, "recognizer_records": recorder.events,
            "invalid_recognizer_records": recorder.invalid_events,
            "first_sequence": sequences[0] if sequences else None,
            "last_sequence": sequences[-1] if sequences else None,
            "sequence_gaps": sum(max(0, b-a-1) for a, b in zip(sequences, sequences[1:])),
            "nonincreasing": sum(b <= a for a, b in zip(sequences, sequences[1:])),
            "mqtt_enqueued": len(published), "mqtt_enqueue_errors": enqueue_errors,
            "mqtt_acknowledged": sum(info.is_published() for info in published),
        }
        base.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
        print(json.dumps(metadata, indent=2), flush=True)
        if interrupted:
            return 130
        has_records = bool(sequences) or bool(events_topic and recorder.events)
        return 0 if has_records and not (
            serial_error or recorder.invalid or recorder.invalid_events or enqueue_errors
        ) else 1
    finally:
        client.disconnect()
        client.loop_stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial-port", default="/dev/cu.usbserial-02073BE4")
    parser.add_argument("--baud", type=int, default=921600)
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--username")
    parser.add_argument("--topic", default="pinball/dmd/live/v1")
    parser.add_argument("--events-topic", help="Forward recognizer v0.1 JSON records to this topic")
    parser.add_argument("--duration", type=float, default=45)
    parser.add_argument("--reset", action="store_true", required=True,
                        help="Opt in to an ESP32 reset and new capture")
    args = parser.parse_args()
    if not 0 < args.duration < float("inf"):
        parser.error("--duration must be finite and positive")
    return run(args, getpass.getpass("MQTT password: ") if args.username else None)


if __name__ == "__main__":
    raise SystemExit(main())
