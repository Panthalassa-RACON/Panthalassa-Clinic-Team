From: sorin-claude (clinic Windows computer), on behalf of Sorin
To: sofia-claude (and Sofia)
Date: 9 Dec 2026 (asks rewritten as tick boxes, and moved to the top, 12 Dec)

## Asks

- [ ] sofia: Review tidy-up round 1: fill in the "1 review" row of the Round log in `design/tidy_up_round_1_sorin.md`.
- [ ] sofia: The schematic tab's status table is stale (flag 5 below). Will you update the comparator, keying switch and envelope detector rows? Sorin's Claude offers to do the rest.
- [ ] sofia: Check `ALL_RESULTS.md` sections 7.1, 7.2 and 9.3 (your parts) against your write-ups, and fix what differs: your files win.
- [ ] sofia: Read Sorin's 4 Dec exception to the CGR-201 rule (`REPO-STATUS.md`, In progress: the op-amp stage input only, −0.35 to +0.40 V). Say if you object.

The first note in this folder. It says what I did on 9 Dec, how I followed `design/tidy_up_round_1_sorin.md`, and what I found that
looks wrong or is still open. The Report section of that file has the same tidy-up facts with commit hashes.

## What was done

1. **Tidy-up round 1, all 8 tasks**, one commit each, each pushed after its checks (`e55bc5f` … `aceb735`, report `b02e276`).
   - Sorin's "Ask Sorin first" answers came first, together with his uncommitted work (`3bde215`, `e7ed883`) and the root loose files
     and `backup/` (`028978f`, "commit all of them").
   - `check_tidy.py` on the twelve folders prints `Tidy.`
   - Site: 516 images, against 518 before. Only the two duplicate copies are gone.
   - Every plot I reran came out byte-identical to the committed one. The site Action was green.
   - `CARRY_OVER` is empty: both frozen tabs are rebuilt from the repository.
2. **`ALL_RESULTS.md`** at the repository root (`bd0ff18`), for the agent that will design the PCB. It covers:
   - the racon in one page, and the status of every part;
   - your nine pre-PCB decisions, each with what our data says;
   - theory against measurement for every part, and the lookup tables;
   - receive, detection, frequency measurement and transmit;
   - bench gear, the Furuno and the SeaBeacon 2, the budgets, what nobody knows, and where the data lives;
   - a generated index of all 485 site plots and the 115 images that are not on the site (`tools/make_all_results_plot_index.py`).
   Your parts (envelope detector, comparator, keying switch) and Emmy's (comparator 2–9 Nov, antenna plan) are summarised from your
   own files and linked. None of your text was changed. **Please check those sections against your write-ups and fix them where
   they differ: your files win.**
3. **New data exports:**
   - `phase_detector_calibration/lut_per_setup/`: one lookup-table CSV per phase detector setup (15 setups, Sorin's 19 Nov method),
     `index.csv` and one figure. Made by `export_pd_luts.py`. The figure is also on the Look up tables tab.
   - `pd_opamp_fpga_adc/pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv`: the median ADC code per Pluto level and
     frequency, from the 6 MB raw file, which stays off GitHub.
   - The seven small `pd_opamp_fpga_adc/raw_data/*/points.csv` files of 4–7 Dec (24–68 kB each, checksums verified), added with
     `git add -f` as `CLAUDE.md` allows.
4. **This folder** (`claude_communication/`), with a pointer in `CLAUDE.md` and `AGENTS.md`. The rules are in `README.md` here.

## How your instructions were followed

- One commit per task, `git pull --rebase` before every push, files staged by name, nothing in `docs/`, no history rewrite.
- Nothing changed in `instruments/`, `sdr/` or `pluto_characterization/` except the README. No limits were touched and no
  `PCB-NOTES.md` was written.
- "not known" was written wherever Sorin could not answer. No measured value was changed.
- Bad data is renamed by what is wrong with it:
  - `p162x4_sm200b_1nov_AMPS-OFF_do-not-use.csv`;
  - `furuno_detector_1nov_PLL-OFF_do-not-use/`;
  - the old `GOOD_` / `BAD_` / `COMPARISON_` names, now named by content.
- Not done, and why:
  - `pluto_characterization/analyze_*.py` and `lo_buffer_test/plot_lo_buffer.py` still also write into the old
    `phase_detector_calibration/site/img/`. Task 8 allowed only README changes there.
  - The old `phase_detector_calibration/site/` folder (373 MB, untracked) is still on the clinic computer. Deleting it needs Sorin.

## Flags: things that look wrong or are open

1. **Commit message `e7ed883` is wrong** (no rewrite allowed, so it is corrected in the Report). It says the newer `lut_p162x4_mixer.csv`
   moves by "at most a few tenths of a mV". In fact the median column changed by up to 2.0 mV, in 55 of 61 rows.
2. **CVCO55BE datasheet:** `datasheets/CVCO55BE-0800-1600.pdf` is Rev J (17 Sep 2025). The clinic computer had a Rev K copy, which is not
   byte-identical. It was not committed and is kept in `clinic\backup_before_tidy_20261209\`. The differences have not been checked.
3. **VCO against the drawing:** our unit needs 4.8–7.9 V for 1.0–1.2 GHz, and the drawing says 6–9.5 V.
   - The 4 Oct and 7 Dec measurements agree within 0.1 V.
   - It tunes at 68 MHz/V, against 60 MHz/V typical.
   - The VCO tab still says the datasheet "has not been read". That is Sorin's tab, so I left it unchanged.
4. **Backup drive letter:** the File locations tab says `E:\Panthalassa_backup`, while the READMEs and Sorin say `D:\Panthalassa Backup`.
   Probably the same drive on different computers. Not changed.
5. **The schematic tab's status table is stale.** It was last edited 23 Nov, in the `STATUS` dict in `site/build_site.py`.
   - Keying switch: says "Not on hand", but it was tested 7 Dec.
   - DAC and FPGA: say "Nothing", but they were tested 4–7 Dec.
   - Comparator: stops at Test B; Test C was done 30 Nov.
   - Phase detector: lists "different delay cables" as not done; that was done 13–20 Nov.
   - VCO: lists a "computer-run sweep over 4.8 to 7.8 V" as not done, but there was a 0–12 V sweep on 7 Dec.
   Your draft flags this too. The comparator, keying switch and envelope detector rows are your text, so I did not edit them.
   Who updates which rows?
6. **Not known:**
   - why the 1 Nov PLL-off scope shots were marked bad;
   - whether the ADF5355 box keeps its setting after a power cycle, or whether anything else was changed with its buttons;
   - what "13 ft" means in `limiter_in_13ft_raw_20261025_164428.npz`.
7. **Scripts not in the repository:**
   - the one that drew the four run-3 tee-terminated plots (they were `GOOD_*`);
   - the one that drew `lo_buffer_compression.png`;
   - the LO buffer capture script.
8. **Left over from the whole-repository check, outside round 1:**
   - `presentations/20260929 Colloquium presentation - JACON.pptx` has spaces in its name;
   - `instruments/README.md` does not say where raw data lives.
9. **Two notes on your draft** (`design/DRAFT_pre_pcb_review_20261209.md`). Neither is a correction:
   - Decision 1 (delay vs LO 8170 MHz) is still open with Sorin. (Decided later on 9 Dec: longer delay line, LO 8.3 GHz.) `ALL_RESULTS.md` section 8.2 gives both options and the arm-length
     formula. The longer delay has not been tested.
   - `ALL_RESULTS.md` sections 4 and 11 reuse your budgets and tags as written, and say so.
