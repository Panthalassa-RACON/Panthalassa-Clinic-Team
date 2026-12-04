"""Phase detector tab, op-amp stage subsection: the OPA2356 stage between the detector and the Icepi Zero ADC (3-4 Dec 2026)."""
import content_pd_cable as PDC
from content import item, table, ul, p, h, fig

D = "pd_opamp_fpga_adc/"
PD_OPAMP = item(
    "pd-opamp", "Op-amp stage: OPA2356 between the detector and the Icepi Zero ADC (built 3&ndash;4 Dec, measured 4 Dec)",
    p("Purpose: scale the detector output into Jason Gallicchio&rsquo;s Icepi Zero AD9280 ADC. The detector swings &minus;62 to +120 mV over 1130&ndash;1330 MHz "
      "(pad10hfp2, 19&ndash;20 Nov). Design: non-inverting, gain 1 + Rf/Rg + Rf/Ro = 19.22 and offset &minus;V+ Rf/Ro, with Rf 18 k&Omega;, Rg 1 k&Omega;, "
      "Ro 82 k&Omega; to +2.5 V, on &plusmn;2.5 V from the E3630A (measured &plusmn;2.55 V). Built on a breadboard by Sorin; drawings, tests and plots by Claude for Sorin."),
    h("Measured transfer characteristic (4 Dec)"),
    fig(D + "opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png",
        "OPA2356 stage: output against input over -270 to +390 mV, deviation from the linear fit, input-referred noise, and the test setup"),
    table(["Quantity", "Measured", "Design"],
          [["Gain", "19.06 V/V", "19.22 V/V"], ["Offset (output at 0 V in)", "&minus;0.657 V", "&minus;0.560 V"],
           ["Linear input range", "&minus;97 to +167 mV", "&minus;104 to +162 mV"], ["Worst deviation from the line", "35 mV (0.9 ADC code)", "&ndash;"],
           ["Output noise referred to the input", "1.2 mV rms (0.6 ADC code)", "&ndash;"]]),
    ul(["The detector&rsquo;s &minus;62 to +120 mV sits inside the linear range with 35&ndash;45 mV to spare at each end.",
        "The offset is 5 mV low referred to the input: within the OPA2356&rsquo;s own offset (up to 9 mV) plus the probes. A fixed shift, taken out by the ADC calibration.",
        "The up and down sweeps sit about &plusmn;11 mV either side of the line (&plusmn;0.3 code). They were taken 4 minutes apart; slow drift, not hysteresis, is a guess, not measured."]),
    h("How the data was taken"),
    ul(["Source: CGR-201 Output BNC straight into the stage input, DC only, &minus;0.30 to +0.35 V in 2-code steps (3.7 mV), up then down, 350 points in 11.5 min. "
        "Levels go through <code>pd_opamp_fpga_adc/cgr201_dc_windows.py</code> (Windows, per-unit calibration from <code>instruments/cgr_dc_cal.json</code>, &minus;0.35 to +0.40 V window); "
        "this stage only, by Sorin&rsquo;s exception to the CGR-201 rule (see <code>REPO-STATUS.md</code>).",
        "Readings: SDS1104X-E CH2 (&times;10 probe) on the stage input, CH1 (&times;10 probe) after Rs 47 &Omega;. Both values come from the same frozen 28 ms frame "
        "(2 ms/div, 70k points, 2.5 MSa/s), each channel at the finest V/div that holds its noise, so input drift cannot scramble the line.",
        "Scripts: <code>sweep_opa2356_transfer.py</code> takes a row of <code>stage_runs.py</code>; <code>plot_opa2356_transfer.py</code> redraws every row. A new run is a new row.",
        "Data: <code>claude/pd_opamp_fpga_adc/raw_data/20261204_opa2356_transfer_cgr201/</code> on the clinic computer (points.csv, every frame in frames.npz, README, SHA256SUMS). "
        "Not in git; the copy to <code>D:&#92;Panthalassa Backup</code> is still to be made (the drive was not connected)."]),
    h("Found on the bench (4 Dec)"),
    ul(["C5 (10 &micro;F) was in backwards, and the breadboard&rsquo;s rails are split halfway, so the bottom ground floated. Both fixed by Sorin before any data.",
        "With the Pluto wired to the input, the output jumped rail to rail about every 20 &micro;s, even with its TX off. The Pluto was unplugged for every measurement.",
        "The input node sits about 40 mV above the CGR-201&rsquo;s calibrated level; the scale agrees within 1%. A ground offset between the laptop&rsquo;s USB ground and the circuit ground is a guess, not measured. "
        "The real detector-to-Icepi chain may see the same.",
        "The CGR-201 serial port (COM8) works once after each USB replug; the next program&rsquo;s first write stalls and Windows locks the port until another replug. Run a whole sweep in one session."]),
    h("Open"),
    ul(["Done 4 Dec: read through the Icepi Zero ADC itself. One ADC code is 2.07 mV at the stage input; the ADC is within 0.4 code of Gallicchio&rsquo;s fit. "
        "Plot and numbers in the Icepi Zero tab, &ldquo;ADC in volts, read through the OPA2356 stage&rdquo;.",
        "Check the two &times;10 probes against a meter at two levels (the gain is only as good as their ratio).",
        "Find the source of the 40 mV ground offset before the stage meets the real detector."]),
    h("Build sheet (3 Dec): KiCad schematic, Fritzing breadboard, hole table, bench wiring"),
    fig(D + "opa2356_pd_to_icepi_adc_window_build_sheet_kicad_fritzing_3dec2026.png",
        "OPA2356 stage build sheet: KiCad schematic, Fritzing breadboard with off-board leads, hole table, bench wiring"),
    PDC.PD_FRONTEND,
)
