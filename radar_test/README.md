# radar_test/: the Furuno radar and the SeaBeacon 2 racon, measured over the air

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). The tests themselves, in order, with every reading and who read it:
**[`test_log.md`](test_log.md)** (not repeated here). Website: Radar and Racon tabs.

Who and when: Sorin (with Claude). Furuno 1722C alone 25–26 Oct 2026 (SM200B, Vivaldi R120 at 11.3 m); the receive chain (limiter,
LNA, RX mixer, phase detector) with the radar as source 31 Oct–1 Nov 2026; the SeaBeacon 2 racon and the radar together 9 Nov 2026.

## Numbers the PCB needs

**M** = measured, **W** = worked out from measured numbers, **S** = specification. Furuno 1722C, long pulse (24 nm range) only.

| Quantity | Value | M/W/S | File |
|---|---|---|---|
| Carrier frequency | 9402.62 MHz median (9402.41–9402.80 over 705 pulses) on 25 Oct; 9405.21 MHz on 9 Nov | M | `radar_signal_table.csv`; `furuno_raw_iq_one_rotation_9nov_15m/README.md` |
| Frequency, other units of this model | 9410 ± 30 MHz, so 9380–9440 MHz for this model only; a racon must cover the whole band, 9.3–9.5 GHz | S | Radar tab, "What the front end must handle" |
| Pulse-to-pulse frequency change | 74 kHz standard deviation in one beam pass | M | Radar tab (from `radar_pulses.py` captures in `pulses_*/`) |
| Frequency inside one pulse, and drift over an evening | within ±0.3 MHz of the pulse's mean from 100 to 560 ns, 2 to 4 MHz off at the two ends; 2.8 MHz lower in 65 min | M | section below |
| Pulse width | 680 ns at half power (630–700 ns); shorter ranges use pulses down to about 0.08 µs: **not measured** | M (long), S (short) | `radar_signal_table.csv`, `pulses_*/pulses.csv` |
| Rise time, 10–90 % | 40 ns median (20–120 ns), limited by the 20 ns sample: design for 20 ns. Fall 80 ns median | M | Radar tab; `plots/pulse_stats.png` |
| Occupied bandwidth | 1.30 / 2.20 / 7.8 MHz at −3 / −10 / −20 dB | M | `radar_signal_table.csv`, `plots/fft_pulse.png` |
| Pulse rate | 16 staggered spacings 1606.5–1706.5 µs (6.67 µs steps), mean 1655 µs = 604 pulses/s; shorter ranges use higher rates: not measured | M | `radar_signal_table.csv`, `plots/pri.png` |
| Rotation | 2.5885 s (25 Oct), 2.685 s (9 Nov) | M | `radar_signal_table.csv`; one-turn README |
| Antenna (photos, 25 Sep and 9 Nov) | **an open bar about 1 m long**, not the 18-inch dome of the specification used in the two rows marked S below: those may be another model's [U]. Far field from about 60 m [C] | photos | [`racon/README.md`](racon/README.md) |
| Main beam | 5.2° × 25° (24 dBi); −3 dB over 16° at 11.3 m (room reflections; far field from about 13 m) | S; M | `plots/beam.png` |
| Peak at the antenna connector (Vivaldi output) | at least +8.7 dBm at 11.3 m, no foam (SM200B −20.3 dBm + 29 dB pads; cable loss not taken out); −8.2 dBm with AN-72 foam on the radar | M | `radar_power_table.csv` |
| Peak at the antenna connector at 15 m | about +0.6 dBm (main beam, 9 Nov, chain gain −27.8 dB) | M | `furuno_raw_iq_one_rotation_9nov_15m/README.md` |
| Peak at the antenna connector at the radio horizon | about −45.5 to −50.5 dBm (two-ray over the sea, radar 4 m and our antenna 2 m high, both assumed) = −32 to −37 dBm at the RX mixer output | W | `../phase_detector_calibration/pd_furuno_link_budget_19nov.png` |
| Radar EIRP | 73.7 dBm worked out (Vivaldi gain 8 dBi assumed, not measured); 87.4 dBm in the specification | W; S | `radar_power_table.csv` |
| Second harmonic (18.8 GHz) | under −41.7 dBm at the SM200B on 25 Oct (fundamental −22 dBm); seen at −63 dBm on 9 Nov | M | `spectra_20261025_130335/`; Racon tab |
| **The racon we copy (SeaBeacon 2, 9 Nov)** | reply starts 1.72 µs after the radar pulse (5–95 %: 1.4–2.4 µs; short replies 1.34 µs); Morse R, dot 8.50 µs, dash 25.65 µs, whole 59.83 µs (a short version ×0.75); about +2 MHz above the radar, spread ±3–5 MHz reply to reply; edges about 30 ns (10–90 %) | M | `racon/` (`racon_stats.py`, `racon/data/*.csv`), Racon tab |

