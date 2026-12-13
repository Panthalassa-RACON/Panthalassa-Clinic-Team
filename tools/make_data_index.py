"""Writes DATA_INDEX.csv: one row per data file in git, then one row per data set that is only on the laptop and the 4 TB drive.
Columns, rows, sizes and array shapes are read from the files; what each file is comes from RULES (first match wins).
A new kind of data file = one more line in RULES. The script stops if a data file matches none. Search with tools/find_data.py.

    python tools/make_data_index.py            # rewrite DATA_INDEX.csv
    python tools/make_data_index.py --check    # only say whether every data file has a rule
"""
import csv, gzip, io, itertools, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/"
DATA = re.compile(r"\.(csv|csv\.gz|npz|npy|c64|json|xlsx)$")
SKIP = re.compile(r"^(docs|site|tools|\.claude|\.github)/|_erc\.json$|^DATA_INDEX")
PD, OP, RT, RC, VR = "phase_detector_calibration/", "pd_opamp_fpga_adc/", "radar_test/", "radar_test/racon/", "vco_rise_time/"
PD_IN = "Pluto -> amplifiers -> ZFRSC-42-S+ splitter -> two cables -> ZX05-30W-S+ mixer; IF read on the SDS1104X-E"
PD_VCO = "CGR-201 -> VCO Vt; VCO -> ZFRSC-42-S+ splitter -> two cables -> ZX05-30W-S+ mixer -> SDS1104X-E; VCO also on the SSA3021X"
PAD = "Pluto -> 2 x ZX60-P103LN+ -> 4 x ZX60-P162LN+ -> ZFRSC-42-S+ -> cable H | cables B + F, 10 dB pad at each mixer port -> ZX05-30W-S+"
STAGE = PAD + " IF -> OPA2356 stage -> Icepi Zero ADC (AD9280)"
CHAIN = "antenna -> limiter HLM-20PSM -> 20 dB pad -> LNA ZX60-5123LN+ -> 29 dB of pads -> SM200B"
VIV = "Vivaldi -> pads -> SM200B. 12:58-13:02: 11.3 m, 14 dB (test 4); 16:30: 11.3 m, 29 dB (test 11); 16:35: the same with the limiter (test 12); 16:44: 3.96 m, limiter, 29 dB (test 13)"
CMP = "two CGR-201 DC sources on IN+ and IN-; EVAL-ADCMP604"
NOW, OLD, BAD, LOG = "current", "superseded", "DO NOT USE", "history"

