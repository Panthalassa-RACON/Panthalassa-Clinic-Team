# instruments/: rules for Claude and other agents

Loaded when working in `instruments/`, on top of the root `CLAUDE.md`. These files are shared by every part folder: a
change here changes every bench script that imports them.

- **must:** never loosen `cgr_guard.py`: `MIN_V` (0.10 V), `MAX_V` (3.00 V), DC only, the re-check right before sending,
  and the refusal of a unit with no calibration all stay, unless Sofia agrees and `REPO-STATUS.md` records it.
- **must:** never edit `cgr_dc_cal.json` by guesswork: only from DMM readings taken at the Output BNC with the board
  disconnected, with the date, codes and readings in the entry's `measured` line.
- **must:** after any change, run every script listed in `README.md` ("Used by") in a mode that sends nothing
  (`--dry-run`, `--limits`, `--help`) and say which ones you ran.
- Keep drivers free of test-specific settings (levels, sweep plans, file names): those belong in the part's scripts.
- A new shared driver goes here with a line in `README.md`; a driver used by one test only may stay in that test's folder.
