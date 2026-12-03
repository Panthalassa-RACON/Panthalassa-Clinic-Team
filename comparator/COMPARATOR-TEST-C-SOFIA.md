# Comparator Test C: envelope detector → comparator (Sofia, 30 Nov 2026)

Board: EVAL-ADCMP604BKSZ (same chip as Test B). Detector: ADL5511. Time-stamped log: `COMPARATOR-BENCH-NOTES-SOFIA.md` (30 Nov entries). Scripts: `comparator/test_c_30nov/` (the CGR-only staircase and pulse script is `cmp_cgr_only.py`, called `cmp_cgr.py` in the 30 Nov log); shared CGR-201, WB-SG1 and guard code in `instruments/`.

## What changed since Test B

Test B (18–24 Nov, further down) never gave a stable trip point: near the threshold the output oscillated at 44–94 MHz, and the oscillation could latch. For 30 Nov the bench was rebuilt, all of these changes at once:
- **No scope probes, ground leads or grabbers on the inputs.** Each input is a straight BNC-to-SMA cable: IN− (J3) from CGR-201 C2BKNPC, IN+ (J1) first from CGR-201 C2BJ0VL, then from the detector's VENV by a short SMA cable.
- **No series resistors or RC filter on the inputs.**
- **Resistor leads cut short** (less loose metal near the board).
- **Outputs read by the CGR-201 only**, through 1 kΩ from each side of the 100 Ω load. Checked with a DMM: the read-out does not shift the outputs (1 mV).

Which of these changes matters was not separated.

## Results

**1. Comparator alone, DC staircase (CGR only).** The output switches within a band about 9 mV wide (−3 to +6 mV), the same going up and down, and repeats from sweep to sweep. Trip point ≈ −2 mV (spec ±5 mV). In Test B this band was 40–160 mV and latched up to 100 mV away. Every sweep started and ended in a quiet LOW.

**2. Comparator alone, slow pulses.** Steps ≥ +9 mV above the trip point: one clean switch per step, from both idle levels. Back at idle: quiet LOW in 36 of 36 windows. No latching.

**3. Detector → comparator, WB-SG1 generator, 1.1 GHz, ≈ 0 dBm.**
- RF off, threshold +20 mV above the detector's no-RF level (VENV ≈ 1.140 V): quiet LOW.
- Pulse top ≈ +263 mV above baseline. 1 kHz pulses are clean (52–53 edges for 52 expected, 50/50) for every threshold from +6 to +258 mV, and at every carrier tested (0.9–2.0 GHz).
- At 100 kHz and faster the output stays HIGH about 1 µs after the RF turns off. At 500 kHz the 1 µs gap is filled completely.

**4. Same with the Pluto as the RF source** (1.1 GHz, 0 dB ≈ 0 dBm, 1 kHz: identical, 52/53/52 edges, 50/50).
- Fixed RF-on time (5 or 2.5 µs), RF-off gap shrinking from 5 to 0.5 µs, read at 40 MS/s.
- **The output stays HIGH only 0.25–0.65 µs past RF off (median ≈ 0.45 µs), against 1.05 µs with the WB-SG1.** So about 0.6 µs of the earlier stretch comes from the generator side. *Unverified: that it is the WB-SG1's modulator turning off slowly; needs a scope on the RF or on VENV.*
- 1 µs gap: the output now dips partly toward LOW. 0.5 µs gap: never reaches LOW.
- New: 1–3 short spikes (≈ 0.1–0.2 µs) at every edge, not seen with the WB-SG1. *Unverified explanations: ringing on the Pluto's pulse edges crossing the low +20 mV threshold, or the comparator chattering while VENV crosses slowly. Next test: the same run at a threshold near mid-pulse (≈ +130 mV).*

## Limits of these numbers

- The CGR-201 is good to a few mV, so trip points and band widths here are ±a few mV. Absolute output levels come from the DMM.
- The CGR-201 bandwidth is about 5 MHz (estimate). It cannot show what happens inside the band (slow noise vs fast oscillation) or anything faster than about 0.1 µs.
- The pulse-train timing is set by the source; the WB-SG1's on/off "sent" trace in the plots is reconstructed, not measured.

## Next

- Lag test at a threshold near mid-pulse, to see if the edge spikes go away.
- More realistic envelopes from the Pluto: shaped (raised-cosine) bursts, noise plus a burst, two tones.
- Scope on VENV during the lag test, to place the remaining ≈ 0.45 µs (detector vs comparator).
