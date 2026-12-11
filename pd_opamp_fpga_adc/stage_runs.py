"""Bench runs of the OPA2356 stage (phase detector IF -> Icepi Zero ADC). A new run or configuration = one more row here;
sweep_opa2356_transfer.py takes a row's data and plot_opa2356_transfer.py redraws every row that has data."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw_data"
SCOPE = "USB0::0xF4EC::0xEE38::SDSMMFCQ5R6919::INSTR"

BENCH_CGR = ["CGR-201\nDC source", "Stage input (PD_IN)\nscope CH2, ×10 probe", "OPA2356 stage\nRf 18 kΩ, Rg 1 kΩ, Ro 82 kΩ\n±2.55 V (E3630A)",
             "Rs 47 Ω → ADC_IN\nscope CH1, ×10 probe"]

# Icepi Zero DAC cabled straight to its ADC, Jason Gallicchio's loopback.sv (tutorial 1.07); reps: records per mode
LOOPBACK_PY = "//wsl.localhost/Ubuntu-24.04/home/wunderbear/icepi-zero-dac-adc/src/verilog/loopback.py"
ICEPI_RUNS = [dict(tag="20261204_icepi_dac_to_adc_loopback", day="4 Dec 2026", serial="DP0525LR", reps=dict(r=200, s=50, p=50),
                   wiring=["Icepi Zero (ECP5)\nloopback.sv", "AD9708 DAC OUT\n(right SMA)", "SMA cable", "AD9280 ADC IN\n(left SMA)", "Icepi Zero\nUART, 1 Mbaud"],
                   png="icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png")]

# Icepi Zero DAC alone on the scope, DC: fpga/dac_dc.sv holds each code (0..255 up, then down); scope CH<ch> reads it zoomed
ICEPI_DAC_RUNS = [dict(tag="20261204_icepi_dac_dc_codes_scope_ch3", day="4 Dec 2026", serial="DP0525LR", ch=3,
                       wiring=["Icepi Zero (ECP5)\ndac_dc.sv", "AD9708 DAC OUT\n(right SMA)", "SMA–BNC cable", "SDS1104X-E CH3\n1 MΩ, DC"],
                       png="icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png")]

# VCO (Crystek CVCO55BE on a CEVAL-055 board) tuned straight from the Icepi Zero DAC: fpga/dac_vt.sv holds each code and never goes
# below 144 (+0.50 V, the VCO's minimum); codes lo..hi up then down, `passes` times; the SSA3021X reads the tone. vcc: E3632A volts
ICEPI_VCO_RUNS = [dict(tag="20261205_vco_vt_from_icepi_dac_ssa3021x", day="5 Dec 2026", serial="DP0525LR", lo=144, hi=255, passes=100, vcc=11.0,
                       wiring=["Icepi Zero (ECP5)\ndac_vt.sv", "AD9708 DAC OUT\n(right SMA)", "SMA cable", "CVCO55BE Vt IN\n(CEVAL-055)",
                               "VCO RF OUT", "SSA3021X\nRF IN"],
                       png="vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_5dec2026.png"),
                  # Sorin, 5 Dec 23:15: rerun, 5 passes, in a pause of the phase detector sweep (fpga: the design loaded, dac_vt_capture.sv takes the same codes)
                  dict(tag="20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes", day="5 Dec 2026", serial="DP0525LR", lo=144, hi=255, passes=5, vcc=11.0,
                       fpga="dac_vt_capture.sv",
                       wiring=["Icepi Zero (ECP5)\ndac_vt_capture.sv", "AD9708 DAC OUT\n(right SMA)", "SMA cable", "CVCO55BE Vt IN\n(CEVAL-055)",
                               "VCO RF OUT", "SSA3021X\nRF IN"],
                       png="vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png")]

# VCO Vt from a bench supply turned by hand (Sorin), to find the Vt for the phase detector's band (above the DAC's 3.91 V):
# scope CH<ch> reads Vt (x10 probe, vdiv / ofst in volts at the tip), the SSA3021X the tone; logged until STOP or `minutes`
VCO_VT_SUPPLY_RUNS = [dict(tag="20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x", day="7 Dec 2026", ch=4, vdiv=2.0, ofst=-6.0,
                           vmax=12.0, vcc=11.0, minutes=45,
                           wiring=["NICE-POWER supply\nby hand, 0–12 V, 10 mA", "CVCO55BE Vt IN (CEVAL-055)\nscope CH4\nVcc 11.0 V, 0.02 A",
                                   "VCO RF OUT", "SSA3021X\nRF IN"],
                           png="vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png")]

# Phase detector driven by the Pluto, read by the Icepi Zero ADC through the OPA2356 stage (fpga/dac_vt_capture.sv, DAC held at
# code vt on the VCO). Every pass: tone off, then each Pluto level (dBm, by the Pluto table) over f0..f1 MHz in `step` (direction
# alternating), ADC record of 16384 codes at 25 MS/s / 2^d per point; scope: (input ch, output ch) read as a cross-check
ICEPI_PD_RUNS = [dict(tag="20261205_pd_pluto_levels_opa2356_icepi_adc", day="5 Dec 2026", serial="DP0525LR", f0=1080, f1=1380, step=1, d=6, vt=144,
                      levels=(-36, -40, -45, -50, -54, -58, -63, -68, -72, -76, -81, -85, -89), passes=50, scope=(2, 1), rail=2.49,
                      standby=("2026-12-05 15:39", "2026-12-05 18:16"),                  # laptop in standby, run frozen (Kernel-Power 506/507)
                      wiring=["Pluto TX", "2 x ZX60-P103LN+ 5.00 V\n4 x ZX60-P162LN+ 4.00 V", "ZFRSC-42-S+\nB + F | H, 10 dB pads",
                              "ZX05-30W-S+ IF\nscope CH2", "OPA2356 stage\n±2.49 V, scope CH1", "Icepi Zero ADC\ndac_vt_capture.sv"],
                      png="pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png")]

# Extra tests on the same chain (Sorin, 6 Dec 11:06: "whatever data and testing you find valuable"). Each block: d (25 MS/s / 2^d), reps
# (records per point), points (Pluto dBm or "off", MHz); "off" at f: the tone is set at f, then switched off, so the Pluto LO stays at f - 1 MHz
F4 = (1130, 1180, 1230, 1280)
ICEPI_PD_BLOCK_RUNS = [dict(tag="20261206_pd_pluto_icepi_adc_noise_ripple_level_freq_fine", day="6 Dec 2026", serial="DP0525LR", vt=144,
                            blocks=[dict(name="full_rate", d=0, reps=20, points=[("off", 1230)] + [(L, f) for L in (-45, -68) for f in F4]),
                                    dict(name="ripple_vs_lo", d=0, reps=5, points=[("off", f) for f in range(1080, 1381, 50)]),
                                    dict(name="long", d=10, reps=10, points=[("off", 1230), (-45, 1230), (-45, 1180)]),
                                    dict(name="level_fine", d=6, reps=3, points=[(L, f) for L in range(-58, -81, -1) for f in F4 + (1330,)]),
                                    dict(name="freq_fine", d=6, reps=3, points=[(-45, round(1200 + 0.1 * i, 1)) for i in range(101)])],
                            wiring=ICEPI_PD_RUNS[0]["wiring"],
                            png="pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png")]

# Where the 1.178 / 1.250 MHz lines on the ADC enter (6 Dec blocks: fixed, whatever the Pluto LO, tone or level): at each point
# (Pluto dBm or "off", MHz) `reps` times one scope acquisition of the stage input and output (ch: (input, output), x10 probes,
# tdiv s/div, each zoomed onto its ripple) and then one ADC record at 25 MS/s; gain: the stage's measured gain (4 Dec CGR-201 sweep);
# night: the ICEPI_PD_RUNS row whose tone-off records track the line's frequency through the night
ICEPI_PD_RIPPLE_RUNS = [dict(tag="20261206_pd_ripple_stage_input_output_scope_and_icepi_adc", day="6 Dec 2026", serial="DP0525LR", vt=144,
                             night="20261205_pd_pluto_levels_opa2356_icepi_adc",
                             ch=(2, 1), tdiv=20e-6, reps=5, gain=19.06, points=[("off", 1230), (-45, 1230), (-45, 1180)],
                             wiring=["Pluto TX", "2 x ZX60-P103LN+ 5.00 V\n4 x ZX60-P162LN+ 4.00 V", "ZFRSC-42-S+\nB + F | H, 10 dB pads",
                                     "ZX05-30W-S+ IF\nscope CH2 (×10)", "OPA2356 stage\n±2.49 V, scope CH1 (×10)", "Icepi Zero ADC\n25 MS/s"],
                             png="pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png")]

# The closed loop's two lookup tables, built from the runs above: pd = the ICEPI_PD_RUNS row (every pass and every Pluto level
# from `floor` dBm up, where the amplifier chain limits), vco = the ICEPI_VCO_RUNS row; readable = the stretch where the ADC
# code still rises at least `keep` times its centre slope; csv = (ADC code -> frequency, DAC code -> VCO frequency, the two
# combined: ADC code -> DAC code -> frequency out)
# Frequency read back through the Icepi Zero ADC (Sorin's 19 Nov method, plot_pd_x_uncertainty): lookup = median of every reading
# at levels top..floor; each level's median over passes read back on it, minus the Pluto frequency; sets: (top, threshold) dBm
ICEPI_PD_READBACK_RUNS = [dict(tag="20261210_pd_read_back_through_icepi_adc", day="5–6 Dec 2026", pd="20261205_pd_pluto_levels_opa2356_icepi_adc",
                               lookup=(-36, -58), keep=0.5, show=(-36, -45, -54, -58, -63, -68), sets=((-36, -54), (-36, -58), (-36, -63)),
                               png="pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png")]

ICEPI_LUT_RUNS = [dict(tag="20261207_lut_icepi_adc_code_and_dac_code_to_frequency", day="7 Dec 2026", floor=-58, keep=0.5,
                       pd="20261205_pd_pluto_levels_opa2356_icepi_adc", vco="20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes",
                       csv=("lut_icepi_adc_code_to_pd_frequency_5dec2026.csv", "lut_icepi_dac_code_to_vco_frequency_5dec2026.csv",
                            "lut_icepi_adc_code_to_dac_code_combined_7dec2026.csv"),
                       png="lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png")]

# lo, hi: CGR volts (calibrated) swept up then down in steps of `step` codes; rail: measured supply (offset = -rail Rf/Ro)
RUNS = [dict(tag="20261204_opa2356_transfer_cgr201", day="4 Dec 2026", lo=-0.30, hi=0.35, step=2, ch_in=2, ch_out=1, probe=10, rail=2.55,
             wiring=BENCH_CGR, desc="CGR-201 straight into the stage input (Pluto unplugged), DC steps up then down",
             png="opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png"),
        # adc: the Icepi Zero (USB serial number) running Jason Gallicchio's capture.sv, decimation d (25 MS/s / 2^d)
        dict(tag="20261204_opa2356_cgr201_to_icepi_adc", day="4 Dec 2026", lo=-0.30, hi=0.35, step=2, ch_in=2, ch_out=1, probe=10, rail=2.55,
             adc=dict(serial="DP0525LR", d=6), wiring=BENCH_CGR + ["Icepi Zero AD9280\nADC IN (left SMA)\ncapture.sv, 390.6 kS/s"],
             desc="CGR-201 into the stage, stage output to the Icepi Zero ADC and scope CH1, DC steps up then down",
             png="opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png")]
