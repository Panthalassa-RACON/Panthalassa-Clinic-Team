# envelope_detector/: ADL5511 envelope detector bench test (Test A)

The envelope detector turns the IF signal into a baseband voltage (VENV, referenced to EREF) that the comparator
(`comparator/`) compares with a threshold. Board: ADL5511-EVALZ. Website: the Envelope detector tab.

## Who and when

Sofia (scripts and write-up with Claude), 26 Oct 2026 (CW sweep at 1.1 GHz) and 1 Nov 2026 (band edges at 1.0 and
1.2 GHz, 10 µs and 100 µs pulses, ripple). Limits and plan for the whole ED → comparator → keying-switch slice:
`LIMITS-AND-TEST-PLAN.md` (26 Oct).

## Setup and how the data was taken

- ED at 5.00 V on the E3630A (the procedure asks for a 60 mA current limit; idle current 17–21 mA). RF: ADALM-Pluto TX (Soapy, GNU Radio Python) → SMA → RFIN,
  1.0–1.2 GHz CW or pulsed, up to about 0 dBm.
- VENV → CGR-201 Input A, VRMS → CGR-201 Input B (26 Oct: VRMS on a DMM, typed in); EREF on the DMM.
- Each CW step averages 3 captures of 4096 samples at 156 kS/s. Wiring: see "Wiring" below.
- Procedure with fill-in tables: `ED-TEST-PROCEDURE.md`. Results: `ED-TEST-RESULTS.md`. PCB lessons (draft): `PCB-NOTES.md`.

## Wiring

| What | Drawing (click to open) |
|---|---|
| Test A, the envelope detector on its own (Pluto → RFIN; VENV and VRMS to the CGR-201) | [ed_test_wiring.svg](ed_test_wiring.svg) |
| The planned ED → comparator → computer slice (26 Oct plan, keying switch left out). Superseded for the comparator by the coax setup in `comparator/README.md` (Test C) | [bench_wiring.svg](bench_wiring.svg) |

## Files

| Path | What | Makes |
|---|---|---|
| `ed_sweep.py` | Steps the Pluto level, reads VENV and VRMS on the CGR-201 (driver in `instruments/cgr201_termios.py`) | `data/ed_sweep_<freq>GHz_<time>.csv`, `data/ed_pulse*` |
| `ed_capture.py` | Raw CGR-201 captures with the Pluto on and off | `data/ed_capture_*.csv` |
| `plot_ed_sweep.py` | Plot and summary of one sweep | `data/ed_sweep_*.png` |
| `plot_band_and_pulses.py` | Band edges and pulse response | `data/ed_band_edges_20261101.png`, `data/ed_pulses_20261101.png` |
| `plot_capture.py` | VENV ripple and the average 10 µs pulse | `data/ed_ripple_and_pulse_shape_20261101.png` |
| `ed_test_pluto_tx_soapy.grc`, `ed_test_pluto_tx_soapy.py` | GNU Radio flowgraph for a Pluto tone, and the Python GNU Radio Companion generated from it | — |
| `data/` | All Test A data. `ed_sweep_1.00GHz_20261101_204928_INTERMITTENT-RF_do-not-use.csv`: bad RF connection, not to be used | the scripts above |

Run the scripts from this folder. `ed_sweep.py` and `ed_capture.py` need the GNU Radio Python with the Soapy Pluto driver;
the plots need `matplotlib`.

## Raw data not in git

None: every capture is in `data/`.

## Status (3 Dec 2026)

Done: CW transfer curve at 1.1 GHz, band edges, pulse response, ripple. The detector is flat across the IF band. Below
about −15 dBm VENV falls under the straight-line fit, so thresholds come from the measured curve. Test C
(`comparator/COMPARATOR-TEST-C-SOFIA.md`) ran this detector into the comparator.
