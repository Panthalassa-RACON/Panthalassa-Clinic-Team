# phase_detector_calibration/: the delay-line phase detector (frequency discriminator)

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1), from the website's Phase detector tabs, `pd_runs.py`, the run logs and Sorin's
answers of 9 Dec. **The files were not moved** (about 80 scripts read their data by relative path); this README indexes them.

## 1. What this folder is

The racon must know the radar's frequency to reply on it. The standard asks for ±1.5 MHz (pulses of 200 ns or longer); ±2 MHz was the goal of these bench
tests (Sorin, 19 Nov). The phase detector turns frequency into a DC voltage:
a resistive splitter (ZFRSC-42-S+) feeds two cables of different length into a mixer (ZX05-30W-S+); its IF port gives
V ≈ A cos(2π f τ), τ the delay difference. Limiting amplifiers (ZX60-P162LN+, ZX60-P103LN+) in front make A independent of the
received power. This folder also holds the early tests with the VCO (CVCO55BE) as the source, the Pluto as the source, and
the Furuno radar received over the air. Work by **Sorin (with Claude), 16 Sep to 20 Nov 2026**. The op-amp stage and the FPGA ADC
that read the detector since 3 Dec are in `../pd_opamp_fpga_adc/`.

## 2. The current answer

- **Chain (pad10hfp2, 19–20 Nov; confirmed by Sorin 9 Dec):** Pluto TX → 2 × ZX60-P103LN+ (5.00 V, 0.21 A) → 4 × ZX60-P162LN+
  (4.04 V, 0.22 A) → ZFRSC-42-S+ → port 1: cable B (15.2 cm) + cable F (16.5 cm) → 10 dB pad → mixer RF; port 2: cable H (7.0 cm)
  → 10 dB pad → mixer LO → ZX05-30W-S+ IF → SDS1104X-E (since 4 Dec: the OPA2356 stage and the Icepi Zero ADC). Every cable from the
  Pluto through the amplifiers to the splitter is 7 cm. RF − LO = 24.7 cm plus the B–F joint (not measured); fitted τ = 1.013 ns.