# (path pattern, part, what it holds, setup, use)
RULES = [
    # detection chain (Sofia, Emmy)
    (r"envelope_detector/data/.*do-not-use", "envelope detector", "CW sweep with a bad RF connection", "Pluto -> ADL5511", BAD),
    (r"envelope_detector/data/ed_sweep_1.10GHz_20261026_220822", "envelope detector", "CW transfer curve at 1.1 GHz: VENV and VRMS against input level", "Pluto -> ADL5511 at 5 V -> CGR-201", NOW),
    (r"envelope_detector/data/ed_sweep", "envelope detector", "CW transfer curve at 1.0, 1.1 or 1.2 GHz (tx_level_db is the Pluto's setting; see ED-TEST-RESULTS.md for dBm)", "Pluto -> ADL5511 at 5 V -> CGR-201", NOW),
    (r"envelope_detector/data/ed_(pulse|capture_pulse)", "envelope detector", "10 and 100 us RF pulses: VENV against time", "Pluto pulses -> ADL5511 -> CGR-201", NOW),
    (r"envelope_detector/data/ed_capture_ripple", "envelope detector", "VENV ripple, RF on and off", "Pluto -> ADL5511 -> CGR-201", NOW),
    (r"comparator/data/cmp_sweep_20261119_122152", "comparator", "Staircase through the threshold; the scope kept returning old readings", CMP + "; SDS1104X-E probes", BAD),
    (r"comparator/data/cmp_sweep", "comparator", "Test B: IN+ stepped through the threshold with scope probes on the board; oscillates near the threshold", CMP + "; SDS1104X-E x10 probes", OLD),
    (r"comparator/data/cmp_(points|snapshots|states|waveforms)", "comparator", "Test B: outputs against time at fixed input levels, showing the 44-94 MHz oscillation caused by the probes", CMP + "; SDS1104X-E x10 probes", OLD),
    (r"comparator/data/cmp_cgr_sweep", "comparator", "Test C: comparator alone on coax, IN+ stepped through the threshold both ways; clean switching", CMP + "; OUT read by CGR-201 through 1 kOhm, no probes", NOW),
    (r"comparator/data/cmp_cgr_pulse", "comparator", "Test C: comparator alone on coax, switching between two input levels", CMP + "; no probes", NOW),
    (r"comparator/data/cmp_ed_run", "comparator", "Test C: envelope detector into the comparator with the WB-SG1; first run, raw windows lost", "WB-SG1 -> ADL5511 -> ADCMP604 -> CGR-201", OLD),
    (r"comparator/data/cmp_ed_pluto", "comparator", "Test C: envelope detector into the comparator, RF pulsed by the Pluto", "Pluto -> ADL5511 -> ADCMP604 -> CGR-201", NOW),
    (r"comparator/data/cmp_ed", "comparator", "Test C: envelope detector into the comparator, RF from the WB-SG1", "WB-SG1 -> ADL5511 -> ADCMP604 -> CGR-201", NOW),
    (r"comparator/data/cmp_board_cal", "comparator", "Board map of 30 Nov: CGR-201 code to voltage at the comparator's inputs", CMP, NOW),
    (r"keying_switch/data/ks_ctrl_toggle", "keying switch", "RF level while CTRL toggles every 10 ms: every sweep on and off", "Pluto 1.1 GHz -> ADG901 -> SSA3021X; CTRL from the CGR-201", NOW),
    (r"keying_switch/data/ks_onoff", "keying switch", "On and off level at 1.0 to 1.2 GHz", "Pluto -> ADG901 -> SSA3021X", NOW),
    (r"keying_switch/data/ks_threshold", "keying switch", "RF level against CTRL voltage: where it switches", "Pluto 1.1 GHz -> ADG901 -> SSA3021X", NOW),
    (r"instruments/cgr_dc_cal", "instruments", "DC calibration of both CGR-201 units, code to volts", "CGR-201 against a multimeter", NOW),
    # phase detector (Sorin)
    (r"/lut_per_setup/index", "phase detector", "One row per setup: cables, pads, levels, usable range, which lookup file", PD_IN, NOW),
    (r"/pd_lut_pad10hfp2", "phase detector", "LOOKUP TABLE of the final setup, 19-20 Nov: frequency to millivolts at 8 input levels", PAD, NOW),
    (r"/pd_lut_", "phase detector", "Lookup table of an earlier setup: frequency to millivolts per input level (cables and pads: lut_per_setup/index.csv)", PD_IN, OLD),
    (PD + r"pd_dither_14nov", "phase detector", "EVERY reading of every high-density run, 14-20 Nov. Column `stage` names the run: the final setup is pad10hfp2_*, runs are described in pd_runs.py; stage `off` = tone off", PD_IN + " (per run: pd_runs.py)", NOW),
    (PD + r"pd_zoom_readings", "phase detector", "Second, zoomed scope reading of each point. No header: time, coarse V, fine V/div, fine mean V, fine sd V, clip retries", PD_IN, NOW),
    (PD + r"pd_x_uncertainty_table", "phase detector", "Frequency uncertainty of every setup, Sorin's total-width method", "calculated from the lookup runs", NOW),
    (PD + r"if_toneoff_spectrum", "phase detector", "Spectrum at the IF with the tone off and the amplifiers on (add 20 dB for the IF port)", PD_IN + "; SM200B", LOG),
    (PD + r"pd_kitty", "phase detector", "IF output seen by the SM200B: DC, tone, double and triple frequency, cable E", PD_IN + "; SM200B", OLD),
    (PD + r"pd_(cable|fine|overnight)", "phase detector", "Cable comparison of 13-15 Nov: detector voltage against frequency and level", PD_IN + ", small pads or none", OLD),
    (PD + r"amp_chain", "limiting amplifiers", "Output of 4 x ZX60-P162LN+ against frequency at 2 levels or more, from raw I/Q", "Pluto -> 4 x ZX60-P162LN+ -> 29 dB of pads -> SM200B", NOW),
    (PD + r"amp_ramp", "limiting amplifiers", "Output of 4 x ZX60-P162LN+ against input level, -90 to -36 dBm, 700-1600 MHz: gain, limiting, harmonics", "Pluto -> 4 x ZX60-P162LN+ -> 29 dB of pads -> SM200B", NOW),
    (PD + r"arm_probe_rf_nomixer", "phase detector", "Level in the RF arm with the mixer removed (no ripple: the mixer port reflects)", "18 Nov arm probe, SM200B", NOW),
    (PD + r"arm_probe_rf_padded", "phase detector", "Level in the RF arm with a 10 dB pad at the mixer port (ripple gone)", "18 Nov arm probe, SM200B", NOW),
    (PD + r"arm_probe", "phase detector", "Level in one splitter arm with the mixer connected and no pad: shows the reflection ripple", "18 Nov arm probe, SM200B", NOW),
    (r"AMPS-OFF", "phase detector", "Taken with the amplifiers unpowered", PD_IN, BAD),
    (PD + r"p162x4", "phase detector", "1 Nov maps with 4 x ZX60-P162LN+: detector voltage (or chain output on the SM200B) against frequency and level", PD_IN, OLD),
    (PD + r"tone_off_p162", "phase detector", "Detector voltage with the tone off, 1 Nov", PD_IN, OLD),
    (PD + r"lut_(mixer_alone|p162x4)", "phase detector", "First lookup tables, 1 Nov", PD_IN, OLD),
    (PD + r"pluto_", "phase detector", "1 Nov: Pluto as source through 3 x ZX60-P103LN+: calibration, maps, leakage", PD_IN, OLD),
    (PD + r"furuno_detector_1nov_PLL-OFF", "phase detector", "Real radar into the detector with the PLL off, marked bad on the day", "Vivaldi -> limiter -> LNA -> ZX05-14LH-S+ -> 3 x P103 -> phase detector", BAD),
    (PD + r"furuno_detector_1nov_pll_off", "phase detector", "Real radar, PLL off on purpose, to compare", "Vivaldi -> limiter -> LNA -> ZX05-14LH-S+ -> 3 x P103 -> phase detector", LOG),
    (PD + r"furuno_detector_1nov_pll_on", "phase detector", "THE ONLY TEST WITH A REAL RADAR through the receive chain into the phase detector: scope shots, IF I/Q, spectra", "Vivaldi -> limiter -> LNA -> ZX05-14LH-S+ (LO 8.3 GHz) -> 3 x P103 -> splitter -> 4.5 in delay -> ZX05-30W-S+", NOW),
    (PD + r"phase_detector_calibration_run3", "VCO", "VCO frequency and mixer voltage against Vt, 0-3.5 V in 0.02 V steps", PD_VCO, NOW),
    (PD + r"phase_detector_calibration_run", "VCO", "As run 3, before the CGR-201 leak was fixed: frequencies off by -1.75 to +0.40 MHz", PD_VCO, OLD),
    (r"open_tee", "VCO", "A tee with one open port pulled the VCO by 1.5-3.2 MHz", PD_VCO, BAD),
    (PD + r"drift/", "VCO", "18 sweeps over 74 minutes: drift of the VCO and of the mixer voltage", PD_VCO, LOG),
    (PD + r"noise_cleanDC", "phase detector", "Noise of the mixer reading at 11 Vt values, scope records at 500 MS/s (int8 codes; volts = code x vdiv / 25)", PD_VCO, NOW),
    (PD + r"noise/", "phase detector", "Noise records taken before the CGR-201 leak was fixed", PD_VCO, OLD),
    (PD + r"(step_response|deconvolution)", "VCO", "Step on Vt: drive, mixer voltage and VCO frequency against time", PD_VCO.replace("CGR-201", "CGR-201 square wave"), NOW),
    (PD + r"first_test", "phase detector", "Hand readings of 16 Sep", "source -> splitter -> mixer -> multimeter", OLD),
    (PD + r"opamp_.*xlsx", "op-amp and converters", "Op-amp choices compared, 14 Nov", "datasheet values", LOG),
    # op-amp stage, FPGA converters, VCO drive (Sorin; FPGA board and adapter by Jason Gallicchio)
    (OP + r"lut_icepi_adc_code_to_pd", "op-amp and converters", "LOOKUP TABLE: ADC code to input frequency, 1089-1291 MHz", STAGE, NOW),
    (OP + r"lut_icepi_dac_code_to_vco", "op-amp and converters", "LOOKUP TABLE: DAC code to VCO frequency, 758-940 MHz (the DAC alone reaches only 3.9 V)", "Icepi Zero DAC (AD9708) -> VCO Vt -> SSA3021X", NOW),
    (OP + r"lut_icepi_adc_code_to_dac", "op-amp and converters", "LOOKUP TABLE: ADC code to DAC code, the two above combined (the bands do not meet yet)", "calculated from the two tables", NOW),
    (OP + r"pd_icepi_adc_code_median", "op-amp and converters", "Median ADC code at every frequency and input level, 19 passes", STAGE, NOW),
    (r"20261205_pd_pluto_levels_opa2356_icepi_adc/", "op-amp and converters", "EVERY record of the 19-pass run: mean, spread and percentiles of the ADC code at each frequency and level (74,539 rows)", STAGE, NOW),
    (r"20261206_pd_pluto_icepi_adc_noise", "op-amp and converters", "Noise, averaging, 1 dB level steps and 0.1 MHz frequency steps through the stage", STAGE, NOW),
    (r"20261204_icepi_dac_dc", "op-amp and converters", "Icepi Zero DAC: code to volts at DC, all 256 codes up and down", "AD9708 DAC -> SDS1104X-E", NOW),
    (r"20261204_opa2356_cgr201_to_icepi", "op-amp and converters", "OPA2356 stage and Icepi Zero ADC: input volts, output volts, ADC code", "CGR-201 DC steps -> OPA2356 stage -> AD9280 ADC and SDS1104X-E", NOW),
    (r"20261204_opa2356_transfer", "op-amp and converters", "OPA2356 stage alone: input volts to output volts", "CGR-201 DC steps -> OPA2356 stage -> SDS1104X-E", NOW),
    (r"20261205_vco_vt.*rerun", "VCO", "VCO frequency and power against DAC code, 5 passes up and down", "Icepi Zero DAC -> CVCO55BE Vt -> SSA3021X", NOW),
    (r"20261205_vco_vt", "VCO", "VCO frequency against DAC code, first run", "Icepi Zero DAC -> CVCO55BE Vt -> SSA3021X", OLD),
    (r"20261207_vco_vt", "VCO", "VCO frequency against Vt over the whole band, 0-12.1 V, 670 readings", "bench supply by hand -> CVCO55BE Vt (read on the SDS1104X-E) -> SSA3021X", NOW),
    (r"^vco/VCO_absolute_accuracy_corrected", "VCO", "VCO frequency against Vt, 0-10 V, with the error from 60 MHz/V", "bench supply -> CVCO55BE -> SSA3021X, 4 Oct", NOW),
    (r"^vco/", "VCO", "The hand readings of 4 Oct as typed", "bench supply -> CVCO55BE -> SSA3021X", LOG),
    (VR + r"data/20261010_155415", "VCO", "VCO step response, the full run: drive voltage and frequency against time for ten steps (raw/: int8 scope codes, volts = code x vdiv / 25 - offset)", "CGR-201 50 kHz square wave -> CVCO55BE Vt; VCO -> SDS1104X-E", NOW),
    (VR, "VCO", "VCO step response: trial runs and first looks", "CGR-201 square wave -> CVCO55BE Vt; VCO -> SDS1104X-E", OLD),
    # sources and LO
    (r"lo_buffer_test/compression_corrected", "LO buffer", "LO BUFFER GAIN AND COMPRESSION at 1.0-1.2 GHz with the Pluto's measured level", "Pluto -> ZX60-14012L-S+ -> SSA3021X", NOW),
    (r"lo_buffer_test/compression", "LO buffer", "The same with the Pluto's level assumed, not measured", "Pluto -> ZX60-14012L-S+ -> SSA3021X", OLD),
    (r"lo_buffer_test/", "LO buffer", "Raw readings, with and without the amplifier", "Pluto (-> ZX60-14012L-S+) -> SSA3021X", NOW),
    (r"pluto_characterization/pluto_(tx_calibration|if_band)", "Pluto source", "Pluto output in dBm against attenuation and frequency: the table the scripts use", "Pluto TX -> SSA3021X", NOW),
    (r"pluto_characterization/", "Pluto source", "Pluto output: levels, spectra, harmonics, pulses, drift", "Pluto TX -> SSA3021X", LOG),
    # front end parts on the VNA
    (RT + r"vna/limiter_S", "limiter", "Limiter S-parameters at five markers, 0.05-20 GHz", "HP 8720ES, HLM-20PSM on its evaluation board", NOW),
    (RT + r"vna/mixer_", "phase detector", "Match and isolation between two ports of the ZX05-30W-S+, no LO drive", "HP 8720ES", NOW),
    (RT + r"vna/pad_meas", "attenuator pads", "3 and 6 dB pads, S-parameters at five markers", "HP 8720ES", NOW),
    (RT + r"vna/vivaldi_S11.csv", "RX antenna", "Vivaldi antenna match (S11) at markers", "HP 8720ES", NOW),
    (RT + r"vna/.*delta_raw", "front end", "Values as read from the VNA screen, relative to a marker, not absolute", "HP 8720ES", LOG),
    (RT + r"(vna/ssa3021x|spike_screens)", "RX mixer", "IF of the RX mixer with the real radar, 31 Oct (LO was far too weak, so the conversion loss is not valid)", "Vivaldi -> limiter -> LNA -> pads -> ZX05-14LH-S+ -> SSA3021X", LOG),
    # the radar and the commercial racon
    (RT + r"furuno_raw_iq", "radar", "RAW I/Q OF ONE FULL TURN of a real ship's radar: 50 MS/s complex float32, 12 parts in order; meta.json has the details", "Vivaldi at 15 m -> limiter -> 20 dB pad -> LNA -> 29 dB of pads -> SM200B", NOW),
    (RT + r"furuno_frequency_inside", "radar", "Frequency and power inside the radar's long pulse against time: median and 5-95 % of 2671 pulses, 4 ns steps, 9 Nov", "Furuno at 12.2 m -> horn -> limiter -> 20 dB pad -> LNA -> 29 dB of pads -> SM200B, 250 MS/s", NOW),
    (RT + r"radar_signal_table", "radar", "The radar's frequency, pulse width, pulse rate and rotation, with how each was measured", CHAIN, NOW),
    (RT + r"radar_power_table", "radar", "Power at each point of the path, 25 Oct", CHAIN, NOW),
    (RT + r"pulses_20261025_(130555|164250)", "radar", "Captures in which no pulse was found (13:05 looked at the second harmonic, 18.8 GHz)", "Vivaldi -> pads -> SM200B", LOG),
    (RT + r"pulses_.*/pulses", "radar", "Every radar pulse of one capture: time, peak, width, edges, frequency. Levels include radar power leaking straight into the SM200B (test_log.md, tests 15-26)", VIV, NOW),
    (RT + r"pulses_.*/snippets", "radar", "Raw I/Q around the 20 strongest pulses of one capture", VIV, NOW),
    (RT + r"pulses_", "radar", "Summary, beam profile, or strongest power in every 10 us, of one capture", VIV, NOW),
    (RT + r"raw_20261025_164428", "radar", "Raw I/Q of the radar, 60 ms, with the limiter in", "Vivaldi at 3.96 m -> limiter HLM-20PSM -> 29 dB of pads -> SM200B (test 13)", NOW),
    (RT + r"(raw_2026|pulse_wiggles)", "radar", "Raw I/Q of the radar, 60 ms, 25 Oct 13:08", "Vivaldi at 11.3 m -> 14 dB of pads -> SM200B (test 4)", NOW),
    (RT + r"(spectra_|scans/|monitor_|furuno_characterization|plots/)", "radar", "Swept spectra, look scans, peak power against time, summaries (Furuno exports have no header: frequency in Hz, dBm)", "Vivaldi -> pads -> SM200B", LOG),
    (RC + r"MANIFEST", "commercial racon", "List of the raw recordings of 9 Nov: size, checksum, setup, length, lost samples", CHAIN, NOW),
    (RC + r"data/(synthetic|.*_1855|.*_190354|last_check)", "commercial racon", "Rehearsals and made-up test signals: the replies counted in them are not real", "no racon present", BAD),
    (RC + r"data/stats_.*_replies", "commercial racon", "EVERY REPLY of the SeaBeacon 2 in one recording: delay, dots, dash, gaps, frequency against the radar, edges", CHAIN, NOW),
    (RC + r"data/stats_.*_radar", "commercial racon", "Every radar pulse in one recording: time, frequency, width, level", CHAIN, NOW),
    (RC + r"data/racon_(stats|freq)", "commercial racon", "Statistics over all recordings", CHAIN, NOW),
    (RC + r"data/racon_iq_examples", "commercial racon", "I/Q of one long and one short reply, with the radar's pulse", CHAIN, NOW),
    (RC + r"data/", "commercial racon", "Every pulse and reply element found in one recording, before the statistics", CHAIN, NOW),
    (RC + r"raw_meta", "commercial racon", "Recorder settings and lost-sample log (the antenna and distances inside are wrong: use MANIFEST.csv)", CHAIN, LOG),
    (r"racon_raw_md5", "commercial racon", "Checksums of the raw recordings", "", LOG),
    (r"^simulations/.*SYNTHETIC", "simulations", "Made-up numbers that show the file format", "", BAD),
    (r"^simulations/", "simulations", "Results of the October simulations: the signal levels assumed are out of date", "", OLD),
    (r"documentation/JACON_component", "whole racon", "Component list with datasheet values, October", "datasheet values", OLD),
]

