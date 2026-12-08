# V4c MQTT timing comparison

Three 4,096-frame builds share the same capture and diagnostic code:

| Environment | Wi-Fi | MQTT |
| --- | --- | --- |
| `radio_off` | Off | Off |
| `wifi_idle` | Connected | Off |
| `mqtt_stream` | Connected | Connected, sending snapshots on `pinball/dmd/live/v1` |

Build with PlatformIO from this project or use
`pio run -d experiments/v4c-mqtt-diag -e ENVIRONMENT` from the repository
root. The Wi-Fi and broker settings come from this project's local
`src/mqtt_config.h` or the snapshot project's local header.

Capture stops on the same continuity or deadline errors as the live variant.
After a row mismatch the serial log reports the notification count, sampling
offset from the RCLK ISR, sample duration, interval from the previous sample,
and the previous/current row, dot and RD counters. These are ESP32 sampling
times. An independent trace at the level-shifted inputs is needed to resolve
physical edge timing against a late counter sample.

A streaming pass requires complete firmware continuity and independent
subscriber evidence of the full sequence with valid CRCs.
