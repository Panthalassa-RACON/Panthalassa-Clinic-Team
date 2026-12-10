# sdr/: drive the ADALM-Pluto as an RF source, with a power limit

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). Scripts added on the clinic Windows computer from 12–13 Oct 2026 (git author
WunderBear, Sorin's account), used since by the phase detector tests (`../phase_detector_calibration/`, `../pd_opamp_fpga_adc/`). Measured Pluto levels:
`../pluto_characterization/README.md`; website: Pluto tab.

**Bench safety (CLAUDE.md):** the power limits in `pluto_cw.py` stay as they are unless Sorin agrees. Transmit only after the person at the
bench confirms.

| File | What it does |
|---|---|
| `pluto_cw.py` | CW tone from the Pluto's built-in tone generator. The attenuation is never set below `ATT_MIN_DB`, computed from the worst-case full-scale output (+11 dBm) and `P_LIMIT_DBM` for the part under test (31 dB floor as set). Keeps one libiio context open (13 Nov, against USB drops) |
| `pluto_level.py` | `pluto_dbm(f, att_db)` and `pluto_setting(f, want_dbm)`: output level from the measured table `../pluto_characterization/pluto_if_band_table.csv` (12 Oct) |
| `pluto_pulse.py` | Repeating RF pulse (pyadi-iio; run with `C:\Users\Sorin\radioconda\python.exe`); same attenuation floor unless `--floor` is given on purpose |
| `pluto_safe_tx.grc`, `pluto_safe_tx.py` | GNU Radio flowgraph "Pluto CW TX with output power limit", and the Python GNU Radio generated from it |

No data is written here; each test folder saves its own readings. Raw data: none.
