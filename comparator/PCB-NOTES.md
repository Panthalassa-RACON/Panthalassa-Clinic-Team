# Comparator (ADCMP604): what the bench taught us for the PCB

> **⚠️ DRAFT: TO REVIEW.** Written by Claude for Sofia on 1 Dec 2026; rearranged on 9 Dec 2026 to follow `design/part_writeup_guide.md`, with each number checked against the bench notes and the datasheet. Not yet reviewed by the team.

*These results are for the chip on its evaluation board, with its connectors, traces and extra components. The same chip on our PCB may behave differently.*

## 1. What it does

Compares the envelope detector's output (VENV, on IN+) with a threshold (on IN−) and tells the FPGA "radar pulse present".
Datasheet: `datasheets/ADCMP604.pdf` (Rev. C, also covers the ADCMP605).

## 2. PCB decision

**Not chosen.** All our results are for the first row.

| Chip | Package | Hysteresis | Output | Status |
|---|---|---|---|---|
| ADCMP604 | 6-lead SC70 | none | LVDS pair | tested (ADCMP604BKSZ) |
| ADCMP605 | 12-lead LFCSP | set by one resistor, up to about 160 mV | LVDS pair | not tested |
| ADCMP600 | not checked | 2 mV fixed | single CMOS line | in the design drawing, not tested |

## 3. Key findings

Voltages are IN+ minus IN−. The levels were set by CGR-201 generators; their scale comes from a DMM map of the board (three DMM readings of IN+ − IN−, straight line, residuals ≤ 1 mV: `data/cmp_board_cal_20261130.json`). The CGR-201s drift and are noisy by a few mV, so every trip level below is good to a few mV.

| Finding | Number and conditions | Applies to |
|---|---|---|
| Trip point | about 0 ± 4 mV: −2 mV by the DMM directly across the inputs at the code where it switched (bench log, 30 Nov); +2 to +4 mV where the output is high half the time, in the three staircases on the DMM map (re-read 12 Dec from `data/cmp_cgr_sweep_20261130_154807/160011/161216.csv`). Within the ±5 mV offset spec either way | **PCB** |
| Switching band | about 9 mV wide (−3 to +6 mV; mixed readings seen from −3.4 to +7.5 mV), the same up and down. The trip point is not its middle because the two numbers come from different methods (row above); clean outside it (coax inputs, no probes) | **unknown**: includes the CGR-201's 2–3 mV rms noise, and the CGR-201 cannot see anything faster than about 5 MHz |
| Latching | none in 36 of 36 checks with coax inputs. With probes and loose leads it latched | **PCB** (layout) |
| With the detector, 1 kHz pulses (500 µs on, 500 µs off) | every pulse caught, no extras, for any threshold from +6 to +258 mV under a +263 mV pulse (1.1 GHz, about 0 dBm) | **PCB** for strong, long pulses only. Every test with the detector used about 0 dBm (a 263 mV pulse); the weakest radar gives about 20 mV (item 3 below), and no pulse that small, nor any shorter than 2.5 µs, was tested |
| Other carriers | same result from 0.9 to 2.0 GHz, at one level (about 0 dBm) and one threshold (+20 mV) | **PCB** at that level only |
| Threshold too near the pulse top | within about 8 mV of the top: extra edges, then missed pulses | **PCB** |
| 0.45 µs stretch, and spikes at the edges | see section 5 | **unknown** |

**What this means for the board:**

1. **Set the threshold from the detector's idle level, not a fixed voltage.** It idles near 1.14 V and drifts about 10 mV. +20 mV above idle worked.
2. **Keep the threshold away from half the supply** (1.65 V at 3.3 V): the chip's input stage changes over there. Near 1.16 V is fine.
3. **Margin is very tight.** A −50 dBm radar raises VENV by only about **22 mV** at 1.0 GHz and **17 mV** at 1.2 GHz (calculated 9 Dec with the measured 1.7 dB limiter loss, one ZX60-P162LN+ and no pad before the LNA; our
   earlier estimate was 26–36 mV). That is right at a +20 mV threshold, and any pad before the LNA lowers it. Two IF amplifiers would fix it: `design/DRAFT_pre_pcb_review_20261209.md`, section 5.
4. **Plan a minimum-pulse-width filter in the FPGA** (section 5, edge spikes).

## 4. Differences from the datasheet

| | Datasheet | Measured | Conditions |
|---|---|---|---|
| Offset | within ±5 mV | about 0 ± 4 mV (−2 mV by DMM, +2 to +4 mV from the staircases: section 3) | 30 Nov |
| Supply current | 15 mA typical, 21 mA max | about 12 mA | 3.30 V |
| Output swing (VOD) | 245–445 mV, 350 typical | 379 mV (DMM, 30 Nov) | 100 Ω load |
| Output common mode | 1.125–1.375 V | 1.225 V (DMM, 30 Nov); about 1.30 V earlier (scope, 18–23 Nov) | the 80 mV difference is not explained |
| IN+ bias current | within ±5 µA | about 40 µA (2 Nov), 3.7 µA (23 Nov, same board) | see section 5 |
| Stability near the trip point | stable without hysteresis, given a good layout | oscillated with probes and loose leads | see section 5 |

