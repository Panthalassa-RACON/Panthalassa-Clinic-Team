# Where every data file is, and how to load it

Written 12 Dec 2026 by Sorin's Claude, at Sorin's and Sofia's request, for an agent that will write Python against our data.

[`DATA_INDEX.csv`](DATA_INDEX.csv) has one row per data file: the part, whether to use it, the date, what it holds, the wiring, its columns, its size, which README to read first, and a link. 767 files are on GitHub. The last rows are the 13 sets that are too big for GitHub.

## Search it

```
python tools/find_data.py vco vt                  # every word must appear: part, what, wiring, columns, path
python tools/find_data.py racon reply --columns   # show the columns too
python tools/find_data.py comparator --all        # also superseded files and files marked DO NOT USE
python tools/find_data.py --parts                 # how many files each part has
```

A plain search shows only files marked **current**. The others are kept as a record: *superseded* (a later test answers the question better), *history* (background) and *DO NOT USE* (known bad).

## Start with these

| You want to model | File |
|---|---|
| Phase detector: voltage against frequency and level | [`pd_lut_pad10hfp2.csv`](phase_detector_calibration/lut_per_setup/pd_lut_pad10hfp2.csv), the final setup. The other 14 setups: [`index.csv`](phase_detector_calibration/lut_per_setup/index.csv) |
| The same through our op-amp and ADC, with noise and drift | [`points.csv.gz`](pd_opamp_fpga_adc/raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/points.csv.gz), 74,539 readings |
| Mixer reflections with and without pads | `arm_probe_*_18nov.csv` in [`phase_detector_calibration/`](phase_detector_calibration) |
| Limiting amplifiers: output against input | [`amp_ramp_18nov.csv`](phase_detector_calibration/amp_ramp_18nov.csv) |
| VCO: frequency against tuning voltage | [`points.csv` of 7 Dec](pd_opamp_fpga_adc/raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/points.csv) |
| VCO: how it follows a step | [`mean_traces.csv`](vco_rise_time/data/20261010_155415/mean_traces.csv) |
| Envelope detector: voltage against level | [`ed_sweep_1.10GHz_20261026_220822.csv`](envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.csv) |
| Comparator: trip point, on coax | `cmp_cgr_sweep_20261130_*.csv` in [`comparator/data/`](comparator/data) |
| Keying switch: on and off level | [`ks_onoff_freq_20261207.csv`](keying_switch/data/ks_onoff_freq_20261207.csv) |
| LO buffer: gain and compression | [`compression_corrected_20261012.csv`](lo_buffer_test/compression_corrected_20261012.csv) |
| A real ship's radar, raw I/Q | [`furuno_raw_iq_one_rotation_9nov_15m/`](radar_test/furuno_raw_iq_one_rotation_9nov_15m), one full turn, 1 GB |
| A real radar through our receive chain into the phase detector | [`furuno_detector_1nov_pll_on/`](phase_detector_calibration/furuno_detector_1nov_pll_on), the only such test |
| A commercial racon, every reply measured | `stats_*_replies.csv` in [`radar_test/racon/data/`](radar_test/racon/data) |

## Load it

Run from the top folder of the repository. Every line below was run on 12 Dec 2026 (Python 3.14, numpy, pandas).

```python
import sys; sys.path[:0] = ["radar_test", "tools"]
import numpy as np, pandas as pd
from find_data import find
from furuno_rotation import load
read = lambda f: pd.read_csv(f, comment="#")

print([r["file"] for r in find("vco", "dac", "lookup")])                       # search from Python

# Phase detector: frequency against millivolts in the final setup, one column per input level
lut = read("phase_detector_calibration/lut_per_setup/pd_lut_pad10hfp2.csv")

# The same through the op-amp and the ADC: every reading with its spread, 19 passes ("off" = tone off)
adc = read("pd_opamp_fpga_adc/raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/points.csv.gz")
one = adc[(adc.freq_mhz == 1150) & (adc.level_dbm.astype(str) == "-45")].adc_mean     # 19 readings

# VCO: frequency against tuning voltage, leaving out readings taken while the knob was moving
vco = read("pd_opamp_fpga_adc/raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/points.csv")
vco = vco[(vco.vt_before_v - vco.vt_after_v).abs() < 0.02]

# A real ship's radar, one full turn of raw I/Q at 50 MS/s: power in dBm at our antenna
iq, meta = load("radar_test/furuno_raw_iq_one_rotation_9nov_15m")
dbm = 10 * np.log10(np.abs(iq) ** 2 + 1e-20) + 27.8

# Every reply of the commercial racon in its best recording
replies = read("radar_test/racon/data/stats_20261109_215716_replies.csv")

# Oscilloscope records: int8 codes to volts (an offset is stored only where one was used)
z = np.load("vco_rise_time/data/20261010_155415/raw/hi3.00V_00.npz")
volts = z["drive_codes"] * z["drive_vdiv"] / 25 - z["drive_offset"]
```

