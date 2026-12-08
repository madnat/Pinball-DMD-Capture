"""Receive Fish Tales frames and publish recognized observations to Home Assistant."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import logging
from pathlib import Path
import signal
import sqlite3
import struct
import threading
import time
import zlib

import paho.mqtt.client as mqtt

DEVICE = "fishtales_dmd"
STATE_TOPIC = "pinball/fishtales/dmd/state"
STATUS_TOPIC = "pinball/fishtales/dmd/availability"
HIGH_SCORE_HEADER = "9fcb1adffb6b6a59134a6bcc1c2bf4f6a878aef25bb79b95e96e0947bc1f3ae2"


@dataclass(frozen=True)
class Frame:
    sequence: int
    elapsed_us: int
    pixels: bytes

    @classmethod
    def decode(cls, payload):
        if len(payload) != 528 or payload[:3] != b"DMD" or payload[3] not in (0, 1):
            raise ValueError("invalid DMD envelope")
        sequence, elapsed, crc = struct.unpack_from(">III", payload, 4)
        pixels = payload[16:]
        if not sequence or zlib.crc32(pixels) != crc:
            raise ValueError("invalid DMD sequence or CRC")
        return cls(sequence, elapsed, pixels)


def read_observations(path):
    if not path.exists():
        return {}
    catalog = json.loads(path.read_text())
    if not isinstance(catalog, dict):
        raise ValueError("observations must map pixel SHA-256 hashes to readings")
    for digest, reading in catalog.items():
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("expected lowercase SHA-256 for each frame")
        if not isinstance(reading, dict):
            raise ValueError(f"invalid observation for {digest}")
        mode = reading.get("mode")
        if mode == "attract" and reading.keys() == {"mode"}:
            continue
        if mode == "playing" and reading.keys() == {"mode", "player", "ball", "score"}:
            if (type(reading["player"]) is int and 1 <= reading["player"] <= 4
                    and type(reading["ball"]) is int and reading["ball"] >= 1
                    and type(reading["score"]) is int and 0 <= reading["score"] < 2**63):
                continue
        if mode == "finished" and reading.keys() == {"mode", "scores"}:
            scores = reading["scores"]
            if (isinstance(scores, list) and 1 <= len(scores) <= 4
                    and all(type(score) is int and 0 <= score < 2**63 for score in scores)):
                continue
        raise ValueError(f"invalid observation for {digest}")
    return catalog


def recognize(frame, catalog):
    if sha256(frame.pixels[:240]).hexdigest() == HIGH_SCORE_HEADER:
        return {"mode": "attract"}
    return catalog.get(sha256(frame.pixels).hexdigest())


class GameState:
    def __init__(self, database):
        self.database = database
        self.database.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY, achieved_at TEXT NOT NULL,
                player INTEGER NOT NULL, score INTEGER NOT NULL
            )
        """)
        self.reading = None
        self.last_recognized = None
        self.game_seen = False
        self.last_frame_at = None

    def summary(self):
        count = self.database.execute("SELECT COUNT(*) FROM scores").fetchone()[0]
        rows = self.database.execute("""
            SELECT achieved_at, player, score FROM scores ORDER BY id DESC LIMIT 20
        """).fetchall()
        reading = self.reading or {}
        mode = reading.get("mode")
        return {
            "attract_mode": {"attract": "ON", "playing": "OFF", "finished": "OFF"}.get(mode),
            "player": reading.get("player"),
            "ball": reading.get("ball"),
            "current_score": reading.get("score"),
            "score_count": count,
            "recent_scores": [
                {"achieved_at": timestamp, "player": player, "score": score}
                for timestamp, player, score in rows
            ],
            "frame_received": self.last_frame_at,
        }

    def observe(self, reading, now, received_at):
        self.last_frame_at = received_at
        if reading is None:
            return
        self.last_recognized = now
        mode = reading["mode"]
        if mode == "playing":
            self.game_seen = True
        elif mode == "attract":
            self.game_seen = False
        elif self.game_seen:
            with self.database:
                self.database.executemany(
                    "INSERT INTO scores (achieved_at, player, score) VALUES (?, ?, ?)",
                    [(received_at, player, score) for player, score in enumerate(reading["scores"], 1)],
                )
            self.game_seen = False
        self.reading = reading

    def expire(self, now, timeout):
        if self.last_recognized is not None and now - self.last_recognized >= timeout:
            self.reading = None
            self.last_recognized = None


