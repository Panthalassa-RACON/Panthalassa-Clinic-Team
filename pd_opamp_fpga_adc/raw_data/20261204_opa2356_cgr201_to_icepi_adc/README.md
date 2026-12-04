# 20261204_opa2356_cgr201_to_icepi_adc

CGR-201 into the stage, stage output to the Icepi Zero ADC and scope CH1, DC steps up then down (4 Dec 2026).

Wiring, left to right: CGR-201 DC source -> Stage input (PD_IN) scope CH2, ×10 probe -> OPA2356 stage Rf 18 kΩ, Rg 1 kΩ, Ro 82 kΩ ±2.55 V (E3630A) -> Rs 47 Ω → ADC_IN scope CH1, ×10 probe -> Icepi Zero AD9280 ADC IN (left SMA) capture.sv, 390.6 kS/s

Columns: t_s, direction, cgr_code, cgr_cal_v, vin_v, vin_sd_v, vin_scope_vdiv, vout_v, vout_sd_v, vout_scope_vdiv, adc_code_mean, adc_code_sd. vin and vout are x10-probe volts (scope at ATTN 1, scaled by 10), both from the same 28 ms frame (2 ms/div, 70k points, 2.5 MSa/s); sd is that frame's rms noise; scope_vdiv is the V/div at the scope input. frames.npz holds every fine frame as int8 codes with its V/div and offset (volts = codes x vdiv / 25 - offset, times the probe factor); adc holds each point's 16384 Icepi Zero ADC codes (capture.sv, d = 6), recorded so that the record ends as the scope frame freezes. Taken by sweep_opa2356_transfer.py; plotted by plot_opa2356_transfer.py.

The script stopped writing this README at the Omega sign (Windows cp1252, fixed); README and SHA256SUMS were written afterwards with the same text by Claude, 4 Dec. The CGR-201 was left at 0 V by the script.
