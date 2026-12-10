# Finished items from REPO-STATUS.md

Moved here from `REPO-STATUS.md` on 9 Dec 2026, word for word, to keep that file short. Nothing here is a to-do: what was still open is in
`REPO-STATUS.md`. **Status key:** ✅ done · ⏸️ left as is on purpose · 🚩 flagged, needs a decision · 🔜 agreed, not done yet · ℹ️ note only

## Closed on 9 Dec 2026

| # | Item | Status, who |
|---|---|---|
| S4 | Datasheets in two folders | ✅ 9 Dec (Sofia, with Claude): all in `datasheets/`. Removed 8 copies from `documentation/datasheets/`, identical byte for byte; moved the VCO chip's sheet; the splitter's sheet is now the one for our part, ZFRSC-42-S+ |
| S12 | Simulations use inputs that no longer match the bench (PLL level, VCO tuning and others) | ✅ flagged 9 Dec in `simulations/README.md` and wherever the numbers are quoted; ⏸️ not rerun, because little depends on them |

## Full history of decision D2 (who builds the site)

| # | Question | Decision |
|---|---|---|
| D2 | Who does full site builds? | ✅ **9 Dec 2026 (Sofia, with Claude): a GitHub Action builds `site/` → `docs/` on every push to `main`** (`.github/workflows/site.yml`) and asks Pages to publish. Nobody commits `docs/` by hand any more (except `docs/human_notes.html`). Tested from a clean copy of the repository: everything builds from committed files except two tabs, which are carried over unchanged from the last published page under a visible "Frozen copy" flag (`CARRY_OVER` in `site/build_site.py`): **File locations** (reads Sorin's disks) and **Look-up tables** (newer `lut_p162x4_mixer.csv` only on Sorin's computer). The Code library now lists only scripts in the repository (Sorin's `backup/` scripts dropped off: not committed). Sorin's part: see the 🚩 box at the top of this file. Earlier history of this item: 🔜 Neither computer: a **GitHub Action** builds `site/` → `docs/` on every push (Sofia agreed). Needs first: the build reads only files in the repository and stops with a clear list if one is missing; plot dates from git, not file times; the Files tab from a committed inventory file instead of local disks. Until then: build with `python3 site/build_site.py` and commit `docs/` with the source change. **3 Dec (Sofia):** plot dates now come from git (last change to each file's content; a pure move keeps the earlier date), and the data index lists scripts in sorted order, so those two are the same on every computer. Still different between computers: file sizes (Windows checkouts have CRLF line ends), the Files tab (reads the clinic computer's disks), the look-up tables (built from data not committed yet on the clinic computer), and Code-tab entries for scripts that exist only there (`backup/`). For that reason the 3 Dec push replaced only the Comparator, Code, Gear and All plots parts of the page, not a full Mac build. The Action needs a checkout with history (`fetch-depth: 0`, `filter: blob:none`) for the dates. |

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
- **PCB notes (draft):** `PCB-DESIGN-NOTES.md` (since 9 Dec `design/cross_block_pcb_rules.md`; index plus rules that cross blocks), `comparator/PCB-NOTES.md`,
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