## The radar's frequency inside one pulse and over an evening

Worked out on 13 Dec 2026 by Sorin's Claude, after Sorin recalled that single pulses start several MHz off and then settle. Recorded by Sorin on 9 Nov. Script: `furuno_frequency_inside_pulse.py`.

![Furuno frequency inside one pulse](plots/furuno_frequency_inside_pulse_9nov.png)

**Inside one pulse** [M]: 2671 pulses, each against its own mean over the flat top. Furuno at 12.2 m → horn (aimed at the racon, radar off its axis) → limiter → 20 dB → LNA → 29 dB → SM200B, I/Q at 250 MS/s, 160 MHz wide.

| Time from the rising edge | Frequency minus the pulse's mean, median (5–95 % of all samples) |
|---|---|
| 0–40 ns | +2.1 MHz (+0.9 to +2.6) |
| 40–80 ns | +0.5 MHz (+0.2 to +1.3) |
| 100–560 ns | 0.0 MHz (−0.2 to +0.3): a slow curve, the same in every pulse |
| 560–640 ns | +0.3 MHz (+0.2 to +0.7) |
| 640–700 ns | +2.7 MHz (+0.9 to +4.0), then many MHz low while the power dies |

The same shape is in the 25 Oct capture, which had no limiter and no LNA, and in the one-turn recording of 9 Nov, so it isn't made by our limiter or LNA. The cause is probably the magnetron being switched on and off [U].
Only the long pulse was recorded. In a 50 to 80 ns pulse the whole pulse could be this start-up part [U].

**From pulse to pulse** [M]: the mean of a pulse varies by 0.02 to 0.15 MHz (1 sd) within a recording.

**Over the evening of 9 Nov** [M], medians of the strongest pulses: 9405.24 MHz at 21:19, 9404.71 at 21:21, 9403.43 at 21:32, 9402.97 at 21:51, 9402.46 at 22:24. That is 2.8 MHz down in 65 minutes, probably from warming up [U].

**How close the SeaBeacon 2 answers** [M]: 12 / 23 / 40 / 72 / 87 % of its 8925 replies (the dash) were within ±1 / ±1.5 / ±2 / ±3.5 / ±5 MHz of the pulse's mean. Its median is 2.1 MHz high, about as much as the first 40 ns of the pulse.
So it may read the frequency at the start of the pulse. That is a guess, not checked, and it wouldn't explain the wide spread.

## What is here

