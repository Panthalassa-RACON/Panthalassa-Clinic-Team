"""Icepi Zero tab (Sorin, 4 Dec 2026): Jason Gallicchio's Icepi Zero + AD9280 ADC / AD9708 DAC stack, characterized on the bench.
A result whose plot does not exist yet shows as pending, so the tab can be built before the data."""
from content import ROOT, D, fig, h, item, link, p, table, ul
from content_parts import part_tab, steps_table

F = "pd_opamp_fpga_adc/"
LOOP = F + "icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png"
DAC = F + "icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png"
ADC = F + "opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png"
VCO = F + "vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_5dec2026.png"
VCO2 = F + "vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png"
PD = F + "pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png"
BLK = F + "pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png"
RIP = F + "pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png"
LUT = F + "lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png"
VCOH = F + "vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png"
RB = F + "pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png"


def figure(path, alt):
    return fig(path, alt) if (ROOT / path).exists() else p("<em>Pending: the run is under way or still to come.</em>")


STATUS = item("icepi-status", "Status, methods and open issues (7 Dec 2026)", ul([
    "<b>Goal:</b> read the phase detector on the FPGA (through the OPA2356 stage) instead of the scope, and later drive the VCO from the DAC. "
    "For both, the converters must be known in volts: ADC volts &rarr; code, DAC code &rarr; volts. "
    "End goal (5 Dec): a look-up table from the phase detector reading to the VCO setting for the same frequency.",
    "<b>As built:</b> Icepi Zero (Lattice ECP5-25F), Jason Gallicchio&rsquo;s adapter and AD9280/AD9708 module (" +
    link("https://github.com/gallicchio/icepi-zero-dac-adc", "gallicchio/icepi-zero-dac-adc") + "). ADC IN is the left SMA and DAC OUT the right, "
    "with the USB ports toward you. Only the leftmost USB-C (&ldquo;Flash&rdquo;, FTDI FT231X) talks to the laptop: COM7 in Windows, "
    "<code>/dev/ttyUSB0</code> in WSL after <code>usbipd attach</code>.",
    "<b>Methods:</b> designs are loaded into SRAM from WSL (Jason&rsquo;s <code>make load-&lt;design&gt;</code>, or ours with "
    "<code>pd_opamp_fpga_adc/fpga/build.sh</code>), then the board is detached back to Windows and read from Python. "
    "Every scope reading is zoomed to the finest V/div that holds the level (<code>scope_zoom.py</code>).",
    "<b>Known:</b> DAC to ADC is linear to quantization. The ADC in volts: code = 126.54 + 25.26 V, within 0.44 code of a line and 0.4 code of Jason&rsquo;s fit "
    "(126.7 + 25.35 V) over &minus;2.5 to +2.5 V. Through the OPA2356 stage one code is 2.07 mV at the detector. "
    "The DAC: 30.71 mV per code from &minus;3.918 V (code 0) to +3.909 V (code 255); where the scope reads cleanly (codes 92&ndash;163) it is within 0.11 code "
    "of a line and its steps are equal to 0.03 code rms.",
    "<b>Known (5 Dec):</b> the DAC straight on the VCO&rsquo;s Vt (codes 144&ndash;255, +0.50 to +3.91 V) tunes it from 758.1 to 939.9 MHz in steps of "
    "1.25&ndash;1.96 MHz per code, so any frequency there is within 0.98 MHz of a code; it returns to the same frequency within 11 kHz rms. "
    "With the DAC holding the VCO and the ADC reading the phase detector in one design (<code>fpga/dac_vt_capture.sv</code>), the ADC agrees with the "
    "SDS1104X-E on the stage output to under one code (Pluto sweep below).",
    "<b>Known (6 Dec):</b> over 19 passes (5 Dec 15:29 to 6 Dec 11:21) the phase detector reads the same within 0.47 code (median sd; 0.8 MHz) "
    "and drifted 1.1 codes (about 1.8 MHz) overnight. The amplifier chain limits from &minus;61 dBm (Pluto) up: above that the reading is within 1 code "
    "of the &minus;58 dBm one. In 0.1 MHz steps the ADC follows a straight line, 0.618 code per MHz, within 0.13 MHz rms (42 ms records). "
    "A comb of lines 71.7 kHz apart, strongest at 1.178 and 1.250 MHz (16 and 14 mV at the stage input, 1.5 V peak to peak at its output), is already on the "
    "stage input and does not change with the Pluto LO, the tone or its level: it is not a beat with the Pluto LO. "
    "Over one 680 ns pulse (17 samples) the reading scatters by 2.35 MHz rms at &minus;45 dBm; over 6.8 &micro;s by 0.28 MHz.",
    "<b>Known (7 Dec):</b> lookup tables (below): the phase detector reads 1089&ndash;1291 MHz on ADC codes 67&ndash;183; the DAC tunes the VCO over 758&ndash;940 MHz only, "
    "so combined they do not overlap and the loop cannot close until the VCO&rsquo;s Vt drive reaches the band. "
    "With a bench supply turned by hand, the VCO covers that band at Vt 6.3&ndash;9.2 V (scope), 72&ndash;67 MHz/V there: the Vt drive must map the DAC&rsquo;s "
    "&minus;3.9 to +3.9 V onto about 6.0&ndash;9.5 V.",
    "<b>Open:</b> the DAC&rsquo;s linearity outside codes 92&ndash;163 needs a meter (the scope&rsquo;s own errors there are &plusmn;15 mV); "
    "DAC settling into the VCO&rsquo;s tuning input; an amplified, level-shifted Vt drive to reach the 1130&ndash;1330 MHz band (planned, Sorin); "
    "the source of the 1.18/1.25 MHz comb (guess, not measured: a switching regulator or a ground loop on the bench; test by switching supplies off one "
    "at a time); the window 1295&ndash;1330 MHz is lost at the stage&rsquo;s rail (less gain or a wider swing); the overnight drift (temperature not logged); "
    "with the bench supply on Vt the tone moved a few MHz at a held Vt and was 20&ndash;25 dB weaker above 5 V than on 5 Dec (guess, not measured: supply noise on Vt). "
    "The final VCO table must come from a DAC sweep through the real Vt drive.",
    "<b>Pitfalls:</b> (1) On this laptop the FTDI ports (Icepi COM7, CGR-201 COM8) work for one program after a USB replug; "
    "the next program&rsquo;s first write can hang inside Windows. Attaching the board to WSL and detaching it resets the port. "
    "NoMachine&rsquo;s USB filter driver (nxusbf) on every USB device is a suspect, not tested. "
    "(2) About one 16384-byte record in 8 comes back short at 1 Mbaud (no flow control): retry it. "
    "(3) Unplugging the board loses the loaded design. (4) The scope cannot read a waveform that swings far past a zoomed window: "
    "overdriven by about 30 divisions, its input took about 80 &micro;s to recover, so the DAC is read one held code at a time. "
    "(5) The SDS1104X-E&rsquo;s DC reading moves with its range and offset: one held level read about 12 mV lower at 0.2 V/div than at 0.02&ndash;0.1 V/div, "
    "and beyond about 1.2 V of offset equal DAC steps read as alternating 25 and 37 mV. Compare levels on one range at small offset, or use a meter. "
    "(6) 5 Dec: through a USB hub, ADC records and scope replies were lost; with the Icepi Zero and the scope on the laptop&rsquo;s own ports "
    "about one record in ten still comes back short and is retried. Plugging any USB device in can reset the bus: the Icepi Zero then loses its design "
    "(reload it) and VISA instruments drop (reopen). (7) The scope probes are &times;10: set the channel to ATTN 10."]), open_=True)