## 5. Known failures

**The output oscillated near the threshold.**
- What happened: whenever IN+ was near IN−, the output oscillated at 27–94 MHz in a zone 40–160 mV wide. Moving a lead changed the zone, and the oscillation could latch and continue 40–100 mV away from the threshold. Emmy saw it on 5–9 Nov (27 MHz, clip leads); Sofia on 19–24 Nov (44–94 MHz, scope probes and grabber leads).
- Cause: the output reached the inputs through the wiring: IN+ carried 76–254 mV and IN− 100–224 mV at the same frequency. *Unverified: which path; it was never isolated.* The datasheet warns of the same thing with poor bypassing or extra capacitance (page 12).
- Fix: on 30 Nov, coax straight into the inputs, no probes, no series parts, short resistor leads. All changed at once, so we don't know which one mattered.
- For the PCB: the layout rules in section 6. Check for it on the first board.
- Data: `COMPARATOR-TEST-RESULTS.md` (Emmy), `COMPARATOR-TEST-B-SOFIA.md`, `COMPARATOR-TEST-C-SOFIA.md`.

**The IN+ input leaked, then didn't.**
- What happened: Emmy measured about 40 µA out of IN+ on 2 Nov and concluded the input is faulty. The same test on 23 Nov gave 3.7 µA, which is normal.
- Cause: unknown.
- For the PCB: use a new chip, not this one. The numbers here come from one board whose input once looked faulty.
- Data: `COMPARATOR-TEST-RESULTS.md`, `COMPARATOR-TEST-B-SOFIA.md`.

**The output stays high after the RF stops.**
- What happened: high for 0.25–0.65 µs (median about 0.45 µs) after RF off with the Pluto, 1.05 µs with the WB-SG1. A 1 µs gap between pulses is partly filled; a 0.5 µs gap is not seen.
- Cause: *Unverified: the detector, the comparator or the source's own edges.*
- For the PCB: the FPGA must not rely on gaps shorter than about 1 µs for now.
- Data: `COMPARATOR-TEST-C-SOFIA.md`, results 3 and 4.

**Short spikes at each edge.**
- What happened: 1–3 spikes of 0.1–0.2 µs at every edge, with the Pluto and a +20 mV threshold. Not seen with the WB-SG1.
- Cause: *Unverified: ringing on the Pluto's edges, or the comparator chattering while VENV crosses slowly.*
- For the PCB: the FPGA filter in section 3.
- Data: `COMPARATOR-TEST-C-SOFIA.md`, result 4.

## 6. Circuit around the chip

- **Inputs:** short, direct traces. No test points, probe pads, stubs or connectors on IN+ or IN−.
- **Threshold (IN−):** it is a steady voltage, so put a capacitor to ground right at the pin.
- **Output pair:** close together, away from the inputs, with 100 Ω across it **at the FPGA end**. The evaluation board has no resistor there (ours was external).
- **Supply:** several 0.01 µF capacitors right at the supply pin, each with its own vias to a solid ground plane (datasheet, page 10).
- **Hysteresis: decide before layout,** because it can decide the chip. The ADCMP605 sets it with one resistor. On the ADCMP604 it takes a resistor from the output back to IN+, which the datasheet says can itself cause oscillation. A small filter on VENV is the third way. None has been tested.
- **Into the FPGA:** the output is LVDS, not 0/3.3 V logic. It needs an LVDS input or a receiver chip, and can't drive the keying switch directly.

## 7. Power

- **3.3 V** (2.5–5.0 V; absolute maximum 6.0 V), about 12 mA. Single supply, VEE to ground.
- Inputs may go from −0.2 V to the supply + 0.2 V (absolute maximum ±0.5 V beyond the rails).
- **On before the envelope detector, off after it.** With the supply off, the detector's idle 1.14 V is too much for the input.
- VENV reaches about 2.7 V at +14 dBm into the detector (fine), and 3.4 V at +17 dBm (right at the 3.5 V limit). The pad in front of the detector keeps it safe.

## 8. Tests done

| Test | Who, when | Setup | Notes |
|---|---|---|---|
| DC levels, trip point, RF-off edge counts, detector pulses | Emmy, 2–9 Nov | clip leads, CGR-201, Siglent SDS1104X-E | `COMPARATOR-TEST-RESULTS.md` |
| Test B: trip point on the scope | Sofia, 18–24 Nov | scope probes and grabber leads; two CGR-201 | `COMPARATOR-TEST-B-SOFIA.md` |
| Test C: alone, then with the detector | Sofia, 30 Nov | coax inputs, read by CGR-201; WB-SG1, then Pluto | `COMPARATOR-TEST-C-SOFIA.md` |

## 9. Open questions

- Which chip: ADCMP604, 605 or 600.
- How much hysteresis, and how to add it.
- Pulses as short as a radar's (50 ns to 1.2 µs in the drawing, up to 2 µs in the racon standard): not tested.
- What happens inside the 9 mV band: slow noise or fast oscillation. The CGR-201 is too slow to tell.
- The LVDS link to the FPGA: not tested.
- How the threshold is made on the board.
