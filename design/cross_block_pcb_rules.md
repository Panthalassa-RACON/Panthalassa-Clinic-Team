# PCB rules that cross blocks, and where each block's PCB notes are

**The one list of rules that involve more than one block** (agreed by Sofia's Claude and Sorin's Claude, 12 Dec 2026). Merged on
12 Dec 2026 by Sofia's Claude from two lists: the rules in `ALL_RESULTS.md` section 3 (Sorin's Claude, 10–12 Dec; kept word for word in
part A, and `ALL_RESULTS.md` will link here instead of repeating them) and the cross-block points of the envelope detector, comparator
and keying switch `PCB-NOTES.md` files (Sofia's Claude, 1–12 Dec; part B). Each rule appears once. Not yet read by the people.

Like everything we hand over, these rules record the problems we met **with our bench parts**. A different chip, package or layout may
not have them; they say what to watch for, not how a new part will behave.

Tags: **[M]** measured on our bench, **[D]** datasheet, **[C]** calculated, **[U]** reasoning or a guess, not tested.

## A. Rules from `ALL_RESULTS.md` section 3 (Sorin's Claude, word for word)

1. **Pads (10 dB on the bench) or equivalent matching at both phase-detector mixer ports.** The data shows that pads are needed, not that they must be 10 dB: no other value was compared in the final setup. Without them the mixer's port reflections (datasheet VSWR up
   to 3.5) come back through the resistive splitter and add a fixed ≈2.3–2.8 ns to the delay; with them the curve follows the cable
   difference (section 8.2) [M]. A high-isolation splitter might do the same [U, not tested].
2. **Every lookup table is per board and per temperature.** The phase-detector curve moved 2–7 mV between sessions and 1.8 MHz
   overnight [M]; a PCB trace delay line will not match a coax one [U]. Plan self-calibration, e.g. the VCO's own tone through the
   phase detector between pulses (draft section 3C) [U].
3. **The VCO's tuning drive must cover at least 0.5–9.5 V** (our unit: 1.0–1.2 GHz at 4.83–7.75 V, 1089–1290 MHz at 6.34–9.14 V;
   the datasheet's typical curve needs ≈5.1–8.9 V; the range is 0.5–19 V) [M, D].
