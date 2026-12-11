# TTGO live Fish Tales DMD mirror

Separate application for the original ESP32 TTGO T-Display. Captures the existing wired Fish Tales DMD signals and sends 128×32 four-level grayscale frames to `ws://192.0.2.1:8765/dmd` over YOUR_WIFI_SSID. Use the user-verified **dmdext 2.5.1 SNAPSHOT r21** receiver. Version 2.5.0 crashed while rendering zero-sized frames; do not use it for this test.

This is live hardware capture, not synthetic patterns or replay. Uses the existing continuous capture, filtered validation, genuine-fault recovery, three-refresh grayscale decoder and bounded WebSocket sender. The 100 µs deadline and watchdog remain enabled. LCD rendering is disabled. Grayscale phase remains unverified: three equal-weight binary refreshes form each four-level image; this is not a claim of exact original brightness reproduction.

Wiring is unchanged: RD GPIO26, RCLK GPIO25, DCLK GPIO33, SDATA GPIO13, CS GPIO27 jumpered to GPIO32. Use the existing interface and wiring. No scope probe is required. Local Wi-Fi configuration is in ignored `src/dmd_ws_local.h`; firmware images contain it and must remain local.

## D1 live mirror into Pinball Connect Core

The `d1_dmd_mirror` environment uses the TTGO SPI ISR timing profile
with DCLK on GPIO22 and LCD rendering disabled. The remaining DMD
connections match the TTGO wiring above. `d1_dmd_mirror_diag` also sends
bench status on connection and at a terminal capture error.

For a Core bench preview, point the mirror's local `DMD_WS_URL` at
`ws://<bench-host-lan-ip>:8765/dmd`. Start a local Core instance with one
provisioned bench device using the Core README on
`feature/pinball-connect-baseline`. Run the bridge below from the
repository root using the Core Python environment and the same private
device file. The command assumes the Core source is in
`$CORE_PATH` and the local server is on port 8000.

```sh
PYTHONPATH="$CORE_PATH" "$CORE_PATH/.venv/bin/python" \
  bench/net01-net04/mirror_to_core.py --bind "$BENCH_LAN_IP" --devices "$DEVICES_FILE"
```

Open `http://127.0.0.1:8000/` on the Core host. The bridge converts each
mirror image to three preview planes so Core renders all four shades.
Core's accepted-frame counter counts those planes, at three records per
mirror image. This temporary bridge uses Core's replay preview path.
The existing dmdext format on the D1 is unchanged.

On 10 December 2026 the cabinet-powered D1 displayed live Fish Tales
in Core at about 41 images per second. The four-minute diagnostic run
delivered 9,223 four-shade images with zero Core CRC failures. Three
brief WebSocket send interruptions recovered automatically. The D1
reported no terminal capture error in that run. Capture and ingestion
with the browser closed, screen lock with the host awake, and host
sleep still need separate tests. The original dmdext receiver was
unavailable during the Core test.