# Only on Sorin's laptop and the 4 TB drive: (place on the drive, size, part, what, setup, use, layout)
OFF_GITHUB = [
    ("racon_raw_recordings_9nov/<recording>/iq.c64", "296 GB, 11 recordings", "commercial racon", "RAW I/Q of the radar and the SeaBeacon 2, every sample, 12.3 minutes (list: radar_test/racon/MANIFEST.csv)", CHAIN, NOW, "complex float32 (I, Q), 50 MS/s, centre 9408.5 MHz; I^2 + Q^2 = mW at the SM200B"),
    ("repo/radar_test/racon/data/raw_<recording>.npz", "1 GB, 11 files", "commercial racon", "I/Q around every radar pulse, cut from the recordings: start here, not with the 296 GB", CHAIN, NOW, "snippets: pulses x 4000 complex64; t_abs_s; pre (samples before the pulse); fs; center; meta"),
    ("repo/radar_test/racon/data/seg_horn_racon_250M_20261109_222441/cNN.npz", "0.4 GB, 11 files", "commercial racon", "Replies at 250 MS/s: the finest record of the edges", CHAIN + ", horn", NOW, "snippets: pulses x 20750 complex64; t_abs_s; pre; fs; center; meta"),
    ("repo/radar_test/racon/data/survey_*/survey.npz", "36 GB, 9 files", "commercial racon", "Swept spectra over time: 9-10, 18.6-19.0 and 0.1-20 GHz, radar alone and with the racon", CHAIN, NOW, "f: Hz; W: sweeps x frequencies; t: s; meta"),
    ("repo/radar_test/racon/data/{seg,stream}_radar_20261109_190354/", "0.3 GB", "commercial racon", "Rehearsal with the radar alone, before the field", CHAIN, LOG, "as the snippets above"),
    ("repo/" + PD + "amp_ramp/<rep>_<MHz>_<dBm>.npy", "0.9 GB, 23,304 files", "limiting amplifiers", "Raw I/Q behind amp_ramp_18nov.csv; no_signal_*/ = without the tone", "Pluto -> 4 x ZX60-P162LN+ -> 29 dB of pads -> SM200B", NOW, "4096 complex64 per file"),
    ("repo/" + PD + "amp_chain/<MHz>_<dBm>.npy", "158 MB, 1,207 files", "limiting amplifiers", "Raw I/Q behind amp_chain_18nov.csv", "Pluto -> 4 x ZX60-P162LN+ -> 29 dB of pads -> SM200B", NOW, "16384 complex64 per file"),
    ("repo/" + PD + "arm_probe_{lo,rf,rf_nomixer,rf_padded}/<MHz>_<dBm>.npy", "4 x 79 MB, 4 x 604 files", "phase detector", "Raw I/Q behind the four arm_probe_*_18nov.csv", "18 Nov arm probe, SM200B", NOW, "16384 complex64 per file"),
    ("repo/" + OP + "raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/adc_pass_NNN.npy", "1.2 GB, 19 files", "op-amp and converters", "Every ADC sample of the 19-pass run", STAGE, NOW, "uint8, points x 16384, at 390.6 kS/s; rows in the order of points.csv"),
    ("repo/" + OP + "raw_data/20261206_pd_pluto_icepi_adc_noise_ripple_level_freq_fine/*.npy", "15 MB, 5 files", "op-amp and converters", "Every ADC sample of the noise, ripple, fine-level and fine-frequency blocks", STAGE, NOW, "uint8, records x 16384; rows in the order of points.csv"),
    ("repo/" + OP + "raw_data/20261206_pd_ripple_stage_input_output_scope_and_icepi_adc/records.npz", "", "op-amp and converters", "Scope on the stage's input and output with the ADC, to find where the 1.18 and 1.25 MHz lines enter", STAGE, NOW, "in_i, out_i: int8 scope codes; adc_i: uint8; V/div and offset beside them"),
    ("repo/" + OP + "raw_data/20261204_opa2356_*/frames.npz", "54 MB, 2 files", "op-amp and converters", "Scope frames behind the two stage transfer curves", "CGR-201 DC steps -> OPA2356 stage", NOW, "int8 scope codes with V/div and offset; adc: uint8"),
    ("repo/" + OP + "raw_data/20261204_icepi_dac_to_adc_loopback/records.npz", "0.3 MB", "op-amp and converters", "Icepi Zero DAC cabled to its own ADC: staircase, square wave, pseudo-random", "AD9708 -> AD9280, 25 MS/s", NOW, "r, s, p: records x 16384 ADC codes"),
]

