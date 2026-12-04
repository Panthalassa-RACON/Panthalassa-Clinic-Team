# 20261204_icepi_dac_to_adc_loopback

Icepi Zero AD9708 DAC OUT cabled straight to its AD9280 ADC IN, Jason Gallicchio's loopback.sv (tutorial 1.07), 4 Dec 2026. records.npz: one array per mode, records x 16384 ADC codes at 25 MS/s; sample i was taken at n = i. r: DAC code k for n = 64k..64k+63; s: DAC 32 for n mod 1024 < 512, else 224; p: 10-bit LFSR, HI/LO per sample. Records per mode: {'r': 200, 's': 50, 'p': 50}. Taken by capture_icepi_loopback.py, plotted by plot_icepi_loopback.py.
