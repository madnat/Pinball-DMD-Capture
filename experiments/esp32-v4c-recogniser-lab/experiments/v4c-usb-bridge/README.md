# V4c USB serial-to-MQTT bridge

This standalone firmware is based on the early-sampling capture experiment.
The ESP32 sends checked frames over the CP2104 at 921600 baud. The Wi-Fi
stack is absent. The normal build captures up to 4,096 frames and stops
at the first failed row, RD or DMA check.

Binary serial records are four sync bytes (`FA D9 4D 21`) followed by the
existing 528-byte DMD envelope. The stream-pass byte is zero while the
capture is in flight. The serial log reports the final capture result.
Text diagnostics share the port. The recorder saves the complete raw byte
stream, separates text and CRC-valid frame records, and publishes the
frame payload unchanged to MQTT with QoS 1. The serial and MQTT counters
show distinct stages of delivery.

Build this project in the `ttgo_tdisplay` environment. Before flashing,
verify USB 10C4:EA60 serial 02073BE4 and obtain approval. The root upload
helper targets root V4c. After an approved flash and capture, run from the
repository root:

```sh
python3 -m scripts.usb_mqtt_bridge --host BROKER --username USER --reset
```

The bridge prompts for the password. It uses Paho MQTT 1.6.1 and pyserial.
With the default topic, configure the add-on's frame subscription to
`pinball/dmd/live/v1`. Use a separate topic for continuity testing. An
independent subscriber can confirm sequence coverage and frame CRCs.

Alternate environments allow controlled UART comparisons. Match the host
`--baud` to the firmware environment. The ESP32 checks every DMD frame
even when the UART exports only a subset.

| Environment | Baud | Exported sequences |
| --- | ---: | --- |
| `ttgo_tdisplay` | 921600 | Every sequence |
| `usb_1000000` | 1000000 | Every sequence |
| `usb_460800` | 460800 | Every second sequence |
| `usb_115200` | 115200 | Every eighth sequence |
| `usb_gameplay` | 115200 | Every eighth sequence, up to 109,800 checked frames |

The 115200-baud attract-mode test passed with all 4,096 DMD frames
checked and all 512 scheduled MQTT frames delivered. At this sampling
rate, the gameplay build runs approximately 15 minutes. Open the
independent timestamped MQTT recorder before starting the serial bridge.
Set the bridge to `--baud 115200 --duration 930` for a complete run.
