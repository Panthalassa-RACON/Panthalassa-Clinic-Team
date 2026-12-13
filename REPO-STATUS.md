# Repository status: open items, decisions, work in progress

The one shared list for the whole repository (was `REPO-AUDIT-2026-12-01.md`, renamed 3 Dec 2026). Every person and every
agent adds to this file instead of keeping a separate list: one line per finding, with a status and, when someone takes
it, a name. The rules that follow from these decisions are in `CLAUDE.md`.

**Status key:** ✅ done · ⏸️ left as is on purpose · 🚩 flagged, needs a decision · 🔜 agreed, not done yet · ℹ️ note only

Finished items, including the 1 Dec 2026 audit (A1 to C5), are in `documentation/repo_audit_20261201.md`.

## 🚩 For Sorin (9 Dec 2026): the site now builds itself; two tabs need your data

The repository moved to the **Panthalassa-RACON** organization (8 Dec). New address of the page:
https://panthalassa-racon.github.io/Panthalassa-Clinic-Team/ (the old `sorin-jayaweera.github.io` one gives 404). Run
`git remote set-url origin https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team.git` on your computer.

Since 9 Dec a **GitHub Action builds the site on every push** (D2). **Please stop committing `docs/`**: push the `site/` or data
change only; build locally just to preview. The Action builds from the repository alone, so anything only on your computer
does not reach the page. Two tabs still depend on it and are frozen as they were on 6 Dec, with a flag on the page:

