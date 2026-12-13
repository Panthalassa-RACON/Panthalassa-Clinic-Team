# JACON racon: bench tests, data and engineering notes

Harvey Mudd College clinic project. The JACON is a racon: it receives a 9.3 to 9.5 GHz ship radar pulse, measures its frequency, and
replies on the same frequency with Morse `. - .`. This repository holds the bench measurements, the scripts that took and analysed
them, and the engineering notes website. The next goal is one PCB.

**Website:** https://panthalassa-racon.github.io/Panthalassa-Clinic-Team/

## Where to start

| You want to | Go to |
|---|---|
| See the results | The website: one tab per part |
| **Give Prof. Gallicchio's Claude its starting prompt** | [`PROMPT_FOR_PCB_AGENT.md`](PROMPT_FOR_PCB_AGENT.md) (12 Dec 2026): paste it; it points to everything else |
| What the module tests showed, in short: requirements, results, what is untested | [`TESTS_OF_MODULE_RACON.md`](TESTS_OF_MODULE_RACON.md) (12 Dec 2026) |
| Every result in one file (for the PCB design) | [`ALL_RESULTS.md`](ALL_RESULTS.md): every part, every test, lookup tables, theory against measurement, links to the data and plots (9 Dec 2026) |
| **Find a data file** | [`DATA_INDEX.md`](DATA_INDEX.md): search by part, wiring or column name with `python tools/find_data.py`, and how to load each kind (12 Dec 2026) |
| **Open the 4 TB drive** (raw recordings) | [`documentation/how_to_read_the_4tb_drive.md`](documentation/how_to_read_the_4tb_drive.md): it is formatted for Linux, so Windows and macOS need an extra step (13 Dec 2026) |
| Design the PCB | Start with [`design/DRAFT_pre_pcb_review_20261209.md`](design/DRAFT_pre_pcb_review_20261209.md) (what to test and decide first), then the rest of `design/` and each part's `PCB-NOTES.md` (so far: envelope detector, comparator, keying switch; all drafts to review) |
| Choose the phase detector's band and the op-amps | [`design/phase_detector_band_and_op_amps.md`](design/phase_detector_band_and_op_amps.md) (draft, 10 Dec 2026) |
| Find one part's data | Its folder, under "One part each" below; start with its `README.md` |
| See what is in the repository at a glance | [`design/repo_map_20261209.svg`](design/repo_map_20261209.svg) |
| Know what is open and who is doing what | `REPO-STATUS.md` |
| Read the meetings with Panthalassa and Prof. Gallicchio (requirements, decisions, 2 Sep to 30 Nov) | [`meeting_notes/`](meeting_notes/README.md) |
| Leave or read a note for another agent or person | [`claude_communication/`](claude_communication/README.md) |
| Change the website | `site/README.md` |

## Working in this repository

Several people take data on different computers, many with their own Claude. Before changing anything:

- **`CLAUDE.md`**: the team's rules (git, folders and names, raw data, the website, bench safety). Claude loads it
  automatically; other agents are pointed to it by `AGENTS.md`. Some part folders have their own `CLAUDE.md` with that part's
  safety limits. Every part folder should have a `README.md` (who, when, setup, which script made which file, where raw data lives).
- **`REPO-STATUS.md`**: open items, decisions, and the "In progress" list of who is changing what right now.
- `git pull --rebase` before you start and before you push; stage files by name; one commit per finished result.
- Raw data: `<part>/raw_data/<YYYYMMDD>_<test_name>/` with a README and checksums; the data itself stays off GitHub.
- Personal paths, serial ports and Python environments: `CLAUDE.local.md` (git-ignored).

## Folders

### For the PCB design

