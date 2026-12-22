# Three-board DMD capture bench

[Capture engineering journal and daughterboard integration guide](CAPTURE-ENGINEERING-JOURNAL.md)

This independent experiment pairs two ESP32-C6 boards with an ESP32 Wi-Fi bridge and a local Pinball Core dashboard. The [earlier C6 lab](../esp32-c6-parlio/) remains available. See [bench findings](JOURNAL.md) and [PC-006 v1.1](PROTOCOL.md).

## Run the dashboard without boards

Run from this directory with Python 3.12. The generated reference is deterministic and contains no cabinet recordings or board identifiers. It covers 100 images at each resolution, repeated twice to exercise stream boundaries. A hardware cycle uses eight profiles and 800 images.

```sh
python3 core/fixture.py
python3 -m unittest discover -s core
python3 core/live.py
```

Open [Core](http://127.0.0.1:8606/) and choose **Replay test pattern**. The live reader retries the bridge connection in the background. Do not start a second server if one is already running.

## Build and check the waveforms

Use ESP-IDF v6.0.2. Run the generator before either C6 build. This creates an ignored C++ header containing the bench patterns. Build each role separately.

```sh
python3 generate.py
c++ -std=c++17 -O2 check_wave.cpp -o /tmp/dmd-wave
/tmp/dmd-wave
c++ -std=c++17 -O2 boundary_test.cpp -o /tmp/dmd-boundary
/tmp/dmd-boundary
export IDF_TARGET=esp32c6
bash c6/tools/idf_lab.sh tx build
bash c6/tools/idf_lab.sh rx build
```

For the bridge, copy `bridge/main/private.h.example` to the ignored `bridge/main/private.h`. Choose a local SSID and a unique WPA2 passphrase of 8–63 bytes before using hardware. From this directory run `(cd bridge && IDF_TARGET=esp32 idf.py build)`. Keep that header and the resulting firmware private. Builds do not flash devices.

## Bench wiring

Power each board over USB. Tie grounds together. Connect the blue C6 output to the same numbered yellow C6 input.

| GPIO | Signal |
|---|---|
| 18 | DOTCLK |
| 19 | SDATA |
| 20 | RDATA |
| 21 | RCLK |

Connect **yellow TXD (GPIO16)** to **bridge GPIO18**. This link is receive-only at the bridge. GPIO8 drives each C6 identification LED. GPIO22 is outside the four-wire test. These are 3.3 V bench signals. Cabinet connections require separate electrical validation and conditioning.

## Test on macOS

Install pyserial in the Python environment. Join the bridge access point. Use `python3 -m serial.tools.list_ports -v` and identify the ports by board before starting Core. Export the following local variables in the shell that launches Core.

| Variable | Value |
|---|---|
| DMD_TX_SERIAL | Blue C6 USB UART serial number (wchusbserial) |
| DMD_TAP_SERIAL | Yellow C6 USB UART serial number (wchusbserial) |
| DMD_RX_SERIAL | Yellow native USB Serial/JTAG serial number |
| DMD_ARCHIVE | Optional absolute directory for retained USB captures |
| DMD_BRIDGE_PORT | Bridge console device path for overnight.py |

Clicking **Run board test** or **Start continuous test** resets the emulator and then the receiver during the emulator's quiet startup. Leave their USB ports free. Realistic inserts seven 2 s idle periods. Stress switches immediately and sends three malformed probes. Both default to a 1 µs Whitestar lead. The standalone `python3 threeboard.py realistic --guarded` diagnostic restores the older 17 µs lead for one cycle.

Core writes per-run CSV and latest totals under `outputs/timing-endurance`. For all three USB logs, set a fresh absolute DMD_ARCHIVE before launching Core and run `python3 -u overnight.py` in another shell with the same variables, redirecting its output to a local log. This starts Realistic continuous mode and opens the bridge console, which can reset the bridge. Use **Stop after this run** on the dashboard. Keep the host and network online. The optional `pressure.py` test needs Core stopped because it takes the sole TCP connection and resets the C6 boards.
