# Comparator (ADCMP604): rules for Claude and other agents

Loaded when working in `comparator/`, on top of the root `CLAUDE.md`. Folder overview: `README.md`.

## Bench safety (all **must**)

- **CGR-201 levels only through `instruments/cgr_guard.py`** (`cgr_dc.py`, `cmp_sweep.py`, `test_c_30nov/*`). DC only,
  0.10–3.00 V by each unit's calibration. Never send a negative level, never bypass or loosen the guard, never drive these
  units with Emmy's `cmp_cgr.py` or the CircuitGear app (neither uses the guard or the calibration).
- Before changing any level or cable on the powered board, say the level (volts and code), which unit and input, and why,
  then wait for the person at the bench. Never "reset" an input without saying so first.
- A CGR-201 that was re-plugged or powered up sits at about −0.15 to −0.3 V until set: set it and have it checked with the
  DMM before connecting it to the board. Don't touch the USB hub while the units are connected.
- Inputs: working range −0.5 V to VCC + 0.2 V (3.5 V at VCC = 3.30 V); absolute max −0.5 V to VCC + 0.5 V, ±50 mA.
- Supply 3.30 V; healthy current 12–21 mA. Above 25 mA: supply off, find out why.
- RF (Pluto, WB-SG1) on only after the person confirms; the Pluto only through `test_c_30nov/pluto_guard.py`.
- Resistance and continuity checks only with the board unpowered. No component legs in SMA sockets.

## Data and text

- New runs write to `data/` with the time in the name (`cmp_sweep_<YYYYMMDD_HHMMSS>.csv`); save the console output of a
  run as `data/<script>_<date>_run<N>.log`.
- Add each session to `COMPARATOR-BENCH-NOTES-SOFIA.md` (or the person's own log) with times, levels and what changed on
  the bench. Results go in the matching `COMPARATOR-TEST-*.md`, newest result on top, failed attempts below.
- Emmy's `COMPARATOR-TEST-RESULTS.md` and `COMPARATOR-TEST-PROCEDURE.md` are her text: never reword them; add dated notes
  outside them (the site shows them word for word).
- Explanations of the oscillation, latching and ground coupling are mostly unverified: keep them marked as such.

## Instruments on this bench

- CGR-201 C2BJ0VL → IN+ (J1), C2BKNPC → IN− (J3) and, in Test C, reads OUT+/OUT− (Inputs A/B) through 1 kΩ each.
  Ports `/dev/cu.usbserial-<serial>` on a Mac.
- Siglent SDS1104X-E over USB VISA (`scope_read.py`, `scope_preset.py`): "RUN" does not restart after "STOP", use
  `TRMD AUTO`; the trigger level is written in ×1 units; an interrupted transfer can hang USB until the scope is re-plugged.
