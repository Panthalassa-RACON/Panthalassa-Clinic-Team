# 20261204_icepi_dac_dc_codes_scope_ch3

Icepi Zero AD9708 DAC OUT (right SMA) into SDS1104X-E CH3 through an SMA-BNC cable, 1 Mohm, DC, ATTN 1, 4 Dec 2026. FPGA: pd_opamp_fpga_adc/fpga/dac_dc.sv (holds the code sent over the serial port; uses Jason Gallicchio's uart.sv and pin file). Codes 0..255 up, then 255..0 down. Each point: 2 ms/div (28 ms frame), 70k points, one frame aimed at the level expected from the previous code (30.7 mV per code), at the finest V/div whose +-4 div hold it +-60 mV with the offset in reach (+-2 V below 0.2 V/div), widened if it clips (V/div per point in scope_vdiv, widenings in clip_retries).

Columns: t_s, direction, dac_code, volts, sd_v, scope_vdiv, clip_retries. Taken by capture_icepi_dac_dc.py; plotted by plot_icepi_dac_dc.py.
