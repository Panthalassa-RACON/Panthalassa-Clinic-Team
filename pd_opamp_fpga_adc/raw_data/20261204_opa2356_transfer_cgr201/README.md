# 20261204_opa2356_transfer_cgr201

CGR-201 straight into the stage input (Pluto unplugged), DC steps up then down (4 Dec 2026).

Wiring, left to right: Syscomp CGR-201 Output BNC, DC steps (unit C2BJ0VL, COM8) -> stage input PD_IN R2 1M to GND, R1 100 to pin 3 scope CH2, x10 probe -> OPA2356 stage, window Rf 18k, Rg 1k, Ro 82k +-2.55 V from E3630A -> Rs 47 ohm, ADC_IN scope CH1, x10 probe

Columns: t_s, direction, cgr_code, cgr_cal_v, vin_v, vin_sd_v, vin_scope_vdiv, vout_v, vout_sd_v, vout_scope_vdiv. vin and vout are x10-probe volts (scope at ATTN 1, scaled by 10), both from the same 28 ms frame (2 ms/div, 70k points, 2.5 MSa/s); sd is that frame's rms noise; scope_vdiv is the V/div at the scope input. frames.npz holds every fine frame as int8 codes with its V/div and offset (volts = codes x vdiv / 25 - offset, times the probe factor). Taken by sweep_opa2356_transfer.py; plotted by plot_opa2356_transfer.py.