- **One voltage = one frequency:** with the power unknown between −36 and −54 dBm at the Pluto (the amplifiers rail), the total
  width (Sorin's ±2 MHz test, `plot_pd_x_uncertainty.py`) is ≤4 MHz over **1062–1431 MHz (369 MHz)**; with −36 to −50 dBm over
  1038–1431 MHz. Including the unrailed −63 and −72 dBm levels it holds over only 7 MHz (`pd_x_uncertainty_table.json`).
- **Through the OPA2356 stage into the Icepi Zero ADC (5–6 Dec):** readable 1089–1291 MHz (ADC codes 67–183, 1.5–2 MHz per code);
  above about 1295 MHz the stage output sits on its rail (`../pd_opamp_fpga_adc/README.md`).
- **What the bench taught (Sorin, 9 Dec):** these tests checked that the parts work physically and found what to watch for. The
  mixer ports reflect (datasheet VSWR up to 3.5) and the reflection returns through the resistive splitter (5.94 dB isolation)
  into the other arm: without pads it puts a 2.3–2.8 ns ripple (one cycle per 360–440 MHz) on the curve, whatever the arm lengths.
  **10 dB pads at both mixer ports are needed.** The arm lengths were limited to the cables on hand; on the PCB the delay line can
  be designed for the wanted band (a longer delay line is fine with Sorin), with S-parameter simulation of every trace.
- **Band:** with these cables the good stretch is 1062–1431 MHz, so the plan of 30 Nov moves the LO to 8170 MHz (IF 1130–1330 MHz).
  The alternative for the PCB is a longer delay that puts the good stretch on 1.0–1.2 GHz (decision 1 in
  `../design/DRAFT_pre_pcb_review_20261209.md`).
- **Files for a PCB designer:** `pd_dither_14nov.csv`, stages `pad10hfp2_pri`, `pad10hfp2_rest`, `pad10hfp2_rep` (every reading,
  every level and pass; tone-off readings are stage `off`); and `../pd_opamp_fpga_adc/lut_icepi_adc_code_to_pd_frequency_5dec2026.csv`
  (ADC code → frequency through the stage). `pd_runs.py` describes every configuration. One lookup CSV per setup: `lut_per_setup/` (9 Dec, `export_pd_luts.py`).

## 3. Index by topic

Use it? **current** = use it; **superseded** = kept for history, a later run answers the question better; **do not use** = known bad.

| Topic | Dates | Setup in a few words | Scripts | Data | Plots | Use it? |
|---|---|---|---|---|---|---|
| First hand test | 16 Sep | hand readings, VCO into splitter, cables, mixer | `plotPhaseDetectorTest.m` | `first_test_16sep/` | `first_test_16sep/` | superseded |
| VCO as source: mixer voltage against Vt | 10 Oct | CGR-201 → VCO Vt; VCO → tee → SSA3021X and → splitter → two cables → mixer → scope | `run_calibration.py`, `plot_calibration.py`, `plot_vco_lut.py`, `plot_mapping_and_settle.py`, `plot_component_notes.py` | `phase_detector_calibration*.csv`, `run_log*.txt` | `*mixer_voltage_vs_*.png`, `vco_frequency_vs_*.png`, `power_at_*analyzer_vs_frequency*.png`, `power_repeatability*.png`, `MAPPING_mixer_voltage_to_frequency.png`, `comp_*.png`. The `*_tee_terminated_10oct.png` plots are run 3 (were `GOOD_*` until 9 Dec; the script that drew them is not in the repository); `vco_frequency_vs_tuning_voltage_run3_clean_dc_10oct.png` is `plot_vco_lut.py`; the unsuffixed `mixer_voltage_vs_frequency.png` etc. are `plot_calibration.py` on run 1; `comp_*.png` are `plot_component_notes.py` (from the engineering-notes workbooks) | run 3 (`..._run3_cleanDC_0p02V_steps.csv`) for the VCO curve; runs 1 and 2 **do not use** (CGR-201 leak, frequencies off by −1.75 to +0.40 MHz) |
| Noise of the reading | 10 Oct | as above, VCO held, scope at 500 MS/s | `run_noise.py` | `noise/`, `noise_cleanDC/` | `noise/noise_summary.png` (both runs in one figure, `plot_data_gaps.py`) | `noise_cleanDC/` current; `noise/` before the leak fix |
| Drift, repeated sweeps | 10 Oct | as above, many passes | not recorded (same CSV format as `run_calibration.py`) | `drift/` | `drift/*.png` | history |
| Step response | 10–12 Oct | CGR-201 square wave on Vt; mixer and VCO frequency on the scope | `run_step_response.py`, `deconvolve.py`, `plot_step_labeled.py` | `step_response/`, `deconvolution/` | `step_response/*/*.png`, `deconvolution/deconvolution_result.png` | current for the VCO's settling (10–90 % about 120–145 ns, about the CGR-201 drive's own 143–145 ns edge) |
| Open tee port | 10 Oct | a tee with one port open | `run_calibration.py` | `partial_open_tee_stub_0V_to_0p7V.csv`, `run_log_open_tee_stub_partial.txt` | `vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png`, `vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0_to_0p7v_10oct.png` (were `BAD_open_stub_partial_sweep.png` and `COMPARISON_good_vs_bad_setup.png`) | **do not use** (see §4) |
| Pluto as source | 1 Nov | Pluto → 3 × ZX60-P103LN+ → splitter → cables B + C / D → mixer | `run_pluto_*.py`, `capture_pluto_leak.py`, `plot_pluto_*.py`, `plot_power_freq_map.py` | `pluto_*.csv`, `pluto_*_log.txt`, `pluto_leak_1nov.npz` | `pluto_*.png` | superseded |
| Four ZX60-P162LN+ | 1 Nov | Pluto → 4 × ZX60-P162LN+ → splitter → B + C / D → mixer; SM200B on the chain | `run_p162_*.py`, `check_p162_*.py`, `watch_tone_off.py`, `plot_p162_*.py`, `plot_lut_mixer.py` | `p162x4_*.csv`, `tone_off_p162x4*.csv`, `lut_p162x4_mixer.csv`, `lut_mixer_alone.csv` | `p162x4_*.png`, `lut_*.png`, `pd_x_uncertainty_cable_C_1nov.png` | superseded by pad10hfp2 (still the site's Look-up tables tab); `p162x4_sm200b_1nov_AMPS-OFF_do-not-use.csv` **do not use** (amplifiers unpowered) |
| Furuno as source | 1 Nov | Vivaldi → limiter → LNA → ZX05-14LH-S+ (LO 8.3 GHz) → 3 × P103 → splitter → 4.5 in delay → mixer | `capture_detector_*.py`, `read_furuno_detector*.py`, `plot_furuno_*.py`, `plot_detector_iq.py`, `plot_iq_on_off.py` | `furuno_detector_1nov_pll_on/`, `furuno_detector_1nov_pll_off_deliberate/` | `furuno_detector_1nov_*.png` | current as the only over-the-air detector test; the PLL-off folder **marked bad on 1 Nov** (why is not recorded) |
| Cable comparison | 13–15 Nov | 4 × P162; cables C and E against D; small pads, no pads; SM200B on the IF | `run_pd_sweep.py`, `run_pd_cable.py`, `run_pd_kitty.py`, `run_pd_overnight.py`, `pd_plan.py`, `stop_at_1300.sh`, `after_minus40.sh`, `plot_pd_cable.py`, `plot_pd_c_vs_e.py`, `plot_pd_dense.py`, `plot_pd_overnight.py`, `plot_pd_levels.py`, `plot_pd_recheck.py`, `plot_pd_sweep5.py`, `plot_pd_bisect.py`, `plot_pd_coarse.py`, `plot_pd_key.py`, `plot_pd_nopads.py` | `pd_cable_13nov_*`, `pd_kitty_13nov_*.csv`, `pd_overnight_13nov.*`, `pd_fine_14nov.csv`, `pd_dither_14nov.csv`, `if_toneoff_spectrum_14nov_1530.csv` | `pd_cable_compare.png`, `pd_c_vs_e.png`, `pd_dense_E_pads.png`, `pd_overnight_*.png`, `pd_*_14nov.png`, `pd_*_15nov.png`, `pd_key_*.png` | superseded (best: cable E with 3 dB / 6 dB pads, 159 MHz) |
| High-density runs, one row each in `pd_runs.py` | 15–20 Nov | `hdr`, `ifs` (IF cable), `sc` (short cables), `eq` (equal arms), `elo`, `pad10*` (10 dB pads), `pad10hf`, `pad10hfp2` | `run_pd_overnight.py` + `*_wrapper.sh`, `pad10hfp2_relaunch_after_pluto_drop.sh`, `scope_zoom.py`, `plot_pd_hd_night.py`, `plot_pd_ifs.py`, `plot_pd_repeats.py`, `plot_pd_level_response.py`, `plot_pd_all_config.py`, `plot_pd_old_all.py`, `plot_day_summary.py` | `pd_dither_14nov.csv` (stages `<tag>_*`), `pd_zoom_readings_18nov.csv`, `pd_*.log` | `pd_hd_night_15nov.png`, `pd_ifs_*.png`, `pd_pad10*.png`, `pd_pads_10dB_*.png`, `pd_short_cables_detail_18nov.png`, `pd_equal_arms_detail_18nov.png`, `pd_cable_E_on_LO_detail_18nov.png`, `pd_day_18nov_*.png`, `pd_all_config_raw.png`, `pd_old_setup_all_raw.png` | **pad10hfp2 current**; the others superseded |
| Amplifier chain and arm probes | 18 Nov | chain alone into 29 dB of pads; each arm probed with the SM200B | `run_amp_chain_iq.py`, `amp_probe.py`, `amp_*.sh`, `plot_amp_chain.py` | `amp_chain_18nov.*`, `amp_ramp_18nov.csv`, `arm_probe_*_18nov.csv`, `arm_probe_18nov.log` | `amp_*.png`, `arm_probe_*.png` | current: railed at ≥−58 dBm in; mixer-port reflections confirmed as the ripple's source |
| Lookup table per setup (export) | 9 Dec | every setup above with two or more levels, Sorin's lookup method | `export_pd_luts.py` | `lut_per_setup/pd_lut_<tag>.csv`, `lut_per_setup/index.csv` | `lut_per_setup/pd_lut_every_setup_detector_mv_vs_frequency_1nov_20nov2026.png` | current; summarised in `../ALL_RESULTS.md` |
| Analysis | 19 Nov | Sorin's total-width method; design limits; Furuno link budget; theory | `plot_pd_x_uncertainty.py`, `plot_pd_design_limits.py`, `plot_pd_furuno_link_budget.py`, `plot_pd_theory.py`, `plot_pd_vs_pluto_level.py`, `pd_if_window_for_lo.py` | `pd_x_uncertainty_table.json` | `pd_x_uncertainty_*.png`, `pd_design_limits_19nov.png`, `pd_furuno_link_budget_19nov.png`, `pd_theory_vs_measured.png`, `pd_vs_pluto_level.png` | current |
| Older error estimates | 15–19 Nov | mean or monotonic-forced curves, ±dV added | `plot_pd_resolution.py`, `plot_pd_power_uncertainty.py`, `plot_power_uncertainty.py` | – | `pd_resolution_compare.png`, `pd_power_freq_error_*.png`, `pd_power_uncertainty_*.png`, `p162x4_power_uncertainty.png` | **do not use** their numbers (replaced by the total-width method) |
| Shared code and notes | – | helpers, wiring panels, one-command redraw | `pdlib.py`, `wiring.py`, `make_plots.py`, `plot_data_gaps.py`, `fix_usb_power_admin.ps1` | `opamp_*options_14nov.xlsx` (op-amp choices, continued in `../pd_opamp_fpga_adc/`) | – | current |

## 4. What failed, and why

- **CGR-201 not steady at amplitude 0** (10 Oct): with the square wave selected at amplitude 0 it leaked 48 mV rms onto Vt, so
  calibration runs 1 and 2, the first noise test and the open-tee sweep read frequencies off by −1.75 to +0.40 MHz. Fixed by switching the
  waveform off; run 3 and later are right. Step tests were not affected.
- **Analyzer marker read before the sweep ended** (10 Oct): power jumped 15 dB between neighbouring points. Fixed with one full sweep per reading.
- **Open tee port** (10 Oct): a second tee had one port open; with it closed the VCO ran 1.5–3.2 MHz lower at the same Vt. 15 points kept.
- **Amplifiers unpowered** (1 Nov): one P162 map was taken with the amplifiers off (`p162x4_sm200b_1nov_AMPS-OFF_do-not-use.csv`, was `BAD_amps_off_p162x4_sm200b_1nov.csv`).
- **PLL off** (1 Nov): Furuno detector scope shots taken with the PLL off, marked bad on 1 Nov; the reason is not recorded (`furuno_detector_1nov_PLL-OFF_do-not-use/`, was `BAD_furuno_detector_1nov_pll_off/`). The PLL-off set to use is `furuno_detector_1nov_pll_off_deliberate/` (test 45 in `../radar_test/test_log.md`).
- **Mixer reflections** (13–19 Nov): the ~360 MHz ripple. Not the IF cable (15 Nov), not the Pluto's ripple (16 Nov), not the IF load;
  it is the mixer ports reflecting back through the splitter (18 Nov arm probes). The 10 dB pads remove it. Unpadded, each mixer port
  got +10 to +19 dBm, against the ZX05-30W-S+ RF maximum of +17 dBm.
- **PC crashes** (14 Nov 17:20–18:48, fatal hardware error logged by Windows) stopped a sweep at 1412 MHz; a Windows update shut the
  PC down on 15 Nov night (the `ifs` run has 1618 readings). Measurement scripts were not the cause.
- **USB:** the Pluto drops off USB about hourly (scripts resume); a closed laptop lid (Modern Standby) dropped the scope and the Pluto
  (19 Nov 21:29–21:58); killing a script mid-transfer jams the SDS1104X-E until it is power-cycled.
- **git:** a `git stash` on 18 Nov caught the live CSV (no data lost). Never stash, reset or check out while a run writes here.

## 5. Raw data

Kept off GitHub, on the clinic Windows computer in this folder: `amp_chain/` and `amp_ramp/` (SM200B raw I/Q of 18 Nov, about 150 MB per
sweep; git-ignored) and `arm_probe_lo/`, `arm_probe_rf/`, `arm_probe_rf_nomixer/`, `arm_probe_rf_padded/` (about 80 MB of .npy each,
18 Nov). Copies on `D:\Panthalassa Backup`, but on 9 Dec Sorin noted the backup is behind, so the clinic computer has the only complete
copy. No other place holds raw data for this folder (Sorin, 9 Dec). The old site output `site/` here (373 MB, before 1 Dec) is also
only on the clinic computer (S1 in `../REPO-STATUS.md`); since 9 Dec no script writes to it, and `make_plots.py` only redraws (no copy, no build, no push).