def publish_discovery(client, prefix):
    entities = {
        "attract_mode": ("binary_sensor", "Attract mode"),
        "player": ("sensor", "Player in play"),
        "ball": ("sensor", "Ball in play"),
        "current_score": ("sensor", "Current score"),
        "score_count": ("sensor", "Scores recorded"),
        "frame_received": ("sensor", "Last DMD frame"),
    }
    for key, (component, name) in entities.items():
        config = {
            "name": name,
            "unique_id": f"{DEVICE}_{key}",
            "device": {"identifiers": [DEVICE], "name": "Fish Tales"},
            "availability_topic": STATUS_TOPIC,
            "state_topic": STATE_TOPIC,
            "value_template": "{{ value_json." + key + " }}",
        }
        if key == "score_count":
            config.update(
                json_attributes_topic=STATE_TOPIC,
                json_attributes_template="{{ {'recent_scores': value_json.recent_scores} | to_json }}",
            )
        if key == "frame_received":
            config["device_class"] = "timestamp"
        client.publish(f"{prefix}/{component}/{DEVICE}_{key}/config",
                       json.dumps(config), qos=1, retain=True)


def run(options, database, catalog):
    state = GameState(database)
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    lock = threading.Lock()
    online = False
    dirty = True
    last_preview = float("-inf")
    topic = options["frame_topic"]

    def on_connect(client, userdata, flags, result):
        if result:
            logging.error("MQTT connection rejected (%s)", result)
            return
        client.subscribe(topic, qos=1)

    def on_subscribe(client, userdata, mid, granted):
        nonlocal online, dirty
        if tuple(granted) != (1,):
            logging.error("Broker did not grant QoS 1 for frame topic")
            return
        publish_discovery(client, options["discovery_prefix"])
        with lock:
            online = True
            dirty = True
        client.publish(STATUS_TOPIC, "online", qos=1, retain=True)
        logging.info("Subscribed to the DMD frame topic")

    def on_disconnect(client, userdata, result):
        nonlocal online
        with lock:
            online = False

    def on_message(client, userdata, message):
        nonlocal dirty, last_preview
        if message.retain:
            return
        try:
            frame = Frame.decode(message.payload)
        except ValueError as error:
            logging.warning("Dropped frame: %s", error)
            return
        reading = recognize(frame, catalog)
        now = time.monotonic()
        received_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with lock:
            was_changed = state.reading != reading and reading is not None
            state.observe(reading, now, received_at)
            if was_changed or now - last_preview >= 1:
                last_preview = now
                dirty = True
                logging.debug("Sequence %d, pixels SHA-256 %s, mode %s",
                              frame.sequence, sha256(frame.pixels).hexdigest(),
                              (reading or {}).get("mode", "unknown"))

    client = mqtt.Client(protocol=mqtt.MQTTv311)
    if options["broker_username"]:
        client.username_pw_set(options["broker_username"], options["broker_password"])
    client.will_set(STATUS_TOPIC, "offline", qos=1, retain=True)
    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.connect_async(options["broker_host"], options["broker_port"], 30)
    client.loop_start()
    try:
        while not stop.wait(0.25):
            with lock:
                previous = state.reading
                state.expire(time.monotonic(), options["state_timeout_seconds"])
                dirty = dirty or previous != state.reading
                if online and dirty:
                    payload = json.dumps(state.summary())
                    dirty = client.publish(STATE_TOPIC, payload, qos=1, retain=True).rc != 0
    finally:
        if client.is_connected():
            client.publish(STATUS_TOPIC, "offline", qos=1, retain=True).wait_for_publish(2)
        client.disconnect()
        client.loop_stop()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("/data"))
    parser.add_argument("--catalog", type=Path, default=Path("/config/observations.json"))
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO)
    options = json.loads((args.data / "options.json").read_text())
    with sqlite3.connect(args.data / "scores.sqlite3", check_same_thread=False) as database:
        run(options, database, read_observations(args.catalog))


if __name__ == "__main__":
    main()
