# JACON racon: bench tests, data and engineering notes

Harvey Mudd College clinic project. This repository holds the bench measurements, the scripts that took and
analysed them, and the engineering notes website.

## Working in this repository

Several people take data on different computers, many with their own Claude. Before changing anything:

- **`CLAUDE.md`**: the team's rules (git, folders and names, raw data, the website, bench safety). Claude loads it
  automatically; other agents are pointed to it by `AGENTS.md`. Each part folder has its own `CLAUDE.md` with that part's
  safety limits, and a `README.md` (who, when, setup, which script made which file, where raw data lives).
- **`REPO-STATUS.md`**: open items, decisions, and the "In progress" list of who is changing what right now.
- `git pull --rebase` before you start and before you push; stage files by name; one commit per finished result.
- Raw data: `<part>/raw_data/<YYYYMMDD>_<test_name>/` with a README and checksums; the data itself stays off GitHub.
- Personal paths, serial ports and Python environments: `CLAUDE.local.md` (git-ignored).

## The website

- Source: `site/`. Built page served by GitHub Pages: `docs/index.html`, with exactly the images it uses in `docs/img/`.
- Address: https://panthalassa-racon.github.io/Panthalassa-Clinic-Team/ (the repository moved to the Panthalassa-RACON
  organization on 8 Dec 2026; the old `sorin-jayaweera.github.io` address no longer works).
- GitHub Pages: Settings, Pages, "Deploy from a branch", branch `main`, folder `/docs`.
- `docs/` is generated **by the site Action** (`.github/workflows/site.yml`) on every push to `main`: never edit or commit it by
  hand (the one exception is `docs/human_notes.html`).

### How the source is laid out

| Path | What it is |
|---|---|
| `site/build_site.py` | Builds the page: schematic, look-up tables, the list of tabs (`TABS`), and the output step |
| `site/content.py` | Shared helpers (`fig`, `table`, `item`, …) and the image rule below |
| `site/tabs/` | One module per tab or group of tabs (table below) |
| `site/parts/` | `style.css`, `app.js`, `plots.js`, `review.js`: look and page behaviour |
| `site/images/` | Photos, drawings and screenshots that have no other home in the repository |
| `site/images.json` | Older plots by their published name, pointing at the original file next to its data |
| `site/stars.json` | Shared starred plots for the All plots tab |

| Tab(s) | Module in `site/tabs/` | Text comes from |
|---|---|---|
| Part info, VCO, splitter, phase detector, gear, tests, errors | `content.py` (in `site/`) and `content_parts.py` | the module |
| Limiter, LNA, RX mixer, IF amp | `content_parts.py` | the module |
| LO buffer, image filter | `content_more.py` | the module |
| Phase detector cable work | `content_pd_cable.py` | the module, `phase_detector_calibration/pd_x_uncertainty_table.json` |
| Envelope detector, Comparator | `content_env.py`, with `content_comp_emmy.py` and `content_comp_sofia.py` | `comparator/COMPARATOR-TEST-*.md` (Markdown, rendered at build) |
| PCB notes (draft) | `content_pcb.py` | `PCB-DESIGN-NOTES.md` and each `<folder>/PCB-NOTES.md` |
| Pluto | `content_pluto.py`, `content_pluto_night.py`, `content_pluto_night2.py` | `pluto_characterization/summary.json`, `overnight_summary.json` |
| Radar | `content_radar.py`, `content_radar_tests.py` | `radar_test/` CSVs and `test_log.md` |
| Racon | `content_racon.py`, `setups_racon_view.py` | `radar_test/racon/data/` |
| More data sets (end of several tabs) | `content_data_index.py` | found by folder; plots not shown elsewhere |
| Code library, File locations | `content_code_index.py`, `content_files.py` | the repository itself |
| Gold hand-written notes | `human_notes.py` | `docs/human_notes.html` |

### Images: one rule

- In a module, show an image with `fig(path, caption)`.
  - `fig("comparator/data/my_plot.png", "...")`: a path from the repository root. **Preferred for plots**: the plot stays next to the data and script that made it.
  - `fig("photo.jpg", "...")`: a bare name means `site/images/photo.jpg` (or an older plot listed in `site/images.json`).
- Modules never copy images. The build copies exactly the images the page uses into `docs/img/` (emptied first) and **stops with a list if any is missing**.

### Build

```
python3 site/build_site.py                      # writes docs/ only; needs Python 3 with numpy
python3 site/build_site.py --backup ~/JACON     # also: one-file copy with every image inside, and FILE_LOCATIONS.html, in that folder
```

The build writes nothing outside `docs/` unless `--backup` names a folder (for example a Dropbox or USB folder on your own computer).
Run it locally only to preview: push the source change without `docs/`, and the site Action rebuilds and publishes the page
(a few minutes). Two tabs, File locations and Look-up tables, still need files from Sorin's computer; until those are committed
the Action carries them over unchanged under a flag (`CARRY_OVER` in `site/build_site.py`, REPO-STATUS D2).