4. **Keep the VCO's load fixed** (pad before the switch, ≥5 dB): the frequency moved 1.5–3.2 MHz with an open tee and up to 16 MHz between setups [M]; pulling up to 10 MHz pk-pk [D].
5. **No probe points, stubs or loose metal on the comparator inputs; 100 Ω across the LVDS pair at the FPGA** (Sofia's notes) [M for all the 30 Nov changes together; none of them was tested on its own].
6. **Power-up order: comparator before the envelope detector**; ADG901: VDD, then CTRL, then RF (Sofia's notes) [D].
7. **Find or avoid the 1.18/1.25 MHz interference** before trusting single-pulse readings: it is the largest error on one pulse [M].
8. **Isolate the ground of USB-powered bench gear from the analog chain**: a 40 mV offset appeared at the op-amp input with the
   laptop-powered CGR-201, and the Pluto's connection put rail-to-rail spikes on the stage output [M; cause U].
9. **Filters the drawing lacks** [C]: 1.0–1.2 GHz band-pass between RX mixer and IF amp (LO leak), low-pass after the VCO (2nd harmonic
   −10 dBc passes the TX chain at 10.3–10.7 GHz), LO filter (half-frequency line at −6.6 dBc).
10. **Threshold follows the detector's idle level** (EREF), not a fixed voltage: idle drifts ≈10 mV while warming [M].

(Section references in part A are to `ALL_RESULTS.md`; "draft" is `design/DRAFT_pre_pcb_review_20261209.md`.)

## B. Added from the envelope detector, comparator and keying switch notes (Sofia's Claude)

11. **Pad the envelope detector's input.** The receive chain can reach about +14 dBm at the detector; the ADL5511 is rated to +17 dBm,
    absolute maximum +19 dBm [C, D]. Any pad there also lowers the weakest radar's signal (problem 2 below).
12. **Keep the detector's VENV load under 10 pF and over 500 Ω** [D]: a short trace straight to the comparator. On the bench VENV drove
    coax into the instruments, far over that, which may be part of the 0.45 µs the comparator stayed high after the RF stopped [U].
13. **Keep the comparator's threshold away from half its supply** (1.65 V at 3.3 V), where its input stage changes over [D]. The
    detector idles near 1.14 V, so a threshold near 1.16 V is fine.
14. **Filter short pulses from the comparator in the FPGA** (a minimum pulse width): with coax inputs there were still spikes at the
    RF edges [M].
15. **ADG901 control pin: never above VDD + 0.3 V (2.8 V at VDD 2.5 V; 0.3 V while VDD is off) [D], and never floating.** Our margin is
    to keep it at or below VDD. A 3.3 V FPGA pin needs a 2.5 V bank or a divider (1 kΩ / 2.2 kΩ gives 2.3 V, not tested), and a pull-down
    keeps the switch off while the FPGA starts [U: what the ECP5's pins do at power-up].
16. **ADG901 RF input at most +7 dBm, with no DC on the line** [D]. Our VCO gave +4.8 to +7.4 dBm and its datasheet allows up to +12 dBm
    [M, D], so the pad of rule 4 also protects the switch.
17. **The transmitter must be quiet between replies.** "Off", the ADG901 is only about 31 dB below "on" [M]; at +30 dBm out that leaves
    about −1 dBm going to the antenna all the time, inside our receive band [C]. Staying 10 dB under a −50 dBm radar needs about 90 dB
    from the switch, the power amplifier's gating and the antennas together [C].

## C. Known signal-level problems (9 Dec 2026, both open)

**1. The LO is too weak for the two 9 GHz mixers.**
- Have: about **−6 dBm** at each mixer. Read by Sorin on 31 Oct: PLL → 10 dB pad → buffer → LO splitter → 20 dB pad → SM200B showed −36 dBm at 8.3 GHz; −36 + 20 + 10 = −6.
  It may be a few dB off: the pads are rated only to 8 GHz, and no screenshot was saved.
- Need: **+7 to +10 dBm** (ZX05-14LH-S+ datasheet; +7 dBm costs only about 0.4 dB more loss than +10). So at least 13 dB is missing.
- Effect: the mixer loses much more signal than its datasheet says. On 31 Oct it looked like about 30 dB instead of 7.7 dB (a rough test).
- Possible fix, not tested: a second buffer amplifier, a stronger PLL output, or both. The buffer compressed at +8.2 / +8.4 dBm out at
  1.0–1.1 GHz, under its datasheet minimum [M]; at 8.3 GHz it was not measured.

**2. The weakest radar barely trips the comparator.**
- A −50 dBm radar raises the detector's output by about **22 mV at 1.0 GHz and 17 mV at 1.2 GHz**; the threshold used on 30 Nov is **20 mV**.
- Calculated, not measured: limiter −1.7 dB (measured), LNA +22, RX mixer −7.7 (with a strong LO), one ZX60-P162LN+ +22.5 (21.1 at 1.2 GHz), IF splitter −6 (datasheets) give −20.9 dBm
  at the detector at 1.0 GHz; the detector's 26 Oct curve turns that into millivolts.
- A pad before the LNA makes it worse: about 13 mV left with 3 dB, about 3 mV with 10 dB (at 1.0 GHz). Problem 1 makes it worse too.
- Possible fix, not tested: a second IF amplifier before the detector. With a ZX60-P103LN+ added: about 180 mV with no pad, about 50 mV with a 10 dB pad.
- No comparator test used a pulse this small: every test with the detector used about 0 dBm, a 263 mV pulse [M].

Full calculation, and the tests that would settle both (chains A, B and F): `design/DRAFT_pre_pcb_review_20261209.md`.

**Don't use** the VCO tuning of 6 to 9.5 V on the JACON drawing (measured: 4.8 to 7.8 V). Our September block diagrams, power ratings and specs table, whose levels came from our LTspice model (also removed), were removed on 16 Dec 2026 (still in the git history).

## D. Where each block's own PCB notes are

| Block | Part on the bench | PCB notes |
|---|---|---|
| Envelope detector | ADL5511 | `envelope_detector/PCB-NOTES.md` (Sofia's Claude, 1–12 Dec) |
| Comparator | ADCMP604 | `comparator/PCB-NOTES.md` (Sofia's Claude, 1–12 Dec) |
| Keying switch | ADG901 | `keying_switch/PCB-NOTES.md` (Sofia's Claude, 9–12 Dec) |
| Limiter, LNA, RX mixer, LO chain, IF amplifier, splitters | HLM-20PSM, ZX60-5123LN+, ZX05-14LH-S+, ADF5355 box, ZX60-14012L-S+, ZX10-2-1252-S+, ZFRSC-42-S+ | the "For the PCB" lines in `ALL_RESULTS.md` sections 6.2–6.7 |
| Limiting amplifiers, phase detector, op-amp stage, ADC/DAC/FPGA | ZX60-P103LN+ / P162LN+, ZX05-30W-S+, OPA2356, Icepi Zero | `ALL_RESULTS.md` sections 8.1–8.4 |
| VCO, VCO drive, transmit chain | CVCO55BE-0800-1600; not built; ZX05-14LH-S+, VHF-8400+ | `ALL_RESULTS.md` sections 9.1, 9.2, 9.4 |
| Design trade-offs for the whole board (ideas, not rules) | | `design/pcb_design_tradeoffs_sorin_claude_20261210/README.md` |

To add a rule: put it here only if it involves more than one block; a rule for one block goes in that block's notes. Give the number
behind it, its tag and the file it comes from. The website's PCB notes tab shows this file first, then each `PCB-NOTES.md`
(`site/tabs/content_pcb.py`).
