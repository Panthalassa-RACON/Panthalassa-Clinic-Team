# site/: source code of the website

Moved here from the root `README.md` on 9 Dec 2026. Paths are from the repository root.

## Overview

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
| PCB notes (draft) | `content_pcb.py` | `design/cross_block_pcb_rules.md` and each `<folder>/PCB-NOTES.md` |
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
