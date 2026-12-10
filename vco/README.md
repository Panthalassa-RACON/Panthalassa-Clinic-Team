# vco/: start here for the VCO (Crystek CVCO55BE-0800-1600 on a CEVAL-055 board)

Written 9 Dec 2026 by Sorin's Claude (tidy-up round 1). This folder holds the 4 Oct hand readings, moved here from `measurements/vco/` and
`data/`. The rest of the VCO data stays where it was taken; this page links to all of it. Website: VCO tab, and the Icepi Zero tab for 5–7 Dec.

## Current answer

| Quantity | Measured | Datasheet (`../datasheets/CVCO55BE-0800-1600.pdf`, Rev J) | File |
|---|---|---|---|
| Vt for 1.0 GHz | 4.83 V (4 Oct), 4.93 V (7 Dec) | 5.1 V (straight line between the typical curve's 0.5 V and 9.5 V markers) | `VCO_absolute_accuracy_corrected.csv`; 7 Dec `points.csv` |
| Vt for 1.2 GHz | 7.75 V (4 Oct), 7.86 V (7 Dec) | 8.9 V (same line) | same |
| Vt for the phase detector's band, 1089–1290 MHz | 6.34–9.14 V (7 Dec) | | 7 Dec `points.csv` |
| Frequency at 0.5 V / 9.5 V | 751–754 MHz / 1323 MHz (4 Oct) | 755.5 MHz / 1232.4 MHz (typical-curve markers) | `VCO_absolute_accuracy_corrected.csv` |
| Slope in 1.0–1.2 GHz | 68 MHz/V (4 Oct), 67.8 MHz/V (7 Dec) | 60 MHz/V typical | same |
| Output power in 1.0–1.2 GHz | +4.8 to +7.4 dBm (6 Oct). About +5 dBm at 758–940 MHz (5 Dec). The 7 Dec readings, −12 to −22 dBm above 5 V, are not the output power: the tone was spread over a few MHz (guess, not measured: supply noise on Vt) | +3.0 min, +7.5 typ, +12.0 max dBm | 6 Oct: `Attenuation tracker.xlsx` (not in git, see below) |
| Step response | frequency 10–90 % in 100–176 ns, following the 145 ns drive edge with 0–12 ns lag: limited by the drive, not the VCO. Delay, tuning pin to frequency, 26 ns | | `../vco_rise_time/` |
| Repeatability, drift | 0.10 MHz at a fixed voltage; 59 kHz rms over 74 min, no trend (10 Oct) | | `../phase_detector_calibration/` (run3, drift) |
| Supply | Vcc 11.0 V at 0.020 A (7 Dec) | 11.0–12.0 V, 15 mA typ, 30 mA max; pushing 2.0 MHz/V max | 7 Dec README |
| Vt input capacitance | not measured | 47 pF max | |

**Point to note (task 5 of the tidy-up):** our VCO needs **4.8 to 7.9 V for 1.0 to 1.2 GHz**; the design drawing
(`documentation/racon_draft_design01b_drawing.pdf`) says **6 to 9.5 V**. The two measurements, two months apart, agree within 0.1 V. The drawing's
datasheet's typical curve gives about 5.1 to 8.9 V. Our unit tunes at 68 MHz/V against 60 MHz/V typical, so another unit can need a different range (suggestion: design the Vt driver for the datasheet's whole 0.5–19 V, or at least up to about 9.5 V).
The Icepi Zero DAC as wired on 5 Dec reaches only 758–940 MHz (Vt up to about 3.9 V); for this unit the PCB's Vt driver must reach at least 9.2 V.

**Which file to use:**
- 0–10 V, whole band: `VCO_absolute_accuracy_corrected.csv` (4 Oct, two takes 10 s apart, ±1.34 MHz readout step). The 7 Dec
  run (`points.csv`, 670 readings 0–12.1 V, Vt read on the scope) confirms it, and is the finer data set.
- 0–3.5 V in 0.02 V steps: `../phase_detector_calibration/phase_detector_calibration_run3_cleanDC_0p02V_steps.csv` (10 Oct, 176 voltages).
- Icepi DAC code to frequency: `../pd_opamp_fpga_adc/lut_icepi_dac_code_to_vco_frequency_5dec2026.csv` (5 Dec, 758–940 MHz only).

## What is here

| File | What it is |
|---|---|
| `vco_hand_readings_20261004.csv`, `.png` | Sorin's hand readings of 4 Oct: bench supply on Vt, VCO straight into the spectrum analyzer, read at once and after 10 s (was `data/VCO tests - absolute accuracy 10_4_2026.csv`). Plot by `../phase_detector_calibration/plot_data_gaps.py` |
| `VCO_absolute_accuracy_raw.csv` | The same readings, as typed for `plot_vco_accuracy.py` |
| `plot_vco_accuracy.py` → `VCO_absolute_accuracy_corrected.csv`, `VCO_tuning_and_uncertainty.png`, `VCO_absolute_accuracy.png` | Measured against the straight line 0.8 GHz + 60 MHz/V, with the analyzer's readout step as the error bar |

## VCO data elsewhere

| Where | What | Dates |
|---|---|---|
| `../vco_rise_time/` | Step response (CGR-201 square wave on Vt, VCO on the SDS1104X-E), static tuning from the scope | 10 Oct |
| `../phase_detector_calibration/` | Computer sweep 0–3.5 V (run3), 74-minute drift (`drift/`), analyzer power readings, `plot_vco_lut.py` → `vco_frequency_vs_voltage.png` | 10 Oct |
| `../pd_opamp_fpga_adc/` | Icepi DAC on Vt, two sweeps (5 Dec); Vt by hand 0–12 V on a bench supply, scope on Vt (7 Dec); lookup-table plot | 5–7 Dec |
| `../datasheets/CVCO55BE-0800-1600.pdf` | Crystek datasheet, Rev J (17 Sep 2025) | |

## Raw data

Not all in git:
- The 6 Oct power readings: `Attenuation tracker.xlsx` (sheet "VCO Power"), and the 4 Oct workbook `VCO tests.xlsx`.
  Both are in Sorin's engineering notes on the clinic Windows computer:
  `C:\Users\Sorin\Downloads\Engineering notes-20261010T221011Z-1-001\Engineering notes\Experimental Data`.
  The VCO tab's plots `comp_vco_power.png` and `comp_vco_tuning.png` are drawn from them by `../phase_detector_calibration/plot_component_notes.py`.
- The 5 and 7 Dec readings: `../pd_opamp_fpga_adc/raw_data/2026120*_vco_*/`. On GitHub there is a README and SHA256SUMS for each; the data
  is on the clinic computer and `D:\Panthalassa Backup`.
