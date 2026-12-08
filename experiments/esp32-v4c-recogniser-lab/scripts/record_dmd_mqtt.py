"""Record exact MQTT payloads with host timestamps for offline DMD review."""
import argparse
from datetime import datetime, timezone
import getpass
import json
from pathlib import Path
import signal
import struct
import threading
import time

import paho.mqtt.client as mqtt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--username")
    parser.add_argument("--topic", default="pinball/dmd/live/v1")
    parser.add_argument("--duration", type=int, default=900, help="Seconds to record")
    args = parser.parse_args()
    if args.duration <= 0:
        parser.error("--duration must be positive")

    directory = Path(__file__).resolve().parents[1] / "diagnostics"
    directory.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc)
    path = directory / f"fishtales_live_{now.strftime('%Y%m%d_%H%M%S_%fZ')}.bin"
    stop = threading.Event()
    subscribed = threading.Event()
    count = 0

    def on_connect(client, userdata, flags, result):
        if result == 0:
            client.subscribe(args.topic, qos=1)
        else:
            print(f"Broker connection rejected ({result})", flush=True)
            stop.set()

    def on_subscribe(client, userdata, mid, granted):
        if tuple(granted) != (1,):
            print(f"Unexpected subscription grant {granted}", flush=True)
            stop.set()
            return
        print(f"Recording {args.topic} to {path}", flush=True)
        subscribed.set()

    def on_message(client, userdata, message):
        nonlocal count
        if message.retain:
            return
        payload = message.payload
        output.write(struct.pack(">QI", time.time_ns(), len(payload)) + payload)
        count += 1

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())

    client = mqtt.Client(protocol=mqtt.MQTTv311)
    if args.username:
        client.username_pw_set(args.username, getpass.getpass("MQTT password: "))
    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_message = on_message
    with path.open("xb") as output:
        client.connect(args.host, args.port, keepalive=20)
        client.loop_start()
        try:
            stop.wait(args.duration)
        finally:
            client.disconnect()
            client.loop_stop()
    path.with_suffix(".json").write_text(json.dumps({
        "topic": args.topic, "started_at": now.isoformat(),
        "payloads": count, "subscribed": subscribed.is_set(),
    }, indent=2) + "\n")
    print(f"Saved {count} payloads to {path}", flush=True)
    return 0 if subscribed.is_set() and count else 1


if __name__ == "__main__":
    raise SystemExit(main())
