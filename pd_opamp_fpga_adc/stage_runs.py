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

# lo, hi: CGR volts (calibrated) swept up then down in steps of `step` codes; rail: measured supply (offset = -rail Rf/Ro)
RUNS = [dict(tag="20261204_opa2356_transfer_cgr201", day="4 Dec 2026", lo=-0.30, hi=0.35, step=2, ch_in=2, ch_out=1, probe=10, rail=2.55,
             wiring=BENCH_CGR, desc="CGR-201 straight into the stage input (Pluto unplugged), DC steps up then down",
             png="opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png"),
        # adc: the Icepi Zero (USB serial number) running Jason Gallicchio's capture.sv, decimation d (25 MS/s / 2^d)
        dict(tag="20261204_opa2356_cgr201_to_icepi_adc", day="4 Dec 2026", lo=-0.30, hi=0.35, step=2, ch_in=2, ch_out=1, probe=10, rail=2.55,
             adc=dict(serial="DP0525LR", d=6), wiring=BENCH_CGR + ["Icepi Zero AD9280\nADC IN (left SMA)\ncapture.sv, 390.6 kS/s"],
             desc="CGR-201 into the stage, stage output to the Icepi Zero ADC and scope CH1, DC steps up then down",
             png="opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png")]
