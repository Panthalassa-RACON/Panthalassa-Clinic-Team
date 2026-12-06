# 20261205_pd_pluto_levels_opa2356_icepi_adc

5 Dec 2026, clinic Windows computer (Sorin's bench, Claude's script). Pluto TX -> 2 x ZX60-P103LN+ (5.00 V) -> 4 x ZX60-P162LN+ (4.00 V) -> ZFRSC-42-S+ splitter -> cables B + F on one side and H on the other, each through a 10 dB pad -> ZX05-30W-S+ mixer (phase detector) IF -> OPA2356 stage (Rf 18k, Rg 1k, Ro 82k, +-2.49 V) -> Icepi Zero AD9280 ADC IN. Scope SDS1104X-E CH2 on the stage input, CH1 on the stage output (x10 probes, scope ATTN 10, 1 Mohm, DC; mean from PAVA? MEAN). FPGA: pd_opamp_fpga_adc/fpga/dac_vt_capture.sv, DAC (VCO Vt) held at code 144; each point one record of 16384 ADC codes at 25 MS/s / 2^6 = 390.6 kS/s (41.9 ms), 0.05 s after the Pluto tone was set. Each pass: 10 records with the tone off (Pluto at -89.75 dB, LO still running), then Pluto levels -36, -40, -45, -50, -54, -58, -63, -68, -72, -76, -81, -85, -89 dBm (attenuation from pluto_characterization/pluto_map_table.csv, run_pd_cable.att_for, never above -36 dBm) over 1080-1380 MHz in 1 MHz steps, up for the 1st, 3rd, ... level and down for the others.

points.csv columns: t_unix, pass, level_dbm, freq_mhz, att_db, adc_mean, adc_sd, adc_min, adc_max, adc_p1, adc_p99, scope_in_v, scope_out_v, adc_tries. adc_pass_NNN.npy: every record of pass NNN in points.csv order (uint8, points x 16384). Taken by capture_pd_pluto_to_icepi_adc.py. Raw data on the clinic Windows computer; backup in D:\Panthalassa Backup.

## Notes on this run (Claude for Sorin, 6 Dec 2026)

- Passes: 19 complete passes, 0–6 (5 Dec 15:29–23:21) and 8–19 (5 Dec 23:39 to 6 Dec 11:21), 3923 points each. Pass 7 holds one tone-off record only: the sweep was stopped at 23:21 on 5 Dec for the 5-pass VCO rerun
  (`raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes/`) and resumed with `--resume` at 23:39 as pass 8.
  The run was stopped on purpose at the end of pass 19 (a STOP file), so pass 20 holds one tone-off record only.
- The laptop went into standby from 15:39 to 18:16 on 5 Dec, during the −50 dBm sweep of pass 0 (Windows Kernel-Power events 506, 507).
  The run froze and the Pluto connection reset once on waking. Every reading after the wake is about 1.5 codes higher than before; the ADC
  still agrees with the scope, so the change is in the chain (cause not measured).
- Failed points: 6 of 74539 (adc_tries 10, NaN). Short records were retried: 0.15 retries per point on average, rising from 0.10
  in the evening to 0.26 in pass 15 (06:00–07:17), cause not measured.
- ADC − SDS1104X-E on the stage output (4 Dec ADC fit, code = 126.54 + 25.26 V): −0.71 ± 0.32 codes over 74483 points.
- Between passes, the same level and frequency: median sd 0.47 codes.
- Drift: the mean over −36 to −63 dBm and 1130–1280 MHz moved from +0.45 codes (passes 1–5, evening of 5 Dec) to −0.68 codes (passes 16–19, morning of 6 Dec) against the mean of all passes, with a step of about 0.5 code between passes 15 and 16 (about 07:17); the tone-off reading from 164.0 to 162.3.
  Cause not measured (guess: temperature of the amplifier chain or the stage).
- Extra tests on the same wiring right after this run: `raw_data/20261206_pd_pluto_icepi_adc_noise_ripple_level_freq_fine/`.
