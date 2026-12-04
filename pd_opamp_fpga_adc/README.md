# Phase detector -> OPA2356 -> Icepi Zero ADC

**Goal (Sorin, 3 Dec 2026):** read the phase detector's DC output on the FPGA's ADC instead of the scope. This sets up the real calibration: sweep the input frequency, record the FPGA's ADC codes, and use them as the look-up table.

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
| `draw_opa2356_pd_to_adc_schematic_breadboard.py`, `..._gain19.2_schematic_breadboard_3dec2026.png` | Superseded hand-drawn matplotlib version (Sorin, 3 Dec: use real circuit tools) |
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

Breadboard lettering: Sorin's board runs blue, red, rows a–e, rows f–j, blue, red from top to bottom. Fritzing prints J..F on the top half, so his a..e = Fritzing J..F and his f..j = Fritzing E..A.

## Measured (4 Dec 2026, Sorin built it; tests by Claude for Sorin)

CGR-201 DC sweep straight into the input: gain 19.06 V/V (design 19.22), offset −0.657 V (design −0.560), linear for −97 to +167 mV in, worst deviation from the line 35 mV (0.9 ADC code), output noise 1.2 mV rms referred to the input. On the site under Phase detector → Op-amp stage.

Icepi Zero DAC cabled to its own ADC (Jason Gallicchio's `loopback.sv`): ADC code = 26.86 + 0.7770 × DAC code, worst deviation 0.50 code (quantization), single-sample noise 0.01 code rms, step delay 226 ns, 10–90 % rise 72 ns. Needed later to characterize the VCO drive.

Icepi Zero DAC at DC (`fpga/dac_dc.sv`, each code held, SDS1104X-E CH3): 30.71 mV per code, −3.918 V at code 0 to +3.909 V at code 255. Codes 92–163, where the scope's offset stays under 1.1 V, lie within 3.3 mV (0.11 code) of a line, with steps equal to 0.03 code rms. Over all codes the deviation is 15.1 mV, set by the scope's range and offset errors (shown by `check_scope_vdiv_dac_held.py`). The DAC's own linearity there needs a meter. On the site under Icepi Zero.

## Status (3 Dec 2026)

- **Done:**
  - Circuit designed; drawn in KiCad (ERC clean, netlist matches), simulated in LTspice, laid out in Fritzing (strip check passes).
  - Open questions for Sorin before he builds: with a–e on top, is column 1 at the left? Are his rails continuous end to end?
  - FPGA toolchain installed in WSL.
  - Board attached to WSL.
- **Next:**
  - Sorin builds the stage on the breadboard.
  - Load Jason's ADC capture design and read the ADC.
  - Sweep the Pluto across the window and log the codes.