RESULTS = "".join([
    item("icepi-loopback", "DAC cabled to ADC: transfer and step response (4 Dec)",
         fig(LOOP, "Icepi Zero DAC to ADC loopback: ADC code against DAC code, deviation from the line, step response, setup"),
         table(["Quantity", "Measured"], [["ADC code against DAC code", "26.86 + 0.7770 &times; DAC code"], ["Worst deviation from the line", "0.50 code (quantization)"],
                                          ["Single-sample noise", "0.01 code rms"], ["Step delay (DAC code 32 &rarr; 224)", "226 ns"], ["10&ndash;90% rise", "72 ns"]]),
         ul(["Jason Gallicchio&rsquo;s <code>loopback.sv</code>: the DAC plays a pattern locked to the ADC&rsquo;s sample counter, so each record shows exactly when the DAC changed. "
             "200 staircase, 50 square-wave and 50 pseudo-random records of 16384 codes at 25 MS/s.",
             "Scripts: <code>pd_opamp_fpga_adc/capture_icepi_loopback.py</code>, <code>plot_icepi_loopback.py</code>; run row in <code>stage_runs.ICEPI_RUNS</code>.",
             "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261204_icepi_dac_to_adc_loopback/</code> on the clinic computer."]), open_=True),
    item("icepi-dac-dc", "DAC code to output voltage, each code held (4 Dec)",
         figure(DAC, "Icepi Zero DAC output voltage against code, deviation from the line, step size error, ADC calibrated through the DAC, setup"),
         table(["Quantity", "Measured"],
               [["Slope", "30.71 mV per code (codes 92&ndash;163 alone: 30.80)"], ["Code 0, code 255", "&minus;3.918 V, +3.909 V"],
                ["Deviation from the line, codes 92&ndash;163", "3.3 mV (0.11 code)"],
                ["Deviation from the line, all codes", "15.1 mV (0.49 code), set by the scope&rsquo;s range and offset (pitfall 5)"],
                ["Step size error, codes 92&ndash;163", "0.03 code rms, worst 0.12"], ["Same code, up pass minus down pass (0 to 7 min apart)", "0.67 mV rms (codes 92&ndash;163); 3.1 mV rms all"],
                ["Noise on a held level (scope included)", "0.77 mV rms at 0.02 V/div"],
                ["ADC through the DAC (loopback codes against these volts)", "125.99 + 25.30 &times; V (through the stage: 126.54 + 25.26 &times; V)"]]),
         h("Scope check on held codes"),
         table(["DAC code", "0.02 V/div", "0.05 V/div", "0.1 V/div", "0.2 V/div"],
               [["128", "+16.8 mV", "+17.3 mV", "+19.3 mV", "+11.2 mV"], ["192", "+1.9859 V", "+1.9864 V", "+1.9868 V", "+1.9741 V"],
                ["193", "&ndash;", "&ndash;", "&ndash;", "+2.0050 V"]]),
         ul(["Our design <code>pd_opamp_fpga_adc/fpga/dac_dc.sv</code> holds the code sent over the serial port and echoes it; codes 0&ndash;255 up, then down, 512 points in 7 min. "
             "Each code: one 28 ms frame (2 ms/div, 70k points) aimed at the level expected from the previous code, at 0.02 V/div with the offset at minus the level, "
             "or 0.2 V/div where the level is beyond the &plusmn;2 V the offset reaches at 0.02 V/div (shaded on the plot).",
             "DAC OUT &rarr; SMA-BNC cable &rarr; SDS1104X-E CH3 (1 M&Omega;, DC). Scripts: <code>capture_icepi_dac_dc.py</code>, <code>plot_icepi_dac_dc.py</code>; "
             "run row in <code>stage_runs.ICEPI_DAC_RUNS</code>.",
             "The jump at code 192&rarr;193 is the scope changing range, not the DAC: holding code 192, the 0.2 V/div reading sits about 12 mV below the three fine ranges, "
             "and 192&rarr;193 read on one range is 30.9 mV (1.01 code). The 25/37 mV alternation beyond about 1.2 V of offset is the scope&rsquo;s offset "
             "(it starts and stops with the offset, not at DAC bit changes); its exact cause in the scope is a guess, not measured. "
             "Check: <code>check_scope_vdiv_dac_held.py</code>, codes 0, 63, 128, 192, 193, 255, each read twice at every range that reaches it.",
             "The ADC fits through the DAC and through the stage agree to 0.14% in slope and 0.55 code (22 mV) in offset, which is within the scope differences above.",
             "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261204_icepi_dac_dc_codes_scope_ch3/</code> and <code>.../20261204_icepi_dac_held_scope_vdiv_check_ch3/</code> "
             "on the clinic computer (points.csv, README, SHA256SUMS).",
             "Failed and stopped tries: reading <code>loopback.sv</code>&rsquo;s running staircase in zoomed windows failed, the overdriven scope input recovered too slowly "
             "(pitfall 4), no data kept. A first held-code run that zoomed in from a coarse frame took 8 s per code and was stopped after 51 codes "
             "(<code>raw_data/20261204_icepi_dac_dc_codes_scope_ch3_first_try_slow_stopped/</code>)."]), open_=True),
    item("icepi-adc-stage", "ADC in volts, read through the OPA2356 stage (4 Dec)",
         figure(ADC, "CGR-201 into the OPA2356 stage, stage output into the Icepi Zero ADC and scope CH1: transfer, ADC code against input, ADC calibration, setup"),
         table(["Quantity", "Measured", "Reference"],
               [["ADC code against ADC input (CH1)", "126.54 + 25.26 &times; V", "Gallicchio: 126.7 + 25.35 &times; V"], ["Worst ADC deviation from that line", "0.44 code", "&ndash;"],
                ["Stage input to ADC code", "0.483 codes/mV; code 110.8 at 0 mV", "&ndash;"], ["One ADC code at the stage input", "2.07 mV", "2.05 mV (design)"],
                ["ADC noise referred to the stage input", "0.68 code = 1.4 mV rms", "&ndash;"], ["Stage gain, offset in this run", "19.12 V/V, &minus;0.619 V", "19.22 V/V, &minus;0.560 V (design)"]]),
         ul(["CGR-201 DC steps into the stage; the stage output goes to the ADC (SMA-BNC to Pomona clips at the scope CH1 point) and CH1 reads the same node, "
             "so each ADC record is calibrated against CH1. Jason&rsquo;s <code>capture.sv</code>, 390.6 kS/s, 16384 codes per point.",
             "Scripts: <code>sweep_opa2356_transfer.py</code>, <code>plot_opa2356_transfer.py</code>, run row <code>20261204_opa2356_cgr201_to_icepi_adc</code>. "
             "More on the stage: Phase detector tab, Op-amp stage.",
             "A first try had a ground lead off: the stage oscillated rail to rail; kept as <code>raw_data/20261204_opa2356_cgr201_to_icepi_adc_ground_lead_unplugged_do_not_use/</code>."])),
])

