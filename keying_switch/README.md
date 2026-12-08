# keying_switch/: ADG901 keying switch (planned)

The keying switch lets the FPGA turn the racon's reply on and off: RF passes while CTRL is high, and is blocked (both
ports terminated in 50 Ω) while CTRL is low. Part: Analog Devices ADG901 on the EVAL-ADG901EBZ board.

## Who and when

Test plan drafted by Sofia (with Claude), 16 Nov 2026; rewritten 6 Dec 2026 with a short minimum (M0–M3) to run before the chain. M0–M3 run by Sofia on 7 Dec 2026 (log: `KS-BENCH-NOTES-SOFIA.md`): M0, M1 (loss 1.00 dB) and M3 (keying, 20/20 sweeps) pass; M2 isolation 31.8 dB is below the ~35 dB pass limit, cause not found.

## Wiring (minimum tests M0–M3)

Steps and pass limits are in `KEYING-SWITCH-TEST-PLAN.md`. M3 was revised on 7 Dec (CGR-201 output toggles CTRL, SSA3021X in zero span, no ED). The M0–M2 drawings predate the bench run: the real board uses J-numbered SMA connectors and the supply drove CTRL directly (see the bench notes).

| What | Drawing (click to open) |
|---|---|
| M0: power-up, no RF | [wiring_m0_power_up.svg](wiring_m0_power_up.svg) |
| M1: on-state loss, Pluto → switch → SSA3021X | [wiring_m1_on_loss.svg](wiring_m1_on_loss.svg) |
| M2: off-state isolation | [wiring_m2_off_isolation.svg](wiring_m2_off_isolation.svg) |
| M3: keying, CGR-201 toggles CTRL, SSA3021X zero span (revised and run 7 Dec) | [wiring_m3_keying.svg](wiring_m3_keying.svg) |

## Files

| File | What |
|---|---|
| `KEYING-SWITCH-TEST-PLAN.md` | Limits (read before connecting anything: VDD 2.5 V, CTRL at most VDD + 0.3 V, 1 kV ESD), setup and the planned tests |
| `wiring_m0_power_up.svg`, `wiring_m1_on_loss.svg`, `wiring_m2_off_isolation.svg`, `wiring_m3_keying.svg` | Wiring diagram and step list for each minimum test M0–M3 (Sofia, with Claude, 6 Dec 2026; M3 redrawn 7 Dec) |
| `KS-BENCH-NOTES-SOFIA.md` | Sofia's time-stamped bench log: M0 pass, M1 on-state loss 1.00 dB (pass), M2 isolation 31.8 dB (below the ~35 dB pass limit, cause not found) |
| `ks_ctrl_toggle.py` | M3: CGR-201 output toggles CTRL (0.10 ↔ 2.50 V, capped), SSA3021X zero-span traces and a per-sweep check; writes `data/ks_ctrl_toggle_<time>.csv/.npz`, `plot` makes a PNG (Sofia, with Claude, 7 Dec 2026) |
| `data/ks_ctrl_toggle_20261207_210716.{csv,npz,png}`, `..._timing.png`, `data/ks_ctrl_toggle_20261207_run1.log` | M3 run, 7 Dec 2026 (Sofia, with Claude): per-sweep summary, all zero-span traces and the CTRL log, plots (`ks_ctrl_toggle.py plot`, `plot-timing`: CTRL as sent and RF on one time axis), console output. The `.npz` (all traces and the CTRL log, 42 kB) is not in git (repo rule); it is on Sofia's Mac in `keying_switch/data/` |
| `data/ks_threshold_20261207_211718.{csv,png}`, `..._run1.log` | CTRL threshold, 7 Dec (`ks_ctrl_toggle.py threshold`, `plot-threshold`): on/off between 1.20 and 1.25 V |
| `data/ks_onoff_freq_20261207.{csv,png}`, `..._run1.log` | On/off ratio at 1.0–1.2 GHz, 7 Dec (`onoff`, `plot-onoff`): 32.1 → 29.6 dB |
| `data/ks_ctrl_toggle_20261207_212159.csv`, `data/ks_ctrl_toggle_20261207_run2_200sweeps.log` | Long M3 run, 200 sweeps, 7225 CTRL changes, all ok (`.npz` on Sofia's Mac only) |
| `make_wiring_diagrams.py` | Draws the four wiring diagrams; edit the text there and rerun (`python3 keying_switch/make_wiring_diagrams.py`), not the SVG files |

The part's datasheet limits next to the envelope detector and comparator: `envelope_detector/LIMITS-AND-TEST-PLAN.md`.

## Raw data not in git

None yet. When the tests run, data goes in `data/` here, raw captures in `raw_data/<YYYYMMDD>_<test_name>/`
(see the root `CLAUDE.md`).