With Claude Code: open this repository and ask for the change. The rule the site follows is on the page itself:
one tab per part, and each part has Specs, Expected behavior, Test plan and Results. Numbers and how they were
calculated, no filler. Every part tab follows `part_tab(title, subtitle, id, specs, expected, plan, results)` in `site/tabs/content_parts.py`.

## Review notes: marking text as validated or under question, and commenting

On the GitHub Pages site, press **Edit**, select some text, and choose Validated, Under question, Comment or Suggest a change.
GitHub opens a new issue with the quote filled in; submit it with your own GitHub account. The page then highlights that text
for everyone, and lists the note under the "Review notes" tab. A GitHub Action copies all notes into the `review/` folder
(`validated.md`, `under_question.md`, `comments.md`, `suggested_changes.md`, `resolved.md`) within about a minute.
Close the issue to withdraw or resolve a note.

Because the Action commits to `main`, run `git pull --rebase` before you push.

## Folders

| Folder | What is in it |
|---|---|
| `site/` | Website source (see "The website" above). |
| `phase_detector_calibration/` | VCO tuning curve, splitter and mixer (phase detector) calibration, step response, noise, drift, deconvolution. Data, scripts, plots. |
| `vco_rise_time/` | VCO step response with the Syscomp CGR-201 and the oscilloscope. Drivers `cgr201.py` and `sds.py`. Raw captures in `data/`. |
| `lo_buffer_test/` | LO buffer amp ZX60-14012L-S+: gain, compression, output with no input. |
| `envelope_detector/` | Envelope detector ADL5511 bench test: `ed_sweep.py` steps the Pluto and reads VENV on the CGR-201 scope, `plot_ed_sweep.py`, data in `data/`, part limits, procedure, results and wiring drawings. |
| `comparator/` | Comparator ADCMP604 bench tests (moved out of `envelope_detector/` on 1 Dec 2026; see its `README.md`). Emmy's tests (`COMPARATOR-TEST-RESULTS.md`, `COMPARATOR-TEST-PROCEDURE.md`, 2–9 Nov; plots in `plots_cmp/`) Sofia's Test C (`COMPARATOR-TEST-C-SOFIA.md`, 30 Nov, envelope detector → comparator; scripts in `test_c_30nov/`) and Test B (`COMPARATOR-TEST-B-SOFIA.md`, 18–24 Nov; `cmp_sweep.py` steps IN+ with a CGR-201 through `cgr_guard.py` and reads the Siglent). Data in `data/`, photos in `photos_cmp_sofia/`. CGR-201 driver and guard in `instruments/`. |
| `instruments/` | Shared instrument drivers and safety guards: CGR-201 driver `cgr201_termios.py`, `cgr_guard.py` (the only way to set a CGR-201 level) and its calibration `cgr_dc_cal.json`, WB-SG1 `wbsg1.py`. |
| `keying_switch/` | ADG901 keying switch: test plan (16 Nov 2026), not run yet. |
| `antenna/` | Horn and R120 Vivaldi antenna tests on the HP 8720ES (procedure, 8 Dec 2026, not run yet) and a draft design note on the JACON antenna options. See its `README.md`. |
| `pluto_characterization/` | ADALM-Pluto TX output measured straight into the spectrum analyzer: level against attenuation setting, frequency, tone scale; spectra; drift. `pluto_tx_calibration.csv` is the setting-to-dBm table. |
| `sdr/` | `pluto_cw.py`: Pluto tone control with a hard power limit. `pluto_safe_tx.grc`: GNU Radio flowgraph with the same limit. |
| `signal_hound/` | Python wrapper for the Signal Hound SM200B. |
| `documentation/` | Block diagrams, component power ratings, datasheet excerpts; the drawing `racon_draft_design01b_drawing.pdf`; early reports in `reports/`; unused early site pieces in `old_site_parts/`. |
| `PCB-DESIGN-NOTES.md` | Draft, to review: what the bench taught us for the PCB, block by block (details in each folder's `PCB-NOTES.md`). |
| `measurements/` | Earlier hand measurements of the VCO. |
| `simulations/` | LTspice and GNU Radio simulations. |
| `animations/` | Racon Morse animation. |
| `adf5355/` | ADF5355 synthesizer box (bought 2021): register calculator, probing scripts, Spike screenshots. See its `README.md`. |
| `cad/` | Foam enclosure: SolidWorks part, drawings, cut plan and the script that makes them. |
| `presentations/` | Colloquium presentation (29 Sep 2026). |
| `CLAUDE.md`, `AGENTS.md`, `REPO-STATUS.md` | Rules for everyone working here, and the shared status list (see "Working in this repository"). |
| `datasheets/` | Datasheet PDFs for the parts. `build_site.py` copies them to `docs/datasheets/` so the website can link to them. |
| `review/` | Review notes copied from the GitHub issues. Generated; do not edit by hand. |
| `tools/` | `build_review.py`, which builds `review/` from the issues. |
| `docs/` | Built website for GitHub Pages, written by the site Action. Do not edit or commit by hand (except `docs/human_notes.html`). |
| `data/` | Early hand-recorded tests (Sept–Oct) and `plotPhaseDetectorTest.m`. |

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
