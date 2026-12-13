# keying_switch/: ADG901 keying switch (tested alone, 7 Dec 2026)

The keying switch lets the FPGA turn the racon's reply on and off: RF passes while CTRL is high, and is blocked (both
ports terminated in 50 Ω) while CTRL is low. Part: Analog Devices ADG901 (8-lead MSOP) on the EVAL-ADG901EBZ board.
Datasheet and board guide: `datasheets/ADG901.pdf` (Rev. D), `datasheets/EVAL-ADG901EBZ_user_guide_UG-676.pdf`.

## Status (9 Dec 2026)

**The switch works on its own and is ready for the chain test (K8).** All numbers are for the chip on its evaluation board.

| Test | Result, 7 Dec | Verdict |
|---|---|---|
| M0 power-up | supply display 0.00 A, at times 0.01 A (10 mA steps) | pass; the 0.01 A flicker is not explained |
| M1 on-state loss, 1.1 GHz | 1.00 dB (datasheet at 1 GHz: 0.8 typical, 1.25 max) | pass |
| M2 off-state isolation, 1.1 GHz | 31.8 dB; about 33 dB at 1.0 GHz, 30.5 dB at 1.2 GHz | **within the datasheet** where it has a limit: at 1 GHz our MSOP package is 31 dB minimum, 37 dB typical. Below the plan's first limit of 35 dB, which was too strict |
| M3 keying, CTRL toggled every 10 ms | 20/20 sweeps, then 200/200 (7225 CTRL changes) | pass at 10 ms; a racon's dot is about 8.5 µs, not tested at that speed |
| K4 CTRL threshold | on and off between 1.20 and 1.25 V, no chatter | pass |
| On/off ratio, 1.0 to 1.2 GHz | 32.1 → 29.6 dB | recorded; this is M2's isolation less the 1 dB on-state loss, not a separate result |

**Not done:** loss and isolation on the VNA (K1, K2), match (K3), switching speed (K6; datasheet 3.6 / 5.8 ns), control
feedthrough (K7), and the chain ED → comparator → FPGA → switch (K8).

**For the PCB** (full list: `PCB-NOTES.md`):
- CTRL must not exceed VDD + 0.3 V (datasheet absolute maximum; `PCB-NOTES.md` keeps it at or below VDD as margin): with VDD at 2.5 V, a 3.3 V FPGA pin needs a divider or a 2.5 V bank.
- RF input at most +7 dBm with no DC bias. The VCO measured +4.8 to +7.4 dBm, so a pad is needed.
- The LFCSP package has better specified isolation at 1 GHz (34 dB minimum, 40 dB typical) than the MSOP we tested.
- Ground every GND pin well. On the bench J3 was open, then had 50 Ω; the board guide says to ground it for this chip. *Unverified:* this may be
  part of why isolation was about 4 dB under typical.
- Open question: how much isolation the racon needs between Morse elements. Nobody has set that number yet.

## Who and when

Test plan drafted by Sofia (with Claude), 16 Nov 2026; rewritten 6 Dec 2026 with a short minimum (M0–M3) to run before the chain. M0–M3 run by Sofia on 7 Dec 2026 (log: `KS-BENCH-NOTES-SOFIA.md`): results in Status above.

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
| `KEYING-SWITCH-TEST-PLAN.md` | Limits (read before connecting anything: VDD 2.5 V, CTRL at most VDD + 0.3 V, 1 kV ESD), setup, and each test with its status |
| `wiring_m0_power_up.svg`, `wiring_m1_on_loss.svg`, `wiring_m2_off_isolation.svg`, `wiring_m3_keying.svg` | Wiring diagram and step list for each minimum test M0–M3 (Sofia, with Claude, 6 Dec 2026; M3 redrawn 7 Dec) |
| `PCB-NOTES.md` | What the tests mean for the PCB (draft, to review) |
| `KS-BENCH-NOTES-SOFIA.md` | Sofia's time-stamped bench log: every reading of M0–M3 and the extra tests, with a 9 Dec note on M2 |
| `ks_ctrl_toggle.py` | M3: CGR-201 output toggles CTRL (0.10 ↔ 2.50 V, capped), SSA3021X zero-span traces and a per-sweep check; writes `data/ks_ctrl_toggle_<time>.csv/.npz`, `plot` makes a PNG (Sofia, with Claude, 7 Dec 2026) |
| `data/ks_ctrl_toggle_20261207_210716.{csv,npz,png}`, `..._timing.png`, `data/ks_ctrl_toggle_20261207_run1.log` | M3 run, 7 Dec 2026 (Sofia, with Claude): per-sweep summary, all zero-span traces and the CTRL log, plots (`ks_ctrl_toggle.py plot`, `plot-timing`: CTRL as sent and RF on one time axis), console output. The `.npz` (all traces and the CTRL log, 42 kB) is not in git (repo rule); it is on Sofia's Mac in `keying_switch/data/` |
| `data/ks_threshold_20261207_211718.{csv,png}`, `..._run1.log` | CTRL threshold, 7 Dec (`ks_ctrl_toggle.py threshold`, `plot-threshold`): on/off between 1.20 and 1.25 V |
| `data/ks_onoff_freq_20261207.{csv,png}`, `..._run1.log` | On/off ratio at 1.0–1.2 GHz, 7 Dec (`onoff`, `plot-onoff`): 32.1 → 29.6 dB |
| `data/ks_ctrl_toggle_20261207_212159.csv`, `data/ks_ctrl_toggle_20261207_run2_200sweeps.log` | Long M3 run, 200 sweeps, 7225 CTRL changes, all ok (`.npz` on Sofia's Mac only) |
| `make_wiring_diagrams.py` | Draws the four wiring diagrams; edit the text there and rerun (`python3 keying_switch/make_wiring_diagrams.py`), not the SVG files |

The part's datasheet limits next to the envelope detector and comparator: `envelope_detector/LIMITS-AND-TEST-PLAN.md`.

## Raw data not in git

On Sofia's Mac only: the two `.npz` files of the M3 runs (`data/ks_ctrl_toggle_20261207_210716.npz`, `..._212159.npz`: all
zero-span traces and the CTRL log) and two photos of the board (`keying_switch_1.jpeg`, `keying_switch_2.jpeg`).
New raw captures go in `raw_data/<YYYYMMDD>_<test_name>/` (see the root `CLAUDE.md`).