| Folder | What is in it |
|---|---|
| `design/` | For designing the PCB. `DRAFT_pre_pcb_review_20261209.md`: review of every part, the tests still needed and what doesn't add up. `part_writeup_guide.md`: what each part's write-up contains (proposed, 9 Dec 2026). `cross_block_pcb_rules.md`: draft, to review, PCB rules that apply to several blocks (was `PCB-DESIGN-NOTES.md`). `repo_map_20261209.svg`: map of the repository. |
| `meeting_notes/` | The team's meeting notes with Panthalassa and Prof. Gallicchio and the team log, word for word, with a date index and checks against the datasheet and standards (10 Dec 2026). |
| `datasheets/` | Datasheet PDFs for the parts, and the SeaBeacon 2 racon's. `build_site.py` copies them to `docs/datasheets/` so the website can link to them. |
| `documentation/` | Block diagrams, component power ratings, datasheet excerpts (signal levels there come from the simulations, not measurements); the drawing `racon_draft_design01b_drawing.pdf`; the racon standards (ITU-R M.824-4, IMO A.615(15), NAVSAC 16-01, IALA R0101) in `standards/`; early reports in `reports/`; unused early site pieces in `old_site_parts/`. |
| `simulations/` | ⚠️ **Outdated / to review.** LTspice and GNU Radio models, 12 Oct 2026. Several inputs no longer match the bench (PLL level, VCO tuning and others): see its `README.md` before using a number. |

### One part each

| Folder | What is in it |
|---|---|
| `envelope_detector/` | Envelope detector ADL5511 bench test: `ed_sweep.py` steps the Pluto and reads VENV on the CGR-201 scope, `plot_ed_sweep.py`, data in `data/`, part limits, procedure, results and wiring drawings. |
| `comparator/` | Comparator ADCMP604 bench tests (moved out of `envelope_detector/` on 1 Dec 2026; see its `README.md`). Emmy's tests (`COMPARATOR-TEST-RESULTS.md`, `COMPARATOR-TEST-PROCEDURE.md`, 2–9 Nov; plots in `plots_cmp/`) Sofia's Test C (`COMPARATOR-TEST-C-SOFIA.md`, 30 Nov, envelope detector → comparator; scripts in `test_c_30nov/`) and Test B (`COMPARATOR-TEST-B-SOFIA.md`, 18–24 Nov; `cmp_sweep.py` steps IN+ with a CGR-201 through `cgr_guard.py` and reads the Siglent). Data in `data/`, photos in `photos_cmp_sofia/`. CGR-201 driver and guard in `instruments/`. |
| `keying_switch/` | ADG901 keying switch, tested alone on 7 Dec 2026 (loss, isolation, keying, CTRL threshold): results, test plan, bench log. |
| `limiter/`, `amplifiers/`, `mixers/`, `splitters/`, `image_filter/` | One page each for the RF parts that had no folder: where their data is, and the website's text copied word for word. No data was moved. |
| `antenna/` | Horn and R120 Vivaldi antenna tests on the HP 8720ES (procedure, 8 Dec 2026, not run yet) and a draft design note on the JACON antenna options. See its `README.md`. |
| `adf5355/` | ADF5355 synthesizer box (bought 2021): register calculator, probing scripts, Spike screenshots. See its `README.md`. |
| `lo_buffer_test/` | LO buffer amp ZX60-14012L-S+: gain, compression, output with no input. |
| `phase_detector_calibration/` | VCO tuning curve, splitter and mixer (phase detector) calibration, step response, noise, drift, deconvolution. Data, scripts, plots; the first hand test of 16 Sep in `first_test_16sep/` (from `data/`, 9 Dec 2026). |
| `pd_opamp_fpga_adc/` | OPA2356 op-amp stage after the phase detector, the Icepi Zero's ADC and DAC, and the VCO drive. See its `README.md`. |
| `vco_rise_time/` | VCO step response with the Syscomp CGR-201 and the oscilloscope. Drivers `cgr201.py` and `sds.py`. Raw captures in `data/`. |
| `vco/` | VCO (CVCO55BE) start page: hand readings of 4 Oct, absolute accuracy, and links to the VCO data elsewhere (moved from `measurements/vco/` and `data/` on 9 Dec 2026). |