MONTH = dict(sep="09", oct="10", nov="11", dec="12")


def day(p):
    if m := re.search(r"2026(\d\d)(\d\d)", p): return f"2026-{m[1]}-{m[2]}"
    if m := re.search(r"(\d{1,2})(sep|oct|nov|dec)", p): return f"2026-{MONTH[m[2]]}-{int(m[1]):02d}"
    return ""


def shape(f):
    """(columns, rows) of a table; the arrays inside an .npz or .npy; '' for the rest."""
    if f.suffix in (".npz", ".npy"):
        import numpy as np
        z = np.load(f)
        if f.suffix == ".npy": return f"{z.dtype} {z.shape}", ""
        a = [f"{k}: {z[k].dtype} {'x'.join(map(str, z[k].shape)) or 'scalar'}" for k in z.files]
        return "; ".join(a[:12]) + (f"; ... {len(a)} arrays" if len(a) > 12 else ""), ""
    if f.suffix not in (".csv", ".gz"): return {".c64": "complex float32 (I, Q)"}.get(f.suffix, ""), ""
    with io.TextIOWrapper(gzip.open(f) if f.suffix == ".gz" else open(f, "rb"), encoding="utf8", errors="replace") as h:
        L = [l for l in h if l.strip(" ,\r\n") and not l.startswith("#")]
    head = next(csv.reader(L[:1]), [])
    if re.fullmatch(r"[\d.\-T:e+, ]+", L[0].strip()) if L else False: return "(no header row)", len(L)
    s = ", ".join(c.strip() for c in head if c.strip())
    return s if len(s) < 900 else s[:900] + " ...", len(L) - 1


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    files = [f for f in files if DATA.search(f) and not SKIP.search(f) and (ROOT / f).exists()]
    rows, missing = [], []
    for f in files:
        r = next((r for r in RULES if re.search(r[0], f)), None)
        if r is None: missing.append(f); continue
        home = next(str(p.relative_to(ROOT).as_posix()) for p in (ROOT / f).parents if (p / "README.md").exists())
        cols, n = shape(ROOT / f) if "--check" not in sys.argv else ("", "")
        rows.append([r[1], r[4], day(f), f, r[2], r[3], cols, n, (ROOT / f).stat().st_size, "GitHub", ("" if home == "." else home + "/") + "README.md", URL + f.replace(" ", "%20")])
    if missing: sys.exit("No rule in RULES for:\n  " + "\n  ".join(missing))
    print(f"{len(rows)} data files in git, all described; {len(OFF_GITHUB)} data sets off GitHub")
    if "--check" in sys.argv: return
    rows += [[p, use, day(path) or "2026-11-09", path, what, setup, cols, "", size, "4 TB drive", "", ""] for path, size, p, what, setup, use, cols in OFF_GITHUB]
    order = {NOW: 0, LOG: 1, OLD: 2, BAD: 3}
    rows.sort(key=lambda r: (r[0], order[r[1]], r[2], r[3]))
    with open(ROOT / "DATA_INDEX.csv", "w", newline="\n", encoding="utf8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow("part,use,date,file,what,setup,columns,rows,bytes,where,read_first,link".split(","))
        w.writerows(rows)


if __name__ == "__main__":
    main()
