# lo_buffer_test/: LO buffer amplifier Mini-Circuits ZX60-14012L-S+, gain and compression (12 Oct 2026)

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). Taken on the clinic Windows computer (Sorin) on 12 Oct 2026. Website: LO buffer tab.

**Setup:** Pluto TX → amplifier (12.0 V from an Agilent E3630A) → SSA3021X. Run A: the Pluto straight into the analyzer; run B: through the
amplifier; gain = B − A at the same Pluto setting. Only 1.0–1.2 GHz: the Pluto cannot reach the 8.3 GHz LO.

**Result (measured, 1.0–1.2 GHz):**
- Gain 10.0–11.4 dB, mean 10.7 dB (datasheet: 11.03 dB at 1 GHz, 9 dB minimum); 0.28 dB spread over 5 repeats at 1.1 GHz.
- Output at 1 dB compression +8.2 dBm (1000 MHz), +8.4 dBm (1100 MHz), about +9 dBm (1200 MHz), with the Pluto level measured alone as the
  input. That is 0.6–0.8 dB under the datasheet minimum (+9 dBm; +11 typical) at 1000 and 1100 MHz.
- Supply 0.06 A at 12.0 V. Second harmonic −22 dBc at +9.1 dBm out (the Pluto's own harmonic included). No lines with no input.
- The Pluto's line near 3 × LO, 10–16 dB under the tone, was amplified too; the readings are at the tone frequency only.
- Not run: gain and compression at 8.3 GHz. The 8.3 GHz levels through the buffer from the ADF5355 (31 Oct) are on the LO buffer tab and in
  `../adf5355/README.md`.

| File | What it is |
|---|---|
| `runA_direct_20261012.csv`, `runA_direct_freq_20261012.csv` | Pluto alone into the analyzer (run A), at four attenuations and across 1.0–1.2 GHz |
| `runB_amp_20261012.csv` | Through the amplifier (run B) |
| `compression_20261012.csv` | Compression: Pluto attenuation 40 → 0 dB at 1000, 1100, 1200 MHz, input taken from the Pluto setting |
| `compression_corrected_20261012.csv`, `lo_buffer_compression_corrected.png` | **Use these:** the same with the Pluto level measured alone as the input; written by `../pluto_characterization/analyze_pluto.py` |
| `amp_output_no_signal_20261012.csv` | Amplifier output with no input, 0–2.1 GHz |
| `plot_lo_buffer.py` → `lo_buffer_gain.png` | Gain against frequency, and output against input at 1100 MHz |
| `lo_buffer_compression.png` | Compression with the assumed input. The script that drew it is not in the repository (not known) |

The script that took the readings is not in the repository (not known). `plot_lo_buffer.py` and `analyze_pluto.py` also write a copy of their
plot into the old `phase_detector_calibration/site/img/`; left as is (the tidy-up says to change only the README here). Raw data: these CSVs are
the readings; nothing else exists.
