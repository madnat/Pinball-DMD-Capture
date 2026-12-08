# Fish Tales event-only replay

Portable C++ recognizer for the sampled 128×32 one-bit Fish Tales frames.
The replay checks each packet CRC before recognition. It emits JSON lines
with the original host receive time in Unix nanoseconds, event type, ball
number when known, and score for changed score updates.

```sh
c++ -std=c++11 -O2 experiments/fishtales-event-replay/{recognizer.cpp,replay.cpp} -o /tmp/fishtales-event-replay
/tmp/fishtales-event-replay diagnostics/fishtales_live_20261129_115309_324551Z.bin
```

The score reader requires the matching BALL footer and two matching reads
of the large score digits. The first stable near-zero score on BALL 1
marks game start. Subsequent recognized increases are reported at most
once per second. Animation frames that cover the glyphs are skipped.
The recognizer identifies LOCKED, MULTIBALL and CAST AGAIN using observed
screen regions. Extra ball requires CAST AGAIN followed by a stable score
on the same ball. Each labeled animation emits one key event per appearance.

These signatures were derived from this single captured game. The replay
is a same-recording check, with capture gaps, and covers one game per
recognizer instance. Other score layouts, including some mode screens,
OCR for the previous-game score, and game-over detection remain open.
The final decoded active score on this replay was 63,224,460.
The post-game attract score of 102,782,920 required visual reading.

The replay produced 45 messages from 4,126 frames. All 45 reached an
independent subscriber on isolated broker topics at QoS 1. This tested
the recognition and message flow from the Mac. The recognition code
cross-compiles for the original ESP32, but it has not been timed on
the board or integrated into a capture build.

The VIDEO MODE title above the instructions also produces a single
`video_mode` event. The earlier VIDEO MODE LIT screen indicates
availability and did not trigger it in the replay. With this event
enabled, the current replay emits 46 messages; the original 45-message
broker test predates this addition.