VCO_ITEM = item("icepi-vco-dac", "VCO tuned straight from the DAC, read on the SSA3021X (5 Dec)",
    figure(VCO2, "Rerun, 5 up and down passes (Sorin, 23:15): frequency, step per code, repeatability by direction, output power, setup"),
    table(["Rerun, 5 passes, 23:19&ndash;23:39", "Measured"],
          [["Code 144, code 255", "758.24 MHz, 939.95 MHz (afternoon sweep: 758.13, 939.90)"], ["Step per DAC code", "1.25&ndash;1.96 MHz, as in the afternoon"],
           ["Same code, up minus down", "7 kHz rms; codes read higher on the way up (cause not measured)"], ["Every reading against the mean of all 10 directions", "4 kHz rms"],
           ["Rerun minus afternoon, same code", "+74 kHz on average (&minus;1 to +143 kHz)"], ["Output power", "+4.5 to +6.0 dBm"]]),
    p("The rerun ran in a pause of the phase detector sweep (after its pass 6), with <code>fpga/dac_vt_capture.sv</code> loaded: it takes the same DAC codes. "
      "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes/</code>. The afternoon sweep follows."),
    figure(VCO, "CVCO55BE frequency against Icepi Zero DAC code: frequency, step per code, repeatability, output power, setup"),
    table(["Quantity", "Measured"],
          [["Code 144 (+0.50 V), code 255 (+3.91 V)", "758.13 MHz, 939.90 MHz"], ["Average tuning slope", "53.3 MHz/V (datasheet: 60 MHz/V typical)"],
           ["Step per DAC code", "1.25&ndash;1.96 MHz"], ["Worst distance to the nearest code (half a step)", "0.98 MHz (goal &plusmn;2 MHz)"],
           ["Same code, up minus down (one pass)", "24 kHz rms"], ["Every reading against the mean", "11 kHz rms"],
           ["Output power (SSA3021X reading)", "+4.7 to +6.2 dBm"]]),
    ul(["Crystek CVCO55BE-0800-1600 on a CEVAL-055 board: Vt IN from the Icepi Zero DAC OUT (right SMA) by an SMA cable, Vcc IN from the E3632A at 11.0 V "
        "(0.020 A), RF OUT into the SSA3021X. Vt is not measured here; the volts come from the 4 Dec DAC calibration.",
        "Our design <code>pd_opamp_fpga_adc/fpga/dac_vt.sv</code>: <code>dac_dc.sv</code> with a floor, so the DAC never goes below code 144 (+0.50 V, "
        "the VCO&rsquo;s minimum Vt). Codes 144&ndash;255 up, then down; each code set and echoed, 0.3 s, then one single 8 MHz sweep (RBW 100 kHz) aimed from the "
        "last two codes; the tone is the trace maximum refined by a parabola through the three highest points.",
        "Scripts: <code>capture_vco_from_icepi_dac.py</code>, <code>plot_vco_from_icepi_dac.py</code>, analyzer driver <code>instruments/ssa3021x.py</code>; "
        "run row in <code>stage_runs.ICEPI_VCO_RUNS</code>.",
        "The DAC alone reaches only the lowest 0.5&ndash;3.9 V of the VCO&rsquo;s 0.5&ndash;19 V tuning range, so 758&ndash;940 MHz. "
        "The 1130&ndash;1330 MHz band needs the planned amplified, level-shifted drive and a new table.",
        "One complete up and down pass and one more up pass (Sorin asked for one sweep). The first pass stopped at code 183 when plugging the scope in reset the USB bus "
        "(the SSA3021X dropped off VISA and the Icepi Zero lost its design); its 40 points are kept and shown.",
        "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x/</code> on the clinic computer (points.csv, README, SHA256SUMS)."]), open_=True)

