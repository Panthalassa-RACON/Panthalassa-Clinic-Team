# Repository status: open items, decisions, work in progress

The one shared list for the whole repository (was `REPO-AUDIT-2026-12-01.md`, renamed 3 Dec 2026). Every person and every
agent adds to this file instead of keeping a separate list: one line per finding, with a status and, when someone takes
it, a name. The rules that follow from these decisions are in `CLAUDE.md`.

**Status key:** ✅ done · ⏸️ left as is on purpose · 🚩 flagged, needs a decision · 🔜 agreed, not done yet · ℹ️ note only

## 🚩 For Sorin (9 Dec 2026): the site now builds itself; two tabs need your data

The repository moved to the **Panthalassa-RACON** organization (8 Dec). New address of the page:
https://panthalassa-racon.github.io/Panthalassa-Clinic-Team/ (the old `sorin-jayaweera.github.io` one gives 404). Run
`git remote set-url origin https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team.git` on your computer.

Since 9 Dec a **GitHub Action builds the site on every push** (D2). **Please stop committing `docs/`**: push the `site/` or data
change only; build locally just to preview. The Action builds from the repository alone, so anything only on your computer
does not reach the page. Two tabs still depend on it and are frozen as they were on 6 Dec, with a flag on the page:

1. **Look-up tables:** commit `phase_detector_calibration/lut_p162x4_mixer.csv` (your newer copy; part of S2), then delete the
   `"tab-lut"` line from `CARRY_OVER` in `site/build_site.py` and push. Check the 900 to 1200 MHz table on the page.
2. **File locations:** it reads your disks (`C:\racon_raw`, the backup drive, the Dropbox folder). Make it read a committed
   inventory file instead (for example `data/file_inventory.csv`: path, size, date, where the copy lives), written by a script
   you run on your computer, then delete the `"tab-files"` line from `CARRY_OVER` and push.
3. **Code library:** the `backup/` scripts (`descriptions.py`, `organize_backup.py`, …) are no longer listed because they are
   not in the repository. Commit them if they should be on the page.
4. While S2 is open, your uncommitted files and the raw data on your computer and backup drive are the only copies. After
   graduation they must live somewhere the Prof owns (see the discussion of raw-data storage with the move to the organization).

## In progress

Add a line before changing a shared area (a folder used by others, a `site/tabs/` module, `instruments/`), and remove it when
done: who, what, date.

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

## Decisions, 3 Dec 2026 (Sofia and Sorin)

These answer the questions Sorin's Claude listed on 3 Dec (measured at commit `f6c4a63`).

