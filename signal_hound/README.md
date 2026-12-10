# signal_hound/: Python access to the Signal Hound SM200B

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). Added on the clinic Windows computer on 12 Oct and 1 Nov 2026 (git author WunderBear,
Sorin's account). The SM200B is also used through Spike 4.0.17; close Spike before a script opens the instrument.

**Bench safety (CLAUDE.md):** the SM200B input stays at or below +10 dBm, measured.

| File | What it is |
|---|---|
| `smdevice/sm_api.py` | Signal Hound's own ctypes wrapper of the SM API ("Copyright (c) 2022 Signal Hound"; licence in Signal Hound's software folder). Test scripts import it from here |
| `example_sweep_plot.py` | Signal Hound's example: one sweep, plotted |
| `check_sm200b_read.py` | Opens the SM200B and reads one 10 ms I/Q block at 1.05 GHz; saves nothing (1 Nov) |
| `listen_leak_during_map.py` | Logs the Pluto tone leak on the SM200B while `../phase_detector_calibration/run_pluto_explore.py` sweeps the Pluto (1 Nov); levels before the 23 dB pads |

The capture scripts that use the wrapper live with their data (`../radar_test/`, `../radar_test/racon/`, `../phase_detector_calibration/`).
No data is written here. Raw data: none.
