# PCB design notes: what the bench taught us, block by block

> **⚠️ DRAFT: TO REVIEW AND REWRITE LATER.** Written by Claude on 1 Dec 2026 from the bench write-ups, during the repo cleanup, without review by the team. Not design guidance yet: check every point against its source before using it.

The point of the bench work is to design the racon on one PCB. This file collects, for each block, the rules the board must follow
and where the evidence is. Each block's detailed list lives next to its data in `<folder>/PCB-NOTES.md`; the website shows all of
them on the **PCB notes** tab.

How to add to it: write `PCB-NOTES.md` in the part's folder (short, rule-like points: what to do on the board, the number behind it,
and the file it comes from; mark guesses as *Unverified: …*), then add the folder to the table below and to `PCB_NOTES` in
`site/tabs/content_pcb.py`.

| Block | Part | Notes | Written |
|---|---|---|---|
| Envelope detector | ADL5511 | `envelope_detector/PCB-NOTES.md` | yes, 1 Dec 2026 |
| Comparator | ADCMP604 | `comparator/PCB-NOTES.md` | yes, 1 Dec 2026 |
| Limiter | HLM-20PSM | results on the Limiter tab, `radar_test/` | not yet |
| LNA | ZX60-5123LN+ (bench) | results on the LNA tab | not yet |
| RX mixer, IF amp, image filter | | results on their tabs | not yet |
| LO buffer | ZX60-14012L-S+ | `lo_buffer_test/` | not yet |
| VCO | CVCO55BE-0800-1600 | `vco_rise_time/`, `measurements/vco/` | not yet |
| Splitter, phase detector | ZFRSC-42-S+, ZX05-30W-S+ | `phase_detector_calibration/` | not yet |
| Keying switch | ADG901 | `envelope_detector/LIMITS-AND-TEST-PLAN.md` (limits only, not tested) | not yet |

## Rules that cross blocks

1. **Power-up order: comparator before the envelope detector; power-down in reverse.** The detector's output idles at 1.14 V,
   which an unpowered comparator input can't take. (Comparator and envelope detector notes.)
2. **Pad the detector's input.** The receive chain can reach about +14 dBm at the detector (rated +17 dBm, absolute maximum +19 dBm).
3. **Set the detection threshold relative to the detector's measured idle level**, not to a fixed voltage; the idle level drifts
   about 10 mV while warming up.
4. **No probe points, stubs or loose wiring on the comparator inputs.** On the bench those alone turned a clean comparator into a
   44–94 MHz oscillator.
5. **The ADG901 keying switch's control pin takes at most VDD (≤ 2.75 V):** 3.3 V logic needs a divider or buffer. (From the part
   limits; not tested.)
