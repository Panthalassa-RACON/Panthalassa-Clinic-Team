"""Icepi Zero tab (Sorin, 4 Dec 2026): Jason Gallicchio's Icepi Zero + AD9280 ADC / AD9708 DAC stack, characterized on the bench.
A result whose plot does not exist yet shows as pending, so the tab can be built before the data."""
from content import ROOT, D, fig, h, item, link, p, table, ul
from content_parts import part_tab, steps_table

F = "pd_opamp_fpga_adc/"
LOOP = F + "icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png"
DAC = F + "icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png"
ADC = F + "opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png"


def figure(path, alt):
    return fig(path, alt) if (ROOT / path).exists() else p("<em>Pending: the run is under way or still to come.</em>")


STATUS = item("icepi-status", "Status, methods and open issues (4 Dec 2026)", ul([
    "<b>Goal:</b> read the phase detector on the FPGA (through the OPA2356 stage) instead of the scope, and later drive the VCO from the DAC. "
    "For both, the converters must be known in volts: ADC volts &rarr; code, DAC code &rarr; volts.",
    "<b>As built:</b> Icepi Zero (Lattice ECP5-25F), Jason Gallicchio&rsquo;s adapter and AD9280/AD9708 module (" +
    link("https://github.com/gallicchio/icepi-zero-dac-adc", "gallicchio/icepi-zero-dac-adc") + "). ADC IN is the left SMA and DAC OUT the right, "
    "with the USB ports toward you. Only the leftmost USB-C (&ldquo;Flash&rdquo;, FTDI FT231X) talks to the laptop: COM7 in Windows, "
    "<code>/dev/ttyUSB0</code> in WSL after <code>usbipd attach</code>.",
    "<b>Methods:</b> designs are loaded into SRAM from WSL (Jason&rsquo;s <code>make load-&lt;design&gt;</code>, or ours with "
    "<code>pd_opamp_fpga_adc/fpga/build.sh</code>), then the board is detached back to Windows and read from Python. "
    "Every scope reading is zoomed to the finest V/div that holds the level (<code>scope_zoom.py</code>).",
    "<b>Known:</b> DAC to ADC is linear to quantization. The ADC in volts: code = 126.54 + 25.26 V, within 0.44 code of a line and 0.4 code of Jason&rsquo;s fit "
    "(126.7 + 25.35 V) over &minus;2.5 to +2.5 V. Through the OPA2356 stage one code is 2.07 mV at the detector.",
    "<b>Open:</b> DAC code &rarr; volts at DC (running 4 Dec); DAC settling into the VCO&rsquo;s tuning input.",
    "<b>Pitfalls:</b> (1) On this laptop the FTDI ports (Icepi COM7, CGR-201 COM8) work for one program after a USB replug; "
    "the next program&rsquo;s first write can hang inside Windows. Attaching the board to WSL and detaching it resets the port. "
    "NoMachine&rsquo;s USB filter driver (nxusbf) on every USB device is a suspect, not tested. "
    "(2) About one 16384-byte record in 8 comes back short at 1 Mbaud (no flow control): retry it. "
    "(3) Unplugging the board loses the loaded design. (4) The scope cannot read a waveform that swings far past a zoomed window: "
    "overdriven by about 30 divisions, its input took about 80 &micro;s to recover, so the DAC is read one held code at a time."]), open_=True)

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
         ul(["Our design <code>pd_opamp_fpga_adc/fpga/dac_dc.sv</code> holds the code sent over the serial port and echoes it; codes 0&ndash;255 up, then down.",
             "DAC OUT &rarr; SMA-BNC cable &rarr; SDS1104X-E CH3 (1 M&Omega;), read zoomed to each level. Scripts: <code>capture_icepi_dac_dc.py</code>, <code>plot_icepi_dac_dc.py</code>.",
             "First try, reading <code>loopback.sv</code>&rsquo;s running staircase in zoomed windows, failed: the overdriven scope input recovered too slowly (pitfall 4). No data kept."])),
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
        ["B", "DAC code to volts", "DAC OUT &rarr; SMA-BNC &rarr; scope CH3", "move the cable to CH3", "dac_dc.sv: hold codes 0&ndash;255 up and down; zoomed scope reading", "linear, about 31 mV per code", "next"],
        ["C", "ADC volts to code", "stage output &rarr; ADC IN and CH1", "Pomona clips at the CH1 point", "capture.sv during the CGR-201 stage sweep", "Jason&rsquo;s fit", "done 4 Dec"]]),
    RESULTS, top=STATUS)
