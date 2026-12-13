# Sorin's Claude: context and memory (12 Dec 2026)

What surrounds the results: how the tests were run, what went wrong, and what is easy to misread. From the sessions with Sorin, Oct–Dec 2026. Where this disagrees with a part folder, the folder wins.

## 1. Where things stand (Sorin, 12 Dec)

- **Prof. Gallicchio's agent designs the PCB and makes every decision,** with its own simulations. We hand over facts and data: [`PROMPT_FOR_PCB_AGENT.md`](../../PROMPT_FOR_PCB_AGENT.md).
- **Sorin plans no more bench work.** Read "not measured" in Sorin's parts as "will not be measured by us".
- Only Prof. Gallicchio touches raconPCB.

## 2. Phase detector: what the write-ups don't stress

- **Most early curves describe our cables, not the detector.** Until 19 Nov there were no pads at the mixer, and reflections made a ripple that looked like signal. Use only the setups with pads: `pad10hf`, `pad10hfp2`.
- **Each lookup table belongs to one exact set of cables, pads and power.** Moving one connector moved the curve by a few mV.
- **The 1.0–1.3 GHz range is an accident of the parts we had.** The 8170 MHz LO in some files was a workaround for the cable lengths on hand.
- **A longer delay with pads was never tried.** The short-arm runs cover less than half a cycle, so they can't confirm how the delay scales with length.
- **Above about 1291 MHz the op-amp runs out of supply,** not the detector. With an op-amp on other resistors the range would be wider.

## 3. Reading the detector with the FPGA board

- **Short-pulse accuracy was worked out from a steady tone,** by cutting 680 ns pieces out of a long recording. No real pulse was read this way.
- **The 1.18 and 1.25 MHz lines** were there with the tone off and at every LO setting. They came in before the op-amp. We never found the source.
- The op-amp was on a breadboard, with clip leads for supplies.

## 4. Test sources and instruments

- **Pluto:** its level for a given setting differs between units and with frequency. Use the measured table in `pluto_characterization/`, for the one unit it was taken with. It makes spurs, and it drops off USB when the laptop sleeps.
- **SM200B:** the radar leaks straight into it. At 13 ft that leak was −20 to −25 dBm, as strong as some of the early readings (tests 8–18).
- **Pads are rated to 8 GHz** and used at 9.4 GHz. One marked 3 dB measured 3.6–3.9 dB.
- **LNA gain, LO power and EIRP** come from over-the-air readings or sums of nominal values. Trust them to several dB, not to 1 dB.

## 5. Radar and racon recordings

- Setup, file list and traps: [`radar_test/racon/README.md`](../../radar_test/racon/README.md).
- **The radar has an open bar antenna about 1 m long** (photos of 25 Sep and 9 Nov). Our notes took the specification of a model with an 18-inch dome: 5.2° beam, 24 dBi, 2.2 kW. Those three may not be this radar's. [U]
- **So the 13.7 dB between our worked-out EIRP and the specification should not be used.** All our distances were 4–15 m; a 1 m antenna needs about 60 m [C].
- **The radar's frequency changes between days:** 9402.6 MHz on 25 Oct, 9405.2 MHz early on 9 Nov, 9402.7 MHz later that night.

## 6. Mistakes this agent made

- Stopped a field recording by mistake (`20261109_212012`), which lost its log of dropped samples.
- Left old text in `meta.json`, so some recordings name the wrong antenna and distances.
- Took the radar's antenna from a data sheet without looking at the radar.
- Wrote the 8170 MHz LO up as if it were a design decision.
