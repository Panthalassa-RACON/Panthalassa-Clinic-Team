# Tidy-up, round 1: instructions for Sorin's Claude

Written 9 Dec 2026 (Sofia, with Claude). Delete this file when the last round is done.

**Sorin: paste this into Claude Code,** opened in an up-to-date clone of the repository:

> Read `CLAUDE.md`, then do everything in `design/tidy_up_round_1_sorin.md`. First ask me all the questions under "Ask Sorin first" in one
> message. Then do the tasks in order, one commit per task, and push after each one once its checks pass. Never guess an answer: write
> "not known". At the end, fill in the Report and tell me what is left for me to do.

(That message is also your OK for Claude to commit and push this work, which `CLAUDE.md` asks for.)

**Goal:** a person or an agent who has never seen this repository can open a folder and know what it holds, which result is
current, and which data to trust. Good enough, not perfect. The immediate reader is the agent that will design the PCB.

**You need only a fresh clone** (about 2.3 GB) and Python 3 with `numpy`. Nothing here needs the bench or the raw data; tasks 2 and 7 need
answers or files from Sorin. The plot scripts also need `matplotlib`. The repository moved on 8 Dec:
`git clone https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team.git`. In an old clone with uncommitted work, don't pull yet: see step 2 below.

## Ask Sorin first

1. Is any bench run still writing into the repository? Is there uncommitted work on the clinic computer or the backup drive (S2)?
2. How was the ADF5355 box retuned to 8.3 GHz, can it be done again, and does it keep the setting after a power cycle? (task 2)
3. Which cable, pads and amplifiers are the current choice for the phase detector, and which CSV should a PCB designer use? (task 1)
4. Where are the raw recordings and the newer `lut_p162x4_mixer.csv` now: which computer or drive? (tasks 1, 3, 7)
5. May the 10 empty `*err*.txt` files in `pluto_characterization/` be deleted? (task 8)
6. Are the headers of the new `limiter/`, `amplifiers/`, `mixers/` and `splitters/` READMEs right (who, when, where the data is)? (task 8)

**How the rounds work:** you do the tasks below → Sofia's Claude reviews them and fixes what is left → a short round 2 only if
something still needs Sorin. Ask Sorin whenever an answer is not in the files; **write "not known" rather than a guess.**

## Before you start

1. Read `CLAUDE.md` (the rules) and `design/part_writeup_guide.md` (what a good write-up contains).
2. Uncommitted files for these folders (S2 in `REPO-STATUS.md`): if they can be recovered, commit them **before** moving anything.
3. Add your line under "In progress" in `REPO-STATUS.md`.
4. Build the site once and save the image list, to compare later:
   `python site/build_site.py`, then list `docs/img/` into a file outside the repository. (516 images on 9 Dec.)
   Do not commit `docs/`.

## Tasks, most useful first

Do one task per commit. If time is short, tasks 1 to 3 matter most.

### 1. `phase_detector_calibration/README.md` (no README, 264 loose files)

**Do not move the loose files in this round.** About 80 scripts read their data by relative path and import each other, so an index
gives most of the benefit at little risk. Moving them (D4) can wait for a quiet day, or be dropped.

Write, in this order, at most about 150 lines:

1. **What this folder is**, and the parts it covers (phase detector ZX05-30W-S+, splitter ZFRSC-42-S+, IF amplifiers, some VCO).
2. **The current answer**, in a few lines: which cable, pads and amplifiers; which curve and file to use; over which frequencies one
   voltage means one frequency; the frequency error. Start from `PD_STATUS` and `PD_KEY` in `site/tabs/content_pd_cable.py`.
   Name the one or two CSV files a PCB designer should use.
3. **Index by topic**, one table: topic, dates, setup in a few words, script that took the data, data files, plots, and **use it?**
   (current / superseded by … / do not use, because …). File patterns such as `pd_hd_*.csv` are fine. Suggested topics: first
   tests (Sept), VCO as source (10 Oct), noise and drift, step response, Pluto as source (1 Nov), three and four amplifiers (`p162x4_*`),
   Furuno as source (1 Nov), cable comparison (13 to 15 Nov), high-density runs (`pd_runs.py`), amplifier chain (18 Nov), analysis (19 Nov).
