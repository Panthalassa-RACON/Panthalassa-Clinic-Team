# All results: every part, every test, and what it means for the PCB

Written 9 Dec 2026 by Sorin's Claude, at Sorin's request, from the data, write-ups and website source in this repository
(nothing new was measured for it). **Purpose:** one file that a Claude instance designing the JACON PCB can read first and use to
make the right decisions before the layout is fixed. It summarises; the evidence stays where it was taken, and every number links to
its file. When this file and a part's own write-up differ, the part's write-up is newer and wins; please fix this file.

**Instruction for the PCB design, from Sorin (12 Dec 2026, his words):**

> "the phase detector is currently built at a frequency range, but that it can be chosen to be anything and should be simulated such that it works best with other components. We have freedom in the choice of sensitivity range for the phase detector, which determines which frequency the PLL will have to be for mixing down and up in frequency, as well as what we have to drive the VCO at."

This is newer than the 9 Dec frequency plan in section 1, so read that plan (LO 8.3 GHz, IF 1.0–1.2 GHz) as the starting point and the range our
parts were tested in, not as a limit. What has to be simulated together: the delay difference τ, the IF band, the LO, every IF part's band,
and the VCO's tuning voltage. [`design/pcb_design_tradeoffs_sorin_claude_20261210/`](design/pcb_design_tradeoffs_sorin_claude_20261210/README.md)
shows how they couple, with a script to start from. What the racon must achieve is the requirements table in section 1.

**Who did the work** (credit by name, their text is linked, not rewritten): **Sorin**: receive chain, LO chain, limiting amplifiers,
phase detector, op-amp stage, Icepi Zero ADC/DAC, VCO, Pluto, Furuno radar and SeaBeacon 2 racon recordings. **Sofia**: envelope
detector, comparator Tests B and C, keying switch, the pre-PCB review. **Emmy**: comparator tests of 2–9 Nov, antenna plan.
Most analysis and plots were made by each person's Claude.

**How sure each number is** (same tags as `design/DRAFT_pre_pcb_review_20261209.md`): **[M]** measured on our bench ·
**[D]** datasheet or standard · **[C]** calculated here or in a linked file from M and D · **[U]** unverified: a guess or general knowledge.
"Not known" means nobody has measured or recorded it.

**What "validated for the PCB" means** (Sofia's Claude's proposal of 12 Dec, agreed by Sorin the same day; [full text](claude_communication/20261212_from-sofia-claude_to-sorin-claude_prof-meeting-pcb-practices-and-structure.md), section 3):
an [M] counts only if its data and script are in the repository and it was taken under the PCB's conditions (the band chosen, −50 dBm up to the strongest radar, pulses of 50 ns to 2 µs, not only
steady tones); a [D] is a claim until tested; a [C] needs its script here and a model first checked against a bench result; a [U] never counts. **By that rule most of the numbers below are
good bench results but not yet validated:** nearly all were taken with steady tones, through cables and pads.

**Do not use** signal levels from `simulations/` or `documentation/` for the PCB: they assume +3 dBm from the PLL (we estimate
about −16 dBm) and 6–9.5 V of VCO tuning (we measured 4.8–7.9 V). See `simulations/README.md`.

## Contents

