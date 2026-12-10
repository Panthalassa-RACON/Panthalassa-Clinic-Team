"""Setup and settings for each test folder of the backup (key -> title, setup, settings per file type, notes, columns).
Only what was recorded at the bench, in the site or in the script that took the data. Anything not known is left out, and the
folder's TEST_DESCRIPTION.txt then says "Not recorded" and quotes the scripts."""
SM_IQ = "SM200B I/Q streaming, 50 MS/s, 41.5 MHz bandwidth, complex64, I^2+Q^2 = mW at the SM200B input (measured)"
PD_CHAIN = ("Pluto TX -> 7 cm -> 4 x ZX60-P162LN+ (7 cm between, Agilent E3630A about 4.03 V, 0.23 A) -> 7 cm -> ZFRSC-42-S+ splitter -> "
            "right arm (LO) cable D 16.6 cm, left arm (RF) cable B 15.2 cm + cable E with adapter (about 9 cm) -> ZX05-30W-S+ mixer -> IF to SDS1104X-E CH1 (1 Mohm, DC) "
            "and, through 20 dB of pads, the SM200B. Pads at the mixer ports and the arm cables change per configuration: see pd_runs.py.")
AMP = "Pluto TX -> 7 cm -> 4 x ZX60-P162LN+ (7 cm cables between, Agilent E3630A 4.03-4.04 V, 0.23 A) -> 10 + 10 + 3 + 6 dB pads (29 dB) -> SM200B. No splitter or mixer."
AMP_COLS = {"tone_dbm": "tone (FFT line within 1 MHz of the expected offset), dBm at the amplifier output = measured + 29 dB",
            "p_mean_dbm": "mean instantaneous power over the capture, dBm, measured + 29 dB", "p01_dbm": "1st percentile of |I+jQ|^2, dBm, measured + 29 dB",
            "p50_dbm": "median of |I+jQ|^2, dBm, measured + 29 dB", "p99_dbm": "99th percentile of |I+jQ|^2, dBm, measured + 29 dB",
            "p_max_dbm": "largest single sample |I+jQ|^2, dBm, measured + 29 dB", "h2_dbm": "2nd harmonic line, dBm, measured + 29 dB",
            "h3_dbm": "3rd harmonic line, dBm, measured + 29 dB", "sm_in_dbm": "tone as measured at the SM200B input (no pads added back), dBm",
            "pluto_att_db": "Pluto TX attenuation actually set (never under the 31 dB safety floor)", "pluto_want_dbm": "Pluto output level asked for, dBm (set, not measured)",
            "freq_mhz": "Pluto tone frequency, MHz", "rep": "repeat number of the whole level ramp"}
AMP_SET = {"CSV": "one row per (frequency, Pluto level); powers measured + 29 dB except sm_in_dbm",
           "raw_iq/*.npy": SM_IQ + "; centre = tone - 10 MHz; 16384 samples per point (ramp reps after the first: 4096). SM200B auto attenuation, reference 0 dBm",
           "log": "progress lines, Pluto USB drops, restarts"}