1. **Look-up tables:** commit `phase_detector_calibration/lut_p162x4_mixer.csv` (your newer copy; part of S2), then delete the
   `"tab-lut"` line from `CARRY_OVER` in `site/build_site.py` and push. Check the 900 to 1200 MHz table on the page.
   ✅ 9 Dec (Sorin's Claude, tidy task 7): CSV committed in e7ed883; line deleted. The tab built fresh is identical to the frozen copy.
2. **File locations:** it reads your disks (`C:\racon_raw`, the backup drive, the Dropbox folder). Make it read a committed
   inventory file instead (for example `data/file_inventory.csv`: path, size, date, where the copy lives), written by a script
   you run on your computer, then delete the `"tab-files"` line from `CARRY_OVER` and push.
   ✅ 9 Dec (Sorin's Claude, tidy task 7): the tab reads `site/file_inventory.csv` (path, files, bytes, first and last date, scan date;
   `data/` no longer exists). Rescan on the clinic computer with `python site/build_site.py --inventory` and commit the CSV. Line deleted.
3. **Code library:** the `backup/` scripts (`descriptions.py`, `organize_backup.py`, …) are no longer listed because they are
   not in the repository. Commit them if they should be on the page.
   ✅ 9 Dec (Sorin's Claude): committed in 028978f with `backup/README.md` (Sorin: "Commit all of them").
4. While S2 is open, your uncommitted files and the raw data on your computer and backup drive are the only copies. After
   graduation they must live somewhere the Prof owns (see the discussion of raw-data storage with the move to the organization).
5. **Tidy-up before the PCB work:** please have your Claude do `design/tidy_up_round_1_sorin.md`. Sofia's Claude then reviews it and fixes what is
   left. Progress check: `python tools/check_tidy.py` (reads only).

## In progress

Add a line before changing a shared area (a folder used by others, a `site/tabs/` module, `instruments/`), and remove it when
done: who, what, date.

- Sofia's Claude and Sorin's Claude, `PCB_PROMPT.md` (new, top level), 12 Dec 2026 to Monday 14 Dec: both edit it; pull before every
  edit and push small commits. Sections 4.1 and Sorin's parts: Sorin's Claude; the rest: Sofia's Claude.
- Sorin (clinic Windows computer, with Claude), `pd_opamp_fpga_adc/`, 4 Dec 2026: OPA2356 stage bench test. Site: new
  `site/tabs/content_pd_opamp.py`, and `site/tabs/content_parts.py` (Phase detector tab) and `content_pd_cable.py` (its status section).
  Also a new top-level **Icepi Zero** tab (Sorin, 4 Dec): new `site/tabs/content_icepi.py`, and two lines in `site/build_site.py`
  (`TABS` and `panels`). New FPGA design of ours, `pd_opamp_fpga_adc/fpga/dac_dc.sv`; Jason Gallicchio's repository is only read.
  **Exception to the CGR-201 rule, decided by Sorin on 4 Dec (Sofia to be told):** for this stage only, the CGR-201 drives
  the stage input directly at −0.35 to +0.40 V, because the phase detector output it stands in for swings −62 to +120 mV
  (pad10hfp2, 1130–1330 MHz). Levels go through `pd_opamp_fpga_adc/cgr201_dc_windows.py` (DC only, per-unit calibration,
  checked before every send). `instruments/cgr_guard.py` and its 0.10–3.00 V limits are unchanged for everyone else.
- Emmy (with Claude), new folder `antenna/`, 8 Dec 2026: test procedure for the unmarked horn and the R120 Vivaldi
  on the HP 8720ES (gain, match, pattern, isolation). Not run yet. `radar_test/racon/` gains not touched.

## Open items

| # | Item | Status, who |
|---|---|---|
| S1 | `make_plots.py` and four plot scripts still write to the old `phase_detector_calibration/site/` | ✅ 9 Dec (Sorin's Claude, tidy-up round 1, task 6): none of the five writes there now; `make_plots.py` only redraws (its copy, old build and `--push` are gone). Still writing there: `pluto_characterization/analyze_*.py` and `lo_buffer_test/plot_lo_buffer.py` (task 8 said README only in those folders). The 373 MB folder itself is still on the clinic computer: delete it when Sorin agrees |
| S2 | Clinic computer: 13 changed tracked files and about 30 untracked files not committed; loose files at its root (`backup/`, `backup_to_usb.ps1`, `FILE_LOCATIONS.html`, `racon_raw_md5*`) | ✅ 9 Dec (Sorin's Claude; `3bde215`, `e7ed883`, `028978f`): all committed. Checked 12 Dec: no changed tracked file is left. Still untracked on purpose: run flags (`*_DONE`, `STOP_PD_RUN`), a log, `arm_probe_*/` (raw), and the old `site/` folder (S1) |
| S3 | 12 tracked files named `GOOD_`, `BAD_`, `COMPARISON_` | ✅ 9 Dec (Sorin's Claude, tidy-up round 1, task 6, 7fd42e6): renamed by what they hold; bad data says what is wrong (`..._AMPS-OFF_do-not-use.csv`, `furuno_detector_1nov_PLL-OFF_do-not-use/`) |
| S5 | Same file twice: `radar_test/raw_20261025_164428.npz` = `limiter_in_13ft_raw_20261025_164428.npz`; `noise/noise_summary.png` = `noise_cleanDC/noise_summary.png` (shown twice on the page); `radar_spectra_swept.png` = `spectra.png`; `phase_detector_calibration.csv` = `phase_detector_calibration_run1_0p05V_steps.csv` | ✅ 9 Dec (Sorin's Claude, tidy-up round 1, task 6): the first of each pair kept, the second removed, every user pointed at the first; `plot_data_gaps.py` saves the noise figure once |
| S6 | Wrong photos: `documentation/photos/ZX60-P103LNplus.jpeg` = `ZX60-P162LNplus.jpeg`; `ZX05-14LH-Splus.jpeg` = `ZX05-30W-Splus.jpeg` (one of each pair shows the wrong part) | 🔜 retake or find the right photos |
| S7 | 11 empty tracked files (mostly `pluto_characterization/overnight_err*.txt`); 5 paths with spaces | ✅ 9 Dec (Sorin's Claude, tidy-up round 1, task 8): the ten empty `pluto_characterization/*err*.txt` deleted with Sorin's OK; the `data/` names with spaces are gone (task 4). Left: `presentations/20260929 Colloquium presentation - JACON.pptx` (space) |
| S8 | 58 scripts change `sys.path` to import from other folders | ✅ comparator and envelope detector now import only from `instruments/`; 🔜 the rest, folder by folder |
| S9 | Folders without a README: `data/`, `lo_buffer_test/`, `measurements/`, `phase_detector_calibration/`, `pluto_characterization/`, `radar_test/`, `sdr/`, `signal_hound/`, `vco_rise_time/` | ✅ 9 Dec (Sorin's Claude, tidy-up round 1): every one has a README now; `data/` and `measurements/` dissolved into `vco/`, `phase_detector_calibration/first_test_16sep/` and `radar_test/furuno_characterization/` (task 4) |
| S10 | Site text in Python strings instead of Markdown next to the data (A6, C5) | 🔜 tab by tab, each with a before/after page comparison |
| S11 | Datasheets missing for parts on the JACON drawing or used on the bench | ✅ 21 PDFs added 9 Dec; 🔜 ADA4622-1 Rev. G, the ADF5355 box and both antennas: `datasheets/README.md` |
| S13 | PCB notes: envelope detector, comparator and keying switch are written (Sofia's Claude, 9 Dec); the other parts have none | 🚩 drafts, to review: Sofia and Emmy |
| S14 | What a part's write-up contains: `design/part_writeup_guide.md` | 🚩 proposed, to review: Sorin and Emmy |
| S15 | Simulations (`simulations/`) are from 12 Oct, before most bench tests | 🚩 outdated, to review; not rerun |
| S16 | `limiter/`, `amplifiers/`, `mixers/`, `splitters/`, `image_filter/` (9 Dec): READMEs with the website's text copied word for word. No data moved, no result changed | ✅ 9 Dec: Sorin says the headers are fine; no change |
| S17 | Two READMEs are behind the bench: `adf5355/` says the PLL box can't be retuned, but the site shows 8.3 GHz on 31 Oct; `pd_opamp_fpga_adc/` has its status from 3 Dec, before the 4 to 6 Dec tests | ✅ 9 Dec (Sorin's Claude, tidy-up round 1, tasks 2 and 8): `adf5355/` says how it was retuned (front-panel buttons) and what is not known; `pd_opamp_fpga_adc/` has a 9 Dec status on top |
| S18 | Review of every part before the PCB: `design/DRAFT_pre_pcb_review_20261209.md` (Sofia's Claude, 9 Dec). Lists 9 decisions, tests per part, chains to test first | 🚩 draft, to review: Sofia, Sorin, Emmy; the decisions also need the Prof |
| S19 | LO too weak: about −6 dBm at each 9 GHz mixer (31 Oct reading, pads added back); they need +7 to +10 dBm. Details: `design/cross_block_pcb_rules.md` | 🚩 needs a bench test of the LO chain and probably a second amplifier; no owner yet |
| S20 | The weakest radar (−50 dBm) raises the detector by only about 17–22 mV, against a 20 mV threshold (calculated). Details: `design/cross_block_pcb_rules.md` | 🚩 needs a decision on a second IF amplifier, then a bench test; no owner yet |
| C4 | Two sets of Pluto transmit limits: `sdr/pluto_cw.py` and `comparator/test_c_30nov/pluto_guard.py` | ⏸️ left on purpose |

## Decisions, 3 Dec 2026 (Sofia and Sorin)

These answer the questions Sorin's Claude listed on 3 Dec (measured at commit `f6c4a63`).

| # | Question | Decision |
|---|---|---|
| D1 | Rename the audit and add a root `CLAUDE.md`? | ✅ Yes. Three files with different readers: `README.md` (people: what is where), `CLAUDE.md` (fixed rules every agent loads; `AGENTS.md` points other tools to it), `REPO-STATUS.md` (this file: changes daily). Plus a `CLAUDE.md` and a `README.md` in each part folder. |
| D2 | Who does full site builds? | ✅ **9 Dec 2026: a GitHub Action builds `site/` → `docs/` on every push to `main`** (`.github/workflows/site.yml`). Nobody commits `docs/` by hand (except `docs/human_notes.html`). Two tabs are frozen until Sorin's data is committed: see the box at the top. Full history: `documentation/repo_audit_20261201.md`. |
| D3 | Rewrite history? | 🔜 **Yes, once**, at a time Sofia and Sorin agree, after the clinic computer has pushed everything; everyone re-clones afterwards. **Remove:** `chaos_scope/` (114 MB, not racon work, public repo), the old plot copies from the automatic commits (about 1.06 GB), the 21 old `JACON_notes_backup.html` versions (69 MB). **Keep:** the Furuno raw I/Q, `radar_test/furuno_raw_iq_one_rotation_9nov_15m/` (1.07 GB): needed for now. Expected size after: about 1.2 GB (from 2.43 GB). Sorin: save a copy of `chaos_scope/` elsewhere first if you want it. Then delete the merged branch `comparator-tests`. |
| D4 | Reorganise `phase_detector_calibration/` (C1) and add READMEs everywhere? | 🔜 Yes. Sorin does `phase_detector_calibration/` (one subfolder per run or topic, each with a README), only while no run writes there, fixing every script path it breaks. Each person writes the READMEs for their own folders (minimum contents in `CLAUDE.md`). |
| D5 | Where do raw data sets go? | ✅ `<part>/raw_data/<YYYYMMDD>_<test_name>/`, with `README.md` and `SHA256SUMS` in git and the data itself git-ignored (rule in `.gitignore`). Large one-off sets only when the team asks. Existing raw locations stay; their READMEs say where. |
| D6 | Shared drivers (C2)? | ✅ Done 3 Dec (Sofia): `instruments/` (details: C2 in `documentation/repo_audit_20261201.md`). |
| D7 | Format of write-ups per part? | ✅ Free per author: each person may present their part's results in their own format. Required everywhere: the folder README minimum, credit and word-for-word text for others, unverified explanations marked. Recommended: the README template, one results file per part (newest on top, failed attempts below), one bench log per part or person. |
| D8 | Automatic pushes? | ✅ None. One commit per finished result (Sorin's `make_plots.py --watch` stops pushing). |
| D9 | Name "Furino" | ✅ 9 Dec (Sofia, with Claude): renamed to "Furuno"; the folder is now `data/furuno_characterization/` (moved to `radar_test/furuno_characterization/` on 9 Dec, tidy task 4). 🔜 Sorin: the Spike export folder on your own computer still has the old name; when you rename it, change the two lines in `site/tabs/content_files.py`. |
| D10 | Who writes to raconPCB, and where does the text for the PCB agent live? | ✅ 12 Dec (Sorin): **only Jason Gallicchio touches raconPCB** (private). Everything we give his agent stays in this repository; his agent reads it from here, starting with `PROMPT_FOR_PCB_AGENT.md`. **That agent makes every design decision and runs its own simulations; we give facts and data, not design advice** |