PD_ITEM = item("icepi-pd-pluto", "Phase detector from the Pluto, read on the Icepi Zero ADC: 1080&ndash;1380 MHz at 13 levels, 19 passes (5&ndash;6 Dec)",
    figure(PD, "Icepi Zero ADC code against Pluto frequency at every level, against level, noise, against the scope, map over level and frequency, setup"),
    table(["All 19 passes (5 Dec 15:29 to 6 Dec 11:21)", "Measured"],
          [["Same level and frequency, between passes", "0.47 code median sd (0.8 MHz)"],
           ["Drift of the &minus;36 to &minus;63 dBm readings (1130&ndash;1280 MHz) against their mean", "+0.45 code (passes 1&ndash;5, evening) to &minus;0.68 code "
            "(passes 16&ndash;19, morning), with a 0.5 code step at about 07:17; tone off 164.0 to 162.3. Cause not measured (guess: temperature)"],
           ["ADC minus the SDS1104X-E on the stage output (4 Dec fit)", "&minus;0.71 &plusmn; 0.32 codes over 74 483 points"],
           ["Records lost on the USB link", "6 of 74 539 points (0.15 retries per point)"]]),
    table(["Pluto level", "Measured in pass 0 (5 Dec, 15:28&ndash;18:51)"],
          [["&minus;36 to &minus;63 dBm", "One curve: the level makes no difference (within 2 codes; the amplifier chain limits). ADC 65 at 1080 MHz, rising to 186 at about 1295 MHz, "
            "flat above. 0.58 code per MHz over 1130&ndash;1280 MHz (1.7 MHz per code). 65 and 186 are the stage output&rsquo;s limits (&minus;2.4, +2.4 V on &plusmn;2.49 V), "
            "so 1295&ndash;1330 MHz of the window is lost at the stage"],
           ["&minus;68 dBm", "Compressed: 69 at 1080 MHz to about 155 above 1250 MHz"],
           ["&minus;72, &minus;76 dBm", "Depends on level; moves toward the tone-off reading"],
           ["&minus;81 to &minus;89 dBm", "Same as tone off: no signal"],
           ["Tone off", "163.8, with a 1.18/1.25 MHz ripple (6 Dec tests below)"],
           ["Noise within one record (16384 codes)", "5.5 codes sd at &minus;36 to &minus;63 dBm, up to 7.6 at &minus;72 dBm"],
           ["ADC minus the SDS1104X-E on the stage output (4 Dec fit)", "&minus;0.68 &plusmn; 0.38 codes over 3893 points"]]),
    ul(["Pluto TX &rarr; 2 &times; ZX60-P103LN+ (5.00 V) &rarr; 4 &times; ZX60-P162LN+ (4.00 V) &rarr; ZFRSC-42-S+ splitter &rarr; cables B + F on one side, H on the other, "
        "each through a 10 dB pad &rarr; ZX05-30W-S+ mixer IF &rarr; OPA2356 stage (&plusmn;2.49 V) &rarr; Icepi Zero ADC IN. SDS1104X-E CH2 on the stage input, "
        "CH1 on the stage output (&times;10 probes), read as a check on the ADC.",
        "Our design <code>pd_opamp_fpga_adc/fpga/dac_vt_capture.sv</code>: Jason Gallicchio&rsquo;s <code>capture.sv</code> with the DAC held at a code (144 here, VCO at 758 MHz), "
        "so the VCO stays tuned while the ADC is read. A hex digit starts a record of 16384 codes at 25 MS/s / 2<sup>d</sup>; any other byte sets the DAC.",
        "Passes 0&ndash;6 ran 15:28&ndash;23:21; the sweep was paused for the VCO rerun and resumed at 23:39 as pass 8 (pass 7 holds one tone-off record); "
        "it was stopped on purpose at the end of pass 19 on 6 Dec at 11:21 (pass 20 holds one tone-off record). "
        "Each pass: 10 records with the tone off, then Pluto levels &minus;36, &minus;40, &minus;45, &minus;50, &minus;54, &minus;58, &minus;63, &minus;68, &minus;72, &minus;76, "
        "&minus;81, &minus;85, &minus;89 dBm (Pluto table, never above &minus;36 dBm) over 1080&ndash;1380 MHz in 1 MHz steps, direction alternating per level; "
        "one record per point at 390.6 kS/s (41.9 ms), 0.05 s after the tone is set. 3923 points, 43&ndash;78 min per pass (slower when more records "
        "came back short); passes repeat to show the spread.",
        "Scripts: <code>capture_pd_pluto_to_icepi_adc.py</code>, <code>plot_pd_pluto_to_icepi_adc.py</code>; run row in <code>stage_runs.ICEPI_PD_RUNS</code>.",
        "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/</code> on the clinic computer (points.csv, adc_pass_NNN.npy with every record, "
        "README, SHA256SUMS).",
        "First try stopped after 15 points: through the USB hub, ADC records came back short and the scope did not answer "
        "(<code>raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc_first_try_stopped_usb_hub_lost_adc_bytes/</code>).",
        "The laptop went into standby from 15:39 to 18:16 during the &minus;50 dBm sweep (Windows Kernel-Power events 506, 507); the run froze and the Pluto connection "
        "reset once on waking. Every reading after the wake is 1.5 codes (about 3 mV at the detector) higher than before; the ADC still agrees with the scope, "
        "so the change is in the chain (cause not measured). The repeated passes show the drift.",
        "A bump near 1238 MHz at &minus;68 to &minus;81 dBm, the same in every one of those levels: cause not known (guess, not measured: a Pluto spur)."]), open_=True)

