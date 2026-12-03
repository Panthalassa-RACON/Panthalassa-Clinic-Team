# keying_switch/: ADG901 keying switch (planned)

The keying switch lets the FPGA turn the racon's reply on and off: RF passes while CTRL is high, and is blocked (both
ports terminated in 50 Ω) while CTRL is low. Part: Analog Devices ADG901 on the EVAL-ADG901EBZ board.

## Who and when

Test plan drafted by Sofia (with Claude), 16 Nov 2026. **Not run yet**: there is no data in this folder.

## Files

| File | What |
|---|---|
| `KEYING-SWITCH-TEST-PLAN.md` | Limits (read before connecting anything: VDD 2.5 V, CTRL at most VDD + 0.3 V, 1 kV ESD), setup and the planned tests |

The part's datasheet limits next to the envelope detector and comparator: `envelope_detector/LIMITS-AND-TEST-PLAN.md`.

## Raw data not in git

None yet. When the tests run, data goes in `data/` here, raw captures in `raw_data/<YYYYMMDD>_<test_name>/`
(see the root `CLAUDE.md`).
