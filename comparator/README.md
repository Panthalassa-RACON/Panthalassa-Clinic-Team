# comparator/: ADCMP604 comparator bench tests

The comparator decides "radar pulse present" from the envelope detector's output (VENV above a threshold). Chip:
Analog Devices ADCMP604 on the EVAL-ADCMP604BKSZ board (LVDS output; the board has no resistor across OUT+/OUT−, so our tests added 100 Ω externally). The design drawing
calls for the ADCMP600. Website: the Comparator tab.

## Who and when

| Test | Who | Dates | Write-up |
|---|---|---|---|
| Tests 1–4: DC levels, trip-point sweep, slow triangle, edge counting with RF off | Emmy | 2–9 Nov 2026 | `COMPARATOR-TEST-RESULTS.md`, `COMPARATOR-TEST-PROCEDURE.md` (her text, unchanged) |
| Test B: comparator alone, IN+ stepped through the threshold, outputs on the Siglent | Sofia (scripts and write-up with Claude) | 18–24 Nov 2026 | `COMPARATOR-TEST-B-SOFIA.md` |
| Test C: envelope detector → comparator, CGR-201 read-out, no scope | Sofia (with Claude) | 30 Nov 2026 | `COMPARATOR-TEST-C-SOFIA.md` |

Sofia's time-stamped log for B and C: `COMPARATOR-BENCH-NOTES-SOFIA.md`. Plug-in procedure and limits: `COMPARATOR-PLUGIN-PROCEDURE.md`.
PCB lessons (draft, to review): `PCB-NOTES.md`.

## Setup in short

- Supply: 3.30 V (procedure: 30 mA current limit; the E3630A linear supply used since 23 Nov has none), about 12 mA drawn.
  Board grounds tied locally.
- Threshold on IN− (J3) and test level on IN+ (J1) from two CGR-201 generators, **only through `instruments/cgr_guard.py`**
  (C2BKNPC on IN−, C2BJ0VL on IN+; per-unit calibration in `instruments/cgr_dc_cal.json`).
- Test B: Siglent SDS1104X-E, ×10 probes: CH1 IN+, CH2 IN−, CH3 OUT+, CH4 OUT−. Test C: no probes on the inputs;
  OUT+/OUT− read by CGR-201 C2BKNPC (Inputs A/B) through 1 kΩ each; RF from the WB-SG1 or the Pluto into the ADL5511.
- Wiring drawings: in the "Wiring" section below.

## Wiring

### Current setup: coaxial cables, no scope probes (Test C, 30 Nov 2026)

This is the wiring to use. Every input and output runs on coax; the CGR-201 reads OUT+/OUT− through 1 kΩ each.

| What | Drawing (click to open) |
|---|---|
| Comparator alone, CGR-201 only. Drawn for J2/J4; built on J1/J3 | [comparator_cgr_only_wiring.svg](data/comparator_cgr_only_wiring.svg) |
| Envelope detector → comparator, CGR-201 read-out | [comparator_ed_wiring.svg](data/comparator_ed_wiring.svg) |

### Earlier setups with scope probes (Test B, 18–24 Nov 2026): did not work out

Kept for the record. With ×10 probes and grabber leads on the board, the output oscillated at 44–94 MHz near the
threshold (see Status below and `COMPARATOR-TEST-B-SOFIA.md`). Do not rebuild these for new tests.

| What | Drawing (click to open) |
|---|---|
| Test B as wired on 19 Nov, and Test C as first planned with probes | [comparator_test_wiring.svg](comparator_test_wiring.svg) |
| Test B ground returns, three local groups | [comparator_grounding.svg](comparator_grounding.svg) |
| Planned hysteresis resistor; never built | [comparator_hysteresis.svg](comparator_hysteresis.svg) |
| Outputs to the CGR-201 with screw terminals, no soldering | [comparator_output_hookup.svg](comparator_output_hookup.svg) |

## Files

| Path | What | Made by |
|---|---|---|
| `cmp_cgr.py`, `cmp_scope.py`, `plot_cmp.py`, `plots_cmp/` | Emmy's test script, scope edge counter, plots | Emmy |
| `cgr_dc.py` | Set one CGR-201 output to a DC level by serial number (through the guard); `--limits`, `--dry-run` | Sofia |
| `cmp_sweep.py` | Test B staircase: 147 IN+ steps up and back down, reads the Siglent → `data/cmp_sweep_<time>.csv` | Sofia |
| `cmp_points.py`, `cmp_snapshot.py` | Test B: readings at five fixed levels → `data/cmp_points_*.csv`; 2.8 µs snapshots → `data/cmp_snapshots_*.csv` | Sofia |
| `scope_read.py`, `scope_preset.py` | Read and summarize all four Siglent channels; two display presets | Sofia |
| `plot_cmp_sweep.py`, `plot_cmp_compare.py`, `plot_cmp_time.py`, `plot_cmp_repeats.py`, `plot_cmp_overlay.py`, `plot_cmp_states.py` | Test B plots → `data/cmp_testB*.png`, `data/cmp_states_*.png` | Sofia |
| `test_c_30nov/cmp_cgr_only.py` | Test C, comparator alone: CGR-only staircase and pulse test → `data/cmp_cgr_sweep_*.csv`, `data/cmp_cgr_pulse_*` (named `cmp_cgr.py` until 3 Dec) | Sofia |
| `test_c_30nov/cmp_ed.py`, `cmp_ed_pluto.py`, `pluto_guard.py` | Test C, ED → comparator with the WB-SG1 or the Pluto (Pluto only through `pluto_guard.py`) → `data/cmp_ed_*` | Sofia |
| `plot_cmp_cgr.py`, `plot_cmp_cgr_compare.py`, `plot_cmp_cgr_pulse.py`, `test_c_30nov/plot_cmp_ed_lag.py`, `test_c_30nov/plot_cmp_ed_pluto_lag.py` | Test C plots → `data/cmp_cgr_*.png`, `data/cmp_ed_*.png` | Sofia |
| `make_grounding_svg.py`, `make_hysteresis_svg.py`, `make_cgr_only_svg.py`, `make_ed_cmp_svg.py` | Generate the wiring drawings | Sofia |
| `data/` | Every comparator data file: CSVs, run logs (`*_run*.log`), `.npz` windows, plots, the 30 Nov board map `cmp_board_cal_20261130.json` | the scripts above |
| `photos_cmp_sofia/` | Bench photos, 19 Nov | Sofia |

Run the scripts from this folder (`cd comparator`); plot scripts take `data/...` paths. Python for the scope scripts needs
`pyvisa`, `pyvisa-py`, `pyusb`, `numpy`; plots need `matplotlib`.

## Raw data not in git

- Emmy's raw data (`data/cmp_trip_*`, `data/cmp_scope_*`, `data/cgr201_offset_cal.json`) stayed on the loaner Mac.
- Sofia's runs are all here. Her old working folder on her Mac (`Clinic/envelope detector/`, outside the repository) holds
  older copies only and is no longer used; new bench work happens in this folder.

## Status (3 Dec 2026)

- Test B: the chip works; near the threshold the output oscillated at 44–94 MHz through the bench wiring, 40–160 mV wide,
  and could latch. Hysteresis not tested.
- Test C: with coaxial inputs and no probes the output switched within a band about 9 mV wide (−3 to +6 mV), the same up
  and down and repeatable; with the envelope detector, 1 kHz pulses came through clean. Read by the CGR-201, which cannot
  see oscillation above about 5 MHz. Details, unverified explanations and open questions in the write-ups.
