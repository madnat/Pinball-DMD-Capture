# Standalone TTGO WebSocket display test

Independent PlatformIO project for original ESP32 TTGO T-Display. No DMD GPIO,
PCNT, SPI acquisition or LCD initialization. Fish Tales can remain OFF.

Connects to YOUR_WIFI_SSID using the ignored `src/dmd_ws_local.h` copied from the existing
local capture project. Do not publish that header or compiled firmware images:
they contain the local Wi-Fi configuration. Default receiver is
`ws://192.0.2.1:8765/dmd`. Uses the existing receiver's binary `dimensions`
and `gray2Planes` protocol, 128x32, approximately 30 frames/s.

Display: TTGO WS TEST, six-digit advancing frame counter, four brightness bands,
a moving vertical marker and animated bottom stripe. Reconnects using the ESP-IDF
WebSocket client and sends dimensions again for each connection. Serial 115200
reports connection, frames sent and errors every five seconds.

Build: `pio run -d . -e ttgo_tdisplay`
Upload only after explicit authorization and verification of CP2104
10C4:EA60 serial 02073BE4:
`pio run -d . -e ttgo_tdisplay -t upload --upload-port /dev/cu.usbserial-02073BE4`

Portable pattern/protocol test:
`clang++ -std=c++11 -I src test/test.cpp -o /tmp/ttgo-pattern-test && /tmp/ttgo-pattern-test`

This replaces the currently flashed capture diagnostic. Its preserved image is
still in the original capture worktree; that source/configuration was not modified.
No relay or scope action is part of this test app.

The supplied wpc-emu RAW dump remains untouched. It is not played by this first
version: the synthetic pattern gives a known orientation/brightness/motion test.
Live playfield.dev output would require an explicit browser/emulator bridge;
this app does not assume the website exposes a network DMD streaming endpoint.
