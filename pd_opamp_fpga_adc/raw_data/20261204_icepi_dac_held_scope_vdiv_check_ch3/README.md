# 20261204_icepi_dac_held_scope_vdiv_check_ch3

Scope consistency check, 4 Dec 2026: Icepi Zero AD9708 DAC OUT (right SMA) -> SMA-BNC -> SDS1104X-E CH3, 1 Mohm, DC, ATTN 1, 2 ms/div, 70k points (wiring as 20261204_icepi_dac_dc_codes_scope_ch3). fpga/dac_dc.sv holds DAC codes 0, 63, 128, 192, 193, 255; each held level is read twice at every V/div from 0.02 to 1 V/div whose offset can reach it (offset = minus the level from a 1 V/div frame). The spread across V/div at one held code is the scope's own range and offset error.

Columns: dac_code, repeat, scope_vdiv, scope_offset_v, volts, sd_v, clipped. Taken by check_scope_vdiv_dac_held.py.
