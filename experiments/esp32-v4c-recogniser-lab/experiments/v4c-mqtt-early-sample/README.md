# V4c early DCLK sample comparison

This experiment is based on the three modes in
[the timing comparison](../v4c-mqtt-diag/README.md). It reads DCLK via the
startup-verified PCNT register immediately after the row delay and CS close
at the frame boundary. It reads the RCLK/RD counters next. The timestamp
conversion takes place after the DMA reopen path, using the cycle count
recorded at the CS close. Row, phase, DMA ownership and deadline checks
remain enabled.

The `radio_off`, `wifi_idle` and `mqtt_stream` environments each have a
4,096-frame target. The last uses `pinball/dmd/live/v1`. The broker subscriber
must be ready before capture to check every sequence and CRC.

Credentials and build process match the original timing comparison, using
`experiments/v4c-mqtt-early-sample` as the project directory.