| Path | What it is |
|---|---|
| `test_log.md` | Every test, 25 Oct–9 Nov, with wiring, pads, readings and who read them |
| `radar_signal_table.csv`, `radar_power_table.csv` | The radar's signal (frequency, pulse, rate, rotation) and power at each point of the path (25 Oct) |
| `radar_pulses.py` → `pulses_20261025_*/` | SM200B I/Q pulse captures: every pulse (`pulses.csv`), 10 µs envelope, 40 µs snippets of the strongest, `summary.json`; `_dec8` = decimated by 8 for long captures |
| `radar_spectra.py` → `spectra_20261025_130335/` | Swept spectra 0–20 GHz, X band, the pulse at 30 k / 300 k / 3 MHz RBW, the 2nd harmonic. Its swept-spectra figure is `plots/spectra_swept.png` (the copy in the folder was removed on 9 Dec) |
| `capture_raw.py`, `plot_raw.py`, `plot_raw_iq_all.py` → `raw_20261025_130811.npz`, `raw_20261025_130811_strongest_pulse.csv`, `raw_20261025_164428.npz` | Raw I/Q of 25 Oct. **The 16:44 capture, `raw_20261025_164428.npz`, was taken with the limiter in**; until 9 Dec it also had a byte-identical copy named `limiter_in_13ft_raw_20261025_164428.npz` |
| `sm200b_monitor.py` → `monitor_20261025_*.csv`, `monitor_live.txt` | Peak power against time while the radar ran |
| `sm200b_scan.py` → `scans/` | Baseline and look scans, wide and X band (25 Oct) |
| `plot_stats.py`, `plot_pulse_wiggles.py` (`pulse_wiggles_raw.csv`), `plot_load_vs_antenna.py`, `plot_spike_exports.py` → `plots/` | Pulse statistics, the pulse top's ripple, load against antenna readings, Spike exports |
| `furuno_frequency_inside_pulse.py` → `furuno_frequency_inside_pulse_9nov.csv`, `plots/furuno_frequency_inside_pulse_9nov.png` | Frequency and power inside the radar's pulse (9 Nov, 250 MS/s), drift over the evening, and how close the SeaBeacon 2 answered. The raw snippets are git-ignored; without them the script redraws the plot from the CSV (13 Dec 2026) |
| `furuno_characterization/` | Sorin's Spike exports of the radar at 11 m through 14 dB of 8 GHz pads, max hold at 100 kHz and 3 MHz RBW (moved here from `data/` on 9 Dec 2026); plotted by `plot_spike_exports.py` → `plots/furuno_spike_maxhold_9370-9430MHz_rbw100kHz_vs_3MHz_11m_14dB_pads.png` |
| `spike_screens/` | Screens of the SM200B (Spike), SDS1104X-E and SSA3021X, 31 Oct–1 Nov, named by test number |
| `vna/` | VNA measurements (instrument and dates other than the limiter's 31 Oct not recorded here): limiter S-parameters (`limiter_S_params.csv`), ZX05-30W-S+ mixer port pairs (`mixer_ZX05-30W_*.csv`), pads (`pad_measurements.csv`), Vivaldi S11 (`vivaldi_S11*.csv`); `ssa3021x_IF_direct_31oct.csv` (test 39) |
| `furuno_rotation.py`, `furuno_rotation_export.py` → `furuno_raw_iq_one_rotation_9nov_15m/` | **One full turn of the radar, raw I/Q, 1 GB, kept in git on purpose** (Sorin, 2 Dec: for the team to test and simulate the receive chain); 12 parts with SHA-256 checksums; its own README |
| `racon/` | SeaBeacon 2 racon, 9 Nov: capture and analysis scripts (`racon_capture.py`, `racon_stats.py`, `setups_9nov.py`, …), `data/` (per-reply tables; the raw `.npz` are git-ignored), `plots/`, `raw_meta/` |

## Raw data

The full 9 Nov streams (complex64, 50 MS/s, a `meta.json` block log each) are in the Dropbox clinic folder `racon_raw_9nov`
(276 GB; the duplicate `C:\racon_raw` was deleted on 11 Dec 2026 after a SHA256 check of all 24 files on 10 Dec, checksums in `../racon_raw_md5.csv`; also on the 4 TB backup drive). The
racon snippets (`racon/data/**/*.npz`, about 38 GB) are git-ignored and also only on the clinic computer. Copies on
`D:\Panthalassa Backup`, which Sorin says (9 Dec) is behind. The 25 Oct captures listed above are small and in git.