LUT_ITEM = item("icepi-lut-7dec", "Lookup tables: phase detector &rarr; ADC code, DAC code &rarr; VCO frequency, and the two combined (7 Dec)",
    figure(LUT, "Frequency against ADC code and against DAC code on one axis, resolution of each table, the combined ADC code to DAC code and frequency in to frequency out, both setups"),
    table(["Table", "Built from", "Range", "Resolution", "File (in <code>pd_opamp_fpga_adc/</code>)"],
          [["Phase detector frequency &rarr; ADC code", "Overnight sweep, 19 passes, every Pluto level from &minus;58 to &minus;36 dBm: median of 34 313 readings",
            "Readable 1089&ndash;1291 MHz (ADC codes 67&ndash;183); flat above, where the stage output sits on its +2.4 V rail",
            "1.5&ndash;2 MHz per code in the middle; readings spread 0.6&ndash;1 MHz (1 sd); one 680 ns pulse 2.35 MHz rms (6 Dec)",
            "<code>lut_icepi_adc_code_to_pd_frequency_5dec2026.csv</code>"],
           ["DAC code &rarr; VCO frequency", "5 Dec rerun, 5 up/down passes, SSA3021X", "758&ndash;940 MHz (codes 144&ndash;255, Vt 0.50&ndash;3.91 V)",
            "1.25&ndash;1.96 MHz per code; passes within 4 kHz rms", "<code>lut_icepi_dac_code_to_vco_frequency_5dec2026.csv</code>"],
           ["Combined: ADC code &rarr; DAC code", "The two above, nearest DAC code", "None: every readable frequency is above the VCO&rsquo;s 940 MHz, so all 117 codes pin at DAC 255",
            "Out &minus; in &minus;350 to &minus;150 MHz", "<code>lut_icepi_adc_code_to_dac_code_combined_7dec2026.csv</code>"]]),
    ul(["Readable stretch: where the ADC code still rises at least half its centre slope. The combined table looks up each ADC code&rsquo;s frequency in the VCO table "
        "and rounds to the nearest DAC code; outside the VCO&rsquo;s range it clamps to the end code. Row in <code>stage_runs.ICEPI_LUT_RUNS</code>; script "
        "<code>plot_lookup_tables_icepi_adc_and_dac_vco.py</code> (writes the figure and the three CSV files).",
        "To close the loop the VCO must reach the readable band: a Vt drive with an offset and a gain that put the DAC&rsquo;s codes on that band only "
        "(200 MHz over 256 codes would be about 0.8 MHz per code). The Vt the VCO needs for 1089&ndash;1291 MHz: 6.3&ndash;9.2 V, measured 7 Dec with a bench supply (next item).",
        "Not measured yet: the loop&rsquo;s timing end to end (comparator &rarr; FPGA &rarr; ADC average &rarr; table &rarr; DAC &rarr; VCO settled), "
        "the up-conversion and the transmitted reply."]), open_=True)

