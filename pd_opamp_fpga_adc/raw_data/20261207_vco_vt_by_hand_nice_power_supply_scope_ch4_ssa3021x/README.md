# 20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x

Crystek CVCO55BE-0800-1600 VCO on a CEVAL-055 board, 7 Dec 2026. Vt IN from a NICE-POWER bench supply turned by hand by Sorin (current limit 10 mA, kept at or below 12.0 V); Vcc IN 11.0 V, 0.02 A; RF OUT into the SSA3021X RF input. SDS1104X-E CH4 on Vt (Pomona clips at the supply-to-Vt joint, x10 probe, ATTN 10, 1 Mohm DC, 20 MHz limit, 2.0 V/div, offset -6.0 V, 1 ms/div); Vt is the scope's own mean (PAVA MEAN) read before and after each frequency reading. Frequency: one 600-1500 MHz single sweep, then one 4 MHz sweep on its peak (RBW 30 kHz); the trace maximum refined by a parabola (instruments/ssa3021x.py). Rows where vt_before and vt_after differ were read while the knob moved.

Columns: t_unix, vt_before_v, vt_after_v, f_wide_hz, f_hz, p_dbm. 670 rows. Taken by capture_vco_vt_by_hand_scope_ssa3021x.py. Raw data on the clinic Windows computer; backup in D:\Panthalassa Backup.

## Notes on this run (Claude for Sorin, 7 Dec 2026)

- Sorin turned the NICE-POWER supply by hand: 0 V, a brief rise to 9.6 V and back at 19:23, then up slowly to 12.1 V (the test's ceiling;
  the datasheet allows 0.5-19.0 V), then down to 0 V, pausing at steps. Current limit 10 mA; the supply showed 0 A on Vt throughout.
- Vcc: 11.002 V at 0.020 A the whole time (Sorin; datasheet 11.0-12.0 V, 15 mA typical, 30 mA maximum).
- Scope against the supply's display (Sorin): display 1.05 V, scope 1.065 V; display 5.03 V, scope 5.14 V (scope 2.4 % higher). Sorin trusts
  the scope; the analysis uses the scope's Vt. Below 4 V it agrees with the 5 Dec DAC sweep (DAC calibrated on the scope, 4 Dec).
- The scope's mean comes back to 10 mV below 10 V and 100 mV above, about 0.7 and 7 MHz there.
- At a held Vt the frequency still moves by a few MHz (at 5.14 V: 1010-1016 MHz; at 1.07 V: 779.9-780.8 MHz), and the tone's peak in the
  4 MHz sweep reads -12 to -22 dBm above 5 V (+5 dBm on 5 Dec with the DAC). Guess, not measured: noise from the supply on Vt spreads the tone.
- Script's README text above; these notes added afterwards. Plot: plot_vco_vt_by_hand_ssa3021x.py.
