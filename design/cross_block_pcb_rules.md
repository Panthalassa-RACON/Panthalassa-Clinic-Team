# PCB rules that apply across blocks, and which blocks have PCB notes

> **⚠️ DRAFT: TO REVIEW AND REWRITE LATER.** Written by Claude on 1 Dec 2026 from the bench write-ups, during the repo cleanup, without review by the team. Not design guidance yet: check every point against its source before using it.

The point of the bench work is to design the racon on one PCB. This file collects, for each block, the rules the board must follow
and where the evidence is. Each block's detailed list lives next to its data in `<folder>/PCB-NOTES.md`; the website shows all of
them on the **PCB notes** tab.

Renamed from `PCB-DESIGN-NOTES.md` on 9 Dec 2026. What each part's notes should contain: `design/part_writeup_guide.md` (proposed).

How to add to it: write `PCB-NOTES.md` in the part's folder (short, rule-like points: what to do on the board, the number behind it,
and the file it comes from; mark guesses as *Unverified: …*), then add the folder to the table below and to `PCB_NOTES` in
`site/tabs/content_pcb.py`.

| Block | Part | Notes | Written |
|---|---|---|---|
| Envelope detector | ADL5511 | `envelope_detector/PCB-NOTES.md` | yes, 1 Dec 2026, updated 9 Dec |
| Comparator | ADCMP604 | `comparator/PCB-NOTES.md` | yes, 1 Dec 2026, updated 9 Dec |
| Limiter | HLM-20PSM | results: `limiter/README.md` | not yet |
| LNA | ZX60-5123LN+ (bench) | results: `amplifiers/README.md` | not yet |
| RX mixer, IF amp, image filter | | `mixers/README.md`, `amplifiers/README.md`, `image_filter/README.md` | not yet |
| LO buffer | ZX60-14012L-S+ | `lo_buffer_test/` | not yet |
| VCO | CVCO55BE-0800-1600 | `vco_rise_time/`, `measurements/vco/` | not yet |
| Splitter, phase detector | ZFRSC-42-S+, ZX05-30W-S+ | `phase_detector_calibration/` | not yet |
| Keying switch | ADG901 | `keying_switch/PCB-NOTES.md` | yes, 9 Dec 2026 |

## Rules that cross blocks

1. **Power-up order: comparator before the envelope detector; power-down in reverse.** The detector's output idles at 1.14 V,
   which an unpowered comparator input can't take. (Comparator and envelope detector notes.)
2. **Pad the detector's input.** The receive chain can reach about +14 dBm at the detector (rated +17 dBm, absolute maximum +19 dBm).
3. **Set the detection threshold relative to the detector's measured idle level**, not to a fixed voltage; the idle level drifts
   about 10 mV while warming up.
4. **No probe points, stubs or loose wiring on the comparator inputs.** On the bench those alone turned a clean comparator into a
   44–94 MHz oscillator.
5. **The ADG901 keying switch's control pin takes at most VDD (≤ 2.75 V):** 3.3 V logic needs a divider or a 2.5 V pin. (Datasheet
   limit. On 7 Dec the switch worked with 2.5 V on CTRL; the divider itself has not been tested.)

## Known signal-level problems (9 Dec 2026, both open)

**1. The LO is too weak for the two 9 GHz mixers.**
- Have: about **−6 dBm** at each mixer. Read by Sorin on 31 Oct: PLL → 10 dB pad → buffer → LO splitter → 20 dB pad → SM200B showed −36 dBm at 8.3 GHz; −36 + 20 + 10 = −6.
  It may be a few dB off: the pads are rated only to 8 GHz, and no screenshot was saved.
- Need: **+7 to +10 dBm** (ZX05-14LH-S+ datasheet; +7 dBm costs only about 0.4 dB more loss than +10). So at least 13 dB is missing.
- Effect: the mixer loses much more signal than its datasheet says. On 31 Oct it looked like about 30 dB instead of 7.7 dB (a rough test).
- Possible fix, not tested: a second buffer amplifier (about +6.5 dBm, calculated, so borderline), a stronger PLL output, or both.

**2. The weakest radar barely trips the comparator.**
- A −50 dBm radar raises the detector's output by about **22 mV at 1.0 GHz and 17 mV at 1.2 GHz**; the threshold used on 30 Nov is **20 mV**.
- Calculated, not measured: limiter −1.7 dB (measured), LNA +22, RX mixer −7.7 (with a strong LO), one ZX60-P162LN+ +22.5 (21.1 at 1.2 GHz), IF splitter −6 (datasheets) give −20.9 dBm
  at the detector at 1.0 GHz; the detector's 26 Oct curve turns that into millivolts.
- A pad before the LNA makes it worse: about 13 mV left with 3 dB, about 3 mV with 10 dB (at 1.0 GHz). Problem 1 makes it worse too.
- Possible fix, not tested: a second IF amplifier before the detector. With a ZX60-P103LN+ added: about 180 mV with no pad, about 50 mV with a 10 dB pad.

Full calculation, and the tests that would settle both (chains A, B and F): `design/DRAFT_pre_pcb_review_20261209.md`.

**Don't use signal levels from `simulations/` or `documentation/` for the PCB.** They assume +3 dBm from the PLL (we estimate about −16 dBm) and
6 to 9.5 V of VCO tuning (measured: 4.8 to 7.8 V). Full list: `simulations/README.md`.
