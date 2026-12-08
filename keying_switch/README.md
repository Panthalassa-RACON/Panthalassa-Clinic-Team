# keying_switch/: ADG901 keying switch (planned)

The keying switch lets the FPGA turn the racon's reply on and off: RF passes while CTRL is high, and is blocked (both
ports terminated in 50 Ω) while CTRL is low. Part: Analog Devices ADG901 on the EVAL-ADG901EBZ board.

## Who and when

Test plan drafted by Sofia (with Claude), 16 Nov 2026; rewritten 6 Dec 2026 with a short minimum (M0–M3) to run before the chain. **Not run yet**: there is no data in this folder.

## Wiring (minimum tests M0–M3, not run yet)

Steps and pass limits are in `KEYING-SWITCH-TEST-PLAN.md`. M3 is a draft to be reviewed.

| What | Drawing (click to open) |
|---|---|
| M0: power-up, no RF | [wiring_m0_power_up.svg](wiring_m0_power_up.svg) |
| M1: on-state loss, Pluto → switch → SSA3021X | [wiring_m1_on_loss.svg](wiring_m1_on_loss.svg) |
| M2: off-state isolation | [wiring_m2_off_isolation.svg](wiring_m2_off_isolation.svg) |
| M3: keying from CTRL (draft) | [wiring_m3_keying.svg](wiring_m3_keying.svg) |

## Files

| File | What |
|---|---|
| `KEYING-SWITCH-TEST-PLAN.md` | Limits (read before connecting anything: VDD 2.5 V, CTRL at most VDD + 0.3 V, 1 kV ESD), setup and the planned tests |
| `wiring_m0_power_up.svg`, `wiring_m1_on_loss.svg`, `wiring_m2_off_isolation.svg`, `wiring_m3_keying.svg` | Wiring diagram and step list for each minimum test M0–M3 (Sofia, with Claude, 6 Dec 2026). M3 is a draft to be reviewed |
| `make_wiring_diagrams.py` | Draws the four wiring diagrams; edit the text there and rerun (`python3 keying_switch/make_wiring_diagrams.py`), not the SVG files |

The part's datasheet limits next to the envelope detector and comparator: `envelope_detector/LIMITS-AND-TEST-PLAN.md`.

## Raw data not in git

None yet. When the tests run, data goes in `data/` here, raw captures in `raw_data/<YYYYMMDD>_<test_name>/`
(see the root `CLAUDE.md`).