4. **What failed and why** (PLL off, amplifiers off, open stub, PC crashes), one line each. This is useful: keep it.
5. **Raw data:** where `amp_chain/` and the rest live (computer and folder, or drive).

### 2. `adf5355/README.md` (says the box cannot be retuned)

The README ends on 26 Oct with the box stuck at 8.000 GHz. `site/tabs/content_more.py` (line 31) and `radar_test/test_log.md` show
it at 8.29995 GHz on 31 Oct. With Sorin's answers, write at the top:

- How was it retuned to 8.3 GHz, and can it be done again? Does it keep the setting after a power cycle?
- Level on Out B: about −8 dBm at 8.0 GHz (26 Oct) and about −16 dBm at 8.3 GHz (31 Oct, estimated). Was anything else changed?
- What this means for the PCB: the mixers need +7 to +10 dBm of LO, and your 31 Oct reading gives about −6 dBm at each (S19 in `REPO-STATUS.md`).

Keep the failed USB attempts below as they are.

### 3. `radar_test/README.md` (no README, 1.46 GB)

- What each subfolder and loose file is. `test_log.md` already lists the tests, so link to it and don't repeat it.
- **Numbers the PCB needs,** each with its file: pulse length, peak level at the antenna connector and at what distance, pulse rate,
  frequency and how much it varies, rise time. Say which were measured and which were worked out.
- That `furuno_raw_iq_one_rotation_9nov_15m/` (1 GB) is kept on purpose, and where the other raw recordings are.

### 4. Dissolve `data/` and `measurements/`

This was tried in a scratch copy on 9 Dec: the site built and kept all 516 images. Use `git mv`.

| From | To |
|---|---|
| `measurements/vco/*` | `vco/` (new folder) |
| `data/VCO tests - absolute accuracy 10_4_2026.csv` | `vco/vco_hand_readings_20261004.csv` |
| `data/VCO_tests_absolute_accuracy_10_4_2026.png` | `vco/vco_hand_readings_20261004.png` |
| `data/Phase Detector Test  9_16_26.csv` (two spaces) | `phase_detector_calibration/first_test_16sep/pd_hand_readings_20260916.csv` |
| `data/Phase_Detector_Test_9_16_26.png` | `phase_detector_calibration/first_test_16sep/pd_hand_readings_20260916.png` |
| `data/plotPhaseDetectorTest.m` | `phase_detector_calibration/first_test_16sep/` |
| `data/furuno_characterization/` | `radar_test/furuno_characterization/` |

Then update every place that names the old paths:

- Scripts: `phase_detector_calibration/plot_data_gaps.py` (6 places), `plot_lut_mixer.py` (1), `radar_test/plot_spike_exports.py` (2),
  and the CSV name inside `plotPhaseDetectorTest.m`.
- Site: `site/images.json` (4 paths), `site/tabs/content_radar.py`, `content_radar_tests.py`, `content_files.py` (lines 63 and 86), and
  `content_data_index.py`: the **folder and the file patterns** of `dx-vco-acc`, `dx-vco-hand` and `dx-pd-first`.
- Text: `README.md` (the rows for `data/` and `measurements/`), `design/cross_block_pcb_rules.md` (the VCO row).

⚠️ **Trap:** `content_data_index.py` finds files by pattern, and a pattern that matches nothing is skipped **without an error**. In the trial
one plot vanished from the page this way. Compare the image lists (see "Before you push").

### 5. One place to start for the VCO

Write `vco/README.md`: the current tuning curve and which CSV to use, output power, step response, and links to the VCO data that stays
elsewhere (`vco_rise_time/`, `pd_opamp_fpga_adc/`, `phase_detector_calibration/`). Our data needs 4.8 to 7.8 V for 1.0 to 1.2 GHz, the
drawing says 6 to 9.5 V: point that out. Write a short `vco_rise_time/README.md` too.

**Leave `vco_rise_time/` where it is:** scripts in three other folders import `cgr201.py` and `sds.py` from it.

### 6. Names and duplicates

