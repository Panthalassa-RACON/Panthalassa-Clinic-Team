# 20261205_pd_pluto_levels_opa2356_icepi_adc_first_try_stopped_usb_hub_lost_adc_bytes

First try of the run `20261205_pd_pluto_levels_opa2356_icepi_adc` (row in `pd_opamp_fpga_adc/stage_runs.py`, `ICEPI_PD_RUNS`),
5 Dec 2026, clinic Windows computer (Sorin's bench, Claude's script `capture_pd_pluto_to_icepi_adc.py`, earlier version).
Same chain as the full run: Pluto TX -> 2 x ZX60-P103LN+ (5.00 V) -> 4 x ZX60-P162LN+ (4.00 V) -> ZFRSC-42-S+ splitter -> cables B + F
on one side and H on the other, each through a 10 dB pad -> ZX05-30W-S+ mixer IF -> OPA2356 stage (+-2.49 V) -> Icepi Zero ADC IN,
FPGA design `pd_opamp_fpga_adc/fpga/dac_vt_capture.sv` (DAC held at code 144 on the VCO Vt).

**Stopped after 15 points; do not use for results.** The Icepi Zero and the SDS1104X-E were both on a USB hub. ADC records of
16384 bytes came back short (one to three tries per point), and the script then stopped on "no complete ADC record in 3 tries".
The scope did not answer at all (scope columns NaN). Sorin moved the scope and the Icepi Zero to the laptop's own USB ports and
the full run was restarted with 10 tries per record (NaN row if all fail).

Kept because its readings differ from the full run taken minutes later: tone off ADC 176.6 here against 163.7 in the full run,
and at -36 dBm, 1080 MHz, ADC 74.3 here against 65 there. Between the two, cables were replugged and the scope was attached to the
stage; which of these moved the reading is not known (not measured).

Files: `points.csv` (columns t_unix, pass, level_dbm, freq_mhz, att_db, adc_mean, adc_sd, adc_min, adc_max, adc_p1, adc_p99,
scope_in_v, scope_out_v, adc_tries), `capture.log` (the script's output, with the error). No ADC record file: the run stopped
before the end of its first pass. Raw data on the clinic Windows computer; backup in D:\Panthalassa Backup.