RB_ITEM = item("icepi-pd-read-back", "Phase detector read back through the op-amp and ADC: frequency read against frequency in, &plusmn;2 MHz (5&ndash;6 Dec data, plotted 10 Dec)",
    figure(RB, "Frequency read through the ADC lookup against Pluto frequency with the plus or minus 2 MHz band, error of each Pluto level, total width top level against weakest level, setup"),
    ul(["<b>&minus;36 to &minus;58 dBm: every level reads within &plusmn;0.8 MHz of the true frequency over all of 1089&ndash;1291 MHz (202 MHz)</b>; "
        "worst error 0.38 / 0.67 / 0.34 / 0.78 MHz at &minus;36 / &minus;45 / &minus;54 / &minus;58 dBm. Total width (Sorin&rsquo;s &plusmn;2 MHz test): within 4 MHz "
        "over the whole readable stretch for &minus;36 to &minus;54 and &minus;36 to &minus;58 dBm; with &minus;63 dBm included only 1089&ndash;1189 MHz (100 MHz).",
        "Each line is the median over 19 passes, so this is the steady-tone calibration, not one pulse: passes spread about 0.8 MHz (1 sd) and one 680 ns pulse "
        "reads to 2.35 MHz rms (6 Dec, item below).",
        "Method: Sorin&rsquo;s of 19 Nov (<code>phase_detector_calibration/plot_pd_x_uncertainty.py</code>, reused). Lookup = median of every reading at &minus;36 to &minus;58 dBm, "
        "the same table as <code>lut_icepi_adc_code_to_pd_frequency_5dec2026.csv</code>. Only the readable stretch counts: above 1291 MHz the stage output sits on its rail, "
        "every level gives the same code, and the total width would look small there although no frequency can be read.",
        "Row <code>stage_runs.ICEPI_PD_READBACK_RUNS</code>; script <code>pd_opamp_fpga_adc/plot_pd_read_back_icepi_adc.py</code>; data "
        "<code>pd_opamp_fpga_adc/raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc/points.csv</code> (6 MB, clinic computer; per-level medians on GitHub in "
        "<code>pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv</code>)."]), open_=True)

VCOH_ITEM = item("icepi-vco-vt-by-hand-7dec", "VCO from 0 to 12 V on Vt, bench supply turned by hand: the Vt for the phase detector&rsquo;s band (7 Dec)",
    figure(VCOH, "VCO frequency against Vt from 0 to 12 V with the 5 Dec DAC curve and the phase detector's band, output power, Vt through the run, setup"),
    ul(["Setup: NICE-POWER bench supply on the CVCO55BE&rsquo;s Vt IN (CEVAL-055), current limit 10 mA, turned by hand by Sorin from 0 to 12.1 V and back "
        "(datasheet range 0.5&ndash;19.0 V); Vcc 11.002 V at 0.020 A; RF OUT into the SSA3021X. SDS1104X-E CH4 (&times;10 probe, 1 M&Omega; DC, 20 MHz limit) "
        "on the supply-to-Vt joint. Nothing was sent to the supply or the VCO: the script only reads.",
        "Each reading: the scope&rsquo;s mean of Vt, a 600&ndash;1500 MHz sweep, a 4 MHz sweep on the tone, the scope&rsquo;s mean again; readings where the "
        "two means agree within 10 mV are &ldquo;still&rdquo;. 670 readings, 19:22&ndash;19:37, about 1.3 s each.",
        "Result: the phase detector&rsquo;s 1089&ndash;1290 MHz needs Vt 6.3&ndash;9.2 V, 72&ndash;67 MHz/V there (quadratic through the still readings; "
        "4.0 MHz rms about it). Up and down sweeps agree. Below 4 V it lies on the 5 Dec curve from the DAC.",
        "Vt is the scope&rsquo;s reading, which is 2.4 % above the supply&rsquo;s display (1.065 against 1.05 V, 5.14 against 5.03 V); Sorin trusts the scope.",
        "Unexplained: at a held Vt the tone still moved a few MHz (5.14 V: 1010&ndash;1016 MHz) and read &minus;12 to &minus;22 dBm above 5 V, against +5 dBm "
        "from the DAC on 5 Dec. Guess, not measured: noise from the bench supply on Vt spreads the tone. So this curve sets the Vt drive&rsquo;s range only; "
        "the table itself must come from the DAC through that drive.",
        "Row in <code>stage_runs.VCO_VT_SUPPLY_RUNS</code>; scripts <code>capture_vco_vt_by_hand_scope_ssa3021x.py</code>, "
        "<code>plot_vco_vt_by_hand_ssa3021x.py</code> (<code>--live</code> redraws while the run is taken). Data: "
        "<code>claude/pd_opamp_fpga_adc/raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/</code> on the clinic computer (README, SHA256SUMS)."]), open_=True)