Units are in the column names (`_mhz`, `_dbm`, `_mv`, `_us`). Raw I/Q is complex float32 in √mW: I² + Q² is the power in mW at the SM200B's input. Lines starting with `#` at the top of a CSV are notes.

## The file tree

```
Panthalassa-Clinic-Team/
├── TESTS_OF_MODULE_RACON.md      what we built and what each part did, in ten minutes
├── ALL_RESULTS.md                every result, lookup table and plot
├── DATA_INDEX.csv                every data file (this page explains it)
├── envelope_detector/data/       ADL5511: sweeps, pulses, ripple
├── comparator/data/              ADCMP604: sweeps, pulses, detector into comparator
├── keying_switch/data/           ADG901: on and off levels, control threshold
├── lo_buffer_test/               ZX60-14012L-S+: gain and compression
├── vco/  vco_rise_time/data/     CVCO55BE: tuning curve, step response
├── phase_detector_calibration/   ZX05-30W-S+ as phase detector, limiting amplifiers
│   ├── lut_per_setup/            one lookup table per setup, with an index
│   ├── pd_dither_14nov.csv       every reading of every long run; pd_runs.py says what each run was
│   ├── amp_*_18nov.csv           the limiting amplifiers alone
│   ├── arm_probe_*_18nov.csv     the reflections, arm by arm
│   └── furuno_detector_1nov_pll_on/   a real radar into the detector
├── pd_opamp_fpga_adc/            OPA2356 stage, Icepi Zero ADC and DAC
│   ├── lut_*.csv                 ADC code to frequency, DAC code to frequency
│   └── raw_data/<date>_<test>/   each with a README; points.csv is the table
├── radar_test/                   the ship's radar
│   ├── furuno_raw_iq_one_rotation_9nov_15m/   raw I/Q
│   ├── vna/                      limiter, mixer, pads and antenna on a network analyzer
│   └── racon/data/               the SeaBeacon 2: every reply
├── pluto_characterization/       the signal source: level, spectra, pulses
└── datasheets/                   PDFs of the parts
```

## What is not on GitHub

About 300 GB of raw I/Q and raw ADC samples are on Sorin's laptop and on a 4 TB drive. Everything on GitHub was made from them, so you need them only to go back to single samples. The last rows of `DATA_INDEX.csv` (`where` = `4 TB drive`) give the place on the drive, the size and the layout of each set:

```
4 TB drive/
├── START_HERE.md                 what is on the drive
├── SEARCH/search.py              searches the words inside every file
├── LIBRARY/index.html            browse and search every file; checksums in LIBRARY/checksums/
├── repo/                         this repository plus its raw data, at the same paths
└── racon_raw_recordings_9nov/    11 recordings, 296 GB (listed in radar_test/racon/MANIFEST.csv)
```

Nothing here is needed to design the board. If the drive is available to you, the row says where each set is on it. It is formatted for Linux (ext4): Windows and macOS can't read it on their own and may offer to format it, which would erase it. How to open it: [`documentation/how_to_read_the_4tb_drive.md`](documentation/how_to_read_the_4tb_drive.md).

## Keep it up to date

New data of a known kind: run `python tools/make_data_index.py`. A new kind: add one line to `RULES` in that script first; it stops and lists any file it does not know.
