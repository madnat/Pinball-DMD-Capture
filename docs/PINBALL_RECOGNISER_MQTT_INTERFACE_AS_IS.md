# Pinball Recogniser MQTT interface as implemented

This describes the experimental Fish Tales D1 MQTT firmware. Pinball Connect has no agreed product contract defined by this implementation.

## Connection and topic behaviour

The firmware uses station Wi-Fi with auto reconnect and persistence disabled. Broker URI and optional credentials come from an ignored compile-time header shared with the V4c MQTT experiment. The example uses plain MQTT on port 1883. ESP-MQTT gets a 1,000 ms network timeout and the library defaults for client ID, reconnect and keepalive. The application sets no client ID or Last Will and Testament. It subscribes to no topics and accepts no inbound commands. Device identity consists of fixed topic segments `fishtales/d1` and the fixed online source string `d1_clone`. Concurrent devices with this same build publish into the same namespace. [Connection implementation, lines 25–51](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/telemetry.cpp#L25)

| Published topic | QoS | Retained | Behaviour |
|---|---:|---|---|
| `pinball/fishtales/d1/status` | 0 | No | `online` each MQTT connection, periodic `capturing` checkpoints (first frame, about once per second and target frame), one `stopped` result. Latest status is cached and replayed after reconnect. |
| `pinball/fishtales/d1/events` | 1 | No | Recognition-driven events. Score changes gated at one second, with an initial score at game start. |

## Payloads

All payloads are JSON objects. Counts, scores, ball and timestamps are unsigned numeric fields as emitted. The CRC is an eight-character uppercase hexadecimal string. Status examples illustrate every message shape.

```jsonl
{"state":"online","source":"d1_clone"}
{"state":"capturing","frames":1,"elapsed_us":8200,"crc":"B39BD2FF"}
{"state":"stopped","passed":false,"frames":102324,"processed":102324,"worker_error":0,"reason":"RCLK notification timeout"}
```

A generic event contains `version`, `type`, `sequence`, `elapsed_us` and `ball`. Types are `game_start`, `ball_lock`, `multiball`, `extra_ball`, `video_mode` and `game_over`. Score is its own event type with a `score` field. Game over adds `final_score` and `final_score_source` only when a final score is available. The arithmetic variant adds three more fields. Example timestamps and intermediate values below illustrate the schema.

```jsonl
{"version":"0.1","type":"game_start","sequence":1280,"elapsed_us":10496000,"ball":1}
{"version":"0.1","type":"score","sequence":2048,"elapsed_us":16793600,"ball":1,"score":95000}
{"version":"0.1","type":"game_over","sequence":28472,"elapsed_us":233470400,"ball":3}
{"version":"0.1","type":"game_over","sequence":75896,"elapsed_us":622347200,"ball":3,"final_score":25963440,"final_score_source":"post_bonus_display"}
{"version":"0.1","type":"game_over","sequence":51888,"elapsed_us":425481600,"ball":3,"final_score":16275670,"final_score_source":"score_plus_total_bonus","base_score":15000000,"bonus_total":1275670,"bonus_sequences":1}
```

Frame count, CRC, sequence, elapsed time and stop diagnostics originate in acquisition. Event kind, ball, scores and bonus fields are recognition outputs. Sequence is the triggering acquisition frame index. Multiple messages may share it. Elapsed time is capture-relative 32-bit microseconds. There is no UTC, boot/session ID or independent observation sequence. Broker receipt time is external evidence.

## Ordering, gaps and reconnect

The capture worker offers every eighth frame via a single overwrite slot. The telemetry worker consumes a 16-entry RAM queue of 256-byte JSON buffers, with nonblocking producer writes. It counts queue-full, formatting, failed publish calls and offline event loss internally. There is no application durable FIFO or replay of offline events. After the initial MQTT gate, capture may continue during outage until its own stop condition. The worker drains offline events and retains the newest status. On reconnection it attempts online then latest status before the current event. A failed online or status publish can be retried by the loop. The app does not restore failed events. ESP-MQTT QoS 1 can redeliver. No application-level duplicate ID, receiver acknowledgement or total order across the topics is defined. A hard power loss can occur before any stopped status reaches the broker.

[Message queues and publishing, lines 15–120](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/telemetry.cpp#L15), [event payloads, lines 11–66](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/serial_frames.cpp#L11), [capture status](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L224), [stop status](../experiments/esp32-v4c-recogniser-lab/experiments/fishtales-recognizer-d1-mqtt/src/main.cpp#L505)