## Build and verify

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
sh scripts/build.sh ttgo_dmd_mirror
```

## Upload and observe

Upload replaces the synthetic-pattern app. After authorization, verify that the serial port is free and upload using the USB identity-checking helper:

```sh
python3 scripts/upload.py --environment ttgo_dmd_mirror --port /dev/cu.usbserial-02073BE4 --confirm-upload
python3 scripts/capture_continuous.py --port /dev/cu.usbserial-02073BE4 --duration 90 --reset --stop-file /private/tmp/ttgo-mirror-stop
```

The stop-file path must not already exist. The capture helper saves raw serial bytes and a JSON sidecar, and closes the port. Expected evidence includes the mirror banner, CONTINUOUS REPLICA, WS readiness, SIGNAL_RETURN/ALIGNED, increasing accepted refresh and grayscale counters, and increasing WS sent counters. Socket writes alone do not establish correct PC rendering; verify the visible DMD separately. Preserve fatal/watchdog output if encountered.

Known limitation: this capture lineage has reproduced an interrupt watchdog during machine-OFF/startup or signal loss, and occasional first-transaction deadline failures. Neither is fixed here. This app does not switch the relay. Keep the machine OFF by default, and coordinate any live run separately. No hardware run is implied by a successful host build.

Source provenance, source hashes and build artifacts are kept under local `diagnostics/`. Original investigation source, evidence and the standalone pattern app are preserved.

## Staged streaming test

Current image connects WebSockets before machine power-on. Decoder output is suppressed until eight consecutive complete grayscale images in the same recovery epoch and WebSocket connection (approximately 200 ms). The eighth image may be sent; earlier settling images are discarded, not replayed. This is a startup gate, not a 200 ms playback buffer. Network connection/background activity remains active. WS STAGED startup and WS STAGE state=STREAMING identify the gate. Capture timing and validation remain unchanged.

## Wi-Fi-off capture startup comparison

Current image explicitly selects WIFI_OFF and logs `WS RADIO_OFF_START wifiMode=0`. Eight valid grayscale images in one capture epoch request networking; the Core-0 sender logs `WS RADIO_ENABLE` before starting Wi-Fi. The existing connection-specific eight-image settling gate still applies after WebSocket connection. Network initialization and association happen while capture is running. This changes network startup sequencing, not acquisition validation or the deadline. A single trial does not establish repeatability. The live_radio_late_test.py runner requires the OFF-mode boot marker instead of pre-power-on WebSocket readiness and records any failure.

## Host-controlled isolation sequence

Current image starts radio OFF and requires serial `w` after at least eight valid grayscale images to start Wi-Fi; `c` connects WebSockets only when associated; `s` permits image transmission only when WebSockets ready. Accepted/rejected commands are logged. `scripts/live_partition_stages.py` observes 60 seconds per stage (OFF, associated, connected idle, streaming), with readiness waits bounded to 30 seconds and initial signal/alignment to 45 seconds. Stops on first validation fault or fatal, saves raw evidence, drains serial and finishes relay OFF. This supersedes automatic radio enabling in the prior trial.

## Two-board live mirror

| Signal | D1 capture | D2 Wi-Fi forwarder |
| --- | --- | --- |
| SPI clock | GPIO18 out | GPIO18 in |
| SPI data | GPIO23 out | GPIO23 in |
| SPI chip select | GPIO21 out | GPIO21 in |
| READY | GPIO19 in | GPIO19 out |
| Ground | GND | GND |

Connect with the boards unpowered. The inter-board link uses a common ground
and separate power supplies. D1 takes level-shifted J603 inputs on GPIO22
(DCLK), GPIO25 (RCLK), GPIO26 (RD), and GPIO13 (SDATA), with its local
GPIO27 to GPIO32 jumper. On the link, D1 uses SPI3 mode 3 at 4 MHz and
asserts chip select at least 3 µs before clocking. The 1,036-byte transfers
carry both shade planes, a sequence number, a capture epoch, and CRC.
D2 forwards the planes with the existing gray2Planes WebSocket protocol.

Build `d1_dmd_spi_capture_120us` for D1 and
`d2_dmd_spi_forward_ws_timeout` for D2. The D1 variant sets a 120 µs
capture handover deadline. The D2 variant allows up to 1.2 seconds per
binary send and logs writes taking at least 100 ms. Put the Wi-Fi and
bridge settings in the ignored local configuration header documented above.

The 4 MHz synthetic link passed 1,024 of 1,024 packets. During the live
D2 timeout retest, Core stayed connected for 10 minutes and all 45 slow
writes completed in 108–400 ms. D2 reported zero SPI CRC, length, or
sequence errors, 261 send-queue drops, and 47 stale-frame discards.
The underlying network stalls and occasional D1 startup handover failures
remain open.

## Single-D1 milestone

Build `d1_dmd_mirror_120us_ws1200` to capture J603 and send directly to the
existing Core bridge over Wi-Fi from one ESP32. This profile uses the
120 µs capture handover deadline and the 1.2-second WebSocket write timeout.
The two-board profiles above remain available for rollback.

In a live run that included gameplay, Core averaged about 40 images/s over
9 minutes 42 seconds after a deliberate Core statistics reset. There were
no unplanned Core reconnects, Core CRC failures, or D1 capture errors. D1
completed all 49 slow writes in 112–379 ms, recorded 318 queue drops and
55 stale-frame discards, and logged a maximum DMA reopen time of 96 µs.

In three cabinet power cycles, the relay was off for 16 seconds each time
and D1 stayed USB-powered. Core showed fresh frames 0.54 s and 2.97 s after
the first two relay-on commands. On the third start, D1 acquired 31
refreshes and then exceeded the 120 µs deadline at chip-select reopen.
Core received no fresh frame within 30 s. This verifies live single-board
operation and records an unresolved J603 restart failure. Cabinet-powered
D1 cold boots remain to be qualified.
