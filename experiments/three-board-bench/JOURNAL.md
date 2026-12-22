# Bench journal · 22 December 2026 GMT

[Capture engineering journal and daughterboard integration guide](CAPTURE-ENGINEERING-JOURNAL.md)

The setup used two 8 MB C6 boards and a classic ESP32 bridge, ESP-IDF v6.0.2 and the macOS harness in [README.md](README.md). The recorded tests were made with local USB identities and network credentials. This public snapshot takes those values from the environment and a private header. The test harness resets the blue board first, then the yellow board during the quiet interval. The dashboard's reference fixture is regenerated from the bench pattern formula. Raw USB streams, flash dumps, board identifiers and cabinet captures stay local.

## Timing and acquisition

| Input slot | Expected family | Geometry |
|---|---|---|
| Data East small | DE16 | 128×16 |
| Data East | LONG32 | 128×32 |
| Bally/Williams | WPC | 128×32 |
| Sega | LONG32 | 128×32 |
| Gottlieb System 3 | GTS3 | 128×32 |
| Whitestar | EVEN | 128×32 |
| Stern SAM | SAM | 128×32 |
| Sega large | SEGA64 | 192×64 |

The [PPUC captures](https://github.com/PPUC/dmdreader/tree/ab3d4fa3a55b0efd048340f65c4df3b297cff03b/logicanalyzer) yielded 1,151 complete Rocky intervals with 32 rows, 8,192 dot clocks and zero row rises during RDATA. The 1,220 complete Playboy intervals had 33 rows, 8,448 clocks and one rise. There were 66 and 12 additional irregular intervals respectively. Timing on [other recordings](https://github.com/ecurtz/RGB_DMD/tree/e49348d1ccfe20b58988b4d1ebca1744633ecb16/recordings) supports nominal 392 and 390 µs row periods. The Sega 128×32 slot shares the long-row model. Detection does not establish manufacturer or title.

A 4 MHz parallel output encodes the two-pass 128×32 profiles at 250 ns resolution. Their fast clock burst precedes the slower burst. Other profiles use SPI. The synthetic Whitestar padding row is last. Cabinet plane weighting and physical padding placement still need independent verification.

The previous receiver missed the recorded 1 µs lead. Live counters could advance before the marker handler read them. Each signal now uses separate hardware counters for high and low RDATA. The ISR reads the half that has stopped counting. Three scans are buffered before lock. A short-marker profile change can add a final idle row edge. Accept it only on an existing compatible lock with the full 4,096 clocks, matching timing and no new dots after the final row. The no-guard tests produced 300/300 Whitestar matches over three cycles. An earlier build lost one Gottlieb frame in forwarding.

## Forwarding and verification

Before the bridge update, drops coincided with seven queued records and one in flight. The pool now grows from eight to at most 24 slots subject to free heap. The UART reader can wait 35 ms for space when the backlog is at most 16 KiB. FLOW reports actual capacity, waits, exhaustion, socket failures, flushed records, maximum send duration and minimum free heap.

The [four completed preflight runs](validation.csv) delivered 3,200 matching frames and 32 complete sweeps. Two tests paused the local TCP reader for 175 and 285 ms. The other two used Stress and Realistic mode in Core. The physical queue peaked at five pending records. The separate host simulation with a paused consumer retained 16 of 16 records with 24 slots and 8 of 16 with the old pool. Longer outages can still exceed finite buffering.

A Realistic endurance run began at 16:53:54 GMT. Results are pending. The preflight figures above exclude that run. Physical cabinet compatibility and electrical timing remain unverified.
