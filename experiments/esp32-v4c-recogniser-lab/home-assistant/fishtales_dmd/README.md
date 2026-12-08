# Fish Tales DMD

A local Home Assistant add-on for the Fish Tales display. It subscribes to the
ESP32's binary MQTT frame topic, checks the envelope and CRC, and publishes
recognized game state through Home Assistant MQTT discovery.

The bundled recognition rule matches the captured `4. MDR` high-score header
and reports **Attract mode**. Player, ball, current score and completed-game
readings require labeled frames. The ESP32 snapshot build can demonstrate
frame reception and that attract screen, while live game tracking requires
a continuous frame publisher.

See [setup and calibration](DOCS.md).
