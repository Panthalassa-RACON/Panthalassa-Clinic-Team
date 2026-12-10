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

**Don't use signal levels from `simulations/` or `documentation/` for the PCB.** They assume +3 dBm from the PLL (we estimate about −16 dBm) and
6 to 9.5 V of VCO tuning (measured: 4.8 to 7.8 V). Full list: `simulations/README.md`.
