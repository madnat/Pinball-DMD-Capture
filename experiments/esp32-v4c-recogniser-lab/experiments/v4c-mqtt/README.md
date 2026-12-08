# V4c MQTT snapshot experiment

This standalone PlatformIO project uses the original TTGO T-Display and the V4c
wiring and capture checks. Each reset runs one capture, then attempts one MQTT
publish using the most recent frame checked by the worker. Wi-Fi starts only
after acquisition ends and the serial summary has been printed. A capture that
stops early can still send a frame with its run-pass flag cleared. Zero completed
frames produces no MQTT message.

The worker copies the 512 bytes before returning the DMA buffer to SPI and
stores the copy in a one-entry queue after rearming. This adds work on core 0
during capture, so use the existing serial continuity and handover evidence to
compare against the root V4c experiment.

## Broker setup and build

1. Use the Mosquitto Broker add-on in Home Assistant, or a shared MQTT broker.
   Give the device its own broker login and use an address the ESP32 can reach
   on the LAN. The example uses plaintext MQTT over the local network.
2. Copy `src/mqtt_config.example.h` to `src/mqtt_config.h` in this project and
   fill in the Wi-Fi and broker settings. The local header is ignored by Git.
   With the example defaults the firmware reports that MQTT needs configuration.
3. Build from the V4c root:

   ```sh
   /Library/Frameworks/Python.framework/Versions/3.12/bin/pio run -d experiments/v4c-mqtt -e ttgo_tdisplay
   ```

   The firmware is built under this project's own `.pio` directory. The root
   upload helper targets the root V4c project, so an approved MQTT firmware
   upload must explicitly target this project and follow the USB identity check.

See the [Home Assistant MQTT documentation](https://www.home-assistant.io/integrations/mqtt/)
for broker setup and additional logins.

## Subscriber contract

A consuming add-on subscribes to `pinball/dmd/frame/v1` (or the configured topic)
on the same broker. The publisher sends one binary message at QoS 1 without
retain. Start the subscriber before capture. A serial broker acknowledgment
confirms receipt by the broker. Verify delivery independently at the subscriber.

| Byte offset | Length | Meaning |
| --- | ---: | --- |
| 0 | 3 | ASCII `DMD` |
| 3 | 1 | Capture run result, 1 for STREAM PASS and 0 otherwise |
| 4 | 4 | One-based frame sequence within this capture |
| 8 | 4 | Frame end in microseconds relative to capture start |
| 12 | 4 | CRC-32 of the raw frame, compatible with Python `zlib.crc32` |
| 16 | 512 | Raw SPI bytes for 128×32 one-bit dots in capture order |

The three integers use big-endian byte order. Verify the 528-byte length, header
and CRC. Use a known display pattern to establish physical orientation and
polarity before rendering. Allow for duplicate delivery under QoS 1.

For a binary-safe check with Mosquitto clients, capture one message with
`mosquitto_sub -h BROKER -t pinball/dmd/frame/v1 -q 1 -C 1 -N > frame.bin`.
Use your broker credentials with the client and compare the sequence and CRC
against the ESP32 MQTT serial line.
