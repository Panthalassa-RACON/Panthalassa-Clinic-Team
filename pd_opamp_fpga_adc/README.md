# Phase detector -> OPA2356 -> Icepi Zero ADC

**Goal (Sorin, 3 Dec 2026):** read the phase detector's DC output on the FPGA's ADC instead of the scope. This sets up the real calibration: sweep the input frequency, record the FPGA's ADC codes, and use them as the look-up table.

## Status (9 Dec 2026, from the 4–7 Dec measurements below; written in the tidy-up)

- **Done:** stage built by Sorin (4 Dec): gain 19.06 V/V, offset −0.657 V, linear for −97 to +167 mV in. Icepi Zero DAC (30.71 mV/code,
  −3.92 to +3.91 V) and ADC calibrated. Phase detector (pad10hfp2) read through the stage on the ADC overnight, 19 passes: readable
  1089–1291 MHz (codes 67–183), 0.58 code/MHz (1.7 MHz per code), the same from −36 to −63 dBm, repeats within 0.47 code. Lookup tables of 7 Dec.
- **The loop cannot close yet:** the DAC drives the VCO only to 940 MHz (Vt up to 3.9 V); the phase detector's band needs Vt 6.3–9.2 V
  (measured 7 Dec). An amplified, level-shifted Vt drive is planned, not built.
- **Open:** the stage's ±2.4 V output limit cuts the window at about 1295 MHz (full-band version, gain 9.2, not built); a 1.178/1.250 MHz
  ripple comb already on the stage input (source not known); readings 1.5 codes higher after the laptop's standby (cause not measured);
  DAC linearity needs a meter.
- **Raw data:** every `raw_data/<YYYYMMDD>_<test>/` folder has its README and SHA256SUMS on GitHub; the data itself (points.csv, .npz, .npy)
  is on the clinic Windows computer only, in this folder, except the small `points.csv` files of 4–7 Dec (under 100 kB each), added to git on 9 Dec 2026 with `git add -f`. The 5–6 Dec levels run's table (74,539 rows) is there since 12 Dec as `points.csv.gz` (1.6 MB). Copies on `D:\Panthalassa Backup` (a separate USB drive, behind since 9 Dec) and, complete up to 10 Dec, on the 4 TB drive.

## The chain

```
mixer IF port (PD out) -> BNC tee -> SDS1104X-E CH1 (1 MΩ)
                                  -> OPA2356 stage -> AD9280 ADC IN SMA -> adapter -> Icepi Zero (ECP5)
                                                   -> USB-C "Flash" port (FTDI) -> laptop
```

The phase detector setup itself is unchanged (pad10hfp2): 10 dB pads, cable H on LO, cables B and F on RF, LO 8170 MHz planned.

## The op-amp stage (window version, built first)

- **Parts:** OPA2356 on a SOIC-8 to DIP-8 adapter, powered at ±2.50 V from the E3630A's ±20 V outputs.
- **Circuit:** non-inverting, with gain 1 + Rf/Rg + Rf/Ro = 19.22 and an offset of −2.5 V × Rf/Ro = −0.549 V.
  - Rf 18 kΩ, Rg 1 kΩ, Ro 82 kΩ to +2.5 V.
  - Input: R1 100 Ω with C1 100 pF to GND, and R2 1 MΩ to GND on the detector side.
  - Output: Rs 47 Ω into the coax.
- **Transfer:** Vout = 19.22 Vpd − 0.549 V, so ADC code ≈ 112.8 + 487 Vpd.
  - Linear for Vpd from −89 to +146 mV.
  - The measured 1130–1330 MHz window at −36 to −63 dBm (−63 to +121 mV) lands on codes 82 to 172.
- **Resolution:** one ADC code is 39.5 mV at the ADC, which is 2.05 mV at the detector, or about 2.3 MHz at the measured 0.91 mV/MHz.
  - The OPA2356's 5 V total supply reaches only about 114 of the ADC's 256 codes.
  - To reach ±1 MHz, average the ~17 samples in each 680 ns pulse (this needs noise of at least about one code), or use a wider-swing amplifier or a finer ADC later.
