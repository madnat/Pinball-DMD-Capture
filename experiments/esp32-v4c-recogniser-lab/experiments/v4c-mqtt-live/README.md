# V4c live MQTT experiment

This separate build streams completed frame data during a bounded capture of
109,800 frames (about 15 minutes). It starts Wi-Fi before arming acquisition
and retains the V4c continuity checks. A failed continuity check still stops
capture. The network task takes the latest available worker snapshot from a
one-entry queue. Slow networking can overwrite snapshots, which appear as
sequence gaps in the subscriber. Wi-Fi and the sender may affect timing.
Compare the final serial continuity report and the subscriber sequences.

Topic: `pinball/dmd/live/v1`. Payload: the V4c snapshot 528-byte envelope
with pass flag zero because the complete run result is unknown at send time.
Transport is non-retained QoS 0. Serial reports successful submissions,
overwritten snapshots and send errors. Submission is not delivery evidence.

The build uses the adjacent snapshot project's local credentials when present.
A local `src/mqtt_config.h` in this project takes precedence. Compile the
`ttgo_tdisplay` environment in this project. The root upload helper targets a
different firmware. Verify the USB identity and obtain approval before upload.

## Gameplay recording

Start `scripts/record_dmd_mqtt.py` before resetting the board. The utility
uses Paho MQTT 1.6.1 and records a header of big-endian Unix nanoseconds
(uint64) and payload length (uint32), followed by each unchanged MQTT
payload. Store observations with approximate host times for first serve,
ball changes, last drain, and the first confirmed new-game score screen.
Start with attract mode, then play one single-player game and leave the
machine in attract after the last ball. A second game start, if practical,
gives an explicit example of the score reset.

Review active-score and ball-number screens across adjacent frames. A
sustained near-zero score after a higher stable score is a candidate new
game boundary. Compare that with the ball number and return to attract or
another stable screen before treating the previous confirmed score as final.
