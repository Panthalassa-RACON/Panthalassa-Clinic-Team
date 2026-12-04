# 20261204_icepi_dac_dc_codes_scope_ch3_first_try_slow_stopped

First try of the Icepi Zero DAC code -> volts DC run (row 20261204_icepi_dac_dc_codes_scope_ch3), 4 Dec 2026. Valid readings, but
slow: scope_zoom.Tracker took about 8 s per code (below 0.2 V/div the scope offset reaches only +-2 V, so outer codes clipped and
fell back to a coarse frame each time). Stopped by Claude after 51 of 512 codes (process killed, so the DAC stayed at its last code
until the rerun). Rerun with one aimed frame per code under the original tag. Columns as there; log next to it.