- Rename the `GOOD_`, `BAD_` and `COMPARISON_` files (S3) by what they hold; say what is wrong with bad data in the name, for example
  `furuno_detector_1nov_PLL-OFF_do-not-use/`. In `site/images.json` change only the **path on the right**; the name on the left is the image's
  address on the page and stays. Other users: `plot_vco_lut.py`, `content_data_index.py` (`BAD_amps_off*`), `content_files.py` line 46.
  ⚠️ `GOOD_vco_frequency_vs_voltage.png` can't simply lose its prefix: `vco_frequency_vs_voltage.png` already exists next to it.
- Same file twice (S5). Keep the first, remove the second, point every user at the first:
  - `radar_test/raw_20261025_164428.npz` = `radar_test/limiter_in_13ft_raw_20261025_164428.npz` (say in the README that the limiter was in)
  - `radar_test/plots/spectra_swept.png` = `radar_test/spectra_20261025_130335/spectra.png`
  - `phase_detector_calibration_run1_0p05V_steps.csv` = `phase_detector_calibration.csv` (`plot_calibration.py` reads the second)
  - `phase_detector_calibration/noise/noise_summary.png` = `noise_cleanDC/noise_summary.png`: one figure that compares both runs, saved twice by
    `plot_data_gaps.py` (line 40). Save it once, in `noise/`.
- Five plot scripts still write to the old `phase_detector_calibration/site/` (S1): `make_plots.py`, `plot_component_notes.py`,
  `plot_step_labeled.py`, `plot_mapping_and_settle.py`, `plot_vco_lut.py`. Drop that output path.

### 7. Two frozen tabs on the website

Items 1 and 2 under "🚩 For Sorin" in `REPO-STATUS.md`: commit the newer `lut_p162x4_mixer.csv`, and replace the disk scan of the File
locations tab. Do this only if the files can be recovered; otherwise say so there.

### 8. Short READMEs for the folders that have none, and two status updates

- `lo_buffer_test/`, `pluto_characterization/`, `sdr/`, `signal_hound/`: 10 to 20 lines each, the minimum in `CLAUDE.md` (what it is, who and when,
  which script made which file, where raw data is). **Add the README only; change nothing else in those folders,** except the
  empty `*err*.txt` files if Sorin agrees.
- `pluto_characterization/` has 82 loose files: name them by pattern, and say which file is the one to use (`pluto_tx_calibration.csv`).
- `lo_buffer_test/`: give the result too (gain, compression); today it is only on the website.
- `pd_opamp_fpga_adc/README.md`: its Status is from 3 Dec, before the 4 to 6 Dec tests. Write the current one on top, and say where raw data is.
- `limiter/`, `amplifiers/`, `mixers/`, `splitters/`: correct the header of each README if Sorin says it is wrong. The text below the line is a
  copy of the website; leave it.

## Do not

- Commit `docs/` (the site builds itself) or touch `docs/human_notes.html`.
- Change Pluto or CGR-201 limits, or any script or data in `instruments/`, `sdr/` or `pluto_characterization/`.
- Rewrite history, force-push, or use `git add -A`.
- Change measured values, or edit someone's text. Add a note next to it instead.
- Write `PCB-NOTES.md` files: Sofia's Claude drafts those from your READMEs, and Sorin reviews them.

## Before you push

1. `python tools/check_tidy.py phase_detector_calibration vco vco_rise_time measurements data radar_test adf5355 lo_buffer_test sdr signal_hound pluto_characterization pd_opamp_fpga_adc`
   prints `Tidy.` (50 things to fix on 9 Dec; 10 of them are the empty files). It checks names, duplicates and that every loose file is covered by the README; **it cannot
   check that the text is right.**
2. Build the site again and compare the image list. Only names you changed on purpose may differ.
3. Rerun each plot script you edited, and check that the plot still looks the same.
4. `git pull --rebase`, push, and check that the site Action is green.
5. Update S1, S3, S5, S7, S9, S16 and S17 in `REPO-STATUS.md`. Remove your "In progress" line and add a short report below.

## Report (fill in)

- Done:
- Not done, and why:
- Questions Sorin could not answer:
- Anything in the data that looked wrong:

## Round log

| Round | Who | Date | Result |
|---|---|---|---|
| 1 | Sorin's Claude | | |
| 1 review | Sofia's Claude | | |