DESC = {
    "amp_sweep": dict(title="Amplifier chain alone, frequency sweep, 18 Nov 13:06-13:19", setup=AMP, settings=AMP_SET, columns=AMP_COLS,
                      notes="Pluto -36, -43, -50, -57, -64, -71 dBm, 600-1600 MHz every 25 MHz then every 5 MHz. Run by run_amp_chain_iq.py (AMP_MODE=sweep). "
                            "amp_chain_18nov.log also holds the power ramp's log."),
    "amp_ramp": dict(title="Amplifier chain alone, power ramp, 18 Nov from 13:18", setup=AMP, settings=AMP_SET, columns=AMP_COLS,
                     notes="Pluto -90 to -36 dBm in 1 dB steps at 700-1600 MHz every 50 MHz plus 770, 960, 1160, 1340, 1510 MHz, repeated up to 30 times. "
                           "Gap 14:40-15:11: amplifier supply unplugged at the bench; the rows taken without signal were removed (backup copy in backups/). "
                           "Run stops itself at +10 dBm measured at the SM200B input; a pad check at Pluto -90 dBm runs before every start."),
    "pd_dither": dict(title="Delay-line phase detector, all bench configurations 14-18 Nov (one CSV, one stage tag per configuration)", setup=PD_CHAIN,
                      settings={"pd_dither_14nov.csv": "one row per scope reading; stage = <run tag>_pri/_rest/_rep, tone-off readings stage 'off'; detector_mean_v = scope CH1 mean (V)",
                                "configurations": "pd_runs.py RUNS table (in analysis/) lists each run tag, day, cables, pads, IF cable and IF load"}),
    "pd_overnight": dict(title="Delay-line phase detector, overnight 13-14 Nov", setup=PD_CHAIN + " On this run: 3 dB pad at LO, 6 dB pad at RF."),
    "pd_cable13": dict(title="Delay-line phase detector, cable test 13 Nov (baseline cable C, then cable E, then pads)", setup=PD_CHAIN),
    "pd_1nov": dict(title="Delay-line phase detector, first setup 1 Nov (right arm cable D, left arm cable B + C, no pads)",
                    setup="Pluto TX -> 4 x ZX60-P162LN+ (KUAIQU supply, then Agilent E3630A 3.94 V) -> ZFRSC-42-S+ -> right arm cable D, left arm cable B + C (C about 12 cm), no pads -> "
                          "ZX05-30W-S+ -> IF to SDS1104X-E CH1 (1 Mohm) and, through pads, the SM200B (SM200B run only).",
                    notes="p162x4_sm200b_1nov_AMPS-OFF_do-not-use.csv (was BAD_amps_off_p162x4_sm200b_1nov.csv): the amplifiers were unpowered by mistake; do not use as data."),
    "pd_full_range": dict(title="Phase detector DC output over the whole Pluto range, 1 Nov",
                          setup="From run_pluto_full_range.py: Pluto -> 3 x ZX60-P103LN+ -> ZFRSC-42-S+ -> 4.5 in delay -> ZX05-30W-S+ -> IF -> scope (1 Mohm) and SM200B."),
    "pd_3amp": dict(title="Phase detector with three ZX60-P103LN+ amplifiers, 1 Nov (Pluto level calibration, explore passes, map runs, IF leak check, 50-6000 MHz range)",
                    setup="From the scripts (capture_pluto_leak.py, run_pluto_full_range.py, run_pluto_explore.py): Pluto -> 3 x ZX60-P103LN+ -> ZFRSC-42-S+ -> 4.5 in delay -> ZX05-30W-S+ -> IF -> scope (1 Mohm) and, through 23 dB of pads (stated as assumed in run_pluto_explore.py), the SM200B.",
                    notes="Sorin confirmed on 18 Nov that these are this setup, not the Pluto alone. Each subfolder is one run; the scripts in analysis/ describe the passes."),
    "pd_vco_cal": dict(title="Phase detector calibration with the VCO, 10 Oct",
                       setup="From run_calibration.py: Syscomp CGR-201 -> VCO Vt (and scope CH1). VCO RF -> tee -> SSA3021X spectrum analyzer, and -> splitter -> two cable lengths -> mixer -> scope CH2 (DC)."),
    "pd_step": dict(title="Phase detector step response with the VCO, 10 Oct",
                    setup="From run_step_response.py: Syscomp square wave -> VCO -> splitter/delay/mixer -> scope CH2."),
    "pd_noise": dict(title="Phase detector output noise at fixed VCO tuning voltages, 10 Oct",
                     setup="From run_noise.py: mixer output on scope CH2 (AC coupled, 1 mV/div); CH3 open as the scope's own floor."),
    "pluto_char": dict(title="Pluto TX characterization, 12-13 Oct", setup="Pluto TX straight into the Siglent SSA3021X spectrum analyzer input; Pluto on USB. Nothing else connected."),
    "pluto_night": dict(title="Pluto TX overnight characterization, 13 Oct", setup="Pluto TX straight into the Siglent SSA3021X spectrum analyzer input; Pluto on USB. Nothing else connected."),
    "radar_pulses": dict(title="Furuno 1722C pulse captures over the air, 25 Oct",
                         setup="Furuno 1722C/NT (12.1 V, 6.35 A transmitting), AN-72 foam -> air, 11.3 m -> Vivaldi R120 -> 14 dB of X-band pads -> SM200B.",
                         settings={"I/Q": SM_IQ + "; '_dec8' folders decimated by 8; internal attenuator 30 dB, reference +20 dBm"}),
    "radar_raw": dict(title="Furuno 1722C raw I/Q, 25 Oct", setup="Same over-the-air chain as the pulse captures; the 13 ft capture goes through the limiter.",
                      settings={"npz": "From capture_raw.py: 50 MS/s, 41.5 MHz bandwidth, centre 9.4026 GHz, 60 ms around the strongest pulse (iq, fs, center, t0)"}),
    "radar_scans": dict(title="Spectrum scans with the radar off (baseline) and on, 25 Oct",
                        settings={"sweeps": "From sm200b_scan.py: SM200B internal attenuator 30 dB, reference +20 dBm, preamp off, max-hold over several sweeps"}),
    "radar_spectra": dict(title="Max-hold spectra of the radar at several spans, 25 Oct", settings={"sweeps": "From radar_spectra.py: internal attenuator 30 dB, reference +20 dBm"}),
    "radar_monitor": dict(title="SM200B watch of 9.0-10.8 GHz while the radar was on, 25 Oct", settings={"csv": "From sm200b_monitor.py: one row per 3 s max-hold: largest level, where, margin to +20 dBm"}),
    "radar_analysis": dict(title="Furuno 1722C, analysis across the 25 Oct captures (plots and summary tables)",
                           setup="Same over-the-air chain as the 25 Oct captures (see pulse_captures_25oct). Which capture each plot or table used is not recorded; the scripts in analysis/ read them."),
    "racon_rec": dict(title="Racon and radar recordings, 9 Nov (one folder per recording)",
                      setup="Per recording (setups_9nov.py in analysis/): Vivaldi R120 or horn -> SMA cable -> Marki limiter -> 20 dB pad -> ZX60-5123LN+ LNA (6 V, about 23 dB) -> 29 dB of pads -> SM200B.",
                      settings={"iq.c64": "From racon_raw.py: every I/Q sample, interleaved float32 I, Q, 50 MS/s, 41.5 MHz wide, centre 9408.5 MHz, sqrt(mW) at the SM200B (measured)",
                                "meta.json": "rate, centre, levels, chain, every block's sample loss and time", "analysis/": "pulse cut-outs (raw_*.npz), elements and stats CSVs, processing log"}),
    "ed": dict(title="ADL5511 envelope detector bench tests, 26 Oct and 1 Nov (taken on the Mac)",
               setup="From ed_sweep.py / ed_capture.py: Pluto TX -> ADL5511; CGR-201 Input A = VENV, Input B = VRMS.",
               notes="ed_sweep_1.00GHz_..._INTERMITTENT-RF_do-not-use.csv is not to be used."),
    "vco_rise": dict(title="VCO rise time, 10 Oct", setup="From run_step_test.py: CGR-201 square wave -> VCO Vt; the scope records the drive and the RF (aliased)."),
    "lobuf": dict(title="LO buffer amplifier ZX60-14012L-S+ gain and compression, 12 Oct"),
}