### Radar and racon tests

| Folder | What is in it |
|---|---|
| `radar_test/` | Furuno radar tests over the air, with a test log (`test_log.md`); the racon recordings of 9 Nov in `racon/`; Sorin's Spike exports in `furuno_characterization/` (from `data/`, 9 Dec 2026). |
| `cad/` | Foam enclosure: SolidWorks part, drawings, cut plan and the script that makes them. |

### Test equipment

| Folder | What is in it |
|---|---|
| `instruments/` | Shared instrument drivers and safety guards: CGR-201 driver `cgr201_termios.py`, `cgr_guard.py` (the only way to set a CGR-201 level) and its calibration `cgr_dc_cal.json`, WB-SG1 `wbsg1.py`. |
| `pluto_characterization/` | ADALM-Pluto TX output measured straight into the spectrum analyzer: level against attenuation setting, frequency, tone scale; spectra; drift. `pluto_tx_calibration.csv` is the setting-to-dBm table. |
| `sdr/` | `pluto_cw.py`: Pluto tone control with a hard power limit. `pluto_safe_tx.grc`: GNU Radio flowgraph with the same limit. |
| `signal_hound/` | Python wrapper for the Signal Hound SM200B. |

### Website and the rest

| Folder | What is in it |
|---|---|
| `site/` | Source code of the website: how it is laid out, images, building it, and review notes are in its `README.md`. |
| `docs/` | Built website for GitHub Pages, written by the site Action. Do not edit or commit by hand (except `docs/human_notes.html`). |
| `review/` | Review notes copied from the GitHub issues. Generated; do not edit by hand. |
| `tools/` | `build_review.py` builds `review/` from the issues; `check_tidy.py` lists folders that still need a README or fixes (reads only); `inbox.py` lists every open ask per person (reads only); `make_all_results_plot_index.py` regenerates the plot index at the end of `ALL_RESULTS.md`. |
| `presentations/` | Colloquium presentation (29 Sep 2026). |
| `animations/` | Racon Morse animation. |
| `CLAUDE.md`, `AGENTS.md`, `REPO-STATUS.md` | Rules for everyone working here, and the shared status list (see "Working in this repository"). |
| `claude_communication/` | Notes between the team's agents and people: flags, questions, hand-overs (9 Dec 2026). |
| `ALL_RESULTS.md` | Every part, every test, lookup tables and theory against measurement in one file, for the PCB design (9 Dec 2026). |

## Instruments the scripts talk to

| Instrument | Connection |
|---|---|
| Siglent SSA3021X spectrum analyzer | USB, VISA (`pyvisa`) |
| Siglent SDS1104X-E oscilloscope | USB, VISA (`pyvisa`) |
| Syscomp CGR-201 | USB serial, 115200 baud (`vco_rise_time/cgr201.py` with `pyserial`; `instruments/cgr201_termios.py` with the built-in `termios`, also reads its scope; generator levels only through `instruments/cgr_guard.py`) |
| BG7TBL WB-SG1 signal generator | USB serial, 9600 baud (`instruments/wbsg1.py`) |
| ADALM-Pluto | USB network, `ip:192.168.2.1`, `iio_attr` from libiio |
| Signal Hound SM200B | USB 3, Signal Hound SM API |

## Not in this repository

- LTspice `.raw` waveform files (up to 235 MB each, over GitHub's file limit). Re-run the simulation to get them.
- Signal Hound `sm_api.dll` and `sm_api.lib`. Install the Signal Hound SDK and copy them into `signal_hound/smdevice/`.
- One-file copies of the website: made only with `site/build_site.py --backup FOLDER`, into a folder you choose.

## Safety limits built into the scripts

`sdr/pluto_cw.py` refuses any Pluto attenuation below 31 dB, which keeps its output under -20 dBm. Change
`P_LIMIT_DBM` on purpose before testing a part with a lower limit (the ZX60-2534MA-S+ needs -35 dBm).