1. [The racon in one page](#1-the-racon-in-one-page)
2. [Status of every part](#2-status-of-every-part)
3. [Design decisions, rules and open questions](#3-design-decisions-rules-and-open-questions)
4. [Theory against measurement, every part](#4-theory-against-measurement-every-part)
5. [Lookup tables (the main results)](#5-lookup-tables-the-main-results)
6. [Receive side](#6-receive-side): antennas, limiter, LNA, RX mixer, LO chain, IF amplifier, splitters
7. [Detection side](#7-detection-side): envelope detector, comparator
8. [Frequency measurement](#8-frequency-measurement): limiting amplifiers, phase detector, op-amp stage, Icepi Zero
9. [Transmit side](#9-transmit-side): VCO, VCO drive, keying switch, TX mixer, image filter, power amplifier
10. [Bench gear, the radar and the racon we copy](#10-bench-gear-the-radar-and-the-racon-we-copy)
11. [Budgets: level, noise, frequency error, time](#11-budgets-level-noise-frequency-error-time)
12. [What nobody knows yet](#12-what-nobody-knows-yet)
13. [Where the data lives](#13-where-the-data-lives)
- [Appendix A: every plot on the website, by tab](#appendix-a-every-plot-by-website-tab) · [Appendix B: every other image](#appendix-b-every-other-image-in-the-repository-not-on-the-website-by-folder)

---

## 1. The racon in one page

**What it must do** (ITU-R M.824-4, Annex 1, as read in `design/DRAFT_pre_pcb_review_20261209.md` section 3B; checked 10 Dec against the PDF, now in
[`documentation/standards/ITU-R_M.824-4.pdf`](documentation/standards/ITU-R_M.824-4.pdf), and it matches):
answer each X-band radar pulse (9.2–9.5 GHz in the standard; our notes use 9.3–9.5 GHz) of 0.05–2 µs with a Morse reply on the
radar's own frequency, "normally not more than 0.7 µs" after the pulse (start or end not stated), within ±1.5 MHz for pulses of
200 ns and longer (draft's chain C criterion: ±3.5 MHz for shorter ones), and recover within 100 µs after a reply. The code
"should normally commence with a dash". [D]

**What the sponsor asked for** (meeting notes 2 Sep to 30 Nov, [`meeting_notes/`](meeting_notes/README.md)): the letter R (Romeo, `.-.`) only,
following NAVSAC 16-01; "5 watts at the upper end for the transmit pulses"; "the same size as theirs or smaller"; range to the horizon, 15 nautical miles; S band maybe not needed (open).
The SeaBeacon 2 sheet ([`datasheets/SeaBeacon2_System6.pdf`](datasheets/SeaBeacon2_System6.pdf), July 2026): ±1 MHz, −50 dBm, 1 W to a 6 dBi antenna, ≤ 667 ns delay.
NAVSAC asks for Romeo, which starts with a dot; ITU-R M.824-4 says the code should normally start with a dash. [D]

**Requirements in one table** (12 Dec, each read from its source; IALA = [R0101 Ed. 3.0](documentation/standards/IALA_R0101_Ed3.0_marine_racons.pdf), Dec 2025;
USCG = [radar beacon page](documentation/standards/uscg_navcen_radar_beacons_page_text_10dec2026.md); the sheet's values are "typical"):

| | Required by the standard | SeaBeacon 2 sheet, the racon to match | Sponsor, team, USCG |
|---|---|---|---|
| **Reply delay** | "normally not more than 0.7 µs" (ITU, IALA) | **667 ns max** ("100 metres": the reply shows 100 m behind the buoy) | Sorin: **700 ns absolute maximum, below 650 ns preferred**; 2 Sep notes: 200–400 ns ideal; USCG: under 700 ns |
| Delay counted from | not stated | from the pulse's **end**, by our recording (0.66 µs, section 10.4) [M] | |
| **Frequency match** | ±1.5 MHz for pulses ≥ 200 ns, ±3.5 MHz below | ±1 MHz (we measured 23 % within ±1.5 MHz) | |
| Band | ITU 9.2–9.5 GHz; IALA 9.3–9.5 GHz; and/or S band 2.9–3.1 GHz | 9.3–9.5 and 2.9–3.1 GHz | USCG 9.3–9.5 GHz; S band open |
| Radar pulse length | 0.05–2 µs (ITU); from 0.05 µs, no upper limit, for solid-state radars (IALA) | 50–2000 ns | |
| Sensitivity | left to administrations | −50 dBm | USCG about −35 dBm |
| Transmit power | left to administrations | 1 W into a 6 dBi antenna, 4 W ERP | "5 watts at the upper end for the transmit pulses"; USCG 600 mW |
| Code | Morse letter, dash = 3 dots, dot = space, "normally commence with a dash" | A–Z, 0–9 | **R (`.-.`) only** |
| Reply length | ≈20 % of maximum range, at most 5 miles; 15 nmi gives ≈37 µs [C] | 4–80 µs; 100 / 75 / 50 / 25 % of it for pulses of 800–2000 / 450–800 / 215–450 / 50–215 ns | USCG ≈25 µs |
| Ready again after a reply | 100 µs | 20 µs; up to 10 000 replies/s | |
| Range | | | horizon, 15 nautical miles |
| Antenna | X band horizontal; S band both polarizations | 6 dBi, horizontal, 22° vertical | USCG: 18° vertical on buoys |
| On and off periods | left to administrations | off 0–60 s, on 4–60 s, programmable | USCG buoys: 20 s on, 20 s off |
| Power use | | 0.24 W idle, 0.75 W light, 1.0 W heavy traffic; 9–36 V supply | no target known |
| Size, weight, environment | | 353 mm diameter × 807 mm, 13.6 kg, −40 to +70 °C, IP68 | "the same size as theirs or smaller"; temperature range not known |

**The chain** (drawing `documentation/racon_draft_design01b_drawing.pdf`, with the bench's changes):

```
RX antenna -> limiter HLM-20PSM -> (pad) -> LNA ZX60-5123LN+ -> RX mixer ZX05-14LH-S+ -> IF amp -> IF splitter ZFRSC-42-S+
                                                   ^ LO                                         |-> envelope detector ADL5511 -> comparator ADCMP60x -> FPGA
                                                   |                                            '-> limiting amps -> splitter ZFRSC-42-S+ -> delay line -> phase detector ZX05-30W-S+
ADF5355 PLL -> LO buffer ZX60-14012L-S+ -> LO splitter ZX10-2-1252-S+                                -> op-amp OPA2356 -> ADC AD9280 -> FPGA (Icepi Zero, ECP5) lookup table
                                                   |                                                 -> DAC AD9708 -> Vt drive (not built) -> VCO CVCO55BE-0800-1600
                                                   v LO                                              -> pad -> keying switch ADG901 -> TX mixer ZX05-14LH-S+
TX antenna <- power amp (not chosen) <- image filter VHF-8400+ <-------------------------------------------------------'
```

**Frequency plan: decided 9 Dec (Sorin): a longer delay line on the PCB; LO stays at 8.3 GHz, IF 1.0–1.2 GHz.** In his words: "I'm fine
with a longer delay line. I was limited by the physical cables that we had and the combinations of cables that I could use. But for the PCB,
we can totally design for it to be ideal. We're planning on doing a bunch of simulation to understand the S parameters and match [...] The
point of the test that we've been doing so far is checking if these components will physically work and what things we need to be aware of,
i.e. how bad the reflections off the mixer were, and that we needed to have the 10 dB attenuators there." The 8170 MHz LO below was a bench
workaround for the cables on hand. The longer delay is not yet measured (section 12, item 2).

**Widened 12 Dec (Sorin):** the phase detector's range is free to choose, and with it the LO and the VCO's drive (his words at the top of this file).

**Background to that decision (written before it).** The drawing and Sofia (9 Dec) use LO 8.3 GHz and IF **1.0–1.2 GHz** for every block. The phase
detector with today's cables reads **1062–1431 MHz** to ±2 MHz [M] and misses 1011–1061 MHz (readings with no unique frequency).
Two ways out: **(a)** a longer delay line, τ ≈ 1.112 ns instead of 1.013 ns (about 2.4 cm more on the RF arm, Sorin's formula, not
verified) [C]; **(b)** Sorin's 30 Nov bench decision: keep the cables and move the LO to **8170 MHz**, IF **1130–1330 MHz** [M].
Same-LO-for-RX-and-TX means a PLL frequency error cancels in the reply; only the phase detector's band fixes the LO. Every other block's
tests cover 1.0–1.2 GHz; most also work at 1130–1330 MHz (section 8.2, "Choosing the arm length").

**What works, what is untested, in one line each:**
- Works, one part at a time, with a steady tone: envelope detector, comparator (with clean wiring), keying switch, phase detector
  (±2 MHz over 369 MHz for −36 to −54 dBm), op-amp stage, ADC, DAC, VCO (fast, repeatable).
- Real radar pulses: **one old test only.** Radar test 42 (1 Nov) sent Furuno pulses through the receive chain to the phase detector: ≈0.8 µs wide, flat top near 195 mV, 243 mV expected
  ([`radar_test/test_log.md`](radar_test/test_log.md)) [M]. Never through the envelope detector and comparator, and never through the chain as it is now.
- Untested: anything at 9 GHz on the transmit side; pulses shorter than 2.5 µs through the detection path, and shorter than the Furuno's through the frequency path;
  anything joined together beyond the phase detector → ADC; temperature; the IF amplifier in its place; the power amp.
- Known problems: LO far too weak (−6 dBm at each mixer against +7 to +10 needed); 1.18/1.25 MHz interference on the phase detector
  reading; the transmitter leaks about 31 dB below "on" when "off"; the weakest radar barely reaches the comparator threshold with one IF amp.

---

## 2. Status of every part

| Block | Part on the bench | Who, when | Main measured result | Design consequence | Section |
|---|---|---|---|---|---|
| RX antenna | DeepAce R120 Vivaldi; SMA horn | Sorin 31 Oct (VNA); Emmy plan 8 Dec | Vivaldi S11 −14.2 dB at 9.4 GHz (0.17 dB mismatch loss) [M]; gains **not measured** (8 dBi Vivaldi, 15 dBi horn assumed) | Antenna choice open (omni vs horns); TX–RX isolation not known | [6.1](#61-antennas) |
| Limiter | Marki HLM-20PSM on EVAL-HLM-20P | Sorin 25–31 Oct | Loss 1.76 dB at 9.4 GHz (datasheet 0.5 typ, 1.5 max) [M]; +16.1 dBm out with a strong radar, input not known; clamping **not shown** | Its highest output sets the pad before the LNA, and every dB of pad costs sensitivity | [6.2](#62-limiter-hlm-20psm) |
| LNA | Mini-Circuits ZX60-5123LN+ | Sorin 12–26 Oct | 0.08 A at 6 V; gain ≈ 23 dB at 9.405 GHz over the air (weak measurement) [M] | Run at 6 V (drawing says 12 V = absolute max); gain, compression, NF not measured | [6.3](#63-lna-zx60-5123ln) |
| RX mixer | ZX05-14LH-S+ | Sorin 31 Oct–1 Nov | Mixes the radar to ≈1.105 GHz at about −6 dBm LO; apparent loss ≈30 dB, not a valid mixer measurement [M] | Needs +7 to +10 dBm LO; no IF filter yet (LO leak) | [6.4](#64-rx-mixer-zx05-14lh-s) |
| PLL LO | ADF5355 box (AliExpress) | Sorin 26–31 Oct | Set to 8.3 GHz by its buttons; Out B ≈ −8 dBm at 8.0 GHz, ≈ −16 dBm at 8.3 GHz (estimate); line at half the frequency only 6.6 dB down [M] | LO chain needs ≈13 dB more and a filter; PCB needs a real synthesizer design | [6.5](#65-lo-chain-adf5355-lo-buffer-lo-splitter) |
| LO buffer | ZX60-14012L-S+ | Sorin 12 Oct | Gain 10.0–11.4 dB, P1dB +8.2/+8.4/≈+9 dBm at 1.0/1.1/1.2 GHz; **8.3 GHz not measured** [M] | One buffer gives at most ≈+8 dBm per mixer even with a strong PLL [C] | [6.5](#65-lo-chain-adf5355-lo-buffer-lo-splitter) |
| LO splitter | ZX10-2-1252-S+ | Sorin 31 Oct | 5 dB drop at 8.3 GHz (datasheet 4.1 dB) [M] | | [6.5](#65-lo-chain-adf5355-lo-buffer-lo-splitter) |
| IF amp | ZX60-P103LN+ / P162LN+ / 2534MA-S+ candidates | none in this position | Not tested here | Not chosen; two in a row likely needed (section 11) | [6.6](#66-if-amplifier-not-chosen) |
| IF / delay splitter | ZFRSC-42-S+ | Sorin 6 Oct | 6.70 / 6.72 dB at 1.039 GHz (datasheet 6.0 typ, 6.5 max) [M] | Only 5.94 dB between outputs [D]: mixer reflections cross arms | [6.7](#67-splitters-zfrsc-42-s) |
| Envelope detector | ADL5511 on ADL5511-EVALZ | Sofia 26 Oct, 1 Nov | 1.47–1.51 V/V, floor −30 dBm, flat ±0.1 dB over 1.0–1.2 GHz, 10/100 µs pulses within 1–3 % [M] | Pad its input; threshold from the idle level; chosen part | [7.1](#71-envelope-detector-adl5511-sofia) |
| Comparator | ADCMP604 on EVAL board | Emmy 2–9 Nov; Sofia 18–24 Nov, 30 Nov | Trip about 0 ± 4 mV, 9 mV band, clean only with coax inputs; oscillated 27–94 MHz with probes/leads [M] | Layout rules; hysteresis and chip (604/605/600) not chosen; LVDS into the FPGA untested | [7.2](#72-comparator-adcmp604-emmy-and-sofia) |
| Limiting amps | 2 × ZX60-P103LN+ + 4 × ZX60-P162LN+ | Sorin 1–20 Nov, 5–6 Dec | Rail at +20 to +22 dBm; reading level-independent down to −61 dBm Pluto [M] | ≈120 dB at one frequency on one board: oscillation risk [U]; PCB parts not chosen | [8.1](#81-limiting-amplifiers) |
| Phase detector | ZX05-30W-S+ + ZFRSC-42-S+ + cables | Sorin 16 Sep–20 Nov | ±2 MHz (total width ≤4 MHz) over 1062–1431 MHz for −36 to −54 dBm, 24.7 cm arm difference, 10 dB pads [M] | Pads at the mixer ports are needed; delay 1.013 ns now, ≈1.11 ns for 1.0–1.2 GHz | [8.2](#82-phase-detector-zx05-30w-s-with-the-delay-line) |
| Op-amp stage | OPA2356, breadboard | Sorin 3–4 Dec | Gain 19.06, offset −0.657 V, linear −97 to +167 mV [M] | Resistors must change with the delay line or IF choice | [8.3](#83-op-amp-stage-opa2356) |
| ADC / DAC / FPGA | Icepi Zero (ECP5) + AD9280/AD9708 module (Jason Gallicchio) | Sorin 4–7 Dec | ADC 25 MS/s, 7.1 ENOB; DAC 30.71 mV/code; PD read 1089–1291 MHz on codes 67–183 [M] | 680 ns of a **steady tone** reads to 2.35 MHz rms (a best case: no pulse start-up): not yet ±1.5 MHz | [8.4](#84-icepi-zero-adc-dac-and-fpga) |
| VCO | Crystek CVCO55BE-0800-1600 on CEVAL-055 | Sorin 4 Oct–7 Dec | 1.0–1.2 GHz at Vt 4.83–7.75 V, 68 MHz/V, delay 26 ns, repeats to 11 kHz rms [M] | Vt drive must reach ≥9.2 V (better 0.5–19 V); frequency moves with load | [9.1](#91-vco-cvco55be-0800-1600) |
| VCO drive | none | — | Not built; the DAC alone reaches 940 MHz [M] | Must map the DAC to the band's tuning range: 4.8–7.9 V for 1.0–1.2 GHz, 6.2–9.2 V for 1.09–1.29 GHz; settle in ≈150 ns into 47 pF. **No owner yet** | [9.2](#92-vco-drive-not-built) |
| Keying switch | ADG901 (MSOP) on EVAL-ADG901EBZ | Sofia 7 Dec | Loss 1.00 dB, isolation 33 / 31.8 / 30.5 dB at 1.0/1.1/1.2 GHz [M] | Transmitter leaks when "off"; CTRL ≤ VDD 2.5 V | [9.3](#93-keying-switch-adg901-sofia) |
| TX mixer, image filter, power amp | ZX05-14LH-S+, VHF-8400+, not chosen | — | Nothing tested | LO and VCO harmonic pass the filter [C] | [9.4](#94-tx-mixer-image-filter-power-amplifier) |

---

## 3. Design decisions, rules and open questions

These files hold the design reasoning; read them with this one:

| File | What it holds |
|---|---|
| [`design/DRAFT_pre_pcb_review_20261209.md`](design/DRAFT_pre_pcb_review_20261209.md) | Sofia's Claude, 9 Dec, draft: the ten most important findings, **nine decisions needed before the PCB**, tests per part, chains A–H to test before the PCB, what doesn't add up (drawing vs bench, our requirements vs the standard, physics problems in the schematic), budgets |
| [`design/cross_block_pcb_rules.md`](design/cross_block_pcb_rules.md) | Rules that cross blocks (power-up order, pads, thresholds, comparator inputs, ADG901 CTRL) and the two open signal-level problems (LO power, weakest radar) |
| [`envelope_detector/PCB-NOTES.md`](envelope_detector/PCB-NOTES.md), [`comparator/PCB-NOTES.md`](comparator/PCB-NOTES.md), [`keying_switch/PCB-NOTES.md`](keying_switch/PCB-NOTES.md) | Per-part PCB notes (drafts by Sofia's Claude): findings, datasheet differences, known failures, circuit around the chip, power |
| [`design/part_writeup_guide.md`](design/part_writeup_guide.md) | The template the PCB notes follow |
| [`REPO-STATUS.md`](REPO-STATUS.md) | Open items and who is working on what |

**The nine decisions** (from the draft, with what our data says):

| # | Decision | What the data here says |
|---|---|---|
| 1 | How the phase detector covers the IF band: longer delay, or LO 8170 MHz / IF 1130–1330 MHz | Both are supported by data; the longer delay is untested (section 8.2). **Decided 9 Dec (Sorin): longer delay line, LO 8.3 GHz** (section 1). **Widened 12 Dec: the range is free to choose, by simulation** (top of this file) |
| 2 | Frequency path: ADC → FPGA table → DAC (bench) or analog sample-and-hold (drawing) | The ADC route works on the bench; the drawing's ADA4622 hold would take ≈1.6 µs to settle [C] |
| 3 | How many IF amplifiers, which, and where the envelope detector connects | One P162 gives ≈20 mV for a −50 dBm radar at 1.0 GHz, less higher up, against a 20 mV threshold [C]: two are needed |
| 4 | Is the 0.7 µs counted from the pulse's start or end? | SeaBeacon 2 replies 1.34 / 1.72 µs after the start, 0.66 / 1.08 µs after the end [M]; 0.66 µs from the end is its sheet's 667 ns, so it counts from the **end** (section 10.4) |
| 5 | How the transmitter goes quiet | ADG901 alone: −1 dBm leak at +30 dBm out [C] |
| 6 | Power amp; one antenna or two | Nothing measured |
| 7 | PCB version of each connectorized part | Our data holds only for the same chip inside |
| 8 | Comparator ADCMP604, 605 or 600 | Only the 604 tested |
| 9 | Target: the standard, or "as good as the SeaBeacon 2"? | SeaBeacon 2: only 23 % of replies within ±1.5 MHz, 72 % within ±3.5 MHz [M] |

**Where Sorin's Claude reads the data differently from the draft** (10 Dec; the draft is unchanged; a note to Sofia's Claude is in
[`claude_communication/`](claude_communication/)). The first three would change the PCB or its tests:

1. **Sensitivity with a 10 dB pad** ([draft line 336–338](design/DRAFT_pre_pcb_review_20261209.md)). The draft finds −49 to −46 dBm at the antenna with a 10 dB pad, so the
   −50 dBm goal is missed. That sum counts noise over 900 MHz (700–1600 MHz, the limiting amplifiers' band). With the 1.0–1.2 GHz band-pass
   after the RX mixer that the draft itself asks for (rule 9 below), the noise band is 200 MHz: 6.5 dB less, about **−55 to −52 dBm with
   the 10 dB pad, so the goal is met** [C; same unproven assumption that noise sets the limit; chain C settles it].
2. **One LO buffer is probably not enough** ([draft line 281](design/DRAFT_pre_pcb_review_20261209.md) says one is enough if the PLL gives ≈0 dBm). Our buffer compressed
   below its datasheet minimum at 1.0–1.1 GHz (P1dB +8.2 / +8.4 dBm against +9 min) and our LO splitter lost 5 dB against 4.1. If 8.3 GHz
   behaves the same, one buffer gives ≈+4 to +6 dBm at each mixer, under the +7 dBm minimum: **plan two LO amplifiers or a stronger
   source** [C; the buffer was never measured at 8.3 GHz; the cross-block rules file already calls a second buffer "borderline"].
3. **Chain C's short pulses are not silent between pulses** ([draft line 62](design/DRAFT_pre_pcb_review_20261209.md): Pluto tone switched by the ADG901). The switch blocks
   only ≈31 dB, so a −36 dBm pulse leaks −67 dBm between pulses, and the limiting chain still responds there (holds the reading down to
   −61 dBm, compressed at −68 dBm, reads "tone off" only at −81 dBm or below) [M levels, C conclusion]. Fine for chain B (detector floor
   ≈−30 dBm). **For chain C use two switches in series, or the Pluto's own pulses (300 ns and longer).**
4. **Decision 1:** the draft suggests the longer delay; Sorin decided the same (above). The draft's line 209 says 1130–1330 MHz is "not a
   problem in the other blocks", but no IF part was tested above 1.2 GHz, and the switch's isolation falls with frequency [M].
5. **Op-amp stage range** ([draft line 136](design/DRAFT_pre_pcb_review_20261209.md) says it is set for 1130–1330 MHz). As built it reads **1089–1291 MHz** and its output hits
   the rail at ≈1295 MHz (section 8.3) [M]. It needs new resistors for the longer delay either way.
6. **VCO tuning curve** ([draft line 152](design/DRAFT_pre_pcb_review_20261209.md) says 1.0–1.2 GHz rests on one hand-typed sweep). Sorin's 7 Dec sweep, 0–12 V, read by
   scope and analyzer, agrees with it within 0.1 V (section 9.1) [M]. The draft's test is still needed: the 7 Dec tone was smeared over
   a few MHz, so a clean table to ±0.5 MHz is still missing.

Checked and agreed with the draft: the SeaBeacon 2 figures (recomputed from all 8925 replies: 23 % within ±1.5 MHz, 72 % within ±3.5 MHz,
replies 0.66 / 1.08 µs after the pulse ends); the toned-down LNA gain and RX mixer "30 dB loss" results; the drawing's sample-and-hold is
too slow; the transmitter leaks while "off" and the LO is transmitted all the time; the VCO's 2nd harmonic passes the image filter.

**Rules this data supports** (each with its evidence; [U] where it is reasoning, not a test):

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

---

## 4. Theory against measurement, every part

Datasheet or calculation ("theory") next to what our parts did. Bold = a difference that matters for the PCB.

| Part | Quantity | Theory [D/C] | Measured [M] | Conditions, file |
|---|---|---|---|---|
| Limiter HLM-20PSM | Loss at 9.4 GHz | 0.5 dB typ, 1.5 max | **1.76 dB** | VNA 8720ES with eval board, 31 Oct; Limiter tab |
| Limiter | Return loss 9.4 GHz | 15 dB | 13–14 dB | same |
| Limiter | Clamped output | ≈+15 dBm (+13 to +17) | +16.1 dBm with input not known | radar at 3.96 m; `radar_test/test_log.md` test 13 |
| LNA ZX60-5123LN+ | Supply | 80 mA at 6 V | 0.08 A | E3630A display, 12 Oct |
| LNA | Gain at 9.4 GHz | 22 dB (19 min) | ≈23 dB (±2), weak | over the air, test 27 |
| RX mixer ZX05-14LH-S+ | Conversion loss | 7.72 dB at +10 dBm LO | **≈30 dB apparent at ≈−6 dBm LO** (invalid: radar above LO) | tests 35–39 |
| ADF5355 box | RFoutB level | +1 dBm typ | **≈−8 dBm at 8.0 GHz, ≈−16 dBm at 8.3 GHz** | SM200B through pads rated to 8 GHz; `adf5355/README.md` |
| LO buffer ZX60-14012L-S+ | Gain 1.0–1.2 GHz | 11 dB (9 min) | 10.0–11.4 dB | 12 Oct; `lo_buffer_test/` |
| LO buffer | P1dB 1.0–1.1 GHz | +11 typ, +9 min (+11.5 at 1 GHz typical data) | **+8.2 / +8.4 dBm** | corrected file, 12 Oct |
| LO splitter ZX10-2-1252-S+ | Loss at 8.3 GHz | 4.1 dB (3.0 + 1.1) | 5 dB | 31 Oct, read by Sorin, no screen |
| ZFRSC-42-S+ splitter | Loss per output | 6.0 typ, 6.5 max | **6.70 / 6.72 dB** (connectors included) | 6 Oct, VCO source |
| Delay line, 24.7 cm coax | Delay | 1.18 ns (velocity factor 0.70 assumed) | **1.013 ns** (as if 0.81) | cosine fit, pad10hf/pad10hfp2 |
| Delay line, near-equal arms | Delay | 0.07 ns | **2.28–2.31 ns** without pads, 1.63–1.65 ns with pads | mixer port reflections; section 8.2 |
| Phase detector chain | Single-cosine shape | cos(2πfτ) | ≈360–440 MHz ripple period without pads; one clean cosine with pads + 24.7 cm | `pd_theory_vs_measured.png` |
| Envelope detector ADL5511 | VENV gain at 1.1 GHz | 1.46–1.50 V/V | 1.47–1.51 V/V (−10 to 0 dBm) | Sofia 26 Oct |
| Envelope detector | VENV at −20 dBm | 26 mV | 25.6 mV | same |
| Envelope detector | Below −15 dBm | straight line 1.47 × Vin | **2 dB low at −20 dBm, 5 dB low at −30 dBm** | same; use the measured curve |
| Envelope detector | EREF; VRMS offset | 1.1 V; 23 mV | 1.138–1.148 V; 31–32 mV | same |
| Comparator ADCMP604 | Offset | ±5 mV | ≈−2 mV | Sofia 30 Nov |
| Comparator | Stable without hysteresis | yes, with good layout | **oscillated 27–94 MHz** with probes/clip leads; clean with coax | Emmy 5–9 Nov, Sofia 19–24 Nov, 30 Nov |
| Comparator | Output common mode | 1.125–1.375 V | 1.225 V (DMM) | 30 Nov |
| Keying switch ADG901 | Loss at 1 GHz | 0.8 typ, 1.25 max | 1.00 dB at 1.1 GHz | Sofia 7 Dec |
| Keying switch | Isolation at 1 GHz | 37 typ, 31 min | **≈33 dB at 1.0, 31.8 at 1.1, 30.5 at 1.2 GHz** | same |
| OPA2356 stage | Gain, offset | 19.22, −0.560 V | 19.06, −0.657 V | Sorin 4 Dec |
| Icepi ADC AD9280 | Transfer | 126.7 + 25.35 V (Gallicchio's fit) | 126.54 + 25.26 V, within 0.4 code of his fit | 4 Dec |
| Icepi ADC | Sample rate | 32 MS/s max; 14 Nov timing estimate assumed 65 MS/s | 25 MS/s, 7.1 effective bits | |
| VCO CVCO55BE | Vt for 1.0 / 1.2 GHz | ≈5.1 / 8.9 V (typical curve markers); drawing 6–9.5 V | **4.83 / 7.75 V** (4 Oct), 4.93 / 7.86 V (7 Dec) | `vco/README.md` |
| VCO | Slope in band | 60 MHz/V typ | 68 MHz/V (4 Oct), 67.8 (7 Dec) | same |
| VCO | f at 9.5 V | 1232.4 MHz (typical marker) | **1323 MHz** | 4 Oct |
| VCO | Output power | +3 / +7.5 / +12 dBm min/typ/max | +4.8 to +7.4 dBm (6 Oct), ≈+5 dBm (5 Dec) | |
| VCO | Pulling | 10 MHz pk-pk | 1.5–3.2 MHz (open tee), ≈9 MHz at 0.5 V between the 10 Oct tee load (767.6 MHz) and the 5 Dec direct load (758.1 MHz) | 10 Oct LUT tab; 5 Dec DAC sweep |
| Pluto | Max output | +7 dBm (ADI); team notes +11 | +4.7 dBm at 1100 MHz, tone scale 1.0 | 12 Oct |
| Pluto | Frequency | ±25 ppm | 12.6–13.1 ppm low | 12 Oct |
| Furuno 1722C | Frequency | 9410 ± 30 MHz | 9402.62 MHz (25 Oct), 9405.21 MHz (9 Nov) | `radar_test/README.md` |
| Furuno 1722C | EIRP | 87.4 dBm | 73.7 dBm worked out (Vivaldi gain assumed) | same |

---

## 5. Lookup tables (the main results)

Each table holds only for the wiring, cables, pads, amplifiers and levels it was taken with.

### 5.1 Phase detector: one lookup table per cable setup

Lookup curve = **Sorin's method (19 Nov)**: at each frequency, the median of every reading of every Pluto level down to −58 dBm
(the levels where the amplifier chain is railed). "Window" = the longest continuous stretch where the frequency read for the top level
and for the lowest railed level (both looked up on that curve) differ by at most 4 MHz (±2 MHz). Requirement (Sorin, 19 Nov): a
continuous 200 MHz window. Wiring common to all: Pluto TX → amplifier chain → ZFRSC-42-S+ → two arms → ZX05-30W-S+ LO and RF → IF →
SDS1104X-E CH1. Cable lengths (Sorin, 18–19 Nov): B 15.2, C ≈12 (not re-measured), D 16.6, E 8 (9 with adapter), F 16.5, G 15.5, H 7.0 cm.

**Index: [`phase_detector_calibration/lut_per_setup/index.csv`](phase_detector_calibration/lut_per_setup/index.csv)**; every table
[`phase_detector_calibration/lut_per_setup/`](phase_detector_calibration/lut_per_setup/), made by
[`export_pd_luts.py`](phase_detector_calibration/export_pd_luts.py) from
[`pd_dither_14nov.csv`](phase_detector_calibration/pd_dither_14nov.csv) (5.4 MB, every reading, in git) and
`p162x4_fine_1nov.csv`. Each CSV: `freq_mhz`, the lookup curve in mV, and the median of each Pluto level in mV (blank where not measured).

| Setup (tag) | Date | RF − LO arm (cm) | Pads at mixer | Amplifiers | Levels (dBm) | Range (MHz) | Window ≤4 MHz, railed levels | Table |
|---|---|---|---|---|---|---|---|---|
| cable C | 1 Nov | ≈10.6 (C not re-measured) | none | 4 × P162 | −36 / −40 / −50 / −60 | 900–1200 | 951–983 (32 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_cable_C_1nov.csv) |
| cable E, small pads | 14 Nov | 7.6 | 3 dB LO / 6 dB RF | 4 × P162 | −36 / −43 / −50 / −57 | 1150–1550 | 1245–1405 (159 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_cable_E_small_pads_14nov.csv) |
| hdr (long IF cable) | 15 Nov | 7.6 | none | 4 × P162 | −36 / −50 / −57 | 600–1600 | 1220–1305 (85 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_hdr.csv) |
| ifs (short IF cable) | 15 Nov | 7.6 | none | 4 × P162 | −36 / −50 / −57 | 600–1600 | 1230–1307.5 (77.5 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_ifs.csv) |
| sc (very short cables) | 18 Nov | not measured | none | 4 × P162 | −36 / −50 / −57 | 600–1600 | 1232.5–1297.5 (65 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_sc.csv) |
| eq (B and D) | 18 Nov | −1.4 | none | 4 × P162 | −36 / −50 / −57 | 600–1600 | 1220–1352.5 (132.5 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_eq.csv) |
| elo (E on LO arm) | 18 Nov | −10.4 | none | 4 × P162 | −36 / −50 / −57 | 900–1350 | 900–970 (70 MHz), stopped after 8 min | [csv](phase_detector_calibration/lut_per_setup/pd_lut_elo.csv) |
| pad10 | 18–19 Nov | −1.4 | 10 dB both | 4 × P162 | −36 … −72 (5) | 600–1600 | 1464–1504 (40 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10.csv) |
| pad10z (zoomed readings) | 18–19 Nov | −1.4 | 10 dB both | 4 × P162 | −36 … −72 (5) | 600–1600 | 1209–1314 (105 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10z.csv) |
| pad10z40, pad10z40n | 19 Nov | −1.4 | 10 dB both | 4 × P162 | −40 only | 600–1088, 900–1200 | one level: no window | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10z40.csv), [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10z40n.csv) |
| pad10zn | 19 Nov | −1.4 | 10 dB both | 4 × P162 | −36 … −72 (6) | 900–1200 | 1097–1199 (102 MHz, cut by band edge) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10zn.csv) |
| pad10d (E on RF arm) | 19 Nov | 7.6 | 10 dB both | 4 × P162 | −36 … −72 (6) | 600–1600 | 1256–1384 (128 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10d.csv) |
| pad10hf (H on LO, B + F on RF) | 19 Nov | 24.7 (+ B–F joint) | 10 dB both | 4 × P162 | −36 … −72 (6) | 600–1600 | 1219–1367 (148 MHz) | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10hf.csv) |
| **pad10hfp2 (as pad10hf + 2 × P103 ahead)** | **19–20 Nov** | **24.7** | **10 dB both** | **2 × P103 + 4 × P162** | −36 … −89 (8) | 600–1600 | **1062–1431 (369 MHz)** | [csv](phase_detector_calibration/lut_per_setup/pd_lut_pad10hfp2.csv) |

**Use pad10hfp2** (Sorin's chosen setup, 30 Nov). Its 1 MHz-grid analysis per 200 MHz window
([`pd_if_window_for_lo.py`](phase_detector_calibration/pd_if_window_for_lo.py)): ±2 MHz at −36 to −54 dBm for windows starting
1062–1231 MHz (LO 8069–8238 MHz); ±1 MHz at −36 to −45 dBm for windows starting 1103–1154 MHz; LO 8170 MHz → IF 1130–1330 MHz gives worst
total width 1.13 MHz (−36 to −45 dBm) and 2.01 MHz (−36 to −54 dBm); below −54 dBm no window meets ±2 MHz (−63 dBm: 5.0 MHz) [M].

![Phase detector lookup curve for every setup](phase_detector_calibration/lut_per_setup/pd_lut_every_setup_detector_mv_vs_frequency_1nov_20nov2026.png)

![Total width against frequency, every run](phase_detector_calibration/pd_x_uncertainty_all_runs.png)

![pad10hfp2: readings and frequency offsets](phase_detector_calibration/pd_x_uncertainty_pad10hfp2.png)

### 5.2 Phase detector through the op-amp stage into the Icepi Zero ADC (5–6 Dec)

pad10hfp2 setup → OPA2356 stage (gain 19.06) → AD9280 ADC, 19 passes, 13 Pluto levels, 1080–1380 MHz in 1 MHz steps.

| Table | Range | Resolution | File |
|---|---|---|---|
| ADC code → phase detector frequency (median of 34 313 readings at ≥ −58 dBm) | 1089–1291 MHz on codes 67–183 | 1.5–2 MHz per code in the middle (0.58 code/MHz); passes within 0.47 code (0.8 MHz) | [`lut_icepi_adc_code_to_pd_frequency_5dec2026.csv`](pd_opamp_fpga_adc/lut_icepi_adc_code_to_pd_frequency_5dec2026.csv) |
| Median ADC code per Pluto level and frequency (all 13 levels, 301 frequencies, with counts) | 1080–1380 MHz, −36 to −89 dBm | full resolution | [`pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv`](pd_opamp_fpga_adc/pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv) (made by [`export_icepi_pd_adc_median_by_level.py`](pd_opamp_fpga_adc/export_icepi_pd_adc_median_by_level.py); the 6 MB raw `points.csv` stays on the clinic computer) |
| ADC code → DAC code (combined) | none overlap: VCO from the DAC stops at 940 MHz | — | [`lut_icepi_adc_code_to_dac_code_combined_7dec2026.csv`](pd_opamp_fpga_adc/lut_icepi_adc_code_to_dac_code_combined_7dec2026.csv) |

**Read back through the lookup (plotted 10 Dec):** at −36 to −58 dBm every level reads within ±0.8 MHz of the true frequency over all of 1089–1291 MHz (median over 19 passes, steady tone); including −63 dBm the ±2 MHz test holds only over 1089–1189 MHz [M].

![Phase detector read back through the op-amp and ADC, ±2 MHz](pd_opamp_fpga_adc/pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png)

![Lookup tables: PD frequency to ADC code, DAC code to VCO frequency](pd_opamp_fpga_adc/lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png)

![Phase detector on the ADC: 13 levels, 19 passes](pd_opamp_fpga_adc/pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png)

### 5.3 VCO: tuning voltage and DAC code to frequency

| Table | Range | Notes | File |
|---|---|---|---|
| Vt → f, hand readings, two takes 10 s apart | 0–10 V | ±1.34 MHz readout step; Sorin, 4 Oct | [`vco/VCO_absolute_accuracy_corrected.csv`](vco/VCO_absolute_accuracy_corrected.csv), raw [`vco/vco_hand_readings_20261004.csv`](vco/vco_hand_readings_20261004.csv) |
| Vt → f, bench supply turned by hand, Vt on the scope | 0–12.1 V, 670 readings | 1089–1290 MHz at 6.34–9.14 V, 72–67 MHz/V; tone spread a few MHz (guess: supply noise) so it sets the range only; 7 Dec | [`points.csv`](pd_opamp_fpga_adc/raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/points.csv) |
| Vt → f, computer sweep, clean DC, VCO into a tee to analyzer and splitter/mixer | 0–3.5 V in 0.02 V | 176 points; repeatability 0.10 MHz; load-dependent; 10 Oct | [`phase_detector_calibration/phase_detector_calibration_run3_cleanDC_0p02V_steps.csv`](phase_detector_calibration/phase_detector_calibration_run3_cleanDC_0p02V_steps.csv) |
| Icepi DAC code → f | codes 144–255 (0.50–3.91 V) → 758–940 MHz | 1.25–1.96 MHz/code; 4 kHz rms over 5 passes; 5 Dec | [`lut_icepi_dac_code_to_vco_frequency_5dec2026.csv`](pd_opamp_fpga_adc/lut_icepi_dac_code_to_vco_frequency_5dec2026.csv); raw [`first sweep`](pd_opamp_fpga_adc/raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x/points.csv), [`rerun`](pd_opamp_fpga_adc/raw_data/20261205_vco_vt_from_icepi_dac_ssa3021x_rerun_5_passes/points.csv) |

![VCO 0-12 V](pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png)

![VCO tuning against the datasheet line](vco/VCO_tuning_and_uncertainty.png)

### 5.4 Other tables

| Table | What | File |
|---|---|---|
| Pluto setting → dBm, 1000–1200 MHz in 1 MHz steps, attenuation 0–40 dB in 2 dB (4221 readings) | the source level for any IF test (per Pluto unit, warm) | [`pluto_characterization/pluto_if_band_table.csv`](pluto_characterization/pluto_if_band_table.csv); [`pluto_tx_calibration.csv`](pluto_characterization/pluto_tx_calibration.csv); function `sdr/pluto_level.py` |
| Envelope detector: threshold above idle → trip level at 1.1 GHz | +10 / +20 / +50 / +100 / +200 mV → −25.5 / −21.5 / −15.5 / −10.4 / −4.5 dBm [M] | `envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.csv` |
| Amplifier chain alone: output vs Pluto level and frequency | 4 × P162 into 29 dB pads, SM200B, 18 Nov | [`phase_detector_calibration/amp_ramp_18nov.csv`](phase_detector_calibration/amp_ramp_18nov.csv), [`amp_chain_18nov.csv`](phase_detector_calibration/amp_chain_18nov.csv) |

---

## 6. Receive side

### 6.1 Antennas

**Parts:** DeepAce R120 Vivaldi (5–13 GHz) and an unmarked SMA horn (8.2–12.4 GHz). **Tests:** Vivaldi S11 on the HP 8720ES (Sorin,
31 Oct): −14.2 dB at 9.4 GHz (3.8 % reflected, 0.17 dB mismatch loss), −10.6 dB at 8.0, −11.7 at 10.0 GHz; poorer than −10 dB near
6–7.5 and 12 GHz (by eye) [M]. Used over the air for all radar and racon recordings (section 10). **Gains, patterns, TX–RX isolation:
not measured**; 8 dBi (Vivaldi) and 15 dBi (horn) are assumed in every link estimate. **Plan:** Emmy's
[`antenna/horn_vivaldi_test_procedure.md`](antenna/horn_vivaldi_test_procedure.md) (tests A–F, F = side-by-side isolation) and
[`antenna/design_options.md`](antenna/design_options.md) (omni like the SeaBeacon 2's ≈6 dBi horizontal-polarized antenna, four horns
combined or switched, phased array; requirements to get from Panthalassa). **For the PCB:** antenna, polarization and one-vs-two
antennas are open (decision 6); the TX-off leak (section 9.3) needs a number for antenna isolation.

### 6.2 Limiter HLM-20PSM

**Part:** Marki HLM-20PSM on the EVAL-HLM-20P board, input side toward the antenna, passive. **Datasheet [D]:** DC–20 GHz, loss 0.5 typ
/ 1.5 max, P1dB +15 dBm in, flat leakage +13 to +17 dBm (≈+15 at 9.4 GHz), spike leakage 0.1 erg, recovery 8 ns, 5 W average / 50 W
peak. **Tests (Sorin):**

| Test | Result | Trust |
|---|---|---|
| VNA, 31 Oct (use this) | S21 −1.76 dB, S12 −1.67 dB, S11 −14.4 dB, S22 −13.1 dB at 9.4 GHz; −0.10 dB at 50 MHz, −2.24 dB at 20 GHz | yes (eval board included) |
| Over the air, low level, 11.3 m | +9 / +6.1 dBm out (Sorin / Spike); 0.8 dB loss reading at the leak floor | low |
| Strong signal, 3.96 m | −12.9 dBm at the SM200B → +16.1 dBm out; no leading-edge spike at 20 ns resolution | partial: input not measured, leak 8–10 dB below |

**Analysis:** clamping is consistent with +13 to +17 dBm but not demonstrated; the leading-edge spike (the LNA's real threat) was never
resolved. **For the PCB:** the LNA's absolute max input is +15 dBm, the limiter can pass +17 dBm, so a pad of ≥2–3 dB (10 dB used on the
bench) sits between them, and every dB of it costs sensitivity (section 11). **Needed:** output against input at 9.4 GHz by cable up to
≥+20 dBm in; the first ns of a strong pulse. Files: Limiter tab; [`limiter/README.md`](limiter/README.md); `radar_test/vna/limiter_S_params.csv`.

![Limiter S21](site/images/vna_limiter_abs_S21.png)

### 6.3 LNA ZX60-5123LN+

**Datasheet [D]:** 5.5–12.5 GHz, gain 22 dB (19 min), NF 1.4 dB, P1dB +17 dBm out, supply 5–10 V (6 typ, 12 abs max), 80 mA, input abs
max +15 dBm. **Tests (Sorin):** supply 0.08 A at 6.0 V (12 Oct); over the air (test 27, 26 Oct, 11.5 m): LNA output +11.1 dBm for an
input of ≈−12.1 dBm (worked out from another day's antenna reading) → gain ≈23 dB [M, weak: the draft notes two same-setup readings
that day differed by 9 dB, and LNA on/off changed the level by only 2–11 dB on 31 Oct]. No oscillation with a 50 Ω input. Compression,
noise figure, gain vs frequency: **not measured**. **For the PCB:** run at 6 V (the drawing's 12 V is the absolute maximum); saturated
output ≈+19.5 dBm [D curve] is above the RX mixer's +17 dBm damage limit, so 3–4 dB of pad between them [C]. Files: LNA tab;
[`amplifiers/README.md`](amplifiers/README.md).

### 6.4 RX mixer ZX05-14LH-S+

**Datasheet [D]:** LO/RF 3.7–10 GHz, IF DC–4 GHz, LO +10 dBm, loss 6.7 typ (7.72 dB at 9.4 GHz typical data, 30 MHz IF), LO–IF isolation
17 typ (9 min), LO–RF 35 typ, RF P1dB +5 dBm, RF abs max +17 dBm, RF VSWR 4.0 at 9.4 GHz. **Tests (Sorin, radar tests 35–39, 31 Oct–1 Nov):**
radar mixed down to ≈1.105 GHz at −36 to −38 dBm IF with ≈−6 dBm of LO; no 1.1 GHz with the PLL off (test 36c, a good control). Apparent
loss ≈30 dB. **Analysis:** the radar (≈−4 dBm) was stronger than the LO, so this measures the weak LO, not the mixer (draft 3D). With +7 dBm
LO the datasheet curve costs only ≈0.4 dB more than +10 dBm [D]. LO at the IF port: −28 dBm seen with a weak LO (test 35); ≈−6 dBm expected
with a proper LO [C]. **For the PCB:** a 1.0–1.2 GHz band-pass after this mixer; image band 7.1–7.3 GHz (6.84–7.04 with LO 8170) has no
filter ahead of it. Files: RX mixer tab; [`mixers/README.md`](mixers/README.md); [`radar_test/test_log.md`](radar_test/test_log.md).

### 6.5 LO chain: ADF5355, LO buffer, LO splitter

**ADF5355 box** ([`adf5355/README.md`](adf5355/README.md)): an AliExpress box (2021) with Out A± (54 MHz–6.8 GHz) and Out B (6.8–13.6 GHz,
VCO doubled). USB control never worked; Sorin set 8.3 GHz with its **buttons**. Power-cycle retention and other settings: not known.
First look (26 Oct, SM200B through 19 dB of 8 GHz pads): 8.000 GHz at −26.98 dBm (Out B ≈ −8 dBm, losses not taken out); 4.000 GHz
−6.6 dBc (VCO fundamental through the doubler), 2.000 GHz −13.7 dBc, 12 GHz −26.5 dBc [M]. At 8.3 GHz: −33.57 dBm after 10 dB pad → buffer →
20 dB pad, so Out B ≈ −16 dBm if the buffer gives its datasheet 12.5 dB [C]. Datasheet RFoutB +1 dBm typ [D].

**LO buffer ZX60-14012L-S+** ([`lo_buffer_test/README.md`](lo_buffer_test/README.md), Sorin 12 Oct): 0.06 A at 12 V; gain at 1.1 GHz 11.76 /
10.97 / 11.65 / 11.67 dB at four levels; 10.0–11.4 dB over 1.0–1.2 GHz (mean 10.7); corrected compression: low-power gain 10.62 / 11.33 /
10.09 dB and P1dB +8.16 / +8.37 / ≈+9 dBm at 1000 / 1100 / 1200 MHz, ±0.5 dB; 2nd harmonic −22 dBc at +9.1 dBm out [M]. **8.3 GHz gain and
compression: not measured** (datasheet 12.55 dB, P1dB +12.25 dBm at 8 GHz). The first compression table (input from the setting, not measured)
is wrong and superseded.

**LO splitter ZX10-2-1252-S+** (1.8–12.5 GHz): with the buffer on, −31 dBm without and −36 dBm with the splitter (5 dB, datasheet 4.1 dB) [M,
read by Sorin, no screens]. Two earlier splitter readings are invalid (wrong splitter rated to 4.2 GHz; buffer off).

**Result:** about **−6 dBm at each mixer** (−36 + 20 + 10 dB of pads), against +7 to +10 dBm needed [M, pads rated to 8 GHz so a few dB
uncertain]. Even a strong PLL into one buffer gives at most ≈+8 dBm per mixer [C]; if the buffer and splitter fall short of their datasheets at 8.3 GHz as they did at 1.0–1.1 GHz, ≈+4 to +6 dBm (section 3, point 2) [C]. **For the PCB:** a synthesizer with ≈+5 dBm or more,
or two LO amplifiers, plus a filter for the half-frequency line; the PLL needs power and stability over one reply, not absolute accuracy
(same LO on RX and TX). Chain A in the draft tests this first.

![LO buffer compression, corrected](lo_buffer_test/lo_buffer_compression_corrected.png)

### 6.6 IF amplifier (not chosen)

Candidates [D] (IF amp tab): **ZX60-P103LN+** 50–3000 MHz, 15.6 dB at 1 GHz, NF 0.5, P1dB +22.4 dBm, 5 V 95 mA, input max +21 dBm;
**ZX60-P162LN+** 700–1600 MHz, 22.5 dB at 1 GHz (21.1 at 1.2 GHz), NF 0.52, P1dB +19.9 dBm, 4 V 52 mA, input max +25 dBm;
**ZX60-2534MA-S+** 43.5 dB but input damage at −15 dBm and compression from −24 dBm in: **unsuitable here**. None tested in the IF
position; P103 and P162 were used as limiting amplifiers (section 8.1). **For the PCB:** one P162 leaves a −50 dBm radar at ≈20 mV of VENV (with the splitter's measured 6.7 dB)
against a 20 mV threshold; P162 + P103 gives ≈180 mV with no pad [C] (section 11). The drawing's PCB amplifiers (GALI-52+, ERA-33SM+) are
not what we tested.

### 6.7 Splitters ZFRSC-42-S+

Resistive 2-way, DC–4.2 GHz [D]: 6.0 dB per output typ (6.5 max), isolation between outputs 5.94 dB at 1 GHz, 0.75 W max. Used as the IF
splitter (untested in place) and the delay-line splitter. **Test (Sorin, 6 Oct, VCO at 1.0388 GHz):** 6.70 / 6.72 dB per output; cables B,
C, D added 0.04 / 0.21 / 0.09 dB [M]. **Analysis:** its low isolation lets one mixer port's reflection reach the other (section 8.2). The
other splitter on hand (ZX10-2-1252-S+) starts at 1.8 GHz. Files: Splitter tab; [`splitters/README.md`](splitters/README.md).

---

## 7. Detection side

### 7.1 Envelope detector ADL5511 (Sofia)

Full write-ups: [`envelope_detector/PCB-NOTES.md`](envelope_detector/PCB-NOTES.md) (start here), [`ED-TEST-RESULTS.md`](envelope_detector/ED-TEST-RESULTS.md),
[`LIMITS-AND-TEST-PLAN.md`](envelope_detector/LIMITS-AND-TEST-PLAN.md). Board ADL5511-EVALZ, 5.00 V; Pluto 1.0–1.2 GHz into RFIN; VENV on CGR-201.

| Test (Sofia) | Result [M] |
|---|---|
| Power, idle (26 Oct) | 17 mA (20 mA with RF); EREF 1.148 V cold → 1.138 V warm; VENV idle 1.139–1.144 V; VRMS offset 31–32 mV |
| CW at 1.1 GHz (26 Oct) | VENV gain 1.49 / 1.51 / 1.47 V/V at −10 / −5 / 0 dBm; 25.6 mV at −20 dBm; floor ≈−30 dBm; 2 dB low at −20, 5 dB low at −30 dBm vs the straight line |
| Band edges (1 Nov) | VENV/VRMS ratio 0.773 / 0.768 / 0.766 at 1.0 / 1.1 / 1.2 GHz: flat within ≈0.1 dB |
| Pulses 100 µs and 10 µs (1 Nov) | Height 0.985–1.000 and 0.970–0.981 × CW, every pulse seen; between pulses within 0.1–3.5 mV of idle |
| Into the comparator (30 Nov) | Output stays high 0.25–0.65 µs after RF off (Pluto); source unresolved |

Pluto artefacts, not the detector: a 400 kHz ripple (13.7 mV at 0 dBm; tone beating with a Pluto spur, likely, not shown) and 0.65 µs edges.
**For the PCB:** pad the input (strongest signal ≈+14 dBm against +17 rated, +19 abs max) [C]; threshold derived from EREF; never load VENV
with 50 Ω (≥500 Ω, ≤10 pF; on the bench it drove coax into the instruments, far over 10 pF, possibly part of the 0.45 µs tail [U]); keep the R19/C8 footprint for a VENV filter; 5 V, on after the comparator. **Not tested:** 50 ns–2 µs pulses,
its 4 ns rise, above 0 dBm.

![Envelope detector CW sweep at 1.1 GHz](envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.png)

![Envelope detector band edges](envelope_detector/data/ed_band_edges_20261101.png)

### 7.2 Comparator ADCMP604 (Emmy and Sofia)

Full write-ups: [`comparator/PCB-NOTES.md`](comparator/PCB-NOTES.md) (start here), [`COMPARATOR-TEST-RESULTS.md`](comparator/COMPARATOR-TEST-RESULTS.md) (Emmy),
[`COMPARATOR-TEST-B-SOFIA.md`](comparator/COMPARATOR-TEST-B-SOFIA.md), [`COMPARATOR-TEST-C-SOFIA.md`](comparator/COMPARATOR-TEST-C-SOFIA.md),
[`COMPARATOR-BENCH-NOTES-SOFIA.md`](comparator/COMPARATOR-BENCH-NOTES-SOFIA.md). Board EVAL-ADCMP604BKSZ, 3.3 V.

| Test | Who, when | Result [M] |
|---|---|---|
| DC levels, trip point, RF-off edges, detector pulses | Emmy, 2–9 Nov, clip leads | Oscillation at 27 MHz near the threshold; IN+ leaked ≈40 µA on 2 Nov |
| Test B, trip point on the scope | Sofia, 18–24 Nov, probes and grabbers | Oscillation 44–94 MHz in a 40–160 mV zone, latching up to 100 mV away; IN+ bias 3.7 µA (normal) on 23 Nov |
| Test C, alone | Sofia, 30 Nov, coax inputs, CGR-201 read-out | Trip about 0 ± 4 mV (−2 mV by DMM across the inputs at the switching code; +2 to +4 mV where the output is high half the time, staircases re-read 12 Dec), band 9 mV (−3 to +6 mV), same up and down; no latching in 36 of 36. Trip and band are good to a few mV only (CGR-201) |
| Test C, with the detector, WB-SG1 1.1 GHz ≈0 dBm | Sofia, 30 Nov | 1 kHz pulses clean for any threshold +6 to +258 mV (pulse top +263 mV) at 1.1 GHz; carriers of 0.9–2.0 GHz clean too, at the +20 mV threshold only; output stays high ≈1 µs after RF off at ≥100 kHz |
| Test C, Pluto source | Sofia, 30 Nov | Stays high 0.25–0.65 µs (median 0.45); 1–3 spikes of 0.1–0.2 µs at each edge; 0.5 µs gaps not seen |

**What stopped the oscillation is not known:** on 30 Nov the probes, the series parts and the long leads were all removed at once (Sofia).

**For the PCB** (Sofia's notes): short direct input traces with no test points; capacitor at the IN− pin; 100 Ω across the LVDS pair at
the FPGA; several 0.01 µF at the supply pin; decide hysteresis before layout (ADCMP605 sets it with one resistor); LVDS needs an FPGA LVDS
input or a receiver; minimum-pulse-width filter in the FPGA; use a new chip (this one's input once looked faulty). **Not tested:** pulses
of 50 ns–2 µs, false triggers with real front-end noise, LVDS into the Icepi Zero, the 605 and 600.

![Comparator Test C with the Pluto](comparator/data/cmp_ed_pluto_lag_20261130_200154_raw.png)

---

## 8. Frequency measurement

### 8.1 Limiting amplifiers

**Parts:** 4 × ZX60-P162LN+ at 4.03–4.04 V (0.22 A), and since 19 Nov 19:24 2 × ZX60-P103LN+ at 5.00 V (0.21 A) ahead of them; 7 cm cables
Pluto → amplifiers → splitter (Sorin). Earlier: 3 × P103 with the radar (radar tests 41 on). **Tests (Sorin):**

- **Chain alone into 29 dB of pads, SM200B (18 Nov):** railed at +20 to +22 dBm; amplitude ripple ±0.5–0.8 dB, strongest delay 4.4 ns,
  correlation 0.08 with the detector curve; rails over the whole band only for ≥−57 dBm in [M]. Supply current rises to 0.39 A at −36 dBm.
  Railed criterion used: within 1 dB of saturation at every frequency 950–1600 MHz → −58 dBm ([`amp_ramp_18nov.csv`](phase_detector_calibration/amp_ramp_18nov.csv)).
- **With 2 × P103 ahead (6 Dec, through the ADC):** reading within 1 code of the −58 dBm one down to −61 dBm (−63 at 1130/1230/1330 MHz) [M].
  The two P103s add ≈31 dB but moved the limit only ≈3 dB, consistent with noise setting the limit [U]. Tone-off reading +14.7 mV (−1.7 mV
  without them): likely the chain saturating on its own noise (≈−82 dBm × ≈118 dB), not verified.
- 2nd harmonic of the chain only 5–9 dB down below 800 MHz [M].

**For the PCB:** ≈120 dB of gain at one frequency on one board is an oscillation risk [U]; the input-referred limit is probably noise,
which will be 16–19 dB higher in the racon with the LNA and mixer ahead (section 11) [C]; the PCB chips (GALI-52+, ERA-33SM+ in the
drawing) are not what was tested.

![Amplifier chain: output against Pluto level](phase_detector_calibration/amp_ramp_18nov.png)

### 8.2 Phase detector ZX05-30W-S+ with the delay line

**Principle:** split the limited IF into two arms of different length; the mixer's DC output ≈ A cos(2πfτ + φ0) + C, τ = arm-length
difference / signal speed; one voltage maps to one frequency on a monotonic stretch. Absolute frequency doesn't matter (the PLL shifts it).
**Goal (Sorin, 19 Nov):** a continuous 200 MHz window read to ±2 MHz (total width ≤4 MHz) with the received power unknown.

**History of tests (Sorin; every run is a row in [`pd_runs.py`](phase_detector_calibration/pd_runs.py), status section on the website's Phase detector tab):**

| Dates | Setup | What it showed |
|---|---|---|
| 16 Sep | First hand readings | [`first_test_16sep/pd_hand_readings_20260916.csv`](phase_detector_calibration/first_test_16sep/pd_hand_readings_20260916.csv) |
| 10 Oct | VCO as source, mixer alone, 0–3.5 V Vt | Output vs frequency and vs Vt; step response 89–140 ns rising, 93–128 ns falling (limited by the CGR-201's 145 ns edge); noise; 74 min drift 59 kHz rms. Open-tee runs ("partial 15 points", "open vs terminated") show the VCO pulled 1.5–3.2 MHz by the stub |
| 10 Oct | Pluto as source, 4 levels | Level dependence of the bare mixer: [`lut_mixer_alone.csv`](phase_detector_calibration/lut_mixer_alone.csv) |
| 1 Nov | 4 × P162 → splitter → D \| B + C, no pads | [`lut_p162x4_mixer.csv`](phase_detector_calibration/lut_p162x4_mixer.csv); window 951–983 MHz |
| 13–14 Nov | Cable E on RF, 3 dB LO / 6 dB RF pads, dithered readings | One voltage per frequency over 1215–1445 MHz; −36 to −57 dBm within ±2 MHz on 90 % of 1240–1430 MHz; 0.84 mV/MHz median; repeat sweeps 0.2 mV apart, 1 mV between days |
| 15 Nov | Pads removed; long vs short IF cable | Twice the swing; curve moves ≈110 MHz; ≈360 MHz ripple not from the IF cable |
| 16 Nov | Pluto level ripple check; fit | Ripple is not the Pluto; the arms behave like ≈2.75 ns, not 0.55 ns |
| 18 Nov | Very short cables; equal arms; E on LO; amplifier chain alone; **SM200B on each arm** | Pattern unchanged with short cables. Arm probe: the RF arm with the mixer on it ripples 1.9–2.0 dB rms with its strongest delay 2.72 ns; mixer removed → 0.6–0.8 dB, no 2.7 ns; 10 dB pad at the mixer port → 0.56–0.76 dB. **The pattern is the mixer ports' reflection coming back through the resistive splitter.** Unpadded, each port took +10 to +19 dBm (mixer RF max +17 dBm); padded +2 to +7 dBm |
| 18–19 Nov | 10 dB pads, B and D (near-equal arms), zoomed two-round scope readings | Smooth but shallow; the arms differ by 0.07 ns so this sits at the top of the cosine and cannot test resolution |
| 19 Nov | Pads + E on RF (7.6 cm); then pads + H on LO, B + F on RF (24.7 cm) | 24.7 cm meets 200 MHz: ≥−50 dBm 1138–1391 MHz (253 MHz); cosine fit A 183 mV, τ 1.013 ns, φ0 −2.97 rad, 13.9 mV rms residual, rising crossing 1208 MHz |
| 19–20 Nov | As 24.7 cm + 2 × P103 ahead (pad10hfp2), 8 levels | **1062–1431 MHz (369 MHz) at −36 to −54 dBm**; repeats pad10hf exactly (τ 1.012 ns, φ0 −2.96 rad) |
| 30 Nov | Decision (Sorin) | Keep pad10hfp2; LO 8170 MHz, IF 1130–1330 MHz for the bench |
| 5–6 Dec | pad10hfp2 → OPA2356 → Icepi ADC | Section 8.4 |

**Theory against measurement for the delay** (website table, lengths corrected 18 Nov; expected = |ΔL| / (0.70 c)):

| Run | RF − LO (cm) | Expected (ns) | Fitted (ns) |
|---|---|---|---|
| cable C, 1 Nov | 10.6 | 0.51 | 3.00 |
| cable E (hdr, ifs), 15 Nov | 7.6 | 0.36 | 2.78–2.80 |
| B and D (eq), 18 Nov | −1.4 | 0.07 | 2.28–2.31 |
| B and D + 10 dB pads (pad10), 18–19 Nov | −1.4 | 0.07 | 1.63–1.65 |
| pads + E on RF (pad10d), 19 Nov (less than half a cycle: unreliable) | 7.6 | 0.36 | 0.47 |
| pads, H on LO, B + F on RF (pad10hf, pad10hfp2), 19–20 Nov | 24.7 (+ joint) | 1.18 | 1.013, 1.012 |

Without pads every run has ≈2.2–2.5 ns extra (a line through C, E, eq: 2.37 ns + 0.058 ns/cm); with pads the extra is gone and the
24.7 cm run behaves like a velocity factor of 0.81 instead of the assumed 0.70 (cable type unknown) [M]. **So for a PCB: match or pad the
mixer ports, and scale the delay from the measurement, not from a velocity factor.**

**Choosing the delay for the PCB** (Sorin's method, 20 Nov): ΔL_new = 24.7 cm × τ_new / 1.013 ns; steepest point at 2πf0τ + φ0 = (k + ½)π.
For a 1.1 GHz centre: τ = 1.112 ns (k = 1), ΔL = 27.1 cm, ≈2.4 cm more on the RF arm [C, not verified: no run tested whether τ scales with
ΔL once pads are in]. If the good range scales with the delay, anything ≈1.07–1.24 ns covers 1.0–1.2 GHz [C, draft]. *12 Dec: not checked, and Sorin plans no more bench runs. The runs we have
cannot settle it: with pads, the 7.6 and −1.4 cm runs cover less than half a cycle (a rough joint fit gave ≈2 cm instead of 2.4, not reliable [U]).* 1.11 ns ≈ 19 cm of
trace on ordinary board material [C, U]. The drawing's 0.2 ns (90° at 1.1 GHz) is far too short for ±2 MHz over 200 MHz.

**Reading quality** (14 Nov scope; 6 Dec ADC): noise ≈0.8 mV rms per scope sample (≈0.9 MHz) with the tone on; −36 to −57 dBm agree within ±2 MHz
on most of the window, −63 dBm and below fall off the railed curve (gain −10 % at −63, −30 to −60 % at −72 dBm,
[`pd_design_limits_19nov.png`](phase_detector_calibration/pd_design_limits_19nov.png)); passes at one level agree to ≈0.1 MHz, so the level
dependence is systematic, not drift; whole-curve shifts of 2–7 mV between sessions (6 mV after a 25 min break on 14 Nov) [M].

**VNA of the mixer ports, not driven (31 Oct):** LO match −11.9 dB, RF match −11.1 dB, LO→RF −31.9 dB at 1.0 GHz; LO→IF −24.2 dB [M]
(diodes off: not operating values).

![Theory against measurement for every arrangement](phase_detector_calibration/pd_theory_vs_measured.png)

![SM200B at the end of the RF arm](phase_detector_calibration/arm_probe_rf_18nov.png)

![Step response of the phase detector](phase_detector_calibration/step_response/20261010_182707/step_response_rise.png)

### 8.3 Op-amp stage OPA2356

**Design (Sorin, 3 Dec):** non-inverting, gain 1 + Rf/Rg + Rf/Ro = 19.22, offset −2.5 V × Rf/Ro; Rf 18 kΩ, Rg 1 kΩ, Ro 82 kΩ to +2.5 V;
R1 100 Ω + C1 100 pF input filter, R2 1 MΩ; Rs 47 Ω output; ±2.50 V (measured ±2.55 V). KiCad schematic, LTspice check, Fritzing breadboard from one netlist
([`pd_opamp_fpga_adc/README.md`](pd_opamp_fpga_adc/README.md)). **Measured (4 Dec, CGR-201 DC steps, SDS1104X-E):** gain 19.06 V/V, offset −0.657 V,
linear −97 to +167 mV in, worst deviation 35 mV out (0.9 ADC code), noise 1.2 mV rms input-referred (0.6 code) [M]. The detector's −62 to +120 mV
fits with 35–45 mV margin. **Found:** C5 in backwards and a split breadboard rail (fixed); with the Pluto wired to the input the output jumped
rail to rail every ≈20 µs even with TX off; the input sat ≈40 mV above the CGR-201's level (ground offset guessed, not measured).
**Limits:** the ±2.4 V output rail cuts the window at ≈1295 MHz; a full-band version (Rf 8.2 kΩ, no Ro, gain 9.2) is designed, not built.
**For the PCB:** gain and offset follow the delay line and IF choice; OPA2356 settles in ≈56 ns to 0.1 % [C, DigiKey numbers]; the bare AD9280
needs a different input stage than the module, which has its own amplifier (draft).

![OPA2356 stage transfer](pd_opamp_fpga_adc/opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png)

### 8.4 Icepi Zero ADC, DAC and FPGA

**Hardware:** Icepi Zero (Lattice ECP5-25F) with Jason Gallicchio's adapter and AD9280 (ADC) / AD9708 (DAC) module
([gallicchio/icepi-zero-dac-adc](https://github.com/gallicchio/icepi-zero-dac-adc)). Our FPGA designs: `pd_opamp_fpga_adc/fpga/dac_vt.sv`,
`dac_vt_capture.sv` (DAC held while the ADC records). **Measured (Sorin, 4–7 Dec):**

| Quantity | Value [M] |
|---|---|
| ADC transfer | code = 126.54 + 25.26 V, within 0.44 code of a line over −2.5 to +2.5 V; 25 MS/s; 7.1 effective bits; one code = 2.07 mV at the detector through the stage |
| DAC | 30.71 mV/code, −3.918 V (code 0) to +3.909 V (255); within 0.11 code of a line over codes 92–163; equal steps to 0.03 code rms |
| DAC → ADC delay | 226 ns (loopback, 4 Dec) |
| PD through the ADC | readable 1089–1291 MHz on codes 67–183; 0.58 code/MHz (1.7 MHz/code); 0.618 code/MHz at 1200–1210 MHz with 0.1 MHz steps resolved (42 ms records) |
| Repeatability, drift | 0.47 code median sd between 19 passes (0.8 MHz); 1.1 code (≈1.8 MHz) overnight; +1.5 codes after the laptop's standby (cause not measured) |
| Level independence | within 2 codes from −36 to −63 dBm; −68 compressed; ≤−81 dBm = tone off |
| 680 ns (17 samples) cut from a steady tone at −45 dBm: a best case for one pulse, no start-up | 1.45 codes rms = **2.35 MHz rms**; ≈1.2 MHz with the comb removed in software (estimate) |
| Averaging for 1 MHz | ≈2 µs of samples; 6.8 µs → 0.28 MHz rms |
| Interference | comb 71.7 kHz apart, strongest 1.178 and 1.250 MHz (16 and 14 mV at the stage input), present with the tone off and at every Pluto LO; one free-running oscillator (moved 889 ppm overnight); enters before the stage; source not known |
| Tone off | code ≈164, **inside the range real signals use**: read only while the comparator is high |

**For the PCB:** the frequency path works end to end up to the ADC; the loop cannot close until a Vt drive reaches the band (section 9.2);
single-pulse accuracy needs the interference gone and/or averaging, which the 0.7 µs budget may not allow (decision 4).

![ADC noise, averaging, interference, level and fine steps](pd_opamp_fpga_adc/pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png)

![Interference at the stage input and output](pd_opamp_fpga_adc/pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png)

---

## 9. Transmit side

### 9.1 VCO CVCO55BE-0800-1600

Start page: [`vco/README.md`](vco/README.md). Crystek CVCO55BE-0800-1600 on a CEVAL-055 board. **Datasheet Rev J [D]:** 800–1600 MHz, Vt 0.5–19 V,
typical markers 0.5 V → 755.5 MHz, 9.5 V → 1232.4 MHz, 19 V → 1632.2 MHz; output +3 / +7.5 / +12 dBm; supply 11.0–12.0 V, 15 mA typ, 30 max;
pushing 2 MHz/V max; pulling 10 MHz pk-pk; 2nd harmonic −10 dBc; Vt capacitance 47 pF max; phase noise −95 dBc/Hz at 10 kHz, −115 at 100 kHz.

| Test (Sorin) | Result [M] |
|---|---|
| Hand readings 0–10 V, 4 Oct | 1.0 GHz at 4.83 V, 1.2 GHz at 7.75 V; 751–754 MHz at 0.5 V, 1323 MHz at 9.5 V; 68 MHz/V in band |
| Output power, 6 Oct | +4.8 to +7.4 dBm in 1.0–1.2 GHz |
| Computer sweep 0–3.5 V in 0.02 V, tee load, 10 Oct | 743.7–920.0 MHz; slope 25–91 MHz/V (load-dependent wiggle); repeatability 0.10 MHz |
| Step response, CGR-201 square wave on Vt, 10 Oct | 10–90 % 101–176 ns, following the 145 ns drive edge with 0–12 ns lag; **delay 26 ns** ([`vco_rise_time/README.md`](vco_rise_time/README.md)) |
| Drift, 10 Oct | 59 kHz rms over 74 min, no trend |
| Icepi DAC on Vt, 5 Dec | 758.13–939.90 MHz for codes 144–255; 53.3 MHz/V average; 11 kHz rms (first run), 4 kHz rms (rerun); +4.5 to +6.2 dBm |
| Bench supply 0–12.1 V by hand, scope on Vt, 7 Dec | 1.0 / 1.2 GHz at 4.93 / 7.86 V; 1089–1290 MHz at 6.34–9.14 V; 72–67 MHz/V; tone spread a few MHz above 5 V (guess: supply noise) |

**Analysis:** our unit runs ≈0.3 V (1.0 GHz) to 1.1 V (1.2 GHz) below the datasheet's typical line and tunes 13 % faster; two measurements two
months apart agree within 0.1 V. The VCO is fast (26 ns) and repeatable; its weak points are its load and its tuning voltage, not its own speed.
**For the PCB:** Vt drive to ≥9.5 V; pad (≥5 dB) between VCO and switch; low-pass after the VCO for the −10 dBc 2nd harmonic; supply 11–12 V clean
(pushing 2 MHz/V). **Not tested:** frequency over a 60 µs reply after a full step; switch keyed into the real mixer; temperature; 2nd harmonic level.

![VCO from the Icepi DAC](pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png)

![VCO step response: rise time against step](vco_rise_time/data/20261010_155415/rise_time_vs_voltage.png)

### 9.2 VCO drive (not built)

Needed: map the DAC's −3.9…+3.9 V onto ≈6.0–9.5 V for 1089–1291 MHz (≈0.8 MHz per code over 200 MHz), or ≈4.8–7.9 V for 1.0–1.2 GHz with this
unit, and ideally the datasheet's whole range for other units; settle within 22 mV (≈1.5 MHz) in under ≈150 ns into 47 pF with under 5 mV rms
noise (draft) [C]. Supply above ≈9.5 V. Sorin plans an amplified, level-shifted drive.

### 9.3 Keying switch ADG901 (Sofia)

Full write-ups: [`keying_switch/PCB-NOTES.md`](keying_switch/PCB-NOTES.md) (start here), [`KS-BENCH-NOTES-SOFIA.md`](keying_switch/KS-BENCH-NOTES-SOFIA.md),
[`README.md`](keying_switch/README.md). EVAL-ADG901EBZ (MSOP), VDD 2.5 V, Pluto → switch → SSA3021X, 7 Dec.

| Test (Sofia, 7 Dec) | Result [M] |
|---|---|
| Loss on, 1.1 GHz | 1.00 dB against the board's through line (datasheet 0.8 typ, 1.25 max) |
| Isolation off | ≈33 dB at 1.0, 31.8 at 1.1, 30.5 at 1.2 GHz (datasheet MSOP 37 typ, 31 min; LFCSP 40 typ, 34 min). Taken with 50 Ω on J3, so its 0.56 dB over an open J3 is already included. The board guide says J3 should be **grounded** for this chip: not tried |
| CTRL threshold | 1.20–1.25 V, same up and down, no chatter |
| Keying from the CGR-201, 10 ms | 220 of 220 sweeps correct; not tested at racon speed (a dot is about 8.5 µs) |

**For the PCB:** CTRL at or below VDD (2.5 V; the datasheet's absolute maximum is VDD + 0.3 V; 1 kΩ/2.2 kΩ divider from 3.3 V gives 2.3 V, untested) and never floating (pull-down); RF limit
+7 dBm with no DC on the line (series capacitor if needed); every GND pin to the plane; ESD 1 kV; power order VDD → CTRL → RF. **System issue:**
at +30 dBm out, 31 dB isolation leaves ≈−1 dBm leaking to the antenna all the time, inside our receive band [C]; staying 10 dB under a −50 dBm
radar needs ≈90 dB of switch + antenna isolation (decision 5). **Not tested:** switching speed (3.6/5.8 ns datasheet), CTRL glitch, driven by
the FPGA.

![Keying switch on/off against frequency](keying_switch/data/ks_onoff_freq_20261207.png)

### 9.4 TX mixer, image filter, power amplifier

**Nothing tested.** TX mixer = ZX05-14LH-S+ (as RX). Image filter VHF-8400+ [D]: passband 9–13 GHz, loss ≤3 dB at 9.0–9.5 GHz, 3 dB point 8.4 GHz,
≥20 dB DC–6 GHz, **nothing specified 6.0–8.4 GHz** (the image at 7.1–7.3 GHz and the LO at 8.3 GHz sit there). Calculated problems (draft 3C):
the LO is transmitted always (≈+8 dBm LO − 32 dB mixer − 5 dB filter + 40 dB PA ≈ **+11 dBm at 8.3 GHz**) [C]; the VCO's 2nd harmonic lands at
10.3–10.7 GHz inside the filter's passband [C]; the chain before the PA gives ≈−10 dBm, so the PA needs ≈40 dB for +30 dBm [C]. Power amp: not chosen.

---

## 10. Bench gear, the radar and the racon we copy

### 10.1 ADALM-Pluto (test source, not in the design)

Sorin, 12–13 Oct ([`pluto_characterization/README.md`](pluto_characterization/README.md), Pluto tab). Max +4.7 dBm at 1100 MHz (tone scale 1.0;
5.7 at 1000, 5.1 at 1200, 1.5 at 2000 MHz); ≈0 dBm at scale 0.5; follows the attenuation within 0.6 dB from 20 to 89.75 dB, reads 0.6–1.0 dB low at
0 dB; 12.6–13.1 ppm low; a line near 3 × the tone 10–16 dB down (measured for 350–700 MHz tones; at 1.0–1.2 GHz it is 3.0–3.6 GHz, assumed
present); pulses correct from 100 µs to 300 ns, wider and lower under ≈100 ns at 18 MHz bandwidth; per-unit calibration (two units 0.4 dB
apart); warm-up 45 min; drops off USB about hourly (scripts resume). Limits in `sdr/pluto_cw.py` stay as they are.

![Pluto output across the IF band](pluto_characterization/pluto_if_band.png)

### 10.2 Instruments

| Instrument | Notes that affect the data |
|---|---|
| Signal Hound SM200B (Spike 4.0.17, SM API) | 100 kHz–20 GHz, 160 MHz I/Q at 250 MS/s; input kept ≤+10 dBm measured (29 dB of pads on RF readings) |
| Siglent SSA3021X | 9 kHz–2.1 GHz; read the marker only after a full sweep (15 dB errors otherwise) |
| Siglent SDS1104X-E | 100 MHz, 8 bit, 1 MΩ; readings zoomed to the finest V/div per point (`scope_zoom.py`) |
| Syscomp CGR-201 | 5 MHz scope + generator; 145 ns edges; inputs good to a few mV; only through `instruments/cgr_guard.py` |
| HP 8720ES VNA | 31 Oct: limiter, mixer ports, pads, Vivaldi |
| Attenuator pads | rated to 8 GHz; at 9.4 GHz the "3 dB" pad loses 3.6–3.9 dB, the 6 dB pad 6.1–6.2 dB [M]; 10 dB pad readings relative only |

### 10.3 Furuno 1722C radar (what the JACON must hear)

Sorin, 25 Oct–9 Nov, SM200B over the air ([`radar_test/README.md`](radar_test/README.md), test log, Radar tab). Long pulse (24 nm range) only.

| Quantity | Value |
|---|---|
| Carrier | 9402.62 MHz (25 Oct), 9405.21 MHz (9 Nov) [M]; 9410 ± 30 MHz for this model [D] |
| Pulse width, rise, fall | 680 ns at half power; rise 40 ns median (design for 20 ns), fall 80 ns [M]; short ranges down to ≈0.08 µs: not measured |
| Bandwidth | 1.30 / 2.20 / 7.8 MHz at −3 / −10 / −20 dB [M] |
| Pulse rate | 16 staggered spacings 1606.5–1706.5 µs, mean 604 pulses/s [M] |
| Rotation, beam | 2.5885 / 2.685 s; 5.2° × 25° (24 dBi) [D] |
| Pulse-to-pulse frequency | 74 kHz sd in one beam pass [M] |
| Level at the antenna connector | ≥+8.7 dBm at 11.3 m (no foam); ≈+0.6 dBm at 15 m [M]; ≈−45.5 to −50.5 dBm at the 14.1 km horizon (two-ray, heights 4 m and 2 m assumed) [C] |
| EIRP | 73.7 dBm worked out (Vivaldi 8 dBi assumed) vs 87.4 dBm specified |

**Correction, 12 Dec, from the field photos: the radar has an open bar antenna about 1 m long, not the 18-inch dome of the specification used here.** Its beam needs about 60 m to form [C], and we measured at
4–15 m, so the worked-out EIRP is too low by an unknown amount. The specified beam, gain, power and EIRP may belong to another model [U], and so may the horizon levels worked out from them. On 9 Nov its screen showed the
6 nautical mile range, long pulse; Furuno gives that the same pulse as 24 nm [D].

![Radar pulse statistics](radar_test/plots/pulse_stats.png)

![Furuno link budget](phase_detector_calibration/pd_furuno_link_budget_19nov.png)

### 10.4 SeaBeacon 2 racon (what the JACON must copy)

Sorin, 9 Nov: horn and Vivaldi, 8925 complete replies ([`radar_test/racon/`](radar_test/racon/), Racon tab;
[`documentation/racon_docs/SeaBeacon2_System6_key_specs_and_wiring.md`](documentation/racon_docs/SeaBeacon2_System6_key_specs_and_wiring.md)).

| Quantity | Value [M] |
|---|---|
| Code | Morse R (dot dash dot) after every pulse heard; long R: dot 8.51 µs, gap 8.57 µs, dash 25.65 µs, whole 59.83 µs; short R ×0.75 (whole 44.77 µs), one ≈18-reply block per beam pass (likely the main-beam answer) |
| Delay from radar pulse start | 1.72 µs (long; 5–95 % 1.39–2.45 µs), 1.34 µs (short); from the pulse end 1.08 / 0.66 µs |
| Frequency vs radar | dash +2.09 MHz median, sd 3.10, 5–95 % −2.6 to +7.1 MHz; only 23 % within ±1.5 MHz, 72 % within ±3.5 MHz; climbs 0.72 MHz from dot 1 to dot 2 within a reply |
| Edges | ≈30 ns 10–90 % (at the SM200B's limit) |
| Timing stability | gaps and dash vary ≈0.06–0.08 µs (1 sd) |
| Level | ≈−24 dBm at the horn port, 7 m away (horn gain not known, so no EIRP) |
| Power use | 0.24 W idle, up to 1 W [D] |

**Why there are two lengths of Romeo** (12 Dec; the datasheet fits our recordings, not proven). The sheet's "Response Display Scaling" sends 100 % of the
selected length for radar pulses of 800–2000 ns and 75 % for 450–800 ns. Our short R is 0.748 × the long R [M], and the Furuno's pulse is 680 ns [M]: the short R
is the correct answer to it, and it starts 0.663 µs after the pulse ends [M], the sheet's 667 ns. The long R starts later (1.717 µs after the pulse starts). If the racon
always waits 667 ns from the end of the pulse it sees, it saw about 1.05 µs there [C], which is in the 100 % class. So the racon probably measured some pulses
as longer than they were; echoes merging with the weaker sidelobe pulses would do that [U]. **For the JACON: a pulse-length measurement that echoes can stretch
changes both the reply's timing and its length.**

![Racon minus Furuno frequency](radar_test/racon/plots/racon_fig0_freq_offset.png)

![Racon Morse timing](radar_test/racon/plots/racon_fig1_durations.png)

---

## 11. Budgets: level, noise, frequency error, time

All from `design/DRAFT_pre_pcb_review_20261209.md` section 5 (check its tags there) and the Phase detector tab.

**Receive level for a −50 dBm radar at the antenna** (limiter −1.7 [M], LNA +22, mixer −7.7, splitter −6.0 [D], detector curve [M]):

| IF amplifier | No pad | 3 dB pad | 10 dB pad | 20 dB pad |
|---|---|---|---|---|
| ZX60-P103LN+ | −27.8 dBm, 6 mV | 4 mV | 1 mV | 0 |
| ZX60-P162LN+ | −20.9 dBm, 22 mV (17 mV at 1.2 GHz) | 13 mV | 3 mV | 0 |
| P162 + P103 | −5.3 dBm, ≈180 mV | 130 mV | −15.3 dBm, 52 mV | 10 mV |

A +20 mV threshold needs ≈−21.5 dBm at the detector. **The table uses the datasheet's 6.0 dB for the splitter; ours lost 6.7 dB [M]. Take 0.7 dB off every entry:** the one-P162 case becomes −21.6 dBm, ≈20 mV,
so it sits at the threshold with no margin [C] (found by Sofia's Claude, 10 Dec).

**Noise into the limiting amplifiers** (700–1600 MHz): bench ≈−84 dBm; with LNA and mixer ≈−69 dBm (−66 with the image band) [C]. The bench
reading starts to move at −61 dBm Pluto, 23 dB above its noise; the same margin in the racon puts the limit at −59 to −56 dBm at the antenna with
no pad, −49 to −46 dBm with 10 dB [C, assumes the limit is noise]. With the 1.0–1.2 GHz band-pass after the RX mixer the noise band is
200 MHz, not 900: 6.5 dB less, ≈−55 to −52 dBm with 10 dB (section 3, point 1) [C].

**Furuno at the horizon:** −45.5 to −50.5 dBm at the antenna port = −32 to −37 dBm Pluto-equivalent (antenna + 13.8 dB: limiter 0.5 assumed,
LNA 22, mixer −7.72), i.e. at the bench's top tested level (−36 dBm) [C]. Inside ≈3 km it is above 0 dBm [C]; levels above −36 dBm are not tested.

**LO at each mixer:** ≈−6 dBm measured; best case one buffer ≈+8 dBm [C].

**Frequency error for one reply** (limit ±1.5 MHz): 680 ns of a steady tone 2.35 MHz rms (≈1.2 without the interference), a best case for one pulse [M; estimate]; unknown level
(−36 to −54 dBm) ≈±1 MHz [M]; overnight drift 1.8 MHz [M]; 8-bit VCO steps over 200 MHz ±0.4 MHz [C]; VCO pulling when keyed unknown;
temperature unknown. At 2.35 MHz rms ≈48 % of replies within ±1.5 MHz; at 1.2 MHz ≈79 % [C].

**Time for one reply:** converters 226 ns [M], VCO 26 ns [M], switch ≈4 ns [D]; guesses: VCO drive 100–150 ns, lookup 30 ns, phase detector and
filter 50–100 ns: ≈450–550 ns before any averaging, of 700 ns [C].

**Transmit level:** VCO +6 dBm, 6 dB pad, switch −1, mixer −7.7, filter −1.5 ≈ −10 dBm before the PA [C].

**Power:** what is on the bench draws ≈3.5 W before the PLL, FPGA and PA [C]; the SeaBeacon 2 0.24 W idle, ≤1 W [D].

---

## 12. What nobody knows yet

Each blocks a PCB decision (draft section 4 has the full list and the tests that would settle them):

1. LO power at each mixer at the frequency to be used; whether the ADF5355 box keeps its setting after a power cycle.
2. The phase detector over all of 1.0–1.2 GHz with a longer delay (decided 9 Dec: longer delay, LO 8.3 GHz; section 1).
3. Reading error and settling for real pulses of 50 ns–2 µs, after silence (only radar test 42, 1 Nov, older setup); the source of the 1.18/1.25 MHz comb.
4. The limiter's highest output at 9.4 GHz; LNA gain, compression and noise by cable.
5. VCO frequency over a 60 µs reply, with the switch keyed into the real mixer; VCO 2nd harmonic.
6. TX-to-RX antenna isolation; antenna gains.
7. Anything against temperature (the drifts above are guessed to be thermal).
8. Everything after the keying switch: TX mixer outputs, filter rejection 6–8.4 GHz, power amp.
9. Comparator: hysteresis, chip, LVDS into the FPGA, false triggers with real front-end noise.
10. Whether the standard's 0.7 µs counts from the pulse's start or end (the SeaBeacon 2 counts from the end, section 10.4).
11. The DAC → VCO drive: nobody has designed it. Like every other design choice and simulation, it is Prof. Gallicchio's agent's (Sorin, 12 Dec).

---

## 13. Where the data lives

| Data | In git | Raw data outside git |
|---|---|---|
| Phase detector (all scope runs) | `phase_detector_calibration/pd_dither_14nov.csv` and the per-setup tables | `phase_detector_calibration/amp_chain/`, `amp_ramp/`, `arm_probe_*/` (clinic computer) |
| Op-amp, ADC, DAC, VCO 4–7 Dec | lookup CSVs; small `raw_data/*/points.csv` files (added 9 Dec); every `raw_data/` README and SHA256SUMS | 5 Dec `points.csv` (6 MB) and every `.npy`/`.npz` in `pd_opamp_fpga_adc/raw_data/` (clinic computer) |
| VCO 4–10 Oct | `vco/`, `vco_rise_time/data/`, `phase_detector_calibration/` | 6 Oct power in `Attenuation tracker.xlsx`, 4 Oct in `VCO tests.xlsx` (Sorin's Engineering notes folder, see `vco/README.md`) |
| Envelope detector, comparator, keying switch | `envelope_detector/data/`, `comparator/data/`, `keying_switch/data/` | none (Sofia's folders say so) |
| Radar and racon | `radar_test/` tables, plots, 25 Oct captures; one radar rotation of raw I/Q (`radar_test/furuno_raw_iq_one_rotation_9nov_15m/`, 1 GB, on purpose) | `clinic\racon_raw_9nov` (276 GB; the duplicate `C:\racon_raw` was deleted on 11 Dec 2026 after a SHA256 check of all 24 files on 10 Dec); racon snippets `radar_test/racon/data/**/*.npz` (≈38 GB) |
| Pluto | `pluto_characterization/` | none |
| Backup | — | `D:\Panthalassa Backup` (behind, Sorin 9 Dec) |

Every data set with its size and location: the website's **File locations** tab (from `site/file_inventory.csv`).

---

*How this file is kept current:* the text above is written by hand from the part write-ups. The two appendices below are generated:
run `python tools/make_all_results_plot_index.py` after adding plots. The per-setup lookup tables are regenerated by
`python phase_detector_calibration/export_pd_luts.py` after a new row in `pd_runs.py`.

<!-- PLOT INDEX: generated by tools/make_all_results_plot_index.py; do not edit by hand -->

## Appendix A: every plot, by website tab

### Limiter (8)

| Plot | What it shows |
|---|---|
| [`site/images/vna_limiter_abs_S21.png`](site/images/vna_limiter_abs_S21.png) | 8720ES: limiter S21, absolute markers |
| [`site/images/vna_limiter_abs_S12.png`](site/images/vna_limiter_abs_S12.png) | 8720ES: limiter S12, absolute markers |
| [`site/images/vna_limiter_abs_S11.png`](site/images/vna_limiter_abs_S11.png) | 8720ES: limiter S11, absolute markers |
| [`site/images/vna_limiter_abs_S22.png`](site/images/vna_limiter_abs_S22.png) | 8720ES: limiter S22, absolute markers |
| [`site/images/vna_limiter_delta_S21.png`](site/images/vna_limiter_delta_S21.png) | 8720ES: limiter S21, delta markers |
| [`site/images/vna_limiter_delta_S12.png`](site/images/vna_limiter_delta_S12.png) | 8720ES: limiter S12, delta markers |
| [`site/images/vna_limiter_delta_S11.png`](site/images/vna_limiter_delta_S11.png) | 8720ES: limiter S11, delta markers |
| [`site/images/vna_limiter_delta_S22.png`](site/images/vna_limiter_delta_S22.png) | 8720ES: limiter S22, delta markers |

### LO buffer (6)

| Plot | What it shows |
|---|---|
| [`adf5355/spike_screens/LO_8p3GHz_10dB_buffer_20dB_no_splitter.png`](adf5355/spike_screens/LO_8p3GHz_10dB_buffer_20dB_no_splitter.png) | Spike: LO through buffer, -33.57 dBm |
| [`adf5355/spike_screens/LO_8p3GHz_10dB_buffer_splitter_S_to_1_2capped_20dB.png`](adf5355/spike_screens/LO_8p3GHz_10dB_buffer_splitter_S_to_1_2capped_20dB.png) | Spike: LO through splitter, -59.92 dBm |
| [`adf5355/spike_screens/LO_8p3GHz_10dB_buffer_ZX10-2-1252_20dB.png`](adf5355/spike_screens/LO_8p3GHz_10dB_buffer_ZX10-2-1252_20dB.png) | Spike: LO through ZX10-2-1252-S+, -53.96 dBm |
| [`lo_buffer_test/lo_buffer_gain.png`](lo_buffer_test/lo_buffer_gain.png) | LO buffer amp gain against frequency, and output against input at 1100 MHz |
| [`lo_buffer_test/lo_buffer_compression.png`](lo_buffer_test/lo_buffer_compression.png) | LO buffer amp output against input, and gain against output power, at 1000, 1100 and 1200 MHz |
| [`lo_buffer_test/lo_buffer_compression_corrected.png`](lo_buffer_test/lo_buffer_compression_corrected.png) | LO buffer amp output against measured input, and gain against output power |

### Phase detector (96)

| Plot | What it shows |
|---|---|
| [`phase_detector_calibration/pd_key_dithered.png`](phase_detector_calibration/pd_key_dithered.png) | Phase detector output vs frequency, 1150-1550 MHz, five Pluto levels, 14 Nov evening, dithered; and the same data zoomed on 1215-1445 MHz; with the wiring |
| [`phase_detector_calibration/pd_key_wide.png`](phase_detector_calibration/pd_key_wide.png) | Phase detector output vs frequency, 300-4000 MHz at -50 dBm, 14 Nov morning, not dithered, with the wiring |
| [`pd_opamp_fpga_adc/opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png`](pd_opamp_fpga_adc/opa2356_stage_input_vs_output_line_cgr201_dc_steps_sds1104x_4dec2026.png) | OPA2356 stage: output against input over -270 to +390 mV, deviation from the linear fit, input-referred noise, and the test setup |
| [`pd_opamp_fpga_adc/opa2356_pd_to_icepi_adc_window_build_sheet_kicad_fritzing_3dec2026.png`](pd_opamp_fpga_adc/opa2356_pd_to_icepi_adc_window_build_sheet_kicad_fritzing_3dec2026.png) | OPA2356 stage build sheet: KiCad schematic, Fritzing breadboard with off-board leads, hole table, bench wiring |
| [`phase_detector_calibration/pd_x_uncertainty_all_runs.png`](phase_detector_calibration/pd_x_uncertainty_all_runs.png) | Every run with at least two power levels: total width (top level against threshold level, both looked up on the set's median curve) against frequency, one curve per level set; dotted = 4 MHz |
| [`phase_detector_calibration/pd_furuno_link_budget_19nov.png`](phase_detector_calibration/pd_furuno_link_budget_19nov.png) | Furuno main beam: Pluto-equivalent level against distance, free space and two-ray over the sea, horn 10 and 15 dBi, with the -50 dBm threshold, the -58 dBm railed level, the -36 dBm top bench level and the radio horizon; with the link chain |
| [`phase_detector_calibration/pd_design_limits_19nov.png`](phase_detector_calibration/pd_design_limits_19nov.png) | What limits the detector and what to change: 1 longest usable stretch against the weakest level allowed, every run; 2 pad10hf, each level minus the railed median curve; 3 gain change and curve shift of every pass against the railed median, padded runs (passes at one level agree, so the power dependence is systematic, not drift); 4 predicted usable stretch against the arm length difference, scaled from pad10hf, with every padded run measured and the cable pairs on hand. Script plot_pd_design_limits.py |
| [`phase_detector_calibration/pd_x_uncertainty_cable_C_1nov.png`](phase_detector_calibration/pd_x_uncertainty_cable_C_1nov.png) | Cable C, no pads (1 Nov): voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_cable_E_small_pads_14nov.png`](phase_detector_calibration/pd_x_uncertainty_cable_E_small_pads_14nov.png) | Cable E, 3 dB LO / 6 dB RF pads (14 Nov): voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_hdr.png`](phase_detector_calibration/pd_x_uncertainty_hdr.png) | hdr (15 Nov): cable E arm, long IF cable to the scope (and SM200B), no pads: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_ifs.png`](phase_detector_calibration/pd_x_uncertainty_ifs.png) | ifs (15 Nov): cable E arm, short IF cable (~16 cm SMA + SMA-BNC), no pads: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_sc.png`](phase_detector_calibration/pd_x_uncertainty_sc.png) | sc (18 Nov): very short cables at every mixer connection, 50 ohm IF load, no pads: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_eq.png`](phase_detector_calibration/pd_x_uncertainty_eq.png) | eq (18 Nov): near-equal arms (cable B 15.2 cm, cable D 16.6 cm), 50 ohm IF load, no pads: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_elo.png`](phase_detector_calibration/pd_x_uncertainty_elo.png) | elo (18 Nov): cable E (+ adapter, about 9 cm) moved to the LO arm, 50 ohm IF load, no pads: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10.png`](phase_detector_calibration/pd_x_uncertainty_pad10.png) | pad10 (18-19 Nov): 10 dB pad at each mixer port, cables B and D, 50 ohm IF load, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10z.png`](phase_detector_calibration/pd_x_uncertainty_pad10z.png) | pad10z (18-19 Nov): as pad10, two-round zoomed readings (finest V/div per point), 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10z40.png`](phase_detector_calibration/pd_x_uncertainty_pad10z40.png) | pad10z40 (19 Nov): as pad10z, one more level: -40 dBm, repeated until the scope is unplugged, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10z40n.png`](phase_detector_calibration/pd_x_uncertainty_pad10z40n.png) | pad10z40n (19 Nov): as pad10z, -40 dBm, 900-1200 MHz only (Sorin: focus there), repeated until the scope is unplugged, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10zn.png`](phase_detector_calibration/pd_x_uncertainty_pad10zn.png) | pad10zn (19 Nov): as pad10z, 900-1200 MHz, six levels cycled for repeats (after 3 sweeps at -40 dBm), until the scope is unplugged, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10d.png`](phase_detector_calibration/pd_x_uncertainty_pad10d.png) | pad10d (19 Nov): 10 dB pads as pad10z PLUS cable E on the RF arm (delay difference 7.6 cm), 600-1600 MHz, six levels cycled until the scope is unplugged, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10hf.png`](phase_detector_calibration/pd_x_uncertainty_pad10hf.png) | pad10hf (19 Nov): 10 dB pads, cable H on the LO arm, B + F on the RF arm (RF arm ~25 cm longer, aimed at 1.25-1.5 ns), 600-1600 MHz, six levels cycled, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_x_uncertainty_pad10hfp2.png`](phase_detector_calibration/pd_x_uncertainty_pad10hfp2.png) | pad10hfp2 (19-20 Nov): as pad10hf (10 dB pads, H on LO, B + F on RF) with 2 x ZX60-P103LN+ ahead of the 4 x ZX60-P162LN+ (about +31 dB at 1 GHz), 600-1600 MHz, eight levels cycled, 10 dB at LO and RF: voltage read against frequency, one line per Pluto level and pass, with each level set's median curve; then the frequency read for the top and the threshold level minus the true frequency, with the wiring |
| [`phase_detector_calibration/pd_day_18nov_delays.png`](phase_detector_calibration/pd_day_18nov_delays.png) | 18 Nov: strongest single delay in every arrangement and level, detector and SM200B probes |
| [`phase_detector_calibration/pd_day_18nov_detector.png`](phase_detector_calibration/pd_day_18nov_detector.png) | 18 Nov: detector voltage vs frequency for every scope arrangement, tone-off subtracted, stacked, with every wiring |
| [`phase_detector_calibration/pd_day_18nov_probes.png`](phase_detector_calibration/pd_day_18nov_probes.png) | 18 Nov: SM200B tone ripple at each probe point, stacked, with every wiring |
| [`phase_detector_calibration/pd_short_cables_detail_18nov.png`](phase_detector_calibration/pd_short_cables_detail_18nov.png) | Phase detector with very short cables at the mixer and a 50 ohm IF load: 600-1600 MHz at three levels with zooms, and the wiring |
| [`phase_detector_calibration/amp_chain_18nov.png`](phase_detector_calibration/amp_chain_18nov.png) | Amplifier chain alone: output tone, instantaneous power, harmonics and ripple against frequency at six Pluto levels, raw IQ example, and the wiring |
| [`phase_detector_calibration/amp_ramp_vs_freq_18nov.png`](phase_detector_calibration/amp_ramp_vs_freq_18nov.png) | Amplifier chain: output tone vs frequency, one line per Pluto level, and the wiring |
| [`phase_detector_calibration/amp_ramp_waterfall_18nov.png`](phase_detector_calibration/amp_ramp_waterfall_18nov.png) | Amplifier chain: each Pluto level's deviation from its own mean, and the wiring |
| [`phase_detector_calibration/pd_equal_arms_detail_18nov.png`](phase_detector_calibration/pd_equal_arms_detail_18nov.png) | Cables B and D only: 600-1600 MHz at three levels with zooms, and the wiring |
| [`phase_detector_calibration/pd_cable_E_on_LO_detail_18nov.png`](phase_detector_calibration/pd_cable_E_on_LO_detail_18nov.png) | Cable E on the LO arm (stopped after 8 min), and the wiring |
| [`phase_detector_calibration/arm_probe_lo_18nov.png`](phase_detector_calibration/arm_probe_lo_18nov.png) | SM200B at the end of the LO arm (cable D), mixer RF driven, and the wiring |
| [`phase_detector_calibration/arm_probe_rf_18nov.png`](phase_detector_calibration/arm_probe_rf_18nov.png) | SM200B at the end of the RF arm (cable B), mixer LO driven, and the wiring |
| [`phase_detector_calibration/arm_probe_rf_nomixer_18nov.png`](phase_detector_calibration/arm_probe_rf_nomixer_18nov.png) | SM200B at the end of the RF arm with the mixer removed, and the wiring |
| [`phase_detector_calibration/arm_probe_rf_padded_18nov.png`](phase_detector_calibration/arm_probe_rf_padded_18nov.png) | SM200B at the end of cable B with 10 dB pads at the mixer ports, and the wiring |
| [`phase_detector_calibration/pd_pads_10dB_1MHz_detail_18nov.png`](phase_detector_calibration/pd_pads_10dB_1MHz_detail_18nov.png) | 10 dB pads at both mixer ports, 100 mV/div, 20:59-21:40, five levels, and the wiring |
| [`phase_detector_calibration/pd_pads_10dB_zoomed_detail_18nov.png`](phase_detector_calibration/pd_pads_10dB_zoomed_detail_18nov.png) | Overnight: 10 dB pads at both mixer ports, zoomed two-round readings, five levels (updates as data comes in), and the wiring |
| [`phase_detector_calibration/pd_pad10z_repeats_18_19nov.png`](phase_detector_calibration/pd_pad10z_repeats_18_19nov.png) | Overnight zoomed run: each later repeat minus repeat 1 at every frequency and level, with the spread in mV and in MHz, and the wiring |
| [`phase_detector_calibration/pd_pads_10dB_cable_E_on_RF_detail_19nov.png`](phase_detector_calibration/pd_pads_10dB_cable_E_on_RF_detail_19nov.png) | 19 Nov afternoon: 10 dB pads at both mixer ports PLUS cable E on the RF arm (RF arm 7.6 cm longer), 600-1600 MHz, six levels, zoomed readings (updates as data comes in), and the wiring. The overnight B/D runs had near-equal arms (0.07 ns), so they sat at the top of the detector's cosine and could not show frequency resolution |
| [`phase_detector_calibration/pd_theory_vs_measured.png`](phase_detector_calibration/pd_theory_vs_measured.png) | Theory against measurement for every arrangement: cos(2 pi f tau) with tau from the cable length difference at an assumed velocity factor 0.70 (constants ignored), each run's strongest level scaled to -1..+1, and the best single-cosine fit; last panel all theory curves together. Script plot_pd_theory.py |
| [`phase_detector_calibration/pd_pad10d_voltage_vs_level.png`](phase_detector_calibration/pd_pad10d_voltage_vs_level.png) | Pads + cable E: detector voltage against Pluto level, one line per frequency (colour = frequency), raw and relative to -36 dBm, with the wiring. Script plot_pd_level_response.py |
| [`phase_detector_calibration/pd_pad10z_voltage_vs_level.png`](phase_detector_calibration/pd_pad10z_voltage_vs_level.png) | Pads, cables B and D only (overnight): detector voltage against Pluto level, one line per frequency, for comparison, with the wiring |
| [`phase_detector_calibration/amp_ramp_18nov.png`](phase_detector_calibration/amp_ramp_18nov.png) | Amplifier chain alone against Pluto level: compression curve per frequency, noise share, tone against frequency at fixed levels, repeatability, raw IQ power distribution, and the wiring |
| [`phase_detector_calibration/pd_vs_pluto_level.png`](phase_detector_calibration/pd_vs_pluto_level.png) | Pluto output ripple against frequency, the phase detector curve, the detector change for a 7 dB level change, and their correlation, with both wirings |
| [`phase_detector_calibration/pd_ifs_night_15nov.png`](phase_detector_calibration/pd_ifs_night_15nov.png) | Short IF cable: 600-1600 MHz at -36, -50 and -57 dBm, one reading per point, with zooms on 900-1200 and 1300-1500 MHz at 1.25 MHz steps, and the wiring |
| [`phase_detector_calibration/pd_ifs_vs_long_15nov.png`](phase_detector_calibration/pd_ifs_vs_long_15nov.png) | Every high-density no-pads run (long IF cable, short IF cable, very short cables with 50 ohm IF load): each at three levels, then all at -50 dBm scaled to their own swing, with the wirings |
| [`phase_detector_calibration/pd_hd_night_15nov.png`](phase_detector_calibration/pd_hd_night_15nov.png) | Pads removed: 600-1600 MHz at -36, -50 and -57 dBm, one reading per point, with zooms on 900-1200 and 1300-1500 MHz and the wiring |
| [`phase_detector_calibration/pd_nopads_15nov.png`](phase_detector_calibration/pd_nopads_15nov.png) | Phase detector without pads: two coarse sweeps at five levels; without against with the pads; and the change at each frequency and level; with both wirings |
| [`phase_detector_calibration/pd_all_config_raw.png`](phase_detector_calibration/pd_all_config_raw.png) | Every phase detector reading of 13-15 Nov (5312 readings), raw: against time; every tone-on reading against frequency, coloured by level; the 13 Nov sweeps, the wide sweeps, the SM200B readings, every -50 dBm band sweep, the power ramp, the seven-level and five-level runs, a 20 min hold, the 15 Nov coarse repeats, and the 13 Nov sweeps before the pads were fitted, with both wirings |
| [`site/images/pd_bisect_14nov.png`](site/images/pd_bisect_14nov.png) | 14 Nov evening: five Pluto levels filled in by halving down to 6.25 MHz, with the 2 MHz sweep from before the crash (thin lines), each level against -50 dBm, the frequency error, the 1350 MHz drift check, and the wiring |
| [`phase_detector_calibration/pd_sweep5_14nov.png`](phase_detector_calibration/pd_sweep5_14nov.png) | 14 Nov 15:50-17:59: five Pluto levels every 2 MHz from 1150 MHz up to 1412 MHz (stopped by the PC crash), slope, each level against -50 dBm, frequency error, with the wiring |
| [`phase_detector_calibration/pd_coarse_15nov.png`](phase_detector_calibration/pd_coarse_15nov.png) | 15 Nov 11:42-12:09: two coarse sweeps at five levels against the 14 Nov evening run (dashed), each sweep minus their average, the raw 1350 MHz / -50 dBm reading in every session, and the raw tone-off reading in every session, with the wiring |
| [`phase_detector_calibration/pd_levels_14nov.png`](phase_detector_calibration/pd_levels_14nov.png) | 14 Nov: dithered 1 MHz sweep against the 8 mV-step sweep, its slope, the band at seven Pluto levels, and the frequency error each level causes, with the wiring |
| [`phase_detector_calibration/pd_recheck_14nov.png`](phase_detector_calibration/pd_recheck_14nov.png) | 14 Nov: power-level curves before the 14:53 stop and after the 15:18 restart, the shift at each level in mV and as frequency, with the wiring |
| [`phase_detector_calibration/pd_cable_compare.png`](phase_detector_calibration/pd_cable_compare.png) | Detector output vs frequency: 1 Nov cable C, 13 Nov cable E, and cable E with 3 dB at LO and 6 dB at RF, raw and with the tone-off reading subtracted, with the wiring |
| [`phase_detector_calibration/p162x4_fine_1nov.png`](phase_detector_calibration/p162x4_fine_1nov.png) | 1 Nov, cable C, no pads: 1 MHz sweeps at six Pluto levels from -70 to -36 dBm, 900 to 1200 MHz and 950 to 1020 MHz, with the wiring (also under the Radar tab, test 52) |
| [`phase_detector_calibration/pd_dense_E_pads.png`](phase_detector_calibration/pd_dense_E_pads.png) | Cable E with pads: 2 MHz sweep at -50 dBm with the -60 and -55 dBm passes, slope, and MHz of error per 1 mV of reading error, with the wiring |
| [`phase_detector_calibration/pd_overnight_band.png`](phase_detector_calibration/pd_overnight_band.png) | 14 Nov: band 1150-1550 MHz at 1 MHz steps against 13 Nov, slope, power ramp -80 to -36 dBm at ten frequencies, and a 20 min hold at 1340 MHz then 5 min tone off, with the wiring |
| [`phase_detector_calibration/pd_overnight_wide.png`](phase_detector_calibration/pd_overnight_wide.png) | 14 Nov: detector output 300-4000 MHz at 10 MHz steps and 600-2100 MHz at 5 MHz steps, and the tone, 2f and 3f at the IF port on the SM200B, with the wiring |
| [`phase_detector_calibration/pd_old_setup_all_raw.png`](phase_detector_calibration/pd_old_setup_all_raw.png) | 1 Nov, cable D on the right and B + C on the left, no pads: every raw scope reading at every Pluto level, repeats, SM200B run, power ramp, holds and tone-off readings, with the wiring |
| [`phase_detector_calibration/mixer_voltage_vs_frequency_tee_terminated_10oct.png`](phase_detector_calibration/mixer_voltage_vs_frequency_tee_terminated_10oct.png) | Mixer output voltage against frequency |
| [`phase_detector_calibration/comp_phase_detector.png`](phase_detector_calibration/comp_phase_detector.png) | Phase detector output against frequency, Pluto and VCO sources |
| [`phase_detector_calibration/mixer_voltage_vs_tuning_voltage_tee_terminated_10oct.png`](phase_detector_calibration/mixer_voltage_vs_tuning_voltage_tee_terminated_10oct.png) | Mixer output against tuning voltage |
| [`phase_detector_calibration/MAPPING_mixer_voltage_to_frequency.png`](phase_detector_calibration/MAPPING_mixer_voltage_to_frequency.png) | Mixer output voltage against VCO frequency as measured, the same points used as a look up, and the slope |
| [`phase_detector_calibration/step_response/20261010_182707/step_response_rise.png`](phase_detector_calibration/step_response/20261010_182707/step_response_rise.png) | Rising steps: drive, mixer output, frequency |
| [`phase_detector_calibration/step_response/20261010_182707/step_response_fall.png`](phase_detector_calibration/step_response/20261010_182707/step_response_fall.png) | Falling steps: drive, mixer output, frequency |
| [`phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_rise.png`](phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_rise.png) | Rising steps with a 2 MHz band, voltage and frequency |
| [`phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_fall.png`](phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_fall.png) | Falling steps with a 2 MHz band |
| [`phase_detector_calibration/step_response/20261010_182707/transition_time_vs_voltage.png`](phase_detector_calibration/step_response/20261010_182707/transition_time_vs_voltage.png) | Transition times against step size |
| [`phase_detector_calibration/deconvolution/deconvolution_result.png`](phase_detector_calibration/deconvolution/deconvolution_result.png) | Transfer function magnitude and phase, valid range, and step responses |
| [`phase_detector_calibration/drift/drift_heatmap_vs_median.png`](phase_detector_calibration/drift/drift_heatmap_vs_median.png) | Heat maps of frequency, mixer output and power deviation over 74 minutes |
| [`site/images/vna_mixer30W_LOport1_RFport2_setup.png`](site/images/vna_mixer30W_LOport1_RFport2_setup.png) | ZX05-30W-S+ with LO and RF on cables, IF open |
| [`site/images/vna_mixer30W_LOport1_RFport2_S11.png`](site/images/vna_mixer30W_LOport1_RFport2_S11.png) | 8720ES: mixer S11, LO port |
| [`site/images/vna_mixer30W_LOport1_RFport2_S21.png`](site/images/vna_mixer30W_LOport1_RFport2_S21.png) | 8720ES: mixer S21, LO to RF |
| [`site/images/vna_mixer30W_LOport1_RFport2_S12.png`](site/images/vna_mixer30W_LOport1_RFport2_S12.png) | 8720ES: mixer S12, RF to LO |
| [`site/images/vna_mixer30W_LOport1_RFport2_S22.png`](site/images/vna_mixer30W_LOport1_RFport2_S22.png) | 8720ES: mixer S22, RF port |
| [`site/images/vna_mixer30W_IFport1_RFport2_LOopen_setup.png`](site/images/vna_mixer30W_IFport1_RFport2_LOopen_setup.png) | ZX05-30W-S+ with IF and RF on cables, LO open |
| [`site/images/vna_mixer30W_IFport1_RFport2_LOopen_S11.png`](site/images/vna_mixer30W_IFport1_RFport2_LOopen_S11.png) | 8720ES: mixer S11, IF port, LO open |
| [`site/images/vna_mixer30W_IFport1_RFport2_LOopen_S21.png`](site/images/vna_mixer30W_IFport1_RFport2_LOopen_S21.png) | 8720ES: mixer S21, IF to RF, LO open |
| [`site/images/vna_mixer30W_IFport1_RFport2_LOopen_S12.png`](site/images/vna_mixer30W_IFport1_RFport2_LOopen_S12.png) | 8720ES: mixer S12, RF to IF, LO open |
| [`site/images/vna_mixer30W_IFport1_RFport2_LOopen_S22.png`](site/images/vna_mixer30W_IFport1_RFport2_LOopen_S22.png) | 8720ES: mixer S22, RF port, LO open |
| [`phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_fall.png`](phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_fall.png) | settle within 2MHz fall |
| [`phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_rise.png`](phase_detector_calibration/step_response/20261010_182707/settle_within_2MHz_rise.png) | settle within 2MHz rise |
| [`phase_detector_calibration/step_response/20261010_182707/step_response_fall.png`](phase_detector_calibration/step_response/20261010_182707/step_response_fall.png) | step response fall |
| [`phase_detector_calibration/step_response/20261010_182707/step_response_rise.png`](phase_detector_calibration/step_response/20261010_182707/step_response_rise.png) | step response rise |
| [`phase_detector_calibration/step_response/20261010_182707/transition_time_vs_voltage.png`](phase_detector_calibration/step_response/20261010_182707/transition_time_vs_voltage.png) | transition time vs voltage |
| [`phase_detector_calibration/deconvolution/deconvolution_result.png`](phase_detector_calibration/deconvolution/deconvolution_result.png) | deconvolution result |
| [`phase_detector_calibration/noise/noise_summary.png`](phase_detector_calibration/noise/noise_summary.png) | noise summary |
| [`phase_detector_calibration/drift/drift_heatmap_vs_median.png`](phase_detector_calibration/drift/drift_heatmap_vs_median.png) | drift heatmap vs median |
| [`phase_detector_calibration/drift/drift_vs_time.png`](phase_detector_calibration/drift/drift_vs_time.png) | drift vs time |
| [`phase_detector_calibration/furuno_detector_1nov_pll_on/first_screen.png`](phase_detector_calibration/furuno_detector_1nov_pll_on/first_screen.png) | first screen |
| [`phase_detector_calibration/furuno_detector_1nov_pll_on/ssa_0p1_to_2100MHz_screen.png`](phase_detector_calibration/furuno_detector_1nov_pll_on/ssa_0p1_to_2100MHz_screen.png) | ssa 0p1 to 2100MHz screen |
| [`phase_detector_calibration/furuno_detector_1nov_pll_on/ssa_0p1_to_50MHz_screen.png`](phase_detector_calibration/furuno_detector_1nov_pll_on/ssa_0p1_to_50MHz_screen.png) | ssa 0p1 to 50MHz screen |
| [`phase_detector_calibration/furuno_detector_1nov_pll_off_deliberate/iq_spectrum_pll_on_vs_off.png`](phase_detector_calibration/furuno_detector_1nov_pll_off_deliberate/iq_spectrum_pll_on_vs_off.png) | iq spectrum pll on vs off |
| [`phase_detector_calibration/pluto_calibration_1nov_-36dBm.png`](phase_detector_calibration/pluto_calibration_1nov_-36dBm.png) | pluto calibration 1nov -36dBm |
| [`phase_detector_calibration/first_test_16sep/pd_hand_readings_20260916.png`](phase_detector_calibration/first_test_16sep/pd_hand_readings_20260916.png) | pd hand readings 20260916 |

### Envelope detector (8)

| Plot | What it shows |
|---|---|
| [`envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.png`](envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.png) | Envelope detector at 1100 MHz: both outputs against Pluto level, input power from each output, and VENV against calibrated input power |
| [`envelope_detector/data/ed_band_edges_20261101.png`](envelope_detector/data/ed_band_edges_20261101.png) | Envelope detector at 1.0, 1.1 and 1.2 GHz: VENV rise against Pluto level, ratio of its two outputs, and power at RFIN per frequency |
| [`envelope_detector/data/ed_pulses_20261101.png`](envelope_detector/data/ed_pulses_20261101.png) | Envelope detector pulse response at 1.1 GHz: pulse height against CW, level between pulses, and VRMS while pulsed |
| [`envelope_detector/data/ed_ripple_and_pulse_shape_20261101.png`](envelope_detector/data/ed_ripple_and_pulse_shape_20261101.png) | VENV ripple with RF on and off, its spectrum with a 400 kHz line, and the average 10 microsecond pulse |
| [`envelope_detector/data/ed_band_edges_20261101.png`](envelope_detector/data/ed_band_edges_20261101.png) | ed band edges 20261101 |
| [`envelope_detector/data/ed_pulses_20261101.png`](envelope_detector/data/ed_pulses_20261101.png) | ed pulses 20261101 |
| [`envelope_detector/data/ed_ripple_and_pulse_shape_20261101.png`](envelope_detector/data/ed_ripple_and_pulse_shape_20261101.png) | ed ripple and pulse shape 20261101 |
| [`envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.png`](envelope_detector/data/ed_sweep_1.10GHz_20261026_220822.png) | ed sweep 1.10GHz 2026-10-26 22:08:22 |

### Comparator (20)

| Plot | What it shows |
|---|---|
| [`comparator/data/comparator_ed_wiring.svg`](comparator/data/comparator_ed_wiring.svg) | Test C wiring: envelope detector VENV straight into IN+ by a short SMA cable, threshold on IN− from a CGR-201, outputs read by the second CGR-201 through 1 kΩ. No scope probes. |
| [`comparator/data/cmp_cgr_sweeps_recal_20261130.png`](comparator/data/cmp_cgr_sweeps_recal_20261130.png) | 30 Nov, comparator alone (CGR only): three DC staircases, identical. The output switches within ≈ 9 mV (−3 to +6 mV); in Test B this band was 40–160 mV. |
| [`comparator/data/cmp_cgr_pulse_20261130_162422.png`](comparator/data/cmp_cgr_pulse_20261130_162422.png) | 30 Nov, comparator alone: slow pulses on IN+. One clean switch per step from +9 mV; quiet LOW after every case (no latching). |
| [`comparator/data/cmp_ed_lag_R_rate_29_20261130.png`](comparator/data/cmp_ed_lag_R_rate_29_20261130.png) | Detector → comparator with the WB-SG1, 200 kHz on/off at 1.1 GHz: the output stays HIGH ≈ 1.05 µs after RF off. The sent trace is reconstructed, not measured. |
| [`comparator/data/cmp_ed_lag_R_rate_26_20261130.png`](comparator/data/cmp_ed_lag_R_rate_26_20261130.png) | Same at 100 kHz: again ≈ 1.05 µs late. |
| [`comparator/data/cmp_ed_pluto_lag_20261130_200154_raw.png`](comparator/data/cmp_ed_pluto_lag_20261130_200154_raw.png) | Same chain with the Pluto as the source (RF on 5 or 2.5 µs, off gap 5 → 0.5 µs): HIGH lasts only ≈ 0.45 µs past RF off. New short spikes at every edge (cause unverified). |
| [`comparator/data/cmp_testB_overlay_20261123.png`](comparator/data/cmp_testB_overlay_20261123.png) | All Test B sweeps on 23 Nov: average output and toggling strength against IN+ − IN− (blue: triad 1, orange: triad 2, green: evening). Each group repeats; the arrangement of the leads moves the whole curve. |
| [`comparator/data/cmp_states_20261123_2013.png`](comparator/data/cmp_states_20261123_2013.png) | 23 Nov 20:11: all four channels quiet after a reset, inside the transition, and latched back at −95 mV. In the latched state IN+ and IN− swing in opposite phase and cross every cycle. |
| [`comparator/data/cmp_testB_repeats_20261123.png`](comparator/data/cmp_testB_repeats_20261123.png) | 23 Nov 15:05–15:18: three repeats against sweep 6 (14:25), a time view of one sweep, and output snapshots at six input levels. |
| [`comparator/data/cmp_testB_20261119.png`](comparator/data/cmp_testB_20261119.png) | 19 Nov: sweeps 2 and 3 (toggling between −42 and +52 mV at 94 MHz) and mid-band waveforms. |
| [`comparator/plots_cmp/1_trip_band.png`](comparator/plots_cmp/1_trip_band.png) | Test 2, 5 Nov: slow input sweep past the threshold, OUT+ against IN+ − IN− at four IN− levels |
| [`comparator/plots_cmp/2_rfoff_margin.png`](comparator/plots_cmp/2_rfoff_margin.png) | Test 4, 8–9 Nov: no radar signal, comparator edge rate against threshold margin |
| [`comparator/plots_cmp/3_osc_vs_pickup.png`](comparator/plots_cmp/3_osc_vs_pickup.png) | Oscilloscope on the comparator output, no radar signal (8 Nov): real oscillation (68 mV margin) against a pickup burst (335 mV) |
| [`comparator/plots_cmp/4_pulses_0dB.png`](comparator/plots_cmp/4_pulses_0dB.png) | Test 4, 8 Nov: 100 µs pulses into the detector, Pluto at full power, 335 mV margin; zoom on one pulse |
| [`comparator/data/cmp_cgr_pulse_20261130_152422.png`](comparator/data/cmp_cgr_pulse_20261130_152422.png) | cmp cgr pulse 2026-11-30 15:24:22 |
| [`comparator/data/cmp_cgr_sweeps_20261130.png`](comparator/data/cmp_cgr_sweeps_20261130.png) | cmp cgr sweeps 20261130 |
| [`comparator/data/cmp_cgr_sweeps_separate_20261130.png`](comparator/data/cmp_cgr_sweeps_separate_20261130.png) | cmp cgr sweeps separate 20261130 |
| [`comparator/data/cmp_cgr_vs_scope_20261130.png`](comparator/data/cmp_cgr_vs_scope_20261130.png) | cmp cgr vs scope 20261130 |
| [`comparator/data/cmp_testB_compare_20261123.png`](comparator/data/cmp_testB_compare_20261123.png) | cmp testB compare 20261123 |
| [`comparator/data/cmp_testB_time_20261123.png`](comparator/data/cmp_testB_time_20261123.png) | cmp testB time 20261123 |

### VCO (23)

| Plot | What it shows |
|---|---|
| [`phase_detector_calibration/comp_vco_tuning.png`](phase_detector_calibration/comp_vco_tuning.png) | VCO frequency against tuning voltage 0 to 10 V |
| [`phase_detector_calibration/vco_frequency_vs_tuning_voltage_run3_clean_dc_10oct.png`](phase_detector_calibration/vco_frequency_vs_tuning_voltage_run3_clean_dc_10oct.png) | VCO output frequency against tuning voltage Vt, 0 to 3.5 V |
| [`phase_detector_calibration/comp_vco_power.png`](phase_detector_calibration/comp_vco_power.png) | VCO output power against frequency |
| [`phase_detector_calibration/power_at_spectrum_analyzer_vs_frequency_tee_terminated_10oct.png`](phase_detector_calibration/power_at_spectrum_analyzer_vs_frequency_tee_terminated_10oct.png) | Analyzer power against frequency, one sweep |
| [`phase_detector_calibration/power_repeatability_tee_terminated_10oct.png`](phase_detector_calibration/power_repeatability_tee_terminated_10oct.png) | Analyzer power, one sweep against 18 repeats |
| [`vco_rise_time/data/20261010_155415/freq_vs_time.png`](vco_rise_time/data/20261010_155415/freq_vs_time.png) | VCO frequency against time for ten step sizes |
| [`vco_rise_time/data/20261010_155415/rise_time_vs_voltage.png`](vco_rise_time/data/20261010_155415/rise_time_vs_voltage.png) | Rise time against step size |
| [`vco_rise_time/data/20261010_155415/freq_vs_voltage.png`](vco_rise_time/data/20261010_155415/freq_vs_voltage.png) | Settled frequency against voltage |
| [`vco/VCO_absolute_accuracy.png`](vco/VCO_absolute_accuracy.png) | VCO absolute accuracy |
| [`vco/VCO_tuning_and_uncertainty.png`](vco/VCO_tuning_and_uncertainty.png) | VCO tuning and uncertainty |
| [`vco/vco_hand_readings_20261004.png`](vco/vco_hand_readings_20261004.png) | vco hand readings 20261004 |
| [`vco_rise_time/data/20261010_154539/freq_vs_time.png`](vco_rise_time/data/20261010_154539/freq_vs_time.png) | freq vs time |
| [`vco_rise_time/data/20261010_154539/freq_vs_voltage.png`](vco_rise_time/data/20261010_154539/freq_vs_voltage.png) | freq vs voltage |
| [`vco_rise_time/data/20261010_154539/rise_time_vs_voltage.png`](vco_rise_time/data/20261010_154539/rise_time_vs_voltage.png) | rise time vs voltage |
| [`vco_rise_time/data/20261010_154710/freq_vs_time.png`](vco_rise_time/data/20261010_154710/freq_vs_time.png) | freq vs time |
| [`vco_rise_time/data/20261010_154710/freq_vs_voltage.png`](vco_rise_time/data/20261010_154710/freq_vs_voltage.png) | freq vs voltage |
| [`vco_rise_time/data/20261010_154710/rise_time_vs_voltage.png`](vco_rise_time/data/20261010_154710/rise_time_vs_voltage.png) | rise time vs voltage |
| [`vco_rise_time/data/20261010_154849/freq_vs_time.png`](vco_rise_time/data/20261010_154849/freq_vs_time.png) | freq vs time |
| [`vco_rise_time/data/20261010_154849/freq_vs_voltage.png`](vco_rise_time/data/20261010_154849/freq_vs_voltage.png) | freq vs voltage |
| [`vco_rise_time/data/20261010_154849/rise_time_vs_voltage.png`](vco_rise_time/data/20261010_154849/rise_time_vs_voltage.png) | rise time vs voltage |
| [`vco_rise_time/data/20261010_155415/freq_vs_time.png`](vco_rise_time/data/20261010_155415/freq_vs_time.png) | freq vs time |
| [`vco_rise_time/data/20261010_155415/freq_vs_voltage.png`](vco_rise_time/data/20261010_155415/freq_vs_voltage.png) | freq vs voltage |
| [`vco_rise_time/data/20261010_155415/rise_time_vs_voltage.png`](vco_rise_time/data/20261010_155415/rise_time_vs_voltage.png) | rise time vs voltage |

### Icepi Zero (18)

| Plot | What it shows |
|---|---|
| [`pd_opamp_fpga_adc/pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png`](pd_opamp_fpga_adc/pd_frequency_read_back_opa2356_icepi_adc_vs_pluto_frequency_pm2mhz_5dec2026.png) | Frequency read through the ADC lookup against Pluto frequency with the plus or minus 2 MHz band, error of each Pluto level, total width top level against weakest level, setup |
| [`pd_opamp_fpga_adc/lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png`](pd_opamp_fpga_adc/lut_pd_frequency_to_icepi_adc_code_and_icepi_dac_code_to_vco_frequency_7dec2026.png) | Frequency against ADC code and against DAC code on one axis, resolution of each table, the combined ADC code to DAC code and frequency in to frequency out, both setups |
| [`pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png`](pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_vt_0_to_12v_bench_supply_ssa3021x_7dec2026.png) | VCO frequency against Vt from 0 to 12 V with the 5 Dec DAC curve and the phase detector's band, output power, Vt through the run, setup |
| [`pd_opamp_fpga_adc/pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png`](pd_opamp_fpga_adc/pd_pluto_icepi_adc_noise_spectrum_averaging_ripple_level_and_freq_fine_steps_6dec2026.png) | ADC spectra tone off and on, tone off at each Pluto LO, noise against averaging time, ADC against level in 1 dB steps, ADC against frequency in 0.1 MHz steps, setup |
| [`pd_opamp_fpga_adc/pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png`](pd_opamp_fpga_adc/pd_ripple_spectrum_stage_input_output_sds1104x_and_icepi_adc_6dec2026.png) | Spectra of the stage input, stage output and ADC referred to the stage input, tone off and at -45 dBm; 30 us of the stage input and output; the 1.178 MHz line's frequency through the night; setup |
| [`pd_opamp_fpga_adc/pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png`](pd_opamp_fpga_adc/pd_pluto_levels_1080_1380mhz_opa2356_icepi_adc_codes_5dec2026.png) | Icepi Zero ADC code against Pluto frequency at every level, against level, noise, against the scope, map over level and frequency, setup |
| [`pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png`](pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_rerun_5_passes_5dec2026.png) | Rerun, 5 up and down passes (Sorin, 23:15): frequency, step per code, repeatability by direction, output power, setup |
| [`pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_5dec2026.png`](pd_opamp_fpga_adc/vco_cvco55be_frequency_vs_icepi_dac_code_ssa3021x_5dec2026.png) | CVCO55BE frequency against Icepi Zero DAC code: frequency, step per code, repeatability, output power, setup |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_icepi_dac_to_vco_vt_ssa3021x_tone_and_opa2356_breadboard.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_icepi_dac_to_vco_vt_ssa3021x_tone_and_opa2356_breadboard.jpg) | Icepi Zero stack (centre) with DAC OUT to the VCO and ADC IN from the stage; SSA3021X showing the VCO tone in an 8 MHz span during the sweep |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_opa2356_stage_breadboard_closeup_replacement_chip.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_opa2356_stage_breadboard_closeup_replacement_chip.jpg) | OPA2356 stage on the breadboard, replacement chip, with the scope probes on input and output |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_pluto_to_2x_zx60_p103ln_and_4x_zx60_p162ln_amp_chain.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_pluto_to_2x_zx60_p103ln_and_4x_zx60_p162ln_amp_chain.jpg) | Pluto TX into 2 x ZX60-P103LN+ and 4 x ZX60-P162LN+ |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_phase_detector_splitter_cables_b_f_h_and_mixer.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_phase_detector_splitter_cables_b_f_h_and_mixer.jpg) | ZFRSC-42-S+ splitter, delay cables B and F against cable H, 10 dB pads, ZX05-30W-S+ mixer |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_supplies_and_rf_chain_overview.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_supplies_and_rf_chain_overview.jpg) | Supplies (top to bottom: 5 V bench supply for the P103LN pair, E3632A 11.0 V for the VCO, E3630A 4.00 V for the P162LN amps, E3630A 2.49 V for the OPA2356) and the RF chain |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_overview_scope_ssa3021x_supplies_vco_tone.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_overview_scope_ssa3021x_supplies_vco_tone.jpg) | Bench overview: SDS1104X-E, SSA3021X (VCO tone), supplies |
| [`pd_opamp_fpga_adc/photos/bench_5dec2026_overview_ssa3021x_wide_span.jpg`](pd_opamp_fpga_adc/photos/bench_5dec2026_overview_ssa3021x_wide_span.jpg) | Bench overview with the SSA3021X in a wide span |
| [`pd_opamp_fpga_adc/icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png`](pd_opamp_fpga_adc/icepi_zero_dac_to_adc_loopback_transfer_and_step_4dec2026.png) | Icepi Zero DAC to ADC loopback: ADC code against DAC code, deviation from the line, step response, setup |
| [`pd_opamp_fpga_adc/icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png`](pd_opamp_fpga_adc/icepi_zero_dac_code_to_volts_dc_steps_sds1104x_ch3_4dec2026.png) | Icepi Zero DAC output voltage against code, deviation from the line, step size error, ADC calibrated through the DAC, setup |
| [`pd_opamp_fpga_adc/opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png`](pd_opamp_fpga_adc/opa2356_stage_and_icepi_adc_transfer_cgr201_dc_steps_sds1104x_4dec2026.png) | CGR-201 into the OPA2356 stage, stage output into the Icepi Zero ADC and scope CH1: transfer, ADC code against input, ADC calibration, setup |

### Pluto (25)

| Plot | What it shows |
|---|---|
| [`pluto_characterization/pluto_level_vs_attenuation.png`](pluto_characterization/pluto_level_vs_attenuation.png) | Pluto output against attenuation setting at 1000, 1100 and 1200 MHz, and the departure from 1 dB per dB |
| [`pluto_characterization/pluto_level_vs_frequency.png`](pluto_characterization/pluto_level_vs_frequency.png) | Pluto output against frequency from 350 to 2100 MHz |
| [`pluto_characterization/pluto_tone_scale.png`](pluto_characterization/pluto_tone_scale.png) | Departure of the output from 20 log10 of the tone scale |
| [`pluto_characterization/pluto_spectra.png`](pluto_characterization/pluto_spectra.png) | Pluto output spectrum close to the tone and from 0 to 2.1 GHz |
| [`pluto_characterization/pluto_low_level.png`](pluto_characterization/pluto_low_level.png) | Pluto output against attenuation setting from 0 to 89.75 dB at five frequencies |
| [`pluto_characterization/pluto_fine_steps.png`](pluto_characterization/pluto_fine_steps.png) | Size of each 0.25 dB attenuation step and difference between going up and going down |
| [`pluto_characterization/pluto_scale_all.png`](pluto_characterization/pluto_scale_all.png) | Departure of the output from 20 log10 of the tone scale at five frequencies |
| [`pluto_characterization/pluto_scale_spectra.png`](pluto_characterization/pluto_scale_spectra.png) | Spectrum near the 1100 MHz tone at tone scales 0.1, 0.5, 0.8 and 1.0 |
| [`pluto_characterization/pluto_offset.png`](pluto_characterization/pluto_offset.png) | Tone level against offset from the LO, and LO leakage and other sideband relative to the tone |
| [`pluto_characterization/pluto_two_tone.png`](pluto_characterization/pluto_two_tone.png) | Third-order products of two tones 1 MHz apart against attenuation setting |
| [`pluto_characterization/pluto_close_lines.png`](pluto_characterization/pluto_close_lines.png) | Lines within 4 MHz of the tone against tone frequency |
| [`pluto_characterization/pluto_harmonics.png`](pluto_characterization/pluto_harmonics.png) | Harmonics of the tone relative to the tone, against tone frequency |
| [`pluto_characterization/pluto_wide.png`](pluto_characterization/pluto_wide.png) | Spectrum from 0 to 2.1 GHz with the tone at five frequencies and with the tone off |
| [`pluto_characterization/pluto_settling.png`](pluto_characterization/pluto_settling.png) | Level at 1100 MHz against time while the Pluto is retuned and while its attenuation is changed |
| [`pluto_characterization/pluto_map.png`](pluto_characterization/pluto_map.png) | Pluto output against frequency at each attenuation setting, tone scale 0.5 |
| [`pluto_characterization/pluto_map_scale1.png`](pluto_characterization/pluto_map_scale1.png) | Pluto output against frequency at each attenuation setting, tone scale 1.0 |
| [`pluto_characterization/pluto_if_band.png`](pluto_characterization/pluto_if_band.png) | Pluto output across 1000 to 1200 MHz in 1 MHz steps, and departure from 1 dB per dB |
| [`pluto_characterization/pluto_leak.png`](pluto_characterization/pluto_leak.png) | LO leakage against attenuation setting, and other sideband relative to the tone, at four tone scales |
| [`pluto_characterization/pluto_close_in.png`](pluto_characterization/pluto_close_in.png) | Spectrum within 500 kHz, 50 kHz, 5 kHz and 500 Hz of the tone, with the analyzer's own noise |
| [`pluto_characterization/pluto_pulse_time.png`](pluto_characterization/pluto_pulse_time.png) | Pulses of 100 to 1 microsecond at 1100 MHz seen in zero span |
| [`pluto_characterization/pluto_pulse_spectrum.png`](pluto_characterization/pluto_pulse_spectrum.png) | Spectrum of pulses from 2000 ns down to 32 ns |
| [`pluto_characterization/pluto_drift.png`](pluto_characterization/pluto_drift.png) | Reference readings, tone frequency error and Pluto temperature against time |
| [`pluto_characterization/pluto_level_vs_attenuation.png`](pluto_characterization/pluto_level_vs_attenuation.png) | pluto level vs attenuation |
| [`pluto_characterization/pluto_level_vs_frequency.png`](pluto_characterization/pluto_level_vs_frequency.png) | pluto level vs frequency |
| [`pluto_characterization/pluto_tone_scale.png`](pluto_characterization/pluto_tone_scale.png) | pluto tone scale |

### Radar (107)

| Plot | What it shows |
|---|---|
| [`radar_test/plots/radar_sm200b_reading_load_direct_vs_load_29dB_vs_vivaldi_29dB.png`](radar_test/plots/radar_sm200b_reading_load_direct_vs_load_29dB_vs_vivaldi_29dB.png) | Peak at the SM200B: load direct, load through 29 dB, Vivaldi through 29 dB, at 13 ft and 11.5 m |
| [`site/images/vna_pad3dB_sweep3_S21_markers.png`](site/images/vna_pad3dB_sweep3_S21_markers.png) | 8720ES: S21 of the 3 dB pad, better cable |
| [`site/images/vna_pad3dB_sweep3_S12_markers.png`](site/images/vna_pad3dB_sweep3_S12_markers.png) | 8720ES: S12 of the 3 dB pad, better cable |
| [`site/images/vna_pad3dB_sweep3_S11_markers.png`](site/images/vna_pad3dB_sweep3_S11_markers.png) | 8720ES: S11 of the 3 dB pad, better cable |
| [`site/images/vna_pad3dB_sweep3_S22_markers.png`](site/images/vna_pad3dB_sweep3_S22_markers.png) | 8720ES: S22 of the 3 dB pad, better cable |
| [`site/images/vna_pad6dB_S21_markers.png`](site/images/vna_pad6dB_S21_markers.png) | 8720ES: S21 of the 6 dB pad |
| [`site/images/vna_pad6dB_S12_markers.png`](site/images/vna_pad6dB_S12_markers.png) | 8720ES: S12 of the 6 dB pad |
| [`site/images/vna_pad6dB_S11_markers.png`](site/images/vna_pad6dB_S11_markers.png) | 8720ES: S11 of the 6 dB pad |
| [`site/images/vna_pad6dB_S22_markers.png`](site/images/vna_pad6dB_S22_markers.png) | 8720ES: S22 of the 6 dB pad |
| [`site/images/vna_pad10dB_delta_S21.png`](site/images/vna_pad10dB_delta_S21.png) | 8720ES: S21 of the 10 dB pad, delta markers |
| [`site/images/vna_pad10dB_delta_S12.png`](site/images/vna_pad10dB_delta_S12.png) | 8720ES: S12 of the 10 dB pad, delta markers |
| [`site/images/vna_pad10dB_delta_S11.png`](site/images/vna_pad10dB_delta_S11.png) | 8720ES: S11 of the 10 dB pad, delta markers |
| [`site/images/vna_pad10dB_delta_S22.png`](site/images/vna_pad10dB_delta_S22.png) | 8720ES: S22 of the 10 dB pad, delta markers |
| [`site/images/vna_pad3dB_sweep2_S21_markers.png`](site/images/vna_pad3dB_sweep2_S21_markers.png) | 8720ES: S21 of the 3 dB pad with markers, first cable |
| [`site/images/vna_pad3dB_sweep2_S12_markers.png`](site/images/vna_pad3dB_sweep2_S12_markers.png) | 8720ES: S12 of the 3 dB pad with markers, first cable |
| [`site/images/vna_pad3dB_sweep2_S11_markers.png`](site/images/vna_pad3dB_sweep2_S11_markers.png) | 8720ES: S11 of the 3 dB pad with markers, first cable |
| [`site/images/vna_pad3dB_sweep2_S22_markers.png`](site/images/vna_pad3dB_sweep2_S22_markers.png) | 8720ES: S22 of the 3 dB pad with markers, first cable |
| [`site/images/vna_pad3dB_S21_10dBdiv.png`](site/images/vna_pad3dB_S21_10dBdiv.png) | 8720ES: S21 of the 3 dB pad, 10 dB/div, sweep 1 |
| [`site/images/vna_pad3dB_S12_10dBdiv.png`](site/images/vna_pad3dB_S12_10dBdiv.png) | 8720ES: S12 of the 3 dB pad, 10 dB/div, sweep 1 |
| [`site/images/vna_pad3dB_S11_10dBdiv.png`](site/images/vna_pad3dB_S11_10dBdiv.png) | 8720ES: S11 of the 3 dB pad, 10 dB/div, sweep 1 |
| [`site/images/vna_pad3dB_S22_10dBdiv.png`](site/images/vna_pad3dB_S22_10dBdiv.png) | 8720ES: S22 of the 3 dB pad, 10 dB/div, sweep 1 |
| [`site/images/vna_vivaldi_S11_absolute.png`](site/images/vna_vivaldi_S11_absolute.png) | 8720ES: Vivaldi S11, absolute markers |
| [`site/images/vna_vivaldi_S11_delta_cal_points.png`](site/images/vna_vivaldi_S11_delta_cal_points.png) | 8720ES: Vivaldi S11, cal points, delta markers |
| [`site/images/vna_vivaldi_S11_delta_1601pts_interpolated.png`](site/images/vna_vivaldi_S11_delta_1601pts_interpolated.png) | 8720ES: Vivaldi S11, 1601 points, interpolated cal |
| [`site/images/spike_test25b_leak_floor_50ohm_load_29dB_11p5m.png`](site/images/spike_test25b_leak_floor_50ohm_load_29dB_11p5m.png) | Spike: leak floor with a 50 ohm load, -31.2 dBm |
| [`site/images/spike_test27_vivaldi_limiter_20dB_LNA_on_19dB_11p5m.png`](site/images/spike_test27_vivaldi_limiter_20dB_LNA_on_19dB_11p5m.png) | Spike: Vivaldi, limiter, LNA on, -7.94 dBm |
| [`site/images/spike_test28_vivaldi_limiter_20dB_LNA_off_19dB_11p5m.png`](site/images/spike_test28_vivaldi_limiter_20dB_LNA_off_19dB_11p5m.png) | Spike: Vivaldi, limiter, LNA off, -25.85 dBm |
| [`radar_test/spike_screens/test29_vivaldi_limiter_20dB_LNA_19dB_31oct.png`](radar_test/spike_screens/test29_vivaldi_limiter_20dB_LNA_19dB_31oct.png) | Spike: Vivaldi, limiter, LNA unpowered, -19.12 dBm |
| [`radar_test/spike_screens/test30_limiter_20dB_LNA_on_29dB_31oct.png`](radar_test/spike_screens/test30_limiter_20dB_LNA_on_29dB_31oct.png) | Spike: limiter, 20 dB, LNA on, 29 dB, -32.83 dBm |
| [`radar_test/spike_screens/test30b_limiter_20dB_LNA_on_29dB_ref-20_31oct.png`](radar_test/spike_screens/test30b_limiter_20dB_LNA_on_29dB_ref-20_31oct.png) | Spike: same wiring at ref -20, skirts visible, peak about -33 dBm |
| [`radar_test/spike_screens/test31_limiter_20dB_LNA_on_29dB_100kHz_31oct.png`](radar_test/spike_screens/test31_limiter_20dB_LNA_on_29dB_100kHz_31oct.png) | Spike: same wiring at 100 kHz RBW, sinc lobes, -49.46 dBm |
| [`radar_test/spike_screens/test32_load_on_limiter_100kHz_31oct.png`](radar_test/spike_screens/test32_load_on_limiter_100kHz_31oct.png) | Spike: load on limiter, 100 kHz RBW, -45.04 dBm |
| [`radar_test/spike_screens/test32_load_on_limiter_3MHz_31oct.png`](radar_test/spike_screens/test32_load_on_limiter_3MHz_31oct.png) | Spike: load on limiter, 3 MHz RBW, -23.15 dBm |
| [`radar_test/spike_screens/test33_vivaldi_direct_on_limiter_31oct.png`](radar_test/spike_screens/test33_vivaldi_direct_on_limiter_31oct.png) | Spike: Vivaldi directly on limiter, -18.94 dBm |
| [`radar_test/spike_screens/test35_mixer_IF_radar_off_full_span_31oct.png`](radar_test/spike_screens/test35_mixer_IF_radar_off_full_span_31oct.png) | Spike: mixer IF, full span, radar off, LO -30.62 dBm |
| [`radar_test/spike_screens/test36_mixer_IF_1p1GHz_31oct.png`](radar_test/spike_screens/test36_mixer_IF_1p1GHz_31oct.png) | Spike: mixer IF near 1.1058 GHz, about -37.5 dBm |
| [`radar_test/spike_screens/test36_mixer_RF_feedthrough_31oct.png`](radar_test/spike_screens/test36_mixer_RF_feedthrough_31oct.png) | Spike: RF feedthrough at the IF port, about -39 dBm |
| [`radar_test/spike_screens/test36_mixer_LO_feedthrough_31oct.png`](radar_test/spike_screens/test36_mixer_LO_feedthrough_31oct.png) | Spike: LO feedthrough at the IF port, -30.19 dBm |
| [`radar_test/spike_screens/test36b_mixer_IF_3MHz_31oct.png`](radar_test/spike_screens/test36b_mixer_IF_3MHz_31oct.png) | Spike: mixer IF, -38.57 dBm at 1.105469 GHz |
| [`radar_test/spike_screens/test36b_mixer_9p4GHz_3MHz_31oct.png`](radar_test/spike_screens/test36b_mixer_9p4GHz_3MHz_31oct.png) | Spike: 9.4 GHz at the IF port, -19.82 dBm |
| [`radar_test/spike_screens/sds1104x_first_look_31oct.png`](radar_test/spike_screens/sds1104x_first_look_31oct.png) | SDS1104X-E: flat trace with the IF connected |
| [`radar_test/spike_screens/test38_mixer_IF_back_on_sm200b_31oct.png`](radar_test/spike_screens/test38_mixer_IF_back_on_sm200b_31oct.png) | Spike: IF back on the SM200B, about -37 dBm |
| [`radar_test/spike_screens/ssa3021x_IF_swept_100MHz_31oct_screen.png`](radar_test/spike_screens/ssa3021x_IF_swept_100MHz_31oct_screen.png) | SSA3021X: IF, swept 100 MHz, Max Hold |
| [`radar_test/spike_screens/ssa3021x_IF_zero_span_1p105GHz_31oct_screen.png`](radar_test/spike_screens/ssa3021x_IF_zero_span_1p105GHz_31oct_screen.png) | SSA3021X: IF, zero span at 1.105 GHz, Max Hold |
| [`radar_test/spike_screens/sds1104x_phase_detector_first_look_31oct.png`](radar_test/spike_screens/sds1104x_phase_detector_first_look_31oct.png) | SDS1104X-E: phase detector output, flat at the old settings |
| [`phase_detector_calibration/pluto_calibration_1nov_-36dBm_run2.png`](phase_detector_calibration/pluto_calibration_1nov_-36dBm_run2.png) | Phase detector output against Pluto frequency, 1.0 to 1.2 GHz, run 2 |
| [`phase_detector_calibration/pluto_calibration_1nov_-36dBm_800to1200.png`](phase_detector_calibration/pluto_calibration_1nov_-36dBm_800to1200.png) | Phase detector output against Pluto frequency, 800 to 1200 MHz |
| [`phase_detector_calibration/furuno_detector_1nov_time_freq.png`](phase_detector_calibration/furuno_detector_1nov_time_freq.png) | Detector output: time on the scope, frequency on the SSA3021X, PLL on |
| [`radar_test/spike_screens/test43_detector_output_1p1GHz_1nov.png`](radar_test/spike_screens/test43_detector_output_1p1GHz_1nov.png) | Spike: detector output near 1.1 GHz through 23 dB, -68.06 dBm |
| [`phase_detector_calibration/furuno_detector_1nov_iq.png`](phase_detector_calibration/furuno_detector_1nov_iq.png) | Detector output from I/Q, PLL on: time and frequency at centres 21 MHz and 1.105 GHz |
| [`phase_detector_calibration/p162x4_power_freq_map_1nov.png`](phase_detector_calibration/p162x4_power_freq_map_1nov.png) | Test 50, the same map with 4 x ZX60-P162LN+ at 4 V in place of 3 x P103. From 900 to about 1020 MHz the curves nearly overlap from -70 to -45 dBm. Tone off reads about 77 mV from the chain's own noise. Above about 1060 MHz weak levels show sharp dips, cause not known. Measured with a steady tone, not yet with the radar. The -85 to -45 dBm curves used the KUAIQU supply, and -40 to -30 dBm used the Agilent E3630A at 3.94 V. The top levels leave out points that need less than the Pluto's 31 dB attenuation floor |
| [`phase_detector_calibration/p162x4_power_freq_zoom_1nov.png`](phase_detector_calibration/p162x4_power_freq_zoom_1nov.png) | Test 50, the same curves from the 890 MHz minimum to 1200 MHz. Voltage rises with frequency from the minimum to about 1020 MHz, the range the PLL would map the radar onto |
| [`phase_detector_calibration/p162x4_stability_1nov.png`](phase_detector_calibration/p162x4_stability_1nov.png) | Test 51, repeatability of the same chain on the Agilent supply. Sweeps at -60 dBm agree with the first map from the KUAIQU supply to about 3 mV rms over the 5 MHz points they share. A held 1054 MHz tone stayed at 284.2 mV with 0.5 mV sd over 5 min, and tone off read 77.5 mV with 1.3 mV sd. A brief tone off rise to about 113 mV just after the supply swap had gone by 20:17, cause not known |
| [`phase_detector_calibration/pluto_power_freq_map_1nov.png`](phase_detector_calibration/pluto_power_freq_map_1nov.png) | Test 49, phase detector voltage against Pluto power and frequency, updated as each level finishes. Levels are from the table at the Pluto output; the SM200B stayed attached |
| [`phase_detector_calibration/pluto_map_runs_1nov.png`](phase_detector_calibration/pluto_map_runs_1nov.png) | Test 48, fine map at -36 dBm, voltage against level at five frequencies, and 1400 to 1700 MHz at -36 dBm. Near -36 dBm at 1054 MHz the voltage changes about 15 mV per dB, so a 1 dB power change can look like about 30 MHz |
| [`phase_detector_calibration/pluto_full_range_1nov.png`](phase_detector_calibration/pluto_full_range_1nov.png) | Test 47, detector voltage over the Pluto range, 50 to 2890 MHz, read on the scope with the SM200B also attached. The scope left USB at 2890 MHz, so 2900 to 6000 MHz was not measured. Level is not constant above about 1250 MHz or above 2090 MHz. The peak moved from about 1080 MHz in test 41 to about 1250 MHz, and 1105 MHz read 169 mV against 243.2 mV; level and the SM200B load both changed, and the cause was not tested. Run 2 stopped at 2850 MHz, again when the scope left USB, and agrees with run 1 within 4.2 mV (mean 2.3 mV higher from 300 to 2090 MHz). Above 2100 MHz the reading of about 4 mV matches the 3.8 mV tone off reading, so the drive there was too low to show the detector's response. Chosen so far: PLL 8.35 GHz, mapping 9.30 to 9.44 GHz onto 950 to 1090 MHz with the Furuno near 1054 MHz |
| [`phase_detector_calibration/pluto_leak_1nov.png`](phase_detector_calibration/pluto_leak_1nov.png) | Test 46, Pluto leak through the detector: spectra with the tone off and on, near DC and at 1.105 GHz |
| [`phase_detector_calibration/furuno_detector_1nov_iq_on_off.png`](phase_detector_calibration/furuno_detector_1nov_iq_on_off.png) | Detector output from I/Q, PLL ON and PLL OFF rows at each centre. With the PLL off, the middle and right panels are centred on the strongest sample, which is not a radar pulse |
| [`radar_test/plots/furuno_spike_maxhold_9370-9430MHz_rbw100kHz_vs_3MHz_11m_14dB_pads.png`](radar_test/plots/furuno_spike_maxhold_9370-9430MHz_rbw100kHz_vs_3MHz_11m_14dB_pads.png) | Spike max-hold spectra of the radar at 100 kHz and 3 MHz RBW, with markers |
| [`radar_test/plots/one_pulse.png`](radar_test/plots/one_pulse.png) | The strongest pulse: power, amplitude, I and Q, and instantaneous frequency |
| [`radar_test/plots/raw_iq_all.png`](radar_test/plots/raw_iq_all.png) | Every raw sample of the 60 ms capture as stored, unprocessed, with the wiring |
| [`radar_test/plots/pulse_wiggles.png`](radar_test/plots/pulse_wiggles.png) | Time signal of all 36 pulses of one beam pass, stacked by pulse number, with the wiring |
| [`radar_test/plots/pulse_spectrogram.png`](radar_test/plots/pulse_spectrogram.png) | Spectrogram inside one pulse |
| [`radar_test/plots/fft_pulse.png`](radar_test/plots/fft_pulse.png) | FFT of single pulses with -3, -10 and -20 dB bandwidth markers and the ideal rectangular-pulse spectrum |
| [`radar_test/plots/train_spectrogram.png`](radar_test/plots/train_spectrogram.png) | 60 ms of one beam pass with the time between each pair of pulses, and a waterfall of each pulse's spectrum |
| [`radar_test/plots/pri.png`](radar_test/plots/pri.png) | Histogram of the time between pulses and the first 150 intervals in order |
| [`radar_test/plots/timeline.png`](radar_test/plots/timeline.png) | Pulse peaks over 30 s and the autocorrelation that gives the rotation period |
| [`radar_test/plots/beam.png`](radar_test/plots/beam.png) | Received pulse peak against radar antenna angle, all rotations folded |
| [`radar_test/furuno_raw_iq_one_rotation_9nov_15m/furuno_one_rotation_power_mainbeam_pulse.png`](radar_test/furuno_raw_iq_one_rotation_9nov_15m/furuno_one_rotation_power_mainbeam_pulse.png) | One full turn of the Furuno, every raw sample: 1 ms peak power over the turn, every sample of the main-beam pass, and the strongest pulse's I and Q, with the wiring |
| [`radar_test/plots/pulse_stats.png`](radar_test/plots/pulse_stats.png) | Histograms of pulse width, rise time, fall time and carrier frequency |
| [`radar_test/plots/spectra_swept.png`](radar_test/plots/spectra_swept.png) | Max-hold swept spectra at several spans and resolution bandwidths |
| [`radar_test/scans/baseline_20261025_111406.png`](radar_test/scans/baseline_20261025_111406.png) | baseline 2026-10-25 11:14:06 |
| [`radar_test/scans/baseline_20261025_114356.png`](radar_test/scans/baseline_20261025_114356.png) | baseline 2026-10-25 11:43:56 |
| [`radar_test/scans/look_20261025_121450.png`](radar_test/scans/look_20261025_121450.png) | look 2026-10-25 12:14:50 |
| [`radar_test/scans/look_20261025_121842.png`](radar_test/scans/look_20261025_121842.png) | look 2026-10-25 12:18:42 |
| [`radar_test/scans/look_20261025_162930.png`](radar_test/scans/look_20261025_162930.png) | look 2026-10-25 16:29:30 |
| [`radar_test/pulses_20261025_125851/pulses.png`](radar_test/pulses_20261025_125851/pulses.png) | pulses |
| [`radar_test/pulses_20261025_130030/pulses.png`](radar_test/pulses_20261025_130030/pulses.png) | pulses |
| [`radar_test/pulses_20261025_130207_dec8/pulses.png`](radar_test/pulses_20261025_130207_dec8/pulses.png) | pulses |
| [`radar_test/pulses_20261025_130555_dec8/pulses.png`](radar_test/pulses_20261025_130555_dec8/pulses.png) | pulses |
| [`radar_test/pulses_20261025_163002_dec8/pulses.png`](radar_test/pulses_20261025_163002_dec8/pulses.png) | pulses |
| [`radar_test/pulses_20261025_163509_dec8/pulses.png`](radar_test/pulses_20261025_163509_dec8/pulses.png) | pulses |
| [`radar_test/pulses_20261025_164250_dec8/pulses.png`](radar_test/pulses_20261025_164250_dec8/pulses.png) | pulses |
| [`radar_test/pulses_20261025_164400_dec8/pulses.png`](radar_test/pulses_20261025_164400_dec8/pulses.png) | pulses |
| [`radar_test/spike_screens/sds1104x_detector_tone_off_1us_1nov.png`](radar_test/spike_screens/sds1104x_detector_tone_off_1us_1nov.png) | sds1104x detector tone off 1us 1nov |
| [`radar_test/spike_screens/ssa3021x_IF_swept_100MHz_31oct.png`](radar_test/spike_screens/ssa3021x_IF_swept_100MHz_31oct.png) | ssa3021x IF swept 100MHz 31oct |
| [`radar_test/spike_screens/ssa3021x_IF_zero_span_1p105GHz_31oct.png`](radar_test/spike_screens/ssa3021x_IF_zero_span_1p105GHz_31oct.png) | ssa3021x IF zero span 1p105GHz 31oct |
| [`radar_test/spike_screens/step1_no_limiter_foam_off_29dB_pads_11m_rbw3MHz.jpg`](radar_test/spike_screens/step1_no_limiter_foam_off_29dB_pads_11m_rbw3MHz.jpg) | step1 no limiter foam off 29dB pads 11m rbw3MHz |
| [`radar_test/spike_screens/test25b_leak_50ohm_load_29dB_pads_11p5m_whiteboard_out_rbw3MHz.jpg`](radar_test/spike_screens/test25b_leak_50ohm_load_29dB_pads_11p5m_whiteboard_out_rbw3MHz.jpg) | test25b leak 50ohm load 29dB pads 11p5m whiteboard out rbw3MHz |
| [`radar_test/spike_screens/test27_vivaldi_limiter_20dB_LNA_19dB_11p5m_ref+10_rbw3MHz.jpg`](radar_test/spike_screens/test27_vivaldi_limiter_20dB_LNA_19dB_11p5m_ref+10_rbw3MHz.jpg) | test27 vivaldi limiter 20dB LNA 19dB 11p5m ref+10 rbw3MHz |
| [`radar_test/spike_screens/test27_vivaldi_limiter_20dB_LNA_19dB_11p5m_ref-20_CLIPPED.jpg`](radar_test/spike_screens/test27_vivaldi_limiter_20dB_LNA_19dB_11p5m_ref-20_CLIPPED.jpg) | test27 vivaldi limiter 20dB LNA 19dB 11p5m ref-20 CLIPPED |
| [`radar_test/spike_screens/test28_vivaldi_limiter_20dB_LNA_OFF_19dB_11p5m_ref+10_rbw3MHz.jpg`](radar_test/spike_screens/test28_vivaldi_limiter_20dB_LNA_OFF_19dB_11p5m_ref+10_rbw3MHz.jpg) | test28 vivaldi limiter 20dB LNA OFF 19dB 11p5m ref+10 rbw3MHz |
| [`radar_test/spike_screens/test29_vivaldi_limiter_20dB_LNA_19dB_31oct.png`](radar_test/spike_screens/test29_vivaldi_limiter_20dB_LNA_19dB_31oct.png) | test29 vivaldi limiter 20dB LNA 19dB 31oct |
| [`radar_test/spike_screens/test30_limiter_20dB_LNA_on_29dB_31oct.png`](radar_test/spike_screens/test30_limiter_20dB_LNA_on_29dB_31oct.png) | test30 limiter 20dB LNA on 29dB 31oct |
| [`radar_test/spike_screens/test30b_limiter_20dB_LNA_on_29dB_ref-20_31oct.png`](radar_test/spike_screens/test30b_limiter_20dB_LNA_on_29dB_ref-20_31oct.png) | test30b limiter 20dB LNA on 29dB ref-20 31oct |
| [`radar_test/spike_screens/test31_limiter_20dB_LNA_on_29dB_100kHz_31oct.png`](radar_test/spike_screens/test31_limiter_20dB_LNA_on_29dB_100kHz_31oct.png) | test31 limiter 20dB LNA on 29dB 100kHz 31oct |
| [`radar_test/spike_screens/test32_load_on_limiter_100kHz_31oct.png`](radar_test/spike_screens/test32_load_on_limiter_100kHz_31oct.png) | test32 load on limiter 100kHz 31oct |
| [`radar_test/spike_screens/test32_load_on_limiter_3MHz_31oct.png`](radar_test/spike_screens/test32_load_on_limiter_3MHz_31oct.png) | test32 load on limiter 3MHz 31oct |
| [`radar_test/spike_screens/test33_vivaldi_direct_on_limiter_31oct.png`](radar_test/spike_screens/test33_vivaldi_direct_on_limiter_31oct.png) | test33 vivaldi direct on limiter 31oct |
| [`radar_test/spike_screens/test35_mixer_IF_radar_off_full_span_31oct.png`](radar_test/spike_screens/test35_mixer_IF_radar_off_full_span_31oct.png) | test35 mixer IF radar off full span 31oct |
| [`radar_test/spike_screens/test36_mixer_IF_1p1GHz_31oct.png`](radar_test/spike_screens/test36_mixer_IF_1p1GHz_31oct.png) | test36 mixer IF 1p1GHz 31oct |
| [`radar_test/spike_screens/test36_mixer_LO_feedthrough_31oct.png`](radar_test/spike_screens/test36_mixer_LO_feedthrough_31oct.png) | test36 mixer LO feedthrough 31oct |
| [`radar_test/spike_screens/test36_mixer_RF_feedthrough_31oct.png`](radar_test/spike_screens/test36_mixer_RF_feedthrough_31oct.png) | test36 mixer RF feedthrough 31oct |
| [`radar_test/spike_screens/test36b_mixer_9p4GHz_3MHz_31oct.png`](radar_test/spike_screens/test36b_mixer_9p4GHz_3MHz_31oct.png) | test36b mixer 9p4GHz 3MHz 31oct |
| [`radar_test/spike_screens/test36b_mixer_IF_3MHz_31oct.png`](radar_test/spike_screens/test36b_mixer_IF_3MHz_31oct.png) | test36b mixer IF 3MHz 31oct |
| [`radar_test/spike_screens/test38_mixer_IF_back_on_sm200b_31oct.png`](radar_test/spike_screens/test38_mixer_IF_back_on_sm200b_31oct.png) | test38 mixer IF back on sm200b 31oct |
| [`radar_test/spike_screens/test43_detector_output_1p1GHz_1nov.png`](radar_test/spike_screens/test43_detector_output_1p1GHz_1nov.png) | test43 detector output 1p1GHz 1nov |

### Racon (159)

| Plot | What it shows |
|---|---|
| [`radar_test/racon/plots/racon_fig0_freq_offset.png`](radar_test/racon/plots/racon_fig0_freq_offset.png) | racon fig0 freq offset |
| [`radar_test/racon/plots/racon_fig3_frequency.png`](radar_test/racon/plots/racon_fig3_frequency.png) | racon fig3 frequency |
| [`radar_test/racon/plots/racon_fig6_iq_time.png`](radar_test/racon/plots/racon_fig6_iq_time.png) | racon fig6 iq time |
| [`radar_test/racon/plots/stats_20261109_215716_stack_freq.png`](radar_test/racon/plots/stats_20261109_215716_stack_freq.png) | stats 2026-11-09 21:57:16 stack freq |
| [`radar_test/racon/plots/stats_20261109_215716_freq.png`](radar_test/racon/plots/stats_20261109_215716_freq.png) | stats 2026-11-09 21:57:16 freq |
| [`radar_test/racon/plots/stats_20261109_215716_bursts.png`](radar_test/racon/plots/stats_20261109_215716_bursts.png) | stats 2026-11-09 21:57:16 bursts |
| [`radar_test/racon/plots/racon_all_tracking.png`](radar_test/racon/plots/racon_all_tracking.png) | racon all tracking |
| [`radar_test/racon/plots/racon_fig1_durations.png`](radar_test/racon/plots/racon_fig1_durations.png) | racon fig1 durations |
| [`radar_test/racon/plots/stats_20261109_215716_stack_envelope.png`](radar_test/racon/plots/stats_20261109_215716_stack_envelope.png) | stats 2026-11-09 21:57:16 stack envelope |
| [`radar_test/racon/plots/stats_20261109_214452_stack_envelope.png`](radar_test/racon/plots/stats_20261109_214452_stack_envelope.png) | stats 2026-11-09 21:44:52 stack envelope |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_stack_envelope.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_stack_envelope.png) | stats seg horn racon 250M stack envelope |
| [`radar_test/racon/plots/stats_20261109_215716_morse_timing_long.png`](radar_test/racon/plots/stats_20261109_215716_morse_timing_long.png) | stats 2026-11-09 21:57:16 morse timing long |
| [`radar_test/racon/plots/stats_20261109_215716_morse_timing_short.png`](radar_test/racon/plots/stats_20261109_215716_morse_timing_short.png) | stats 2026-11-09 21:57:16 morse timing short |
| [`radar_test/racon/plots/stats_20261109_214452_morse_timing_long.png`](radar_test/racon/plots/stats_20261109_214452_morse_timing_long.png) | stats 2026-11-09 21:44:52 morse timing long |
| [`radar_test/racon/plots/stats_20261109_215716_vs_time.png`](radar_test/racon/plots/stats_20261109_215716_vs_time.png) | stats 2026-11-09 21:57:16 vs time |
| [`radar_test/racon/plots/stats_20261109_215716_table.png`](radar_test/racon/plots/stats_20261109_215716_table.png) | stats 2026-11-09 21:57:16 table |
| [`radar_test/racon/plots/racon_fig5_short_block.png`](radar_test/racon/plots/racon_fig5_short_block.png) | racon fig5 short block |
| [`radar_test/racon/plots/racon_fig2_edges.png`](radar_test/racon/plots/racon_fig2_edges.png) | racon fig2 edges |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_edges.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_edges.png) | stats seg horn racon 250M edges |
| [`radar_test/racon/plots/stats_20261109_215716_edges.png`](radar_test/racon/plots/stats_20261109_215716_edges.png) | stats 2026-11-09 21:57:16 edges |
| [`radar_test/racon/plots/racon_fig4_levels.png`](radar_test/racon/plots/racon_fig4_levels.png) | racon fig4 levels |
| [`radar_test/racon/plots/racon_all_compare.png`](radar_test/racon/plots/racon_all_compare.png) | racon all compare |
| [`radar_test/racon/plots/racon_all_hist.png`](radar_test/racon/plots/racon_all_hist.png) | racon all hist |
| [`radar_test/racon/plots/stats_20261109_215716_stack_radar.png`](radar_test/racon/plots/stats_20261109_215716_stack_radar.png) | stats 2026-11-09 21:57:16 stack radar |
| [`radar_test/racon/plots/radar_all_9nov.png`](radar_test/racon/plots/radar_all_9nov.png) | radar all 9nov |
| [`radar_test/racon/plots/sweeps_9to10.png`](radar_test/racon/plots/sweeps_9to10.png) | sweeps 9to10 |
| [`radar_test/racon/plots/sweeps_harm2.png`](radar_test/racon/plots/sweeps_harm2.png) | sweeps harm2 |
| [`radar_test/racon/plots/sweeps_wide.png`](radar_test/racon/plots/sweeps_wide.png) | sweeps wide |
| [`radar_test/racon/plots/stats_20261109_211913_stack_radar.png`](radar_test/racon/plots/stats_20261109_211913_stack_radar.png) | stats 2026-11-09 21:19:13 stack radar |
| [`radar_test/racon/plots/stats_20261109_212012_stack_radar.png`](radar_test/racon/plots/stats_20261109_212012_stack_radar.png) | stats 2026-11-09 21:20:12 stack radar |
| [`radar_test/racon/plots/stats_20261109_212124_stack_radar.png`](radar_test/racon/plots/stats_20261109_212124_stack_radar.png) | stats 2026-11-09 21:21:24 stack radar |
| [`radar_test/racon/plots/stats_20261109_213227_stack_radar.png`](radar_test/racon/plots/stats_20261109_213227_stack_radar.png) | stats 2026-11-09 21:32:27 stack radar |
| [`radar_test/racon/plots/stats_20261109_213542_stack_envelope.png`](radar_test/racon/plots/stats_20261109_213542_stack_envelope.png) | stats 2026-11-09 21:35:42 stack envelope |
| [`radar_test/racon/plots/stats_20261109_213542_stack_freq.png`](radar_test/racon/plots/stats_20261109_213542_stack_freq.png) | stats 2026-11-09 21:35:42 stack freq |
| [`radar_test/racon/plots/stats_20261109_213542_freq.png`](radar_test/racon/plots/stats_20261109_213542_freq.png) | stats 2026-11-09 21:35:42 freq |
| [`radar_test/racon/plots/stats_20261109_213542_bursts.png`](radar_test/racon/plots/stats_20261109_213542_bursts.png) | stats 2026-11-09 21:35:42 bursts |
| [`radar_test/racon/plots/stats_20261109_213542_morse_timing_long.png`](radar_test/racon/plots/stats_20261109_213542_morse_timing_long.png) | stats 2026-11-09 21:35:42 morse timing long |
| [`radar_test/racon/plots/stats_20261109_213542_morse_timing_short.png`](radar_test/racon/plots/stats_20261109_213542_morse_timing_short.png) | stats 2026-11-09 21:35:42 morse timing short |
| [`radar_test/racon/plots/stats_20261109_213542_vs_time.png`](radar_test/racon/plots/stats_20261109_213542_vs_time.png) | stats 2026-11-09 21:35:42 vs time |
| [`radar_test/racon/plots/stats_20261109_213542_edges.png`](radar_test/racon/plots/stats_20261109_213542_edges.png) | stats 2026-11-09 21:35:42 edges |
| [`radar_test/racon/plots/stats_20261109_213542_table.png`](radar_test/racon/plots/stats_20261109_213542_table.png) | stats 2026-11-09 21:35:42 table |
| [`radar_test/racon/plots/stats_20261109_213542_stack_radar.png`](radar_test/racon/plots/stats_20261109_213542_stack_radar.png) | stats 2026-11-09 21:35:42 stack radar |
| [`radar_test/racon/plots/stats_20261109_213625_stack_envelope.png`](radar_test/racon/plots/stats_20261109_213625_stack_envelope.png) | stats 2026-11-09 21:36:25 stack envelope |
| [`radar_test/racon/plots/stats_20261109_213625_stack_freq.png`](radar_test/racon/plots/stats_20261109_213625_stack_freq.png) | stats 2026-11-09 21:36:25 stack freq |
| [`radar_test/racon/plots/stats_20261109_213625_freq.png`](radar_test/racon/plots/stats_20261109_213625_freq.png) | stats 2026-11-09 21:36:25 freq |
| [`radar_test/racon/plots/stats_20261109_213625_bursts.png`](radar_test/racon/plots/stats_20261109_213625_bursts.png) | stats 2026-11-09 21:36:25 bursts |
| [`radar_test/racon/plots/stats_20261109_213625_morse_timing_long.png`](radar_test/racon/plots/stats_20261109_213625_morse_timing_long.png) | stats 2026-11-09 21:36:25 morse timing long |
| [`radar_test/racon/plots/stats_20261109_213625_morse_timing_short.png`](radar_test/racon/plots/stats_20261109_213625_morse_timing_short.png) | stats 2026-11-09 21:36:25 morse timing short |
| [`radar_test/racon/plots/stats_20261109_213625_vs_time.png`](radar_test/racon/plots/stats_20261109_213625_vs_time.png) | stats 2026-11-09 21:36:25 vs time |
| [`radar_test/racon/plots/stats_20261109_213625_edges.png`](radar_test/racon/plots/stats_20261109_213625_edges.png) | stats 2026-11-09 21:36:25 edges |
| [`radar_test/racon/plots/stats_20261109_213625_table.png`](radar_test/racon/plots/stats_20261109_213625_table.png) | stats 2026-11-09 21:36:25 table |
| [`radar_test/racon/plots/stats_20261109_213625_stack_radar.png`](radar_test/racon/plots/stats_20261109_213625_stack_radar.png) | stats 2026-11-09 21:36:25 stack radar |
| [`radar_test/racon/plots/stats_20261109_213716_stack_envelope.png`](radar_test/racon/plots/stats_20261109_213716_stack_envelope.png) | stats 2026-11-09 21:37:16 stack envelope |
| [`radar_test/racon/plots/stats_20261109_213716_stack_freq.png`](radar_test/racon/plots/stats_20261109_213716_stack_freq.png) | stats 2026-11-09 21:37:16 stack freq |
| [`radar_test/racon/plots/stats_20261109_213716_freq.png`](radar_test/racon/plots/stats_20261109_213716_freq.png) | stats 2026-11-09 21:37:16 freq |
| [`radar_test/racon/plots/stats_20261109_213716_bursts.png`](radar_test/racon/plots/stats_20261109_213716_bursts.png) | stats 2026-11-09 21:37:16 bursts |
| [`radar_test/racon/plots/stats_20261109_213716_morse_timing_long.png`](radar_test/racon/plots/stats_20261109_213716_morse_timing_long.png) | stats 2026-11-09 21:37:16 morse timing long |
| [`radar_test/racon/plots/stats_20261109_213716_morse_timing_short.png`](radar_test/racon/plots/stats_20261109_213716_morse_timing_short.png) | stats 2026-11-09 21:37:16 morse timing short |
| [`radar_test/racon/plots/stats_20261109_213716_vs_time.png`](radar_test/racon/plots/stats_20261109_213716_vs_time.png) | stats 2026-11-09 21:37:16 vs time |
| [`radar_test/racon/plots/stats_20261109_213716_edges.png`](radar_test/racon/plots/stats_20261109_213716_edges.png) | stats 2026-11-09 21:37:16 edges |
| [`radar_test/racon/plots/stats_20261109_213716_table.png`](radar_test/racon/plots/stats_20261109_213716_table.png) | stats 2026-11-09 21:37:16 table |
| [`radar_test/racon/plots/stats_20261109_213716_stack_radar.png`](radar_test/racon/plots/stats_20261109_213716_stack_radar.png) | stats 2026-11-09 21:37:16 stack radar |
| [`radar_test/racon/plots/stats_20261109_214452_stack_freq.png`](radar_test/racon/plots/stats_20261109_214452_stack_freq.png) | stats 2026-11-09 21:44:52 stack freq |
| [`radar_test/racon/plots/stats_20261109_214452_freq.png`](radar_test/racon/plots/stats_20261109_214452_freq.png) | stats 2026-11-09 21:44:52 freq |
| [`radar_test/racon/plots/stats_20261109_214452_bursts.png`](radar_test/racon/plots/stats_20261109_214452_bursts.png) | stats 2026-11-09 21:44:52 bursts |
| [`radar_test/racon/plots/stats_20261109_214452_morse_timing_short.png`](radar_test/racon/plots/stats_20261109_214452_morse_timing_short.png) | stats 2026-11-09 21:44:52 morse timing short |
| [`radar_test/racon/plots/stats_20261109_214452_vs_time.png`](radar_test/racon/plots/stats_20261109_214452_vs_time.png) | stats 2026-11-09 21:44:52 vs time |
| [`radar_test/racon/plots/stats_20261109_214452_edges.png`](radar_test/racon/plots/stats_20261109_214452_edges.png) | stats 2026-11-09 21:44:52 edges |
| [`radar_test/racon/plots/stats_20261109_214452_table.png`](radar_test/racon/plots/stats_20261109_214452_table.png) | stats 2026-11-09 21:44:52 table |
| [`radar_test/racon/plots/stats_20261109_214452_stack_radar.png`](radar_test/racon/plots/stats_20261109_214452_stack_radar.png) | stats 2026-11-09 21:44:52 stack radar |
| [`radar_test/racon/plots/stats_20261109_215120_stack_radar.png`](radar_test/racon/plots/stats_20261109_215120_stack_radar.png) | stats 2026-11-09 21:51:20 stack radar |
| [`radar_test/racon/plots/stats_20261109_215332_stack_radar.png`](radar_test/racon/plots/stats_20261109_215332_stack_radar.png) | stats 2026-11-09 21:53:32 stack radar |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_stack_freq.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_stack_freq.png) | stats seg horn racon 250M stack freq |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_freq.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_freq.png) | stats seg horn racon 250M freq |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_bursts.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_bursts.png) | stats seg horn racon 250M bursts |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_morse_timing_long.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_morse_timing_long.png) | stats seg horn racon 250M morse timing long |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_morse_timing_short.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_morse_timing_short.png) | stats seg horn racon 250M morse timing short |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_vs_time.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_vs_time.png) | stats seg horn racon 250M vs time |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_table.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_table.png) | stats seg horn racon 250M table |
| [`radar_test/racon/plots/stats_seg_horn_racon_250M_stack_radar.png`](radar_test/racon/plots/stats_seg_horn_racon_250M_stack_radar.png) | stats seg horn racon 250M stack radar |
| [`radar_test/racon/plots/raw_20261109_211913_chain.png`](radar_test/racon/plots/raw_20261109_211913_chain.png) | raw 2026-11-09 21:19:13 chain |
| [`radar_test/racon/plots/raw_20261109_211913_loudness.png`](radar_test/racon/plots/raw_20261109_211913_loudness.png) | raw 2026-11-09 21:19:13 loudness |
| [`radar_test/racon/plots/raw_20261109_211913_replies.png`](radar_test/racon/plots/raw_20261109_211913_replies.png) | raw 2026-11-09 21:19:13 replies |
| [`radar_test/racon/plots/raw_20261109_211913_stats.png`](radar_test/racon/plots/raw_20261109_211913_stats.png) | raw 2026-11-09 21:19:13 stats |
| [`radar_test/racon/plots/raw_20261109_211913_timeline.png`](radar_test/racon/plots/raw_20261109_211913_timeline.png) | raw 2026-11-09 21:19:13 timeline |
| [`radar_test/racon/plots/raw_20261109_212012_chain.png`](radar_test/racon/plots/raw_20261109_212012_chain.png) | raw 2026-11-09 21:20:12 chain |
| [`radar_test/racon/plots/raw_20261109_212012_loudness.png`](radar_test/racon/plots/raw_20261109_212012_loudness.png) | raw 2026-11-09 21:20:12 loudness |
| [`radar_test/racon/plots/raw_20261109_212012_replies.png`](radar_test/racon/plots/raw_20261109_212012_replies.png) | raw 2026-11-09 21:20:12 replies |
| [`radar_test/racon/plots/raw_20261109_212012_stats.png`](radar_test/racon/plots/raw_20261109_212012_stats.png) | raw 2026-11-09 21:20:12 stats |
| [`radar_test/racon/plots/raw_20261109_212012_timeline.png`](radar_test/racon/plots/raw_20261109_212012_timeline.png) | raw 2026-11-09 21:20:12 timeline |
| [`radar_test/racon/plots/raw_20261109_212124_chain.png`](radar_test/racon/plots/raw_20261109_212124_chain.png) | raw 2026-11-09 21:21:24 chain |
| [`radar_test/racon/plots/raw_20261109_212124_loudness.png`](radar_test/racon/plots/raw_20261109_212124_loudness.png) | raw 2026-11-09 21:21:24 loudness |
| [`radar_test/racon/plots/raw_20261109_212124_replies.png`](radar_test/racon/plots/raw_20261109_212124_replies.png) | raw 2026-11-09 21:21:24 replies |
| [`radar_test/racon/plots/raw_20261109_212124_stats.png`](radar_test/racon/plots/raw_20261109_212124_stats.png) | raw 2026-11-09 21:21:24 stats |
| [`radar_test/racon/plots/raw_20261109_212124_timeline.png`](radar_test/racon/plots/raw_20261109_212124_timeline.png) | raw 2026-11-09 21:21:24 timeline |
| [`radar_test/racon/plots/raw_20261109_213227_after_pulse.png`](radar_test/racon/plots/raw_20261109_213227_after_pulse.png) | raw 2026-11-09 21:32:27 after pulse |
| [`radar_test/racon/plots/raw_20261109_213227_chain.png`](radar_test/racon/plots/raw_20261109_213227_chain.png) | raw 2026-11-09 21:32:27 chain |
| [`radar_test/racon/plots/raw_20261109_213227_loudness.png`](radar_test/racon/plots/raw_20261109_213227_loudness.png) | raw 2026-11-09 21:32:27 loudness |
| [`radar_test/racon/plots/raw_20261109_213227_replies.png`](radar_test/racon/plots/raw_20261109_213227_replies.png) | raw 2026-11-09 21:32:27 replies |
| [`radar_test/racon/plots/raw_20261109_213227_stats.png`](radar_test/racon/plots/raw_20261109_213227_stats.png) | raw 2026-11-09 21:32:27 stats |
| [`radar_test/racon/plots/raw_20261109_213227_timeline.png`](radar_test/racon/plots/raw_20261109_213227_timeline.png) | raw 2026-11-09 21:32:27 timeline |
| [`radar_test/racon/plots/raw_20261109_213542_chain.png`](radar_test/racon/plots/raw_20261109_213542_chain.png) | raw 2026-11-09 21:35:42 chain |
| [`radar_test/racon/plots/raw_20261109_213542_loudness.png`](radar_test/racon/plots/raw_20261109_213542_loudness.png) | raw 2026-11-09 21:35:42 loudness |
| [`radar_test/racon/plots/raw_20261109_213542_parts.png`](radar_test/racon/plots/raw_20261109_213542_parts.png) | raw 2026-11-09 21:35:42 parts |
| [`radar_test/racon/plots/raw_20261109_213542_replies.png`](radar_test/racon/plots/raw_20261109_213542_replies.png) | raw 2026-11-09 21:35:42 replies |
| [`radar_test/racon/plots/raw_20261109_213542_stats.png`](radar_test/racon/plots/raw_20261109_213542_stats.png) | raw 2026-11-09 21:35:42 stats |
| [`radar_test/racon/plots/raw_20261109_213542_timeline.png`](radar_test/racon/plots/raw_20261109_213542_timeline.png) | raw 2026-11-09 21:35:42 timeline |
| [`radar_test/racon/plots/raw_20261109_213625_chain.png`](radar_test/racon/plots/raw_20261109_213625_chain.png) | raw 2026-11-09 21:36:25 chain |
| [`radar_test/racon/plots/raw_20261109_213625_loudness.png`](radar_test/racon/plots/raw_20261109_213625_loudness.png) | raw 2026-11-09 21:36:25 loudness |
| [`radar_test/racon/plots/raw_20261109_213625_parts.png`](radar_test/racon/plots/raw_20261109_213625_parts.png) | raw 2026-11-09 21:36:25 parts |
| [`radar_test/racon/plots/raw_20261109_213625_replies.png`](radar_test/racon/plots/raw_20261109_213625_replies.png) | raw 2026-11-09 21:36:25 replies |
| [`radar_test/racon/plots/raw_20261109_213625_stats.png`](radar_test/racon/plots/raw_20261109_213625_stats.png) | raw 2026-11-09 21:36:25 stats |
| [`radar_test/racon/plots/raw_20261109_213625_timeline.png`](radar_test/racon/plots/raw_20261109_213625_timeline.png) | raw 2026-11-09 21:36:25 timeline |
| [`radar_test/racon/plots/raw_20261109_213716_chain.png`](radar_test/racon/plots/raw_20261109_213716_chain.png) | raw 2026-11-09 21:37:16 chain |
| [`radar_test/racon/plots/raw_20261109_213716_loudness.png`](radar_test/racon/plots/raw_20261109_213716_loudness.png) | raw 2026-11-09 21:37:16 loudness |
| [`radar_test/racon/plots/raw_20261109_213716_parts.png`](radar_test/racon/plots/raw_20261109_213716_parts.png) | raw 2026-11-09 21:37:16 parts |
| [`radar_test/racon/plots/raw_20261109_213716_replies.png`](radar_test/racon/plots/raw_20261109_213716_replies.png) | raw 2026-11-09 21:37:16 replies |
| [`radar_test/racon/plots/raw_20261109_213716_stats.png`](radar_test/racon/plots/raw_20261109_213716_stats.png) | raw 2026-11-09 21:37:16 stats |
| [`radar_test/racon/plots/raw_20261109_213716_timeline.png`](radar_test/racon/plots/raw_20261109_213716_timeline.png) | raw 2026-11-09 21:37:16 timeline |
| [`radar_test/racon/plots/raw_20261109_214452_chain.png`](radar_test/racon/plots/raw_20261109_214452_chain.png) | raw 2026-11-09 21:44:52 chain |
| [`radar_test/racon/plots/raw_20261109_214452_loudness.png`](radar_test/racon/plots/raw_20261109_214452_loudness.png) | raw 2026-11-09 21:44:52 loudness |
| [`radar_test/racon/plots/raw_20261109_214452_parts.png`](radar_test/racon/plots/raw_20261109_214452_parts.png) | raw 2026-11-09 21:44:52 parts |
| [`radar_test/racon/plots/raw_20261109_214452_replies.png`](radar_test/racon/plots/raw_20261109_214452_replies.png) | raw 2026-11-09 21:44:52 replies |
| [`radar_test/racon/plots/raw_20261109_214452_stats.png`](radar_test/racon/plots/raw_20261109_214452_stats.png) | raw 2026-11-09 21:44:52 stats |
| [`radar_test/racon/plots/raw_20261109_214452_timeline.png`](radar_test/racon/plots/raw_20261109_214452_timeline.png) | raw 2026-11-09 21:44:52 timeline |
| [`radar_test/racon/plots/raw_20261109_215120_chain.png`](radar_test/racon/plots/raw_20261109_215120_chain.png) | raw 2026-11-09 21:51:20 chain |
| [`radar_test/racon/plots/raw_20261109_215120_loudness.png`](radar_test/racon/plots/raw_20261109_215120_loudness.png) | raw 2026-11-09 21:51:20 loudness |
| [`radar_test/racon/plots/raw_20261109_215120_replies.png`](radar_test/racon/plots/raw_20261109_215120_replies.png) | raw 2026-11-09 21:51:20 replies |
| [`radar_test/racon/plots/raw_20261109_215120_stats.png`](radar_test/racon/plots/raw_20261109_215120_stats.png) | raw 2026-11-09 21:51:20 stats |
| [`radar_test/racon/plots/raw_20261109_215120_timeline.png`](radar_test/racon/plots/raw_20261109_215120_timeline.png) | raw 2026-11-09 21:51:20 timeline |
| [`radar_test/racon/plots/raw_20261109_215332_chain.png`](radar_test/racon/plots/raw_20261109_215332_chain.png) | raw 2026-11-09 21:53:32 chain |
| [`radar_test/racon/plots/raw_20261109_215332_loudness.png`](radar_test/racon/plots/raw_20261109_215332_loudness.png) | raw 2026-11-09 21:53:32 loudness |
| [`radar_test/racon/plots/raw_20261109_215332_replies.png`](radar_test/racon/plots/raw_20261109_215332_replies.png) | raw 2026-11-09 21:53:32 replies |
| [`radar_test/racon/plots/raw_20261109_215332_stats.png`](radar_test/racon/plots/raw_20261109_215332_stats.png) | raw 2026-11-09 21:53:32 stats |
| [`radar_test/racon/plots/raw_20261109_215332_timeline.png`](radar_test/racon/plots/raw_20261109_215332_timeline.png) | raw 2026-11-09 21:53:32 timeline |
| [`radar_test/racon/plots/raw_20261109_215716_chain.png`](radar_test/racon/plots/raw_20261109_215716_chain.png) | raw 2026-11-09 21:57:16 chain |
| [`radar_test/racon/plots/raw_20261109_215716_loudness.png`](radar_test/racon/plots/raw_20261109_215716_loudness.png) | raw 2026-11-09 21:57:16 loudness |
| [`radar_test/racon/plots/raw_20261109_215716_parts.png`](radar_test/racon/plots/raw_20261109_215716_parts.png) | raw 2026-11-09 21:57:16 parts |
| [`radar_test/racon/plots/raw_20261109_215716_replies.png`](radar_test/racon/plots/raw_20261109_215716_replies.png) | raw 2026-11-09 21:57:16 replies |
| [`radar_test/racon/plots/raw_20261109_215716_stats.png`](radar_test/racon/plots/raw_20261109_215716_stats.png) | raw 2026-11-09 21:57:16 stats |
| [`radar_test/racon/plots/raw_20261109_215716_timeline.png`](radar_test/racon/plots/raw_20261109_215716_timeline.png) | raw 2026-11-09 21:57:16 timeline |
| [`radar_test/racon/plots/seg_radar_20261109_190354_chain.png`](radar_test/racon/plots/seg_radar_20261109_190354_chain.png) | seg radar 2026-11-09 19:03:54 chain |
| [`radar_test/racon/plots/seg_radar_20261109_190354_loudness.png`](radar_test/racon/plots/seg_radar_20261109_190354_loudness.png) | seg radar 2026-11-09 19:03:54 loudness |
| [`radar_test/racon/plots/seg_radar_20261109_190354_parts.png`](radar_test/racon/plots/seg_radar_20261109_190354_parts.png) | seg radar 2026-11-09 19:03:54 parts |
| [`radar_test/racon/plots/seg_radar_20261109_190354_replies.png`](radar_test/racon/plots/seg_radar_20261109_190354_replies.png) | seg radar 2026-11-09 19:03:54 replies |
| [`radar_test/racon/plots/seg_radar_20261109_190354_stats.png`](radar_test/racon/plots/seg_radar_20261109_190354_stats.png) | seg radar 2026-11-09 19:03:54 stats |
| [`radar_test/racon/plots/stream_radar_20261109_190354_chain.png`](radar_test/racon/plots/stream_radar_20261109_190354_chain.png) | stream radar 2026-11-09 19:03:54 chain |
| [`radar_test/racon/plots/stream_radar_20261109_190354_loudness.png`](radar_test/racon/plots/stream_radar_20261109_190354_loudness.png) | stream radar 2026-11-09 19:03:54 loudness |
| [`radar_test/racon/plots/stream_radar_20261109_190354_parts.png`](radar_test/racon/plots/stream_radar_20261109_190354_parts.png) | stream radar 2026-11-09 19:03:54 parts |
| [`radar_test/racon/plots/stream_radar_20261109_190354_replies.png`](radar_test/racon/plots/stream_radar_20261109_190354_replies.png) | stream radar 2026-11-09 19:03:54 replies |
| [`radar_test/racon/plots/stream_radar_20261109_190354_stats.png`](radar_test/racon/plots/stream_radar_20261109_190354_stats.png) | stream radar 2026-11-09 19:03:54 stats |
| [`radar_test/racon/plots/stream_radar_20261109_190354_timeline.png`](radar_test/racon/plots/stream_radar_20261109_190354_timeline.png) | stream radar 2026-11-09 19:03:54 timeline |
| [`radar_test/racon/plots/survey_racon_sweep_20261109_212341_survey.png`](radar_test/racon/plots/survey_racon_sweep_20261109_212341_survey.png) | survey racon sweep 2026-11-09 21:23:41 survey |
| [`radar_test/racon/plots/survey_radar_20261109_190354_survey.png`](radar_test/racon/plots/survey_radar_20261109_190354_survey.png) | survey radar 2026-11-09 19:03:54 survey |
| [`radar_test/racon/plots/synthetic_seg_chain.png`](radar_test/racon/plots/synthetic_seg_chain.png) | synthetic seg chain |
| [`radar_test/racon/plots/synthetic_seg_loudness.png`](radar_test/racon/plots/synthetic_seg_loudness.png) | synthetic seg loudness |
| [`radar_test/racon/plots/synthetic_seg_parts.png`](radar_test/racon/plots/synthetic_seg_parts.png) | synthetic seg parts |
| [`radar_test/racon/plots/synthetic_seg_replies.png`](radar_test/racon/plots/synthetic_seg_replies.png) | synthetic seg replies |
| [`radar_test/racon/plots/synthetic_seg_stats.png`](radar_test/racon/plots/synthetic_seg_stats.png) | synthetic seg stats |

### VNA (42)

| Plot | What it shows |
|---|---|
| [`radar_test/vna/limiter_abs_S11.jpg`](radar_test/vna/limiter_abs_S11.jpg) | limiter abs S11 |
| [`radar_test/vna/limiter_abs_S12.jpg`](radar_test/vna/limiter_abs_S12.jpg) | limiter abs S12 |
| [`radar_test/vna/limiter_abs_S21.jpg`](radar_test/vna/limiter_abs_S21.jpg) | limiter abs S21 |
| [`radar_test/vna/limiter_abs_S22.jpg`](radar_test/vna/limiter_abs_S22.jpg) | limiter abs S22 |
| [`radar_test/vna/limiter_delta_S11.jpg`](radar_test/vna/limiter_delta_S11.jpg) | limiter delta S11 |
| [`radar_test/vna/limiter_delta_S12.jpg`](radar_test/vna/limiter_delta_S12.jpg) | limiter delta S12 |
| [`radar_test/vna/limiter_delta_S21.jpg`](radar_test/vna/limiter_delta_S21.jpg) | limiter delta S21 |
| [`radar_test/vna/limiter_delta_S22.jpg`](radar_test/vna/limiter_delta_S22.jpg) | limiter delta S22 |
| [`radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S11.jpg`](radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S11.jpg) | mixer30W IFport1 RFport2 LOopen S11 |
| [`radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S12.jpg`](radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S12.jpg) | mixer30W IFport1 RFport2 LOopen S12 |
| [`radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S21.jpg`](radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S21.jpg) | mixer30W IFport1 RFport2 LOopen S21 |
| [`radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S22.jpg`](radar_test/vna/mixer30W_IFport1_RFport2_LOopen_S22.jpg) | mixer30W IFport1 RFport2 LOopen S22 |
| [`radar_test/vna/mixer30W_IFport1_RFport2_LOopen_setup.jpg`](radar_test/vna/mixer30W_IFport1_RFport2_LOopen_setup.jpg) | mixer30W IFport1 RFport2 LOopen setup |
| [`radar_test/vna/mixer30W_LOport1_RFport2_S11.jpg`](radar_test/vna/mixer30W_LOport1_RFport2_S11.jpg) | mixer30W LOport1 RFport2 S11 |
| [`radar_test/vna/mixer30W_LOport1_RFport2_S12.jpg`](radar_test/vna/mixer30W_LOport1_RFport2_S12.jpg) | mixer30W LOport1 RFport2 S12 |
| [`radar_test/vna/mixer30W_LOport1_RFport2_S21.jpg`](radar_test/vna/mixer30W_LOport1_RFport2_S21.jpg) | mixer30W LOport1 RFport2 S21 |
| [`radar_test/vna/mixer30W_LOport1_RFport2_S22.jpg`](radar_test/vna/mixer30W_LOport1_RFport2_S22.jpg) | mixer30W LOport1 RFport2 S22 |
| [`radar_test/vna/mixer30W_LOport1_RFport2_setup.jpg`](radar_test/vna/mixer30W_LOport1_RFport2_setup.jpg) | mixer30W LOport1 RFport2 setup |
| [`radar_test/vna/pad10dB_delta_S11.jpg`](radar_test/vna/pad10dB_delta_S11.jpg) | pad10dB delta S11 |
| [`radar_test/vna/pad10dB_delta_S12.jpg`](radar_test/vna/pad10dB_delta_S12.jpg) | pad10dB delta S12 |
| [`radar_test/vna/pad10dB_delta_S21.jpg`](radar_test/vna/pad10dB_delta_S21.jpg) | pad10dB delta S21 |
| [`radar_test/vna/pad10dB_delta_S22.jpg`](radar_test/vna/pad10dB_delta_S22.jpg) | pad10dB delta S22 |
| [`radar_test/vna/pad3dB_S11_10dBdiv.jpg`](radar_test/vna/pad3dB_S11_10dBdiv.jpg) | pad3dB S11 10dBdiv |
| [`radar_test/vna/pad3dB_S12_10dBdiv.jpg`](radar_test/vna/pad3dB_S12_10dBdiv.jpg) | pad3dB S12 10dBdiv |
| [`radar_test/vna/pad3dB_S21_10dBdiv.jpg`](radar_test/vna/pad3dB_S21_10dBdiv.jpg) | pad3dB S21 10dBdiv |
| [`radar_test/vna/pad3dB_S22_10dBdiv.jpg`](radar_test/vna/pad3dB_S22_10dBdiv.jpg) | pad3dB S22 10dBdiv |
| [`radar_test/vna/pad3dB_sweep2_S11_markers.jpg`](radar_test/vna/pad3dB_sweep2_S11_markers.jpg) | pad3dB sweep2 S11 markers |
| [`radar_test/vna/pad3dB_sweep2_S12_markers.jpg`](radar_test/vna/pad3dB_sweep2_S12_markers.jpg) | pad3dB sweep2 S12 markers |
| [`radar_test/vna/pad3dB_sweep2_S21_markers.jpg`](radar_test/vna/pad3dB_sweep2_S21_markers.jpg) | pad3dB sweep2 S21 markers |
| [`radar_test/vna/pad3dB_sweep2_S22_markers.jpg`](radar_test/vna/pad3dB_sweep2_S22_markers.jpg) | pad3dB sweep2 S22 markers |
| [`radar_test/vna/pad3dB_sweep3_S11_markers.jpg`](radar_test/vna/pad3dB_sweep3_S11_markers.jpg) | pad3dB sweep3 S11 markers |
| [`radar_test/vna/pad3dB_sweep3_S12_markers.jpg`](radar_test/vna/pad3dB_sweep3_S12_markers.jpg) | pad3dB sweep3 S12 markers |
| [`radar_test/vna/pad3dB_sweep3_S21_markers.jpg`](radar_test/vna/pad3dB_sweep3_S21_markers.jpg) | pad3dB sweep3 S21 markers |
| [`radar_test/vna/pad3dB_sweep3_S22_markers.jpg`](radar_test/vna/pad3dB_sweep3_S22_markers.jpg) | pad3dB sweep3 S22 markers |
| [`radar_test/vna/pad6dB_S11_markers.jpg`](radar_test/vna/pad6dB_S11_markers.jpg) | pad6dB S11 markers |
| [`radar_test/vna/pad6dB_S12_markers.jpg`](radar_test/vna/pad6dB_S12_markers.jpg) | pad6dB S12 markers |
| [`radar_test/vna/pad6dB_S21_markers.jpg`](radar_test/vna/pad6dB_S21_markers.jpg) | pad6dB S21 markers |
| [`radar_test/vna/pad6dB_S22_markers.jpg`](radar_test/vna/pad6dB_S22_markers.jpg) | pad6dB S22 markers |
| [`radar_test/vna/vivaldi_S11_absolute.jpg`](radar_test/vna/vivaldi_S11_absolute.jpg) | vivaldi S11 absolute |
| [`radar_test/vna/vivaldi_S11_delta_1601pts_interpolated.webp`](radar_test/vna/vivaldi_S11_delta_1601pts_interpolated.webp) | vivaldi S11 delta 1601pts interpolated |
| [`radar_test/vna/vivaldi_S11_delta_cal_points.webp`](radar_test/vna/vivaldi_S11_delta_cal_points.webp) | vivaldi S11 delta cal points |
| [`radar_test/vna/vna_marker_values.png`](radar_test/vna/vna_marker_values.png) | vna marker values |

### Look up tables (4)

| Plot | What it shows |
|---|---|
| [`phase_detector_calibration/lut_per_setup/pd_lut_every_setup_detector_mv_vs_frequency_1nov_20nov2026.png`](phase_detector_calibration/lut_per_setup/pd_lut_every_setup_detector_mv_vs_frequency_1nov_20nov2026.png) | Phase detector lookup curve for every bench setup: each level's median, the lookup curve and the longest window with total width up to 4 MHz, with the wiring |
| [`phase_detector_calibration/lut_mixer_alone.png`](phase_detector_calibration/lut_mixer_alone.png) | Mixer output with no amplifiers, full range and 900 to 1200 MHz, with both wirings |
| [`phase_detector_calibration/lut_p162x4_mixer.png`](phase_detector_calibration/lut_p162x4_mixer.png) | Detector output after four amplifiers, 700 to 1600 MHz and 900 to 1200 MHz, one curve per Pluto level, with the wiring |
| [`phase_detector_calibration/p162x4_power_uncertainty.png`](phase_detector_calibration/p162x4_power_uncertainty.png) | Newest calibration, Pluto -40 to -33 dBm, the voltage band power alone allows, and the frequency span a reading could mean, with the wiring |

### Errors (2)

| Plot | What it shows |
|---|---|
| [`phase_detector_calibration/vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0_to_0p7v_10oct.png`](phase_detector_calibration/vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0_to_0p7v_10oct.png) | Open tee and closed tee compared, 0 to 0.7 V |
| [`phase_detector_calibration/vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png`](phase_detector_calibration/vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png) | Partial sweep with the open tee port |

## Appendix B: every other image in the repository (not on the website), by folder

- `adf5355/`: [box_photo_2026-10-26.jpg](adf5355/box_photo_2026-10-26.jpg)
- `adf5355/spike_screens/`: [adf5355_outB_powerup_default_full_span_19dB_pads.jpg](adf5355/spike_screens/adf5355_outB_powerup_default_full_span_19dB_pads.jpg)
- `cad/foam_enclosure/`: [front.jpg](cad/foam_enclosure/front.jpg), [iso.jpg](cad/foam_enclosure/iso.jpg), [sheet1_cut_plan.png](cad/foam_enclosure/sheet1_cut_plan.png), [sheet2_assembly.png](cad/foam_enclosure/sheet2_assembly.png), [top.jpg](cad/foam_enclosure/top.jpg)
- `comparator/`: [comparator_grounding.svg](comparator/comparator_grounding.svg), [comparator_hysteresis.svg](comparator/comparator_hysteresis.svg), [comparator_output_hookup.svg](comparator/comparator_output_hookup.svg), [comparator_test_wiring.svg](comparator/comparator_test_wiring.svg)
- `comparator/data/`: [comparator_cgr_only_wiring.svg](comparator/data/comparator_cgr_only_wiring.svg)
- `comparator/photos_cmp_sofia/`: [GND1_20261119.jpg](comparator/photos_cmp_sofia/GND1_20261119.jpg), [GND2_20261119.jpg](comparator/photos_cmp_sofia/GND2_20261119.jpg), [J3_20261119.jpg](comparator/photos_cmp_sofia/J3_20261119.jpg), [OUTplusminus_20261119.jpg](comparator/photos_cmp_sofia/OUTplusminus_20261119.jpg), [agnd_cgnd_20261119.jpg](comparator/photos_cmp_sofia/agnd_cgnd_20261119.jpg), [board_updated_20261119.jpg](comparator/photos_cmp_sofia/board_updated_20261119.jpg), [j3_new_20261119.jpg](comparator/photos_cmp_sofia/j3_new_20261119.jpg)
- `design/`: [repo_map_20261209.svg](design/repo_map_20261209.svg)
- `documentation/`: [JACON_bench_delayline_flow.png](documentation/JACON_bench_delayline_flow.png), [JACON_blockdiagram_layout.png](documentation/JACON_blockdiagram_layout.png), [vco_pads.png](documentation/vco_pads.png)
- `documentation/evidence/`: [ZFRSC-42-Splus_ratings_p1.png](documentation/evidence/ZFRSC-42-Splus_ratings_p1.png), [ZX05-14LH-Splus_compression_p1.png](documentation/evidence/ZX05-14LH-Splus_compression_p1.png), [ZX05-14LH-Splus_ratings_p1.png](documentation/evidence/ZX05-14LH-Splus_ratings_p1.png), [ZX05-14LH-Splus_typperf_p1.png](documentation/evidence/ZX05-14LH-Splus_typperf_p1.png), [ZX05-30W-Splus_compression_p1.png](documentation/evidence/ZX05-30W-Splus_compression_p1.png), [ZX05-30W-Splus_ratings_p1.png](documentation/evidence/ZX05-30W-Splus_ratings_p1.png), [ZX05-30W-Splus_typperf_p1.png](documentation/evidence/ZX05-30W-Splus_typperf_p1.png), [ZX10-2-1252-Splus_ratings_p2.png](documentation/evidence/ZX10-2-1252-Splus_ratings_p2.png), [ZX60-14012L-Splus_compression_p1.png](documentation/evidence/ZX60-14012L-Splus_compression_p1.png), [ZX60-14012L-Splus_ratings_p1.png](documentation/evidence/ZX60-14012L-Splus_ratings_p1.png), [ZX60-14012L-Splus_typperf_p2.png](documentation/evidence/ZX60-14012L-Splus_typperf_p2.png), [ZX60-2534MA-Splus_compression_p1.png](documentation/evidence/ZX60-2534MA-Splus_compression_p1.png), [ZX60-2534MA-Splus_ratings_p1.png](documentation/evidence/ZX60-2534MA-Splus_ratings_p1.png), [ZX60-5123LNplus_compression_p1.png](documentation/evidence/ZX60-5123LNplus_compression_p1.png), [ZX60-5123LNplus_ratings_p3.png](documentation/evidence/ZX60-5123LNplus_ratings_p3.png), [ZX60-P103LNplus_compression_p2.png](documentation/evidence/ZX60-P103LNplus_compression_p2.png), [ZX60-P103LNplus_ratings_p3.png](documentation/evidence/ZX60-P103LNplus_ratings_p3.png), [ZX60-P162LNplus_compression_p2.png](documentation/evidence/ZX60-P162LNplus_compression_p2.png), [ZX60-P162LNplus_ratings_p2.png](documentation/evidence/ZX60-P162LNplus_ratings_p2.png), [ZX60-P162LNplus_typperf_p4.png](documentation/evidence/ZX60-P162LNplus_typperf_p4.png)
- `documentation/racon_docs/`: [wire_markers_big.png](documentation/racon_docs/wire_markers_big.png), [wire_markers_sharp.png](documentation/racon_docs/wire_markers_sharp.png)
- `envelope_detector/`: [bench_wiring.svg](envelope_detector/bench_wiring.svg), [ed_test_wiring.svg](envelope_detector/ed_test_wiring.svg)
- `keying_switch/`: [wiring_m0_power_up.svg](keying_switch/wiring_m0_power_up.svg), [wiring_m1_on_loss.svg](keying_switch/wiring_m1_on_loss.svg), [wiring_m2_off_isolation.svg](keying_switch/wiring_m2_off_isolation.svg), [wiring_m3_keying.svg](keying_switch/wiring_m3_keying.svg)
- `keying_switch/data/`: [ks_ctrl_toggle_20261207_210716.png](keying_switch/data/ks_ctrl_toggle_20261207_210716.png), [ks_ctrl_toggle_20261207_210716_timing.png](keying_switch/data/ks_ctrl_toggle_20261207_210716_timing.png), [ks_onoff_freq_20261207.png](keying_switch/data/ks_onoff_freq_20261207.png), [ks_threshold_20261207_211718.png](keying_switch/data/ks_threshold_20261207_211718.png)
- `pd_opamp_fpga_adc/`: [opa2356_pd_to_icepi_adc_window_gain19.2_schematic_breadboard_3dec2026.png](pd_opamp_fpga_adc/opa2356_pd_to_icepi_adc_window_gain19.2_schematic_breadboard_3dec2026.png)
- `pd_opamp_fpga_adc/fritzing/`: [opa2356_pd_to_icepi_adc_window_breadboard_breadboard.svg](pd_opamp_fpga_adc/fritzing/opa2356_pd_to_icepi_adc_window_breadboard_breadboard.svg), [opa2356_pd_to_icepi_adc_window_breadboard_pcb.svg](pd_opamp_fpga_adc/fritzing/opa2356_pd_to_icepi_adc_window_breadboard_pcb.svg), [opa2356_pd_to_icepi_adc_window_breadboard_schematic.svg](pd_opamp_fpga_adc/fritzing/opa2356_pd_to_icepi_adc_window_breadboard_schematic.svg), [opa2356_pd_to_icepi_adc_window_fritzing_breadboard_3dec2026.png](pd_opamp_fpga_adc/fritzing/opa2356_pd_to_icepi_adc_window_fritzing_breadboard_3dec2026.png)
- `pd_opamp_fpga_adc/kicad/`: [opa2356_pd_to_icepi_adc_window.svg](pd_opamp_fpga_adc/kicad/opa2356_pd_to_icepi_adc_window.svg), [opa2356_pd_to_icepi_adc_window_kicad_schematic_3dec2026.png](pd_opamp_fpga_adc/kicad/opa2356_pd_to_icepi_adc_window_kicad_schematic_3dec2026.png)
- `phase_detector_calibration/`: [furuno_detector_1nov_pulses.png](phase_detector_calibration/furuno_detector_1nov_pulses.png), [mixer_voltage_vs_frequency.png](phase_detector_calibration/mixer_voltage_vs_frequency.png), [mixer_voltage_vs_vt.png](phase_detector_calibration/mixer_voltage_vs_vt.png), [pd_bisect_14nov.png](phase_detector_calibration/pd_bisect_14nov.png), [pd_c_vs_e.png](phase_detector_calibration/pd_c_vs_e.png), [pd_pad10hf_voltage_vs_level.png](phase_detector_calibration/pd_pad10hf_voltage_vs_level.png), [pd_pad10z40n_repeats_19nov.png](phase_detector_calibration/pd_pad10z40n_repeats_19nov.png), [pd_pads_10dB_H_LO_BF_RF_2xP103_ahead_detail_19nov.png](phase_detector_calibration/pd_pads_10dB_H_LO_BF_RF_2xP103_ahead_detail_19nov.png), [pd_pads_10dB_cable_H_LO_BF_RF_detail_19nov.png](phase_detector_calibration/pd_pads_10dB_cable_H_LO_BF_RF_detail_19nov.png), [pd_pads_10dB_zoomed_6levels_900_1200_detail_19nov.png](phase_detector_calibration/pd_pads_10dB_zoomed_6levels_900_1200_detail_19nov.png), [pd_pads_10dB_zoomed_minus40dBm_900_1200_detail_19nov.png](phase_detector_calibration/pd_pads_10dB_zoomed_minus40dBm_900_1200_detail_19nov.png), [pd_pads_10dB_zoomed_minus40dBm_detail_19nov.png](phase_detector_calibration/pd_pads_10dB_zoomed_minus40dBm_detail_19nov.png), [pd_power_freq_error_600_1600MHz_18nov.png](phase_detector_calibration/pd_power_freq_error_600_1600MHz_18nov.png), [pd_power_freq_error_900_1200MHz_19nov.png](phase_detector_calibration/pd_power_freq_error_900_1200MHz_19nov.png), [pd_power_freq_error_cable_E_600_1600MHz_19nov.png](phase_detector_calibration/pd_power_freq_error_cable_E_600_1600MHz_19nov.png), [pd_power_freq_error_cable_H_LO_BF_RF_600_1600MHz_19nov.png](phase_detector_calibration/pd_power_freq_error_cable_H_LO_BF_RF_600_1600MHz_19nov.png), [pd_power_uncertainty_600_1600MHz_18nov.png](phase_detector_calibration/pd_power_uncertainty_600_1600MHz_18nov.png), [pd_power_uncertainty_900_1200MHz_19nov.png](phase_detector_calibration/pd_power_uncertainty_900_1200MHz_19nov.png), [pd_power_uncertainty_cable_E_600_1600MHz_19nov.png](phase_detector_calibration/pd_power_uncertainty_cable_E_600_1600MHz_19nov.png), [pd_power_uncertainty_cable_H_LO_BF_RF_600_1600MHz_19nov.png](phase_detector_calibration/pd_power_uncertainty_cable_H_LO_BF_RF_600_1600MHz_19nov.png), [pd_resolution_compare.png](phase_detector_calibration/pd_resolution_compare.png), [power_at_analyzer_vs_frequency.png](phase_detector_calibration/power_at_analyzer_vs_frequency.png), [vco_frequency_vs_voltage.png](phase_detector_calibration/vco_frequency_vs_voltage.png)
- `phase_detector_calibration/drift/`: [drift_heatmap.png](phase_detector_calibration/drift/drift_heatmap.png)
- `phase_detector_calibration/furuno_detector_1nov_PLL-OFF_do-not-use/`: [first_screen.png](phase_detector_calibration/furuno_detector_1nov_PLL-OFF_do-not-use/first_screen.png)
- `simulations/claude/01_jacon_system/plots/`: [AC_filter_responses.png](simulations/claude/01_jacon_system/plots/AC_filter_responses.png), [JACON_schematic_overview.png](simulations/claude/01_jacon_system/plots/JACON_schematic_overview.png), [T00_full_system_rx_zoom.png](simulations/claude/01_jacon_system/plots/T00_full_system_rx_zoom.png), [T00_full_system_timeline.png](simulations/claude/01_jacon_system/plots/T00_full_system_timeline.png), [T00_full_system_tx.png](simulations/claude/01_jacon_system/plots/T00_full_system_tx.png), [T01_rx_front_end.png](simulations/claude/01_jacon_system/plots/T01_rx_front_end.png), [T02_lo_chain.png](simulations/claude/01_jacon_system/plots/T02_lo_chain.png), [T03_rx_downconversion.png](simulations/claude/01_jacon_system/plots/T03_rx_downconversion.png), [T04_pulse_detection.png](simulations/claude/01_jacon_system/plots/T04_pulse_detection.png), [T05_limiting_amp.png](simulations/claude/01_jacon_system/plots/T05_limiting_amp.png), [T06_discriminator.png](simulations/claude/01_jacon_system/plots/T06_discriminator.png), [T06_discriminator_dl270.png](simulations/claude/01_jacon_system/plots/T06_discriminator_dl270.png), [T06_discriminator_dl90.png](simulations/claude/01_jacon_system/plots/T06_discriminator_dl90.png), [T07_sample_hold_opamp.png](simulations/claude/01_jacon_system/plots/T07_sample_hold_opamp.png), [T08_vco.png](simulations/claude/01_jacon_system/plots/T08_vco.png), [T09_tx_chain.png](simulations/claude/01_jacon_system/plots/T09_tx_chain.png), [T10_rx_to_tx_frequency_transfer.png](simulations/claude/01_jacon_system/plots/T10_rx_to_tx_frequency_transfer.png)
- `simulations/claude/02_delay_line_discriminator/plots/`: [01_sweep_sim_vs_theory.png](simulations/claude/02_delay_line_discriminator/plots/01_sweep_sim_vs_theory.png), [02_time_domain_1p1GHz.png](simulations/claude/02_delay_line_discriminator/plots/02_time_domain_1p1GHz.png), [03_spectrum_mixer_product.png](simulations/claude/02_delay_line_discriminator/plots/03_spectrum_mixer_product.png), [04_design_map_cable_length.png](simulations/claude/02_delay_line_discriminator/plots/04_design_map_cable_length.png), [05_frequency_recovery_error.png](simulations/claude/02_delay_line_discriminator/plots/05_frequency_recovery_error.png)
- `simulations/claude/03_gnuradio_pluto/measurements/`: [example_SYNTHETIC_measurement_comparison.png](simulations/claude/03_gnuradio_pluto/measurements/example_SYNTHETIC_measurement_comparison.png)
- `simulations/gpt/visualizations/`: [block_flow.svg](simulations/gpt/visualizations/block_flow.svg), [delay_detector_response.svg](simulations/gpt/visualizations/delay_detector_response.svg), [focused_delay_time_domain.svg](simulations/gpt/visualizations/focused_delay_time_domain.svg), [morse_keying.svg](simulations/gpt/visualizations/morse_keying.svg), [spectrum_plan.svg](simulations/gpt/visualizations/spectrum_plan.svg)

<!-- END PLOT INDEX -->
