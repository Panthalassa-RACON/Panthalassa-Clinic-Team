# Envelope detector (ADL5511): rules for Claude and other agents

Loaded when working in `envelope_detector/`, on top of the root `CLAUDE.md`. Folder overview: `README.md`.

## Bench safety (all **must**)

- Supply 4.75–5.25 V (absolute max 5.5 V); set 5.00 V before connecting. Idle current 17–21 mA, about 44 mA at +15 dBm:
  anything well above that, supply off.
- RF input: working range −30 to +17 dBm, absolute max +19 dBm. The Pluto stays at or below about 0 dBm here, and RF goes
  on only after the person at the bench confirms. Never DC or logic levels into the Pluto.
- VENV output needs at least 500 Ω and at most 10 pF: no 50 Ω loads on it. Into the comparator, VENV must stay inside the
  comparator's input range (`comparator/CLAUDE.md`).
- Before changing a level, cable or supply on the powered board, say what and why, and wait for the person at the bench.

## Code and data

- The CGR-201 driver is `instruments/cgr201_termios.py`; `ed_sweep.py` re-exports it (`ed_sweep.CGR201`) for older scripts.
  Change the driver there, not here.
- Data files are named `ed_<kind>_<freq>GHz_<YYYYMMDD_HHMMSS>.csv`. A sweep with a bad connection keeps its data and gets
  a name that says so (as `..._INTERMITTENT-RF_do-not-use.csv`).
- Results go in `ED-TEST-RESULTS.md`; the CGR-201 inputs are good to a few mV (see `LIMITS-AND-TEST-PLAN.md`), so say so
  wherever VENV or VRMS numbers are compared at the mV level.