- **Full-band version:** Rf 8.2 kΩ and no Ro. That gives gain 9.2 and ±245 mV.

## The FPGA board

- **Hardware:** Jason Gallicchio's stack (https://github.com/gallicchio/icepi-zero-dac-adc): Icepi Zero, his adapter board, and the AD9280/AD9708 module.
- **ADC:** −5.0 V gives code 0 and +5.06 V gives code 255 (code = 126.7 + 25.35 V). It runs at 25 MS/s and has 7.1 effective bits.
- **Which SMA is which:** hold the stack with its USB ports toward you. ADC IN is the left SMA, DAC OUT the right.
- **Pins:** the AD0–AD7 and DA0–DA7 pins are the converters' digital lines to the FPGA, not analog inputs.
- **USB:** only the leftmost USB-C ("Flash") talks to the laptop. It shows up as an FTDI 0403:6015, COM7 in Windows.
- **Loading designs:** done from WSL Ubuntu-24.04.
  - The board is bound with usbipd; its bus ID moves with the USB socket (2-6 on 3 Dec, 3-2 on 4 Dec), so check `usbipd list`. Attach it with `usbipd attach --wsl --busid <id>`, which makes it `/dev/ttyUSB0`.
  - The tools are in `~/icepi-zero-dac-adc/tools/oss-cad-suite` inside WSL.

## Files

Run in this order, each with `[window|full]` (default window). Tools: KiCad 9.0.4, LTspice 26.0.2, Fritzing CD-548 (in `C:\Users\Sorin\tools\fritzing\app`).