| # | Question | Decision |
|---|---|---|
| D1 | Rename the audit and add a root `CLAUDE.md`? | ✅ Yes. Three files with different readers: `README.md` (people: what is where), `CLAUDE.md` (fixed rules every agent loads; `AGENTS.md` points other tools to it), `REPO-STATUS.md` (this file: changes daily). Plus a `CLAUDE.md` and a `README.md` in each part folder. |
| D2 | Who does full site builds? | ✅ **9 Dec 2026 (Sofia, with Claude): a GitHub Action builds `site/` → `docs/` on every push to `main`** (`.github/workflows/site.yml`) and asks Pages to publish. Nobody commits `docs/` by hand any more (except `docs/human_notes.html`). Tested from a clean copy of the repository: everything builds from committed files except two tabs, which are carried over unchanged from the last published page under a visible "Frozen copy" flag (`CARRY_OVER` in `site/build_site.py`): **File locations** (reads Sorin's disks) and **Look-up tables** (newer `lut_p162x4_mixer.csv` only on Sorin's computer). The Code library now lists only scripts in the repository (Sorin's `backup/` scripts dropped off: not committed). Sorin's part: see the 🚩 box at the top of this file. Earlier history of this item: 🔜 Neither computer: a **GitHub Action** builds `site/` → `docs/` on every push (Sofia agreed). Needs first: the build reads only files in the repository and stops with a clear list if one is missing; plot dates from git, not file times; the Files tab from a committed inventory file instead of local disks. Until then: build with `python3 site/build_site.py` and commit `docs/` with the source change. **3 Dec (Sofia):** plot dates now come from git (last change to each file's content; a pure move keeps the earlier date), and the data index lists scripts in sorted order, so those two are the same on every computer. Still different between computers: file sizes (Windows checkouts have CRLF line ends), the Files tab (reads the clinic computer's disks), the look-up tables (built from data not committed yet on the clinic computer), and Code-tab entries for scripts that exist only there (`backup/`). For that reason the 3 Dec push replaced only the Comparator, Code, Gear and All plots parts of the page, not a full Mac build. The Action needs a checkout with history (`fetch-depth: 0`, `filter: blob:none`) for the dates. |
| D3 | Rewrite history? | 🔜 **Yes, once**, at a time Sofia and Sorin agree, after the clinic computer has pushed everything; everyone re-clones afterwards. **Remove:** `chaos_scope/` (114 MB, not racon work, public repo), the old plot copies from the automatic commits (about 1.06 GB), the 21 old `JACON_notes_backup.html` versions (69 MB). **Keep:** the Furuno raw I/Q, `radar_test/furuno_raw_iq_one_rotation_9nov_15m/` (1.07 GB): needed for now. Expected size after: about 1.2 GB (from 2.43 GB). Sorin: save a copy of `chaos_scope/` elsewhere first if you want it. Then delete the merged branch `comparator-tests`. |
| D4 | Reorganise `phase_detector_calibration/` (C1) and add READMEs everywhere? | 🔜 Yes. Sorin does `phase_detector_calibration/` (one subfolder per run or topic, each with a README), only while no run writes there, fixing every script path it breaks. Each person writes the READMEs for their own folders (minimum contents in `CLAUDE.md`). |
| D5 | Where do raw data sets go? | ✅ `<part>/raw_data/<YYYYMMDD>_<test_name>/`, with `README.md` and `SHA256SUMS` in git and the data itself git-ignored (rule in `.gitignore`). Large one-off sets only when the team asks. Existing raw locations stay; their READMEs say where. |
| D6 | Shared drivers (C2)? | ✅ Done 3 Dec (Sofia): `instruments/` (see C2 below). |
| D7 | Format of write-ups per part? | ✅ Free per author: each person may present their part's results in their own format. Required everywhere: the folder README minimum, credit and word-for-word text for others, unverified explanations marked. Recommended: the README template, one results file per part (newest on top, failed attempts below), one bench log per part or person. |
| D8 | Automatic pushes? | ✅ None. One commit per finished result (Sorin's `make_plots.py --watch` stops pushing). |
| D9 | Name "Furino" | 🔜 Rename to "Furuno" everywhere: `data/Furino Characterization/` → `data/furuno_characterization/` (`git mv`, also removes the space), and the 7 lines that use the old name in `radar_test/plot_spike_exports.py`, `site/tabs/content_files.py`, `site/tabs/content_radar.py`, `site/tabs/content_radar_tests.py`. Sorin. |

## Open items from Sorin's 3 Dec list

| # | Item | Status, who |
|---|---|---|
| S1 | `make_plots.py` and four plot scripts still write to the old `phase_detector_calibration/site/` | 🔜 Sorin |
| S2 | Clinic computer: 13 changed tracked files and about 30 untracked files not committed; loose files at its root (`backup/`, `backup_to_usb.ps1`, `FILE_LOCATIONS.html`, `racon_raw_md5*`) | 🔜 Sorin, before the history rewrite (D3) |
| S3 | 12 tracked files named `GOOD_`, `BAD_`, `COMPARISON_` | 🔜 Sorin: rename by what they hold (rule in `CLAUDE.md`) |
| S4 | Datasheets: 9 PDFs in both `datasheets/` and `documentation/datasheets/` | 🔜 keep `datasheets/` only (the build copies it to `docs/datasheets/`) |
| S5 | Same file twice: `radar_test/raw_20261025_164428.npz` = `limiter_in_13ft_raw_20261025_164428.npz`; `noise/noise_summary.png` = `noise_cleanDC/noise_summary.png` (shown twice on the page); `radar_spectra_swept.png` = `spectra.png`; `phase_detector_calibration.csv` = `phase_detector_calibration_run1_0p05V_steps.csv` | 🔜 Sorin: keep one, point the page at it |
| S6 | Wrong photos: `documentation/photos/ZX60-P103LNplus.jpeg` = `ZX60-P162LNplus.jpeg`; `ZX05-14LH-Splus.jpeg` = `ZX05-30W-Splus.jpeg` (one of each pair shows the wrong part) | 🔜 retake or find the right photos |
| S7 | 11 empty tracked files (mostly `pluto_characterization/overnight_err*.txt`); 5 paths with spaces | 🔜 Sorin (Pluto folder: with his OK only, see C4) |
| S8 | 58 scripts change `sys.path` to import from other folders | ✅ comparator and envelope detector now import only from `instruments/`; 🔜 the rest, folder by folder |
| S9 | READMEs: 7 of 73 folders have one; `adf5355/`, `cad/`, `presentations/` missing from the root README | ✅ root README rows added; ✅ `comparator/`, `envelope_detector/`, `instruments/`, `keying_switch/` (Sofia, 3 Dec); 🔜 the others |
| S10 | Site text in Python strings instead of Markdown next to the data (A6, C5) | 🔜 tab by tab, each with a before/after page comparison |

---

# Repository audit, 1 Dec 2026 (Sofia, with Claude)

Scope: the whole `Panthalassa-Clinic-Team` repository, with the most attention on how the website is built and published.
First written as a list of findings; updated the same day after the cleanup. Each finding has a status.

**Decisions (Sofia, 1 Dec):** leave C1 (`phase_detector_calibration/` loose files). Leave everything Pluto-related (C4, `pluto_guard.py`,
`sdr/`) for now. Do not rewrite git history (B1). C2 is flagged below, not done. **Updated 3 Dec:** B1, C1 and C2 changed, see D3, D4
and D6 above.

## Summary of the cleanup

- The website source moved from `phase_detector_calibration/site/` to **`site/`**, with one module per tab in `site/tabs/`.
- **One image rule:** content modules only name an image (`fig(path, caption)`); they never copy files. The build copies exactly the
  images the page uses into `docs/img/` and **stops with a list if any is missing**.
- **The build writes only into `docs/`.** The one-file backup and `FILE_LOCATIONS.html` are made only with `--backup FOLDER`.
- Checked before and after: **every one of the 464 distinct images on the old page is still on the new page**, and the page text is
  unchanged except the File locations tab (fixed, see A5).
- README rewritten for the new layout. New **PCB notes (draft)** tab and `PCB-DESIGN-NOTES.md`, clearly marked to review and rewrite later.

---

## A. Website build and publishing

### A1. The site source lived inside an unrelated test folder — ✅ done
- Moved `phase_detector_calibration/site/` → `site/`. Tab modules in `site/tabs/`; all of them take the repository root from one place
  (`content.ROOT`) instead of counting `.parent` levels. README, `.gitignore` and the page's own "edit the files in…" text updated.

### A2. Images stored twice — ✅ done (and corrected)
- Correction to the first version of this audit: git stores identical files once, so the two copies did **not** double the repository
  history; they doubled the working folder (246 MB × 2) and made it unclear which copy was the source.
- 536 of the 584 images in `site/img/` were byte-identical copies of plots already in the data folders. They are gone; each is listed
  in `site/images.json` (published name → original file). The other 48 (VNA screenshots, photos, drawings) moved to `site/images/`.
- `site/index.html` (a third copy of the page) is no longer written or tracked; `docs/index.html` is the page.
- `docs/` stays committed because GitHub Pages serves it from the branch. Building Pages from an Action instead would remove it from
  git, but needs a change in the repository settings: ℹ️ optional later.

### A3. Content files copied images during the build — ✅ done
- `content_comp_sofia.py`, `content_comp_emmy.py`, `content_racon.py` and `content_data_index.py` now reference plots where they live
  (`comparator/data/…`, `comparator/plots_cmp/…`, `radar_test/racon/plots/…`, each data folder). `fig()` records every image;
  `write_pages()` copies them and checks them.
- Found while doing it: the old data-index copy only refreshed a file when it was older, and `drift_heatmap.png` on the page was a
  copy of `drift_heatmap_vs_median.png` under another name. Kept as it was shown (no change to what readers see). ℹ️

### A4. Missing images and wrong image types — ✅ done
- The build now stops if any `img/…` link has no file (it passed with 498 published names, 464 distinct images).
- The `--backup` copy labels each inlined image with its real type (JPG, SVG, WEBP were all labelled PNG before).

### A5. The build wrote outside the repository and depended on one computer — ✅ done
- `python3 site/build_site.py` writes only `docs/`. `--backup FOLDER` writes `JACON_notes_<date>.html` (every image inside) and
  `FILE_LOCATIONS.html` into FOLDER, anywhere on the computer that builds (for example the clinic Dropbox or the USB drive).
- **File locations tab fixed.** It read the clinic computer's folder layout (`clinic/claude/…`); on any other computer it showed that
  computer's full paths and zero sizes. The two builds pushed from Sofia's Mac on 1 Dec showed Mac paths (`/Users/…`) on the live page.
  It now shows paths relative to the repository, reads sizes wherever the build runs, and says "not on the computer that built this
  page" for raw data that isn't there. Its racon run table, which had failed to load on the Mac, now works.
  ℹ️ The two pushes of 1 Dec that carried the Mac paths stay in history (no history rewrite).
- Hard-coded Windows paths remain as **text** on some tabs (the clinic computer's Dropbox folder, `C:\racon_raw`): they describe where
  the raw data lives. ⏸️ left.

### A6. README out of date; site text spread over many Python files — ✅ partly done
- README: new "The website" section with the source layout, a tab → module → text-source table, the image rule and the build command.
- Site source grouped (`site/build_site.py`, `site/content.py`, `site/tabs/`, `site/parts/`, `site/images/`).
- Converting every tab's text from Python strings to Markdown files next to the data (as the comparator already does) was **not**
  done: the tabs mix text with tables computed from data, and a mechanical conversion risked losing content. 🚩 Worth doing tab by
  tab, starting with the tabs you edit most, each checked with the same before/after page comparison.
- **PCB notes (draft):** `PCB-DESIGN-NOTES.md` (index plus rules that cross blocks), `comparator/PCB-NOTES.md`,
  `envelope_detector/PCB-NOTES.md`, shown on a new "PCB notes (draft)" tab. **⚠️ Draft by Claude, to review and rewrite later**;
  each file says so at the top. Other blocks are listed as "not yet".

### A7. Unused files in the site folder — ✅ done
- `site/parts/extra.css`, `head.html`, `log.html`, `nuance.html`, `testplan.html` were never used by the build. `log.html`,
  `nuance.html` and `testplan.html` contain notes that are **not** on the website, so they were moved (not deleted) to
  `documentation/old_site_parts/` with a README.
- The 6 unused images in `docs/img/` disappeared on their own: `docs/img/` now holds only what the page uses.

### A8. The review Action commits to main — ⏸️ left (by design)
- Still `git pull --rebase` before pushing.

---

## B. Repository size and history

### B1. The repository is 1.5 GB (2.43 GB on 3 Dec) — 🔜 changed 3 Dec: one history rewrite, see D3
- Causes, for the record: large files committed before they were ignored (`JACON_notes_backup.html` 89 MB, `chaos_scope/` GIFs
  41–49 MB, radar `envelope_10us.csv` 47 MB each, 22 MB IQ `.npz` files). They stay in history.
- Going forward: the build no longer writes the 384 MB one-file backup into the repository folder.

---

## C. Folder layout and code

### C1. `phase_detector_calibration/` has 264 loose files — 🔜 changed 3 Dec: Sorin reorganises it, see D4

### C2. The same script in several places; bench work outside the repo — ✅ done 3 Dec (Sofia)
- **3 Dec:** `instruments/` holds one copy of the CGR-201 driver (`cgr201_termios.py`, moved out of `envelope_detector/ed_sweep.py`),
  `cgr_guard.py` (the newer Test C copy; the older `comparator/cgr_guard.py` is gone), `cgr_dc_cal.json` (was
  `comparator/data/`) and `wbsg1.py`. The `ed_sweep.py` copy in `comparator/test_c_30nov/` is gone. The 30 Nov `cmp_cgr.py` is now
  `test_c_30nov/cmp_cgr_only.py`. Test C scripts now find the calibration and write to `comparator/data/` (before, both pointed at a
  `test_c_30nov/data/` folder that does not exist in the repository). Checked with `--dry-run`, `--limits` and `--help`: same codes,
  same limits. The bench files that were only on Sofia's Mac (24 Nov sweeps, Test C plot and drawing scripts, the keying-switch
  plan) are in the repository; bench work now happens inside it. `pluto_guard.py` stays where it is (C4).

Original finding (1 Dec):
- `cgr_guard.py` exists in `comparator/` and `comparator/test_c_30nov/` and the two **differ** (the Test C one is newer).
  `cmp_cgr.py` in those two folders are different programs with the same name. `ed_sweep.py` (CGR-201 driver) is in
  `envelope_detector/` and copied into `comparator/test_c_30nov/`. 20+ scripts edit `sys.path` to import from sibling folders.
- Sofia's working copy of the bench scripts is outside the repository (`Clinic/envelope detector/`), so the repository copies fall
  behind what is run on the bench.
- **Proposed (needs Sofia's go-ahead and her moving files locally):** work inside the repository; one `instruments/` folder for the
  shared drivers and guards (CGR-201, WB-SG1, Siglent; `pluto_guard.py` left where it is for now); a git-ignored `local/` folder in
  each part folder for raw captures and scratch work that should not go to GitHub.

### C3. Loose files at the top level and odd names — ✅ partly done
- Moved: the two Word reports → `documentation/reports/` (names without spaces); `racon_draft_design01b_drawing.pdf` →
  `documentation/` (`make_blockdiagram.py` updated); `misc code/plotPhaseDetectorTest.m` → `data/`, next to the CSV it reads
  (its hard-coded Windows path replaced by "the folder of this script"). `misc code/` is gone.
- ⏸️ `data/` and `measurements/` stay: scripts in `phase_detector_calibration/` read `data/` by path, and that folder is left alone (C1).
  Their file names with spaces stay for the same reason.

### C4. Two places for Pluto transmit safety — ⏸️ left (decision)
- `sdr/pluto_cw.py` and `comparator/test_c_30nov/pluto_guard.py` still both exist with different limits and drivers.

### C5. Results write-ups follow different conventions per part — 🚩 open
- Same as the Markdown part of A6: one results file per part (newest on top, failed attempts below), one bench log per part.
