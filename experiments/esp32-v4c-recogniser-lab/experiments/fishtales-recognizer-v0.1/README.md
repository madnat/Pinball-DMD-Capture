# Fish Tales recognizer firmware v0.1

The frozen recognizer runs on the ESP32 after the DMA worker verifies a
frame and hands off an independent snapshot. It analyzes every eighth
frame (about 15 frames/s) on core 0. Wi-Fi is disabled. The capture run
targets 109,800 DMD frames, around 15 minutes, with the existing row,
RD, DCLK and DMA handover checks.

- `recognizer_v01` exports score changes and key events over USB at 115200.
- `recognizer_v01_validation` also exports the sampled image records for
  comparison with the on-board readings. The same recognizer source is
  used in both builds.

Game start, locks, multiball, extra ball and Video Mode start are supported.
VIDEO MODE LIT is an availability screen. The standard large-score layout
is supported; mode-specific and post-game scores still need coverage.
Recognition starts fresh on ESP32 reset; this release covers one game
per reset and has no automatic game-end decision.

Build independently from the repository root:

```sh
pio run -d experiments/fishtales-recognizer-v0.1
```

With an approved flash and powered capture, run the USB bridge:

```sh
python3 -m scripts.usb_mqtt_bridge --host BROKER --username USER \
  --baud 115200 --duration 930 --events-topic pinball/fishtales/recognizer/v1 --reset
```

The broker password is prompted privately. The bridge forwards `DMD_EVT`
JSON records at QoS 1 with firmware version, type, sequence, elapsed
microseconds, ball, and score for score updates. The validation build
sends frame payloads on the separate frame topic. The bridge and an
independent MQTT subscriber provide transport evidence.

For the first pass use the validation build and capture a short
attract-mode run. Check the firmware continuity report, dropped samples,
recognition cycles and CRC-validated frame sequence. Then reset before
each of three single-player games, record attract through game-over,
and compare each reported event/score with the image stream or actual
display. Record each firmware mode, reset, captured sequence, detection
and timing in the engineering journal. Evaluate a clean run separately
from a run if continuity checks stop it.
