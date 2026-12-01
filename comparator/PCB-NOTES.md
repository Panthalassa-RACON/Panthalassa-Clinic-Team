# Comparator (ADCMP604): what the bench taught us for the PCB

> **⚠️ DRAFT: TO REVIEW AND REWRITE LATER.** Written by Claude on 1 Dec 2026 from the bench write-ups, during the repo cleanup, without review by the team. Not design guidance yet: check every point against its source before using it.

Each point says what to do on the board and where the evidence is. Sources: `COMPARATOR-TEST-RESULTS.md` (Emmy, 2–9 Nov),
`COMPARATOR-TEST-B-SOFIA.md` (18–24 Nov), `COMPARATOR-TEST-C-SOFIA.md` (30 Nov), time-stamped log `COMPARATOR-BENCH-NOTES-SOFIA.md`.
CGR-201 readings are good to a few mV; DMM readings are used for absolute levels.

## Layout around the inputs

1. **Keep IN+ and IN− free of stubs, test points, probe pads and loose wires.**
   With scope probes, grabber leads and ground clips on the board (Test B), the output oscillated at 44–94 MHz near the threshold,
   the oscillating band was 40–160 mV wide and moved with the position of the leads, and it could latch. With coax straight into
   the inputs and no probes (Test C), the band shrank to about 9 mV and never latched.
   *Unverified: which exact path fed the output back into the inputs; it was never isolated.*
2. **Route VENV to IN+ as a short, direct trace; no series parts unless they are needed** (Test C used none).
3. **Decouple the threshold (IN−) right at the pin.** It is a DC level; nothing fast should reach it.
4. **Keep the LVDS output pair tight and away from the inputs,** with the 100 Ω termination at the receiver.
   The output edges are what coupled back in Test B.

## Hysteresis

5. **Decide on hysteresis before layout.** The ADCMP604 has essentially none (< 0.1 mV), so with a slow-moving input any noise near
   the threshold toggles the output: ms-scale random toggling inside the ±5 mV band (Test C pulse test). Options: a feedback resistor
   from the output to IN+ (pads for it are cheap to add even if unpopulated), a small RC on VENV, or a minimum-width filter in the FPGA.
   Not tested yet on the bench.

## Threshold and levels

6. **Trip point offset ≈ −2 mV** (spec ±5 mV); switching band ≈ 9 mV wide, repeatable to 2–4 mV (Test C, DMM-mapped).
7. **Set the threshold relative to the measured no-RF VENV, not to a fixed voltage.** VENV idles at ≈ 1.14 V and drifts ≈ 10 mV
   during warm-up (envelope detector notes). +20 mV above it worked cleanly for 1 kHz pulses at 0.9–2.0 GHz and for every
   threshold from +6 to +258 mV under a +263 mV pulse top. The threshold must be generated on the board (DAC or divider from a
   reference that tracks the ED's EREF, if possible).
8. **Keep the threshold well below the pulse top.** Within ≈ 8 mV of the top the output chatters or misses pulses (Test C, section B).

## Supplies and power order

9. **VCC 3.3 V** (DMM 3.30 V on the bench); the two output pins sit at ≈ 1.04 V and 1.41 V (DMM), VOD ≈ 380 mV, common mode ≈ 1.23 V, all in spec.
10. **Power the comparator before the envelope detector, and remove it after.** VENV idles at 1.14 V, above what an unpowered
    comparator input accepts (−0.5 V to VCC + 0.5 V). On the PCB: sequence the rails, or add series resistance on IN+.
11. **VENV can reach ≈ 3.4 V at +17 dBm into the ED**: still inside VCC + 0.5 V at 3.3 V, but only just. A pad in front of the ED
    keeps it well inside (see the envelope detector notes).

## Timing (what the FPGA will see)

12. **The output stays HIGH ≈ 0.45 µs after the RF stops** (Pluto source, 30 Nov; 1.05 µs with the WB-SG1 generator, so ≈ 0.6 µs of
    that was the generator). RF-off gaps of 1 µs are partly filled; 0.5 µs gaps are not seen at all. Not yet split between the
    detector and the comparator. *Unverified: that the remaining 0.45 µs is the detector's fall time; needs a scope on VENV.*
13. **Short spikes (≈ 0.1–0.2 µs) at each edge** appeared with the Pluto source at a +20 mV threshold.
    *Unverified cause: ringing on the Pluto's edges, or comparator chatter while VENV crosses slowly.* Plan for a minimum-width
    filter in the FPGA either way.

## Still to test before committing the layout

- Hysteresis value (point 5).
- Fast pulses (50 ns–1.2 µs radar pulses) with a fast scope: the CGR-201 sees only up to ≈ 5 MHz.
- The comparator → FPGA LVDS link.
