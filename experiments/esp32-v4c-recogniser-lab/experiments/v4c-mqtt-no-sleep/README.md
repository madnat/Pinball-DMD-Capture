# V4c early DCLK sample with modem sleep disabled

This comparison adds `WiFi.setSleep(false)` before Wi-Fi association to
the [early-sampling experiment](../v4c-mqtt-early-sample/README.md).
It verifies the active setting after association. Use `mqtt_stream`
to reproduce the modem-sleep-off streaming test.