| File | What |
|---|---|
| `opa2356_stage.py` | Design values and the reference netlist `NETS` that every drawing is checked against (`differences()`) |
| `make_kicad_schematic_opa2356_stage.py` | Writes the KiCad schematic from tables, then runs KiCad's ERC (0 violations), exports its netlist and checks it against `NETS`, and exports PDF/SVG/PNG into `kicad/` |
| `simulate_ltspice_opa2356_stage.py` | Runs LTspice on the netlist KiCad exported (so it tests the drawing): gain 19.214, offset −0.5486 V, output ±2.25 V at Vpd −89 / +146 mV |
| `make_fritzing_breadboard_opa2356_stage.py` | Writes the Fritzing breadboard (`fritzing/*.fzz`) from a table of holes in Sorin's letters. Before drawing, it checks with Fritzing's own strip map (Half_breadboard.fzp buses) that the board makes exactly `NETS`, one leg per hole, and that no body or label covers a hole in use. Fritzing exports the SVG; the PNG adds a white outline under the labels |
| `make_build_sheet_opa2356_stage.py` | One build sheet: KiCad schematic, Fritzing breadboard with where every lead goes, hole table, bench wiring |
| `opa2356_pd_to_icepi_adc_window_build_sheet_kicad_fritzing_3dec2026.png` | The build sheet, window version |
| `kicad/opa2356_pd_to_icepi_adc_window.kicad_sch` (and `.pdf`) | The schematic, opens in KiCad |
| `fritzing/opa2356_pd_to_icepi_adc_window_breadboard.fzz` | The breadboard, opens in Fritzing |
| `draw_opa2356_pd_to_adc_schematic_breadboard.py`, `opa2356_pd_to_icepi_adc_window_gain19.2_schematic_breadboard_3dec2026.png` | Superseded hand-drawn matplotlib version (Sorin, 3 Dec: use real circuit tools) |
| `stage_runs.py` | Run table for bench tests of the built stage: one row per run (sweep range, channels, probe, rails, wiring) |
| `cgr201_dc_windows.py` | DC-only CGR-201 control from Windows for this stage, −0.35 to +0.40 V (Sorin's exception, 4 Dec; see `CLAUDE.md` here and `REPO-STATUS.md`) |
| `sweep_opa2356_transfer.py` | Steps the CGR-201 over a run row, up then down, reading input (CH2) and output (CH1) from the same scope frame → `raw_data/<tag>/` |
| `plot_opa2356_transfer.py` | Transfer characteristic, deviation from the line, noise and setup for every run row → `opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png` |
| `capture_icepi_loopback.py`, `plot_icepi_loopback.py` | Icepi Zero DAC cabled to its own ADC (Jason Gallicchio's `loopback.sv`, `stage_runs.ICEPI_RUNS`) → `raw_data/20261204_icepi_dac_to_adc_loopback/` and `icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png` |
| `raw_data/20261204_icepi_dac_to_adc_loopback/` | 4 Dec loopback records: 200 staircase, 50 square-wave, 50 pseudo-random, 16384 codes each at 25 MS/s (records.npz, README, SHA256SUMS). Clinic computer only |
| `raw_data/20261204_opa2356_cgr201_to_icepi_adc/` | 4 Dec sweep with the stage output also on the Icepi Zero ADC (`capture.sv`, d = 6, 390.6 kS/s); the plot adds (d) input → ADC code and (e) the ADC's own calibration → `opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png` |
| `raw_data/20261204_opa2356_cgr201_to_icepi_adc_ground_lead_unplugged_do_not_use/` | First try of that sweep: a ground lead was off and the stage oscillated rail to rail once out of saturation. 97 points, stopped; kept with a README. Also the log of a restart whose first Icepi write hung (no data) |
| `fpga/dac_dc.sv`, `fpga/build.sh` | Our FPGA design: holds the DAC at the code sent over the serial port and echoes it. `build.sh` builds it in WSL against Jason Gallicchio's `uart.sv` and pin file (read only) into `~/clinic_fpga_build`; `bash build.sh dac_dc load` also loads it |
| `capture_icepi_dac_dc.py`, `plot_icepi_dac_dc.py` | DAC code → volts at DC (row in `stage_runs.ICEPI_DAC_RUNS`): codes 0–255 up and down, DAC OUT on scope CH3, zoomed reading → `icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png`. Replaces reading `loopback.sv`'s running staircase in zoomed windows, which failed: the scope's overdriven input took about 80 µs to recover (`raw_data/capture_20261204_icepi_dac_staircase_scope_ch3.log`). A first DC try with `scope_zoom.Tracker` took 8 s per code and was stopped after 51 codes (`raw_data/20261204_icepi_dac_dc_codes_scope_ch3_first_try_slow_stopped/`); the run now aims one frame per code from the previous code |
| `raw_data/20261204_icepi_dac_dc_codes_scope_ch3/` | 4 Dec DAC run: 512 held codes (0–255 up, then down) in 7 min (points.csv, README, SHA256SUMS). Clinic computer only |
| `check_scope_vdiv_dac_held.py`, `raw_data/20261204_icepi_dac_held_scope_vdiv_check_ch3/` | Holds DAC codes 0, 63, 128, 192, 193, 255 and reads each twice at every scope V/div that reaches it: shows the scope's own range and offset errors (about 12 mV between 0.2 V/div and the fine ranges at 2 V) |
| `raw_data/20261204_opa2356_transfer_cgr201/` | 4 Dec sweep, 350 points (points.csv, frames.npz, README, SHA256SUMS). On the clinic computer only (not in git); backup to `D:\Panthalassa Backup` pending. `..._check/` holds the 4 Dec 5-point checks (the first one read input and output seconds apart; superseded) |
| `fpga/dac_vt.sv` | `dac_dc.sv` with a floor: never below code 144 (+0.50 V, the VCO's minimum Vt). Used for the 5 Dec VCO sweep |
| `fpga/dac_vt_capture.sv` | Jason Gallicchio's `capture.sv` plus the DAC hold: in idle a hex digit d starts a record of 16384 ADC codes at 25 MS/s / 2^d, any other byte sets the DAC (not below 144) and is echoed. Lets the ADC read the phase detector while the DAC holds the VCO. Builds at 127 MHz; the memory read is a separate register so Yosys maps it to block RAM |
| `capture_vco_from_icepi_dac.py`, `plot_vco_from_icepi_dac.py` | VCO (CVCO55BE on CEVAL-055) tuned by the DAC, read on the SSA3021X (`instruments/ssa3021x.py`; row in `stage_runs.ICEPI_VCO_RUNS`) → `vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_5dec2026.png` |
| `raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x/` | 5 Dec VCO sweep: codes 144–255 up and down; pass 0 stopped at code 183 (USB bus reset when the scope was plugged in), pass 1 complete, pass 2 up and part of down, then stopped (one sweep asked for). points.csv, README, SHA256SUMS. Clinic computer only |
| `raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes/` | VCO rerun (Sorin, 23:15): 5 complete up/down passes 23:19–23:39 with `dac_vt_capture.sv` loaded, in a pause of the phase detector sweep → `vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png`. 758.24–939.95 MHz, up minus down 7 kHz rms, 4 kHz rms from the mean. Clinic computer only |
| `capture_pd_pluto_to_icepi_adc.py`, `plot_pd_pluto_to_icepi_adc.py` | Pluto → amplifiers → splitter → cables → mixer → stage → Icepi Zero ADC, 1080–1380 MHz at 13 Pluto levels, scope CH2/CH1 as a check (row in `stage_runs.ICEPI_PD_RUNS`) → `pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png` |
| `raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/` | Pluto sweep, 19 passes, 5 Dec 15:29 to 6 Dec 11:21 (passes 0–6, paused for the VCO rerun, resumed 23:39 as pass 8, stopped on purpose after pass 19; passes 7 and 20 are one tone-off record each): points.csv, adc_pass_NNN.npy (every record), README with run notes, SHA256SUMS. Clinic computer only |
| `icepi_adc.py`, `line_spectrum.py` | Shared: open the Icepi Zero (`dac_vt_capture.sv`) by USB serial number with the DAC at a code and read ADC records (retrying short ones); amplitude spectrum of records (Hann window) |
| `capture_pd_blocks_pluto_to_icepi_adc.py`, `plot_pd_blocks_pluto_to_icepi_adc.py` | 6 Dec extra tests on the same chain (row in `stage_runs.ICEPI_PD_BLOCK_RUNS`): 25 MS/s spectra tone off/on, tone off at each Pluto LO, Allan deviation, 1 dB level steps, 0.1 MHz steps → `pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png` |
| `raw_data/20261206_pd_pluto_icepi_adc_noise_ripple_level_freq_fine/` | Those tests, 6 Dec 11:22–11:32: points.csv (one line per record), one .npy per block, README, SHA256SUMS. 893 records, none lost. Clinic computer only |
| `capture_pd_ripple_scope_and_icepi_adc.py`, `plot_pd_ripple_scope_and_icepi_adc.py` | Where the 1.18/1.25 MHz ripple enters (row in `stage_runs.ICEPI_PD_RIPPLE_RUNS`): SDS1104X-E CH2 (stage input) and CH1 (output) from one acquisition, then an ADC record at 25 MS/s; the plot also tracks the 1.178 MHz line's frequency through the overnight tone-off records → `pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png` |
| `export_icepi_pd_adc_median_by_level.py` | Median ADC code per Pluto level and frequency over the 19 passes of 5–6 Dec → `pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv` (full-resolution table on GitHub; the 6 MB raw `points.csv` stays on the clinic computer). 9 Dec 2026 |
| `plot_pd_read_back_icepi_adc.py` | Phase detector frequency read back through the stage and ADC lookup against the Pluto frequency, ±2 MHz test (Sorin's 19 Nov method, reused), row in `stage_runs.ICEPI_PD_READBACK_RUNS` → `pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png`. −36 to −58 dBm within ±0.8 MHz over 1089–1291 MHz. 10 Dec 2026 |
| `plot_lookup_tables_icepi_adc_and_dac_vco.py` | The closed loop's lookup tables (row in `stage_runs.ICEPI_LUT_RUNS`, 7 Dec 2026): phase detector frequency → ADC code (median of the overnight sweep, Pluto −58 to −36 dBm; readable 1089–1291 MHz, codes 67–183), DAC code → VCO frequency (5 Dec rerun; 758–940 MHz) and the two combined (none overlap: all 117 codes pin at DAC 255) → `lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png`, `lut_icepi_adc_code_to_pd_frequency_5dec2026.csv`, `lut_icepi_dac_code_to_vco_frequency_5dec2026.csv`, `lut_icepi_adc_code_to_dac_code_combined_7dec2026.csv` |
| `capture_vco_vt_by_hand_scope_ssa3021x.py`, `plot_vco_vt_by_hand_ssa3021x.py` | VCO Vt from a NICE-POWER bench supply turned by hand by Sorin, 0–12 V (row in `stage_runs.VCO_VT_SUPPLY_RUNS`, 7 Dec 2026): reads only, SDS1104X-E CH4 mean on Vt before and after each SSA3021X reading; `--live` redraws during the run → `vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png`. The phase detector's 1089–1290 MHz needs Vt 6.3–9.2 V (scope), 72–67 MHz/V |
| `raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/` | That run, 7 Dec 19:22–19:37: points.csv (670 readings), README with run notes (scope reads 2.4 % above the supply's display; a few MHz of scatter at a held Vt and −12 to −22 dBm above 5 V, guess: supply noise), SHA256SUMS. Clinic computer only |
| `raw_data/20261206_pd_ripple_stage_input_output_scope_and_icepi_adc/` | That test, 6 Dec 11:32: records.npz, README, SHA256SUMS. Clinic computer only |
| `raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc_first_try_stopped_usb_hub_lost_adc_bytes/` | First try of that sweep, 15 points: through the USB hub, ADC records came back short and the scope did not answer. Kept with a README |
| `photos/bench_5dec2026_*.jpg` | Sorin's 7 bench photos of 5 Dec (on the site, Icepi Zero tab) |

Breadboard lettering: Sorin's board runs blue, red, rows a–e, rows f–j, blue, red from top to bottom. Fritzing prints J..F on the top half, so his a..e = Fritzing J..F and his f..j = Fritzing E..A.

## Measured (4 Dec 2026, Sorin built it; tests by Claude for Sorin)

CGR-201 DC sweep straight into the input: gain 19.06 V/V (design 19.22), offset −0.657 V (design −0.560), linear for −97 to +167 mV in, worst deviation from the line 35 mV (0.9 ADC code), output noise 1.2 mV rms referred to the input. On the site under Phase detector → Op-amp stage.

Icepi Zero DAC cabled to its own ADC (Jason Gallicchio's `loopback.sv`): ADC code = 26.86 + 0.7770 × DAC code, worst deviation 0.50 code (quantization), single-sample noise 0.01 code rms, step delay 226 ns, 10–90 % rise 72 ns. Needed later to characterize the VCO drive.

Icepi Zero DAC at DC (`fpga/dac_dc.sv`, each code held, SDS1104X-E CH3): 30.71 mV per code, −3.918 V at code 0 to +3.909 V at code 255. Codes 92–163, where the scope's offset stays under 1.1 V, lie within 3.3 mV (0.11 code) of a line, with steps equal to 0.03 code rms. Over all codes the deviation is 15.1 mV, set by the scope's range and offset errors (shown by `check_scope_vdiv_dac_held.py`). The DAC's own linearity there needs a meter. On the site under Icepi Zero.

## Measured (5 Dec 2026, Sorin's bench; scripts and analysis by Claude for Sorin)

VCO from the DAC (`fpga/dac_vt.sv`, SSA3021X): codes 144–255 (+0.50 to +3.91 V by the 4 Dec calibration) tune the CVCO55BE from 758.13 to 939.90 MHz,
53.3 MHz/V on average, 1.25–1.96 MHz per code, so every frequency there is within 0.98 MHz of a code (goal ±2 MHz). Up minus down 24 kHz rms;
every reading within 11 kHz rms of the mean. Output +4.7 to +6.2 dBm on the SSA3021X. The 1130–1330 MHz band needs a higher Vt (amplified,
level-shifted drive, planned).

Pluto into the phase detector, read by the ADC (`fpga/dac_vt_capture.sv`), pass 0 of the overnight run (15:28–18:51; more passes running):
from −36 to −63 dBm the level makes no difference (within 2 codes; the amplifier chain limits). The ADC rises smoothly from code 65 at 1080 MHz
to 186 at about 1295 MHz and stays there to 1380 MHz, 0.58 code per MHz (1.7 MHz per code) over 1130–1280 MHz. 65 and 186 are the stage
output's limits near its ±2.49 V rails (−2.4 and +2.4 V), not the ADC's, so 1295–1330 MHz of the window is lost at the stage. −68 dBm is
compressed, −72 and −76 dBm depend on the level, and −81 to −89 dBm read the same as tone off (163.8, with a 1.18 MHz ripple; guess, not
measured: Pluto LO leakage or amplifier-chain noise through the mixer). The ADC agrees with the SDS1104X-E on the stage output (4 Dec fit) to
−0.68 ± 0.38 codes over 3893 points. The laptop went into standby 15:39–18:16; readings after the wake are 1.5 codes higher (cause not
measured). On the site under Icepi Zero.

## Measured (6 Dec 2026, Sorin's bench; scripts and analysis by Claude for Sorin)

Overnight sweep, all 19 passes (5 Dec 15:29 to 6 Dec 11:21): the same level and frequency repeat within 0.47 code (median sd, 0.8 MHz);
the −36 to −63 dBm readings drifted from +0.45 to −0.68 code against their mean (about 1.8 MHz), tone off from 164.0 to 162.3 (cause not
measured; guess: temperature). ADC − SDS1104X-E −0.71 ± 0.32 codes over 74 483 points; 6 of 74 539 points lost on the USB link.

Extra tests right after it, same wiring:
- The in-record ripple is a comb of lines 71.7 kHz apart, strongest at 1.178 and 1.250 MHz (4.6 and 4.1 codes), the same with the tone
  off or on, at any level, and at every Pluto LO from 1079 to 1379 MHz: not a beat with the Pluto LO (the 5 Dec guess was wrong).
- It is already on the stage input: 16.0 and 14.4 mV there (scope CH2), 10.2 and 8.9 mV at the output ÷ gain, 9.4 and 8.6 mV on the
  ADC ÷ gain; 1.5 V peak to peak at the stage output. Source not known (guess, not measured: a switching regulator or a ground loop).
- Not crystal-locked: in the overnight tone-off records (where it folds to about 6 kHz) the 1.178 MHz line moved 889 ppm (1178.85 kHz before the
  laptop's standby, 1177.81 after, rising to 1178.32 by 07:17), and the line spacing by the same fraction: one free-running oscillator.
- One 680 ns pulse (17 samples at 25 MS/s) reads within 2.35 MHz rms at −45 dBm; 6.8 µs of samples gives 0.28 MHz rms.
- Limiting: within 1 code of the −58 dBm reading down to −61 dBm at 1130–1330 MHz.
- 0.1 MHz steps, 1200–1210 MHz at −45 dBm: 0.618 code per MHz, records within 0.13 MHz rms of a line (worst 0.45 MHz).

## Status (3 Dec 2026; superseded by the status at the top)

- **Done:**
  - Circuit designed; drawn in KiCad (ERC clean, netlist matches), simulated in LTspice, laid out in Fritzing (strip check passes).
  - Open questions for Sorin before he builds: with a–e on top, is column 1 at the left? Are his rails continuous end to end?
  - FPGA toolchain installed in WSL.
  - Board attached to WSL.
- **Next:**
  - Sorin builds the stage on the breadboard.
  - Load Jason's ADC capture design and read the ADC.
  - Sweep the Pluto across the window and log the codes.
