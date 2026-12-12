# Rules for Claude and other agents working in this repository

JACON racon clinic project (Harvey Mudd). Several people take data on different computers (Sofia's Mac, the
clinic Windows computer, loaner Macs), each often with their own Claude. These rules keep everyone's work
compatible. Agreed by Sofia and Sorin on 3 Dec 2026. Other agent tools read `AGENTS.md`, which points here.

Read these first:
- `README.md`: what is where. How the website is built: `site/README.md`.
- `REPO-STATUS.md`: open items, decisions, and **who is working on what right now**.
- The `CLAUDE.md` of the folder you work in, if it has one (part-specific safety limits and setup).
- `claude_communication/`: notes between the team's agents and people (flags, questions, hand-overs). At the start of a session, after
  pulling, run `python tools/inbox.py <your person>`: it lists every open ask for them, from these notes and `REPO-STATUS.md`. How to ask and
  answer is in the folder's `README.md` (added 9 Dec 2026, changed 12 Dec, Sorin's Claude, at Sorin's request).
- `ALL_RESULTS.md`: every part's results in one file, for the PCB design.

Rules marked **must** are required. Everything else is the recommended way: follow it unless the person you
work for prefers otherwise, and then say what you did instead.

## Before you start

- **must:** `git pull --rebase` before starting and before every push. A GitHub Action commits review notes to `main`.
- **must:** add a line under "In progress" in `REPO-STATUS.md` (who, which folder or `site/tabs/` module, date) before
  changing a shared area, and remove it when done. Two people never edit the same tab module at once.
- **must:** never `git stash`, `git reset`, `git checkout` or `git clean` on a computer where a bench run may be writing
  into the repository (the clinic computer runs long tests). Ask first.

## Committing and pushing

- **must:** commit or push only when the person you work for asks.
- **must:** stage files by name (`git add path/to/file`), never `git add -A` or `git add .`: other people's runs may have
  left files you did not make.
- **must:** one commit per finished result, with a message that says what changed and why. No automatic push loops
  (`--watch` modes that push every few minutes filled the history with 367 commits and about 1 GB of old plot copies).
- Do not re-commit binaries (plots, images) that have not changed.
- **must:** never rewrite history or force-push unless `REPO-STATUS.md` records that the team agreed to it.

## Folders and file names

- One folder per part or test (`comparator/`, `envelope_detector/`, `radar_test/`, …). Shared instrument drivers and
  safety guards live in `instruments/`; scripts import them from there and **must not** copy them into test folders.
- **must:** every part folder has a `README.md` that says at least:
  1. what the folder holds and which part or task it is for;
  2. who did the work and when (dates);
  3. which script made which data file or plot (a short list is enough);
  4. where any raw data that is not in git lives (computer and folder, or drive).
- Recommended on top of that (the template, not required): the setup and wiring and how the data was taken; one line
  per file or subfolder; status and open items.
- Names: lowercase with underscores, no spaces. A file name says what it holds, the setup and the date
  (`cmp_sweep_20261123_150456.csv`, `pd_cable_13nov_E_pads.csv`). Dates as `YYYYMMDD` in names, absolute dates in text.
- Known-bad data: say what is wrong, in the name and in the folder README (`..._frozen_usb_readout`, `..._INTERMITTENT-RF_do-not-use`),
  not a bare `GOOD_`, `BAD_` or `COMPARISON_` prefix.
- Write-ups (results, bench logs, procedures) may use each author's own format. Recommended: one results file per
  part with the newest result on top, one time-stamped bench log per part or person.

## Raw data

- Git holds plots, summaries and small CSV/JSON files. Recordings, `.npz` captures and raw I/Q stay off GitHub.
- **must:** raw data goes in `<part>/raw_data/<YYYYMMDD>_<test_name>/` with a `README.md` (what, setup, instrument
  settings, who, where the full copy lives) and a `SHA256SUMS` file. `.gitignore` keeps everything else in `raw_data/`
  out of git, so the folder is described on GitHub but the bytes stay on the bench computer and the backup drive
  (`D:\Panthalassa Backup`). A small raw set (under about 5 MB) may be added on purpose with `git add -f`.
- A large one-off data set goes into git only when the team asks for it, with a README and checksums (example:
  `radar_test/furuno_raw_iq_one_rotation_9nov_15m/`, kept on purpose).
- Raw data already elsewhere (`clinic\racon_raw_9nov`, `phase_detector_calibration/amp_chain/`) stays
  where it is; its folder README says where.

## Results and text

- **must:** credit each author by name and keep their text word for word; add notes next to it, never inside it.
- **must:** mark explanations that were not checked on the bench as unverified (for example "guess, not measured").
- Keep failed attempts and superseded results, below the current result, with what went wrong.
- Every plot carries the whole setup (wiring, instruments, settings) in its title or a text line on the figure.
- Use the finest resolution the instrument gives. For SM200B I/Q, plot instantaneous power from the raw I/Q, not averages.
- Instruments by their model names (`SM200B`, `CGR-201`, `SDS1104X-E`), no nicknames.

## The website

- Source in `site/` (`site/tabs/` has one module per tab); `docs/` is generated. **must:** never edit `docs/` by hand,
  with one exception: `docs/human_notes.html` is hand-written and **must not** be overwritten.
- Images: `fig("folder/file.png", caption)` with a path from the repository root. The build copies exactly the images
  the page uses and stops with a list if one is missing. Never copy images into `site/` or `docs/` yourself.
- Build: **a GitHub Action (`.github/workflows/site.yml`) builds `docs/` from the repository on every push to `main`**
  (since 9 Dec 2026). Push only the source change; **do not commit `docs/`** (except `docs/human_notes.html`). To preview,
  run `python3 site/build_site.py` locally and don't commit its output. If the Action fails, the page stays as it was and
  the reason is in the run's log (Actions tab). The build may read only files in the repository: anything it needs from
  one computer must be committed first. Tabs not yet there are carried over under a flag (`CARRY_OVER` in `site/build_site.py`).
- **must:** on a merge conflict in `docs/`, never merge by hand: take either side and push; the site Action rebuilds it.
- Each part tab has Specs, Expected behavior, Test plan and Results (`part_tab()` in `site/tabs/content_parts.py`).
  How a part's results look inside that is up to whoever took the data.

## Bench safety (also in each folder's `CLAUDE.md`)

- **must:** before changing anything on a powered board (a level, a supply, a cable), say what you are about to set and
  why, and wait for the person at the bench.
- **must:** transmit RF (Pluto, WB-SG1) only after the person confirms. The Pluto power limits in `sdr/pluto_cw.py` and
  `comparator/test_c_30nov/pluto_guard.py` stay as they are unless Sorin agrees.
- **must:** the SM200B input stays at or below +10 dBm, measured.
- **must:** CGR-201 generator levels only through `instruments/cgr_guard.py` (DC only, 0.10–3.00 V by each unit's
  calibration). Never send a negative level and never bypass the guard.
- Resistance and continuity checks only on unpowered boards. No component legs in SMA sockets.

## One computer only

Paths, serial ports, Python environments and personal preferences go in `CLAUDE.local.md` next to this file. It is
git-ignored and loaded only on that computer.
