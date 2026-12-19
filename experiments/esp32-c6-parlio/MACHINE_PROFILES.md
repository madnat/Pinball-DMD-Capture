# C6 machine signal profiles — measurement record

There is one **bench** emitter profile now: 128 bits/row, 32 rows/plane, MSB first, nominal 1 MHz SPI bursts and 256 us minimum row period with a synthetic RDATA marker. It is deliberately configurable via LAB_CLOCK_HZ/LAB_ROW_US but is not a measured physical cabinet replica. Do not reuse this profile under a Stern name until measured. Do not infer physical timing from grayscale image files.

| Machine | Platform | Evidence | Profile state |
|---|---|---|---|
| Fish Tales | Bally/Williams WPC | Existing J603 measurements: ~500 kHz DOTCLK, ~3.9 kHz RCLK, ~122 refresh markers/s, 128 clocks per row, 32 rows | Prior measurements only, C6 bench verification pending |
| Lord of the Rings (2003) | Modified Whitestar | https://pinside.com/pinball/machine/lord-of-the-rings/details | No signal measurements |
| The Walking Dead (2014) | SAM | https://pinside.com/pinball/machine/walking-dead-premium/ | No signal measurements |

## Per-cabinet record (fill in independently)

- Machine edition, ROM version, DMD controller part number, installed display type and connector labels; verify schematic and connector orientation.
- Ground and logic voltage measurements; input-only level translation suitable for observed levels. Cabinet off before wiring; do not probe high-voltage DMD power sections. Never connect transmitter outputs to a cabinet.
- Capture DCLK and SDATA together, then row clock, latch, blank/enable and frame/row-data markers as applicable; identify sample edge and active polarity.
- Count data clocks per row, rows per refresh, marker cadence and inter-row/refresh gaps. Record scope sample rate, capture interval, and uncertainty.
- Use built-in display tests (blank, full, line, checkerboard if available), then attract mode and actual gameplay; record raw captures, timestamps and independent photos/screens where authorised.
- Check bit order, orientation, grayscale level counts, refresh grouping and dwell/weighting. Compare repeatable frames and reference CRCs.
- Only then add a named signal profile with timing constants, polarity, framing and source references; validate the transmitter against scope traces and the receiver against both bench and cabinet. Keep manufacturer-specific decoding separate from transport and recognition.

Content replay can test the logical pixel pipeline before electrical replication. It must not be used as evidence of Stern wire-level compatibility.
