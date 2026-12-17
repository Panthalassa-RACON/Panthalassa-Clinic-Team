# documentation/: the JACON drawing, part ratings, reports

Mostly made by Sorin (with Claude), Oct 2026. Datasheets are in `datasheets/`, not here (since 9 Dec 2026).

| File or folder | What |
|---|---|
| `racon_draft_design01b_drawing.pdf` | **The JACON drawing**: every block and the planned part |
| `JACON_component_power_ratings.pdf`, `.docx` | The most power each of nine parts can take, with the datasheet excerpts |
| `JACON_component_specs.xlsx` | The same numbers as a table |
| `evidence/` | The datasheet excerpts used in the ratings document |
| `JACON_blockdiagram_layout.png`, `JACON_bench_delayline_flow.png` | Block diagrams with signal levels |
| `specs.py`, `make_*.py` | Source data and scripts for the files above |
| `photos/` | Catalog photos of the parts. Two pairs are the same picture, so one of each is wrong: P103LN and P162LN; ZX05-14LH and ZX05-30W |
| `how_to_read_the_4tb_drive.md` | How the 4 TB drive of raw recordings is formatted, and how to open it on Linux, Windows and Mac (13 Dec 2026) |
| `racon_docs/` | SeaBeacon 2 racon: specs and wiring |
| `standards/` | The racon standards: ITU-R M.824-4, IMO A.615(15), NAVSAC 16-01, IALA R0101 Ed. 3.0 (10 Dec 2026) |
| `reports/` | Phase detector calibration and VCO step response, 10 Oct 2026 |
| `repo_audit_20261201.md` | Finished items moved out of `REPO-STATUS.md`, including the 1 Dec 2026 audit |
| `old_site_parts/` | Early website pieces, never shown |
| `vco_pads.png` | The VCO's pads |

⚠️ **Signal levels here are not measurements.** The parts' maximum ratings come from datasheets and still hold. The levels *between* parts,
and so the margins, come from the 12 Oct simulation, which assumes +3 dBm from the PLL; we estimate about −16 dBm. The drawing's VCO
tuning of 6 to 9.5 V is also out of date: we measured 4.8 to 7.8 V. The 12 Oct simulations were removed on 16 Dec 2026 (still in the git history).

## Raw data

None here.