PDX_ITEM = item("icepi-pd-noise-6dec", "Phase detector into the ADC: ripple, averaging, limiting and 0.1 MHz steps (6 Dec)",
    figure(BLK, "ADC spectra tone off and on, tone off at each Pluto LO, noise against averaging time, ADC against level in 1 dB steps, ADC against frequency in 0.1 MHz steps, setup"),
    table(["Question", "Measured (6 Dec, 11:22&ndash;11:32)"],
          [["Is the in-record ripple a beat with the Pluto LO?", "No. The strongest lines are at 1.178 and 1.250 MHz (4.6 and 4.1 codes), part of a comb 71.7 kHz apart, "
            "the same with the tone off, on at &minus;45 or &minus;68 dBm, and at every Pluto LO from 1079 to 1379 MHz (4.55&ndash;4.69 codes)"],
           ["Where does it enter?", "Before the stage: 16.0 and 14.4 mV at the stage input (scope CH2); the stage output &divide; gain reads 10.2 and 8.9 mV, "
            "the ADC &divide; gain 9.4 and 8.6 mV (why the output is 0.64 &times; the input there is not measured). 1.5 V peak to peak at the stage output (1st&ndash;99th percentile)"],
           ["Is its source a crystal clock?", "No. Tracked through the night in the overnight tone-off records (the line folds to about 6 kHz at 390.6 kS/s): "
            "1178.85 kHz before the laptop&rsquo;s standby, 1177.81 kHz after it, then rising to 1178.32 kHz by 07:17 (889 ppm in all). The line spacing moved by the "
            "same fraction (71.38 to 71.41 kHz), so the whole comb comes from one free-running oscillator"],
           ["Reading over one 680 ns pulse (17 samples), &minus;45 dBm", "1.45 codes rms = 2.35 MHz rms (1.2 MHz with the comb bands removed in software: estimate, not measured)"],
           ["Averaging time for 1 MHz", "About 2 &micro;s of contiguous samples at 25 MS/s; 6.8 &micro;s gives 0.28 MHz rms. Every 1024th sample: about 1 ms (30 samples)"],
           ["Where limiting ends", "Within 1 code of the &minus;58 dBm reading down to &minus;61 dBm at all five frequencies (&minus;63 dBm at 1130, 1230, 1330 MHz)"],
           ["Fine steps, 1200&ndash;1210 MHz at &minus;45 dBm", "0.618 code per MHz (1.62 MHz per code); records within 0.13 MHz rms of a line, worst 0.45 MHz; "
            "0.1 MHz steps are resolved with 42 ms records"]]),
    figure(RIP, "Spectra of the stage input, stage output and ADC referred to the stage input, tone off and at -45 dBm; 30 us of the stage input and output; "
                "the 1.178 MHz line's frequency through the night; setup"),
    ul(["Same chain and wiring as the overnight sweep, right after it (no scope readings in the first test). FPGA <code>dac_vt_capture.sv</code>; "
        "the ADC decimates by keeping every 2<sup>d</sup>-th sample (no averaging in the FPGA).",
        "Test 1, five blocks (row in <code>stage_runs.ICEPI_PD_BLOCK_RUNS</code>): 20 records at 25 MS/s with the tone off and at &minus;45 and &minus;68 dBm at 1130, 1180, 1230, 1280 MHz; "
        "5 tone-off records at each Pluto LO 1079&ndash;1379 MHz; 10 records at 24.4 kS/s (every 1024th sample, 0.67 s); 3 records at 390.6 kS/s at every 1 dB from &minus;58 to &minus;80 dBm "
        "at 1130&ndash;1330 MHz; 3 records at every 0.1 MHz from 1200 to 1210 MHz at &minus;45 dBm. 893 records, none lost.",
        "Test 2 (row in <code>stage_runs.ICEPI_PD_RIPPLE_RUNS</code>): tone off, and &minus;45 dBm at 1230 and 1180 MHz; 5 times each, one SDS1104X-E acquisition at 20 &micro;s/div "
        "(250 MS/s) of the stage input (CH2) and output (CH1), each centred and zoomed on its ripple, then one ADC record at 25 MS/s.",
        "Scripts: <code>capture_pd_blocks_pluto_to_icepi_adc.py</code>, <code>plot_pd_blocks_pluto_to_icepi_adc.py</code>, <code>capture_pd_ripple_scope_and_icepi_adc.py</code>, "
        "<code>plot_pd_ripple_scope_and_icepi_adc.py</code>; shared <code>icepi_adc.py</code> (open the board, read a record) and <code>line_spectrum.py</code>.",
        "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261206_pd_pluto_icepi_adc_noise_ripple_level_freq_fine/</code> and "
        "<code>raw_data/20261206_pd_ripple_stage_input_output_scope_and_icepi_adc/</code> on the clinic computer (README, SHA256SUMS).",
        "The comb looks like a burst of about 1.2 MHz repeating every 13.9 &micro;s (panel d of the second figure). Its source is not known. "
        "Guess, not measured: a switching regulator reaching the detector through a ground loop; the 1 kHz jump across the standby and the slow rise after it "
        "look like a board that restarted cold, and the Pluto and the Icepi Zero are both powered from the laptop&rsquo;s USB. "
        "It is the largest noise on a single pulse. Next bench step: watch the stage input on the scope while unplugging or switching off one thing at a time "
        "(Pluto USB, each amplifier supply, the Icepi Zero)."]), open_=True)

