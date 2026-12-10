# vco_rise_time/: how fast the VCO follows a step on its tuning pin (10 Oct 2026)

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). Taken on the clinic Windows computer on 10 Oct 2026. VCO start page: `../vco/README.md`;
method and plots on the website's VCO tab ("Response to a voltage step").

**Setup:** CGR-201 square wave, 50 kHz, 0.5 V to a high level of 0.75–3.0 V in 0.25 V steps, on the CVCO55BE Vt. The drive is read on SDS1104X-E
CH1, and the VCO output goes straight to the scope (no mixer). At 500 MSa/s the 765–875 MHz tone shows as an alias at 1000 MHz minus f. The
signal is tens of µV, so the frequency is found by averaging z[n+m]·z*[n] over 1112 rising edges per level.

**Result:** frequency 10–90 % rise 101–176 ns in the full run, against a drive edge of 145–148 ns, with 0–12 ns lag. The
measurement is limited by the CGR-201's edge, not by the VCO.

| File | What it is |
|---|---|
| `run_step_test.py` | Takes a run: sets the drive (closed loop on CH1), saves every scope record, writes `data/<timestamp>/` |
| `analysis.py`, `plot_results.py` | Edge stacking and alias unfolding; plots for one run folder (`python plot_results.py data/<timestamp>`) |
| `cgr201.py`, `sds.py` | CGR-201 and SDS1104X-E drivers. **They stay here:** scripts in `comparator/`, `envelope_detector/` and `keying_switch/` import them |
| `data/20261010_155415/` | **The full run, to use:** ten levels, 8 records each (`raw/hi*.npz`), `summary.csv`, `mean_traces.csv/.npz`, three plots. Its log: `data/full_run.log` |
| `data/20261010_154539/`, `_154710/`, `_154849/` | Shorter trial runs before it (two or three levels each) |
| `data/explore/` | Two first looks at a 0.5 → 3.0 V step, at 2 µs and 20 µs per division |
| `data/static_tuning_20261010.csv` | Settled frequency against Vt from the scope alias; `run_step_test.py` uses it as the "Scope, static DC" curve. The VCO tab calls that curve wrong by up to 1.7 MHz; the Errors tab lists the 10 Oct morning static curve among the runs hit by the CGR-201 output leak at amplitude 0 |

Raw data: all of it is in git (63 MB, the `raw/*.npz` records). Write-up: `../documentation/reports/vco_step_response_test_2026-10-10.docx`.
