# pluto_characterization/: what the ADALM-Pluto really puts out (12–13 Oct 2026)

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). Taken on the clinic Windows computer (Sorin) on 12 Oct 2026 (21:21–21:41) and overnight
12–13 Oct (21:44 to 16:08 next day, 11,643 readings, 227 traces). Setup: Pluto TX straight into the SSA3021X, nothing else connected. Website: Pluto
tab (all plots and results).

**The file to use: `pluto_tx_calibration.csv`** (also `.json`): Pluto output in dBm against attenuation at 1000, 1100 and 1200 MHz, tone scale 0.5.
For any frequency from 1000 to 1200 MHz in 1 MHz steps use `pluto_if_band_table.csv`, which `../sdr/pluto_level.py` reads.

Main results (measured, 1.0–1.2 GHz unless noted): about 0 dBm at 0 dB attenuation and tone scale 0.5 (+4.3 to +5.8 dBm at scale 1.0), not the +11 dBm in the team notes;
attenuation accurate within about 0.6 dB from 20 to 89.75 dB; a line near 3 × LO only 10–16 dB under the tone (seen for 350–700 MHz tones);
frequency 12.8 ppm low against the SSA3021X.

| Files | Made by | What they are |
|---|---|---|
| `characterize_pluto.py` → `readings.csv`, `spectrum_*MHz_att*.csv` (close, mid and wide spans), `run_log.txt` | first run, 12 Oct | Sections A–H: level against attenuation, frequency and tone scale; frequency error; spectra; drift; tone off |
| `analyze_pluto.py` → `pluto_tx_calibration.csv`, `pluto_tx_calibration.json`, `summary.json`, `pluto_level_vs_attenuation.png`, `pluto_level_vs_frequency.png`, `pluto_tone_scale.png` | | Tables and plots from `readings.csv`; also redoes the LO buffer compression in `../lo_buffer_test/` |
| `overnight.py` → `overnight_readings.csv`, `traces/*.csv`, `overnight_log*.txt`, `overnight_done.txt`, `overnight_pid.txt`, `overnight_current_log.txt` | overnight, 12–13 Oct | Resumable blocks (listed in `overnight_done.txt`); one log per restart; `traces/` holds 227 analyzer traces named by block, frequency and attenuation |
| `_add_stage2.py`, `_add_stage3.py`, `_add_stage4.py`, `restart_overnight.ps1` | | Added blocks to `overnight.py` during the night and restarted it between readings |
| `analyze_overnight.py`, `analyze_overnight2.py` → `overnight_summary.json`, `pluto_if_band_table.csv`, `pluto_map_table.csv`, `pluto_map_scale1_table.csv`, `pluto_*.png` | | Plots and tables from the overnight readings |
| `pluto_iio_info.txt` | | `iio_info` of this Pluto (libiio 0.26) |

The `analyze_*.py` scripts also write a copy of each plot into the old `phase_detector_calibration/site/img/`; left as is (the tidy-up says to
change only the README here). Ten empty `*err*.txt` files (no errors were written) were deleted on 9 Dec with Sorin's agreement. Raw data: all in
git (9.8 MB); nothing elsewhere.