PH = F + "photos/bench_5dec2026_"
PHOTOS = item("icepi-bench-5dec", "Bench photos, 5 Dec 2026: Icepi Zero DAC driving the VCO, Pluto into the phase detector, OPA2356 stage into the ADC", "".join([
    p("Photos by Sorin. The chain: Pluto TX &rarr; 2 &times; ZX60-P103LN+ (5.00 V, 0.194 A) &rarr; 4 &times; ZX60-P162LN+ (4.00 V, 0.22 A) &rarr; "
      "ZFRSC-42-S+ splitter &rarr; cables B and F on one side, cable H on the other, each through a 10 dB pad &rarr; ZX05-30W-S+ mixer &rarr; "
      "OPA2356 stage (&plusmn;2.49 V, 0.01 A, E3630A) &rarr; Icepi Zero ADC IN; scope CH1 on the stage output, CH2 on the stage input. "
      "Icepi Zero DAC OUT &rarr; VCO Vt IN (CEVAL-055 board); VCO Vcc IN from the E3632A at 11.0 V (0.020 A); VCO RF OUT &rarr; SSA3021X RF input."),
    p("The first OPA2356 overheated (0.23&ndash;0.54 A on its supply, very hot; a supply knob had been pushed and the rails went high) and was "
      "replaced; the close-up shows the replacement on its SOIC-8 adapter."),
    fig(PH + "icepi_dac_to_vco_vt_ssa3021x_tone_and_opa2356_breadboard.jpg", "Icepi Zero stack (centre) with DAC OUT to the VCO and ADC IN from the stage; SSA3021X showing the VCO tone in an 8 MHz span during the sweep"),
    fig(PH + "opa2356_stage_breadboard_closeup_replacement_chip.jpg", "OPA2356 stage on the breadboard, replacement chip, with the scope probes on input and output"),
    fig(PH + "pluto_to_2x_zx60_p103ln_and_4x_zx60_p162ln_amp_chain.jpg", "Pluto TX into 2 x ZX60-P103LN+ and 4 x ZX60-P162LN+"),
    fig(PH + "phase_detector_splitter_cables_b_f_h_and_mixer.jpg", "ZFRSC-42-S+ splitter, delay cables B and F against cable H, 10 dB pads, ZX05-30W-S+ mixer"),
    fig(PH + "supplies_and_rf_chain_overview.jpg", "Supplies (top to bottom: 5 V bench supply for the P103LN pair, E3632A 11.0 V for the VCO, E3630A 4.00 V for the P162LN amps, E3630A 2.49 V for the OPA2356) and the RF chain"),
    fig(PH + "overview_scope_ssa3021x_supplies_vco_tone.jpg", "Bench overview: SDS1104X-E, SSA3021X (VCO tone), supplies"),
    fig(PH + "overview_ssa3021x_wide_span.jpg", "Bench overview with the SSA3021X in a wide span")]))

ICEPI = part_tab(
    "Icepi Zero", "Jason Gallicchio&rsquo;s FPGA board with an 8-bit ADC and DAC. Reads the phase detector through the OPA2356 stage; will drive the VCO. "
    "Characterized on 4 Dec 2026 by Claude for Sorin.", "icepi",
    table(["Quantity", "Min", "Typical", "Max", "Unit"],
          [["ADC (AD9280) resolution", D, "8", D, "bits"], ["ADC sample rate", D, "25", D, "MS/s"], ["ADC input range (Gallicchio)", "&minus;5.0", D, "+5.06", "V"],
           ["ADC transfer (Gallicchio fit)", D, "126.7 + 25.35 V", D, "code"], ["ADC effective bits (Gallicchio)", D, "7.1", D, "bits"],
           ["DAC (AD9708) resolution", D, "8", D, "bits"], ["Serial link (FTDI FT231X)", D, "1 000 000", D, "baud"]]),
    ul(["ADC code linear in volts, as Jason&rsquo;s fit; DAC volts linear in code.", "DAC and ADC both settle within a few 25 MS/s samples."]),
    steps_table([
        ["A", "DAC to ADC loopback", "DAC OUT &rarr; SMA cable &rarr; ADC IN", "cable the two SMAs", "loopback.sv: staircase, square wave, pseudo-random", "linear; fast step", "done 4 Dec"],
        ["B", "DAC code to volts", "DAC OUT &rarr; SMA-BNC &rarr; scope CH3", "move the cable to CH3", "dac_dc.sv: hold codes 0&ndash;255 up and down; zoomed scope reading", "linear, about 31 mV per code", "done 4 Dec"],
        ["C", "ADC volts to code", "stage output &rarr; ADC IN and CH1", "Pomona clips at the CH1 point", "capture.sv during the CGR-201 stage sweep", "Jason&rsquo;s fit", "done 4 Dec"],
        ["D", "VCO from the DAC", "DAC OUT &rarr; VCO Vt; VCO RF &rarr; SSA3021X", "E3632A 11.0 V on VCO Vcc", "dac_vt.sv: codes 144&ndash;255 up and down", "&plusmn;2 MHz or better", "done 5 Dec"],
        ["E", "Phase detector into the ADC", "Pluto &rarr; amps &rarr; splitter &rarr; cables &rarr; mixer &rarr; stage &rarr; ADC", "scope CH1, CH2 on the stage", "dac_vt_capture.sv: 1080&ndash;1380 MHz at 13 Pluto levels", "monotonic in the window", "done 5&ndash;6 Dec, 19 passes"],
        ["F", "Noise and ripple of the phase detector reading", "as E", "none", "25 MS/s spectra, Allan deviation, 1 dB and 0.1 MHz steps, scope on the stage input and output",
         "&plusmn;1 MHz per pulse", "done 6 Dec: ripple enters before the stage"],
        ["G", "Lookup tables, phase detector &rarr; ADC &rarr; DAC &rarr; VCO", "from E and D", "none", "median and mean tables, combined by nearest code",
         "out = in &plusmn;2 MHz", "done 7 Dec: VCO below the band (needs a Vt drive)"],
        ["H", "Vt for the phase detector&rsquo;s band", "bench supply &rarr; VCO Vt (scope CH4); VCO RF &rarr; SSA3021X", "NICE-POWER on Vt, 10 mA limit",
         "turned by hand 0&ndash;12 V; scope mean and SSA3021X tone logged", "Vt range for 1089&ndash;1290 MHz", "done 7 Dec: 6.3&ndash;9.2 V"]]),
    RB_ITEM + LUT_ITEM + VCOH_ITEM + PDX_ITEM + PD_ITEM + VCO_ITEM + PHOTOS + RESULTS, top=STATUS)
