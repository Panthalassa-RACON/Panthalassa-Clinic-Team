# Tests of the module racon: what we know

Written 12 Dec 2026 by Sorin's Claude, at Sorin's request, for the agent that designs the racon PCB. Work by Sorin, Sofia and Emmy.
**Every design decision is that agent's.** This file lists facts: what is required, what we built, what it did, and what was never tested. Nothing here is a recommendation.
**This is the short file: read it first.** Detail is one level down in [ALL_RESULTS.md](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md), and the evidence (write-ups,
data, scripts) is in the part folders it links to. If two files differ, the part's folder wins. Links are full addresses, so this file also works when copied elsewhere.

**Tags:** **[M]** measured on our bench · **[D]** datasheet or standard · **[C]** calculated · **[U]** guess, not tested.
**Validated** means: the data and script are in the repository, *and* it was measured under the PCB's conditions (its band, −50 dBm up to the strongest radar, pulses of 50 ns to 2 µs).
**Nothing below is validated in that sense yet.** The [M] values are good bench results, but nearly all were taken with steady tones, one or two parts at a time, through cables and pads.

## 1. The job

Hear an X-band marine radar pulse and answer on the radar's own frequency with Morse **R** (`.-.`), within the limits in section 2. Everything else is open: the frequencies, the phase detector's band,
the parts, the antennas, the architecture. Our parts after the receive mixer were tested at about 1.0–1.3 GHz, because our modules and cables worked there.

Sorin, 12 Dec 2026: "the phase detector is currently built at a frequency range, but that it can be chosen to be anything and should be simulated such that it works best with other components.
We have freedom in the choice of sensitivity range for the phase detector, which determines which frequency the PLL will have to be for mixing down and up in frequency, as well as what we have to
drive the VCO at."

## 2. Requirements

| | Must meet | Source |
|---|---|---|
| Reply delay | **700 ns at most, under 650 ns preferred.** The SeaBeacon 2 (the racon to match) counts it from the **end** of the radar pulse: 667 ns on its sheet, 663 ns on our recording | Sorin; [D]; [M] |
| Frequency match | **±1.5 MHz** for radar pulses ≥ 200 ns, ±3.5 MHz for shorter ones, and as close as possible (Sorin, 13 Dec). SeaBeacon 2: ±1 MHz on its sheet; in our recording 23 % of replies within ±1.5 MHz and 72 % within ±3.5 MHz [M], the least to match. The Furuno itself holds ±0.3 MHz in the middle of a pulse and swings 2 to 4 MHz at its two ends [M] ([plot](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/radar_test/README.md#the-radars-frequency-inside-one-pulse-and-over-an-evening)) | ITU-R M.824-4; [D]; [M] |
| Radar band | 9.3–9.5 GHz (ITU allows 9.2–9.5). S band 2.9–3.1 GHz: the sponsor has not said whether it is needed | IALA R0101, USCG |
| Radar pulse | 50 ns to 2 µs | ITU-R M.824-4 |
| Weakest radar | −50 dBm | SeaBeacon 2 sheet |
| Transmit power | SeaBeacon 2: 1 W into a 6 dBi antenna. Sponsor: "5 watts at the upper end for the transmit pulses" | sheet; 3 Sep notes |
| Reply length | about 25 µs (USCG); SeaBeacon 2: 4–80 µs, scaled by the radar's pulse length; in our recording 59.8 µs, and 0.75 times that [M] | [D], [M] |
| Ready again | within 100 µs after a reply | ITU-R M.824-4 |

All of them with sources: [ALL_RESULTS.md, section 1](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#1-the-racon-in-one-page) ·
[standards](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/documentation/standards) ·
[SeaBeacon 2 sheet](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/datasheets/SeaBeacon2_System6.pdf) ·
[meeting notes](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/meeting_notes/README.md)

## 3. What we built

```
RX antenna → limiter → pad → LNA → RX mixer → IF amp → splitter ┬→ envelope detector → comparator → FPGA: "a pulse is here"
                                       ↑ LO 8.3 GHz (bench)      └→ limiting amps → splitter → two arms, one longer → phase detector
TX antenna ← power amp ← image filter ← TX mixer ← switch ← VCO ← drive ← DAC ← FPGA table ← ADC ← op-amp ←──────────────┘
```

The delay difference between the two arms turns frequency into a voltage. The FPGA looks it up and tunes the VCO to the same IF. One LO feeds both mixers, so the reply lands on the radar's frequency.
**The loop has never been closed:** the DAC → VCO drive, the power amp and everything after the switch do not exist on our bench. The longest chain tested is Pluto → limiting amps → phase detector → op-amp → ADC → FPGA.

## 4. Results, part by part

| Part on the bench | What it did [M] | Seen along the way | Never tested |
|---|---|---|---|
| Limiter HLM-20PSM | 1.76 dB loss at 9.4 GHz (sheet 0.5 typ, 1.5 max) | | That it clamps; its highest output |
| LNA ZX60-5123LN+ | ≈23 dB at 9.4 GHz, a weak measurement over the air | Run at 6 V (12 V is its absolute maximum [D]) | Gain by cable, compression, noise |
| LO: ADF5355 box, ZX60-14012L-S+, splitter | About **−6 dBm at each mixer**; the mixers want +7 to +10 [D] | A line at half the frequency only 6.6 dB down | The buffer at 8.3 GHz |
| RX mixer ZX05-14LH-S+ | Mixes the Furuno to the IF | ≈30 dB apparent loss, with that weak LO | Everything at full LO |
| Envelope detector ADL5511 | 1.47–1.51 V/V, floor −30 dBm, flat within 0.1 dB over 1.0–1.2 GHz | Its idle level drifts ≈10 mV | Pulses under 10 µs; real radar pulses |
| Comparator ADCMP604 | Wired by coax: trip point about 0 ± 4 mV; every 1 kHz pulse (500 µs on) caught for any threshold from +6 to +258 mV under a 263 mV pulse | Oscillated at 27–94 MHz with probes and long leads on its inputs | Pulses of 50 ns–2 µs; pulses as small as the weakest radar's ≈20 mV; LVDS into the FPGA |
| Limiting amps, 2 × P103 + 4 × P162 | Detector reading independent of level down to −61 dBm at the Pluto | ≈118 dB of gain in a row, in separate metal boxes. Adding the two P103s (31 dB) lowered the limit by only ≈3 dB | The chips a PCB would use |
| **Phase detector** ZX05-30W-S+, 24.7 cm arm difference | **±2 MHz over 1062–1431 MHz**, −36 to −54 dBm | Section 5, points 1 to 3 | Any other delay with pads; short pulses; temperature |
| Op-amp OPA2356 + ADC AD9280 | 1089–1291 MHz, −36 to −58 dBm. Steady tone: within ±0.8 MHz of the true frequency averaged over 19 passes, 0.8 MHz rms for one long reading. With only 680 ns of samples, one radar pulse: 2.35 MHz rms. One ADC code is 1.5–2 MHz | The top is the op-amp's supply rail, not the detector | |
| ADC accuracy in one pulse | 680 ns of a steady tone reads to 2.35 MHz rms | A best case: no pulse start-up in it | A real pulse |
| VCO CVCO55BE-0800-1600 | 1.0–1.2 GHz at 4.83–7.75 V, 26 ns delay, repeats to 11 kHz | Shifts 1.5–16 MHz when its load changes | Keyed into the real mixer |
| DAC → VCO drive | Not built. The DAC alone reaches 940 MHz | The VCO needs 4.8–7.9 V for 1.0–1.2 GHz, 6.2–9.2 V for 1.09–1.29 GHz | Everything |
| Keying switch ADG901 | 1.0 dB loss; blocks 33 / 31.8 / 30.5 dB at 1.0 / 1.1 / 1.2 GHz; keyed every 10 ms without a miss | Its control pin must stay under VDD + 0.3 V (2.8 V at 2.5 V supply) [D] | Switching speed; keying at racon speed (a dot is ≈8.5 µs) |
| TX mixer, image filter, power amp | Nothing tested | | Everything |

Full table with dates and links: [ALL_RESULTS.md, section 2](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#2-status-of-every-part).
Theory against measurement: [section 4](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#4-theory-against-measurement-every-part).

## 5. What surprised us

1. **Reflections from the phase detector's mixer.** Without pads they crossed the splitter and added a ripple that hid the delay line, whatever the arm lengths. With 10 dB pads at both ports the ripple was gone.
   No other pad value was compared in the final setup [M].
2. **The delay was shorter than we expected.** 24.7 cm of extra cable behaved like 1.013 ns [M]. We expected 1.18 ns, but that assumed a velocity factor of 0.70; the cable type is not known.
3. **The detector's curve moves.** 2–7 mV between sessions, and 1.8 MHz overnight [M]. The cause is guessed to be temperature [U].
4. **Interference lines at 1.18 and 1.25 MHz** were the largest error when reading one pulse [M]. The source was never found.
5. **The comparator stopped oscillating** when probes, series parts and long leads were all removed at once, so which one caused it is not known [M].
6. **With one IF amplifier, the weakest radar (−50 dBm) gives about 20 mV** at the envelope detector, and the comparator threshold was also 20 mV [C].
7. **LO leakage in the transmit path** would be about +11 dBm at 8.3 GHz with our parts, all the time [C].

More, with the evidence: [ALL_RESULTS.md, section 3](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#3-design-decisions-rules-and-open-questions). Per part: [envelope detector](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/envelope_detector/PCB-NOTES.md),
[comparator](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/comparator/PCB-NOTES.md), [keying switch](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/keying_switch/PCB-NOTES.md).

## 6. Time for one reply

Our own estimate from the end of the radar pulse to a reply on the right frequency [C]: **486 ns** with our bench parts (the converters' and the VCO's delays are measured; 125 ns for the VCO's drive, which was never built, is a guess), and **294 ns** with faster ones.
With the analog input of the ECP5-2ADC-2DAC board, where a step from its own DAC takes 22 ns to rise at the ADC ([its fault list, row 21](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/main/bringup/REVB.md)), 294 becomes about 340 ns.
Step by step: [time budget](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/design/pcb_design_tradeoffs_sorin_claude_20261210/README.md#7-time-budget-650-ns). The loop was never closed, so none of this was measured end to end.

## 7. Recordings you can test a design against

Every other data file, searchable, with Python that loads it: [DATA_INDEX.md](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/DATA_INDEX.md).

| What | Where | Note |
|---|---|---|
| Furuno radar, one full rotation, raw I/Q, SM200B, 9 Nov | [furuno_raw_iq_one_rotation_9nov_15m](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/furuno_raw_iq_one_rotation_9nov_15m) | 1 GB, in git, with a README |
| Furuno pulses, 25 Oct | [radar_test](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/radar_test/README.md) | Pulse ≈680 ns at 9.4 GHz |
| SeaBeacon 2 answering the Furuno, 8925 replies, 9 Nov | [radar_test/racon](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/racon), results in [section 10.4](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#104-seabeacon-2-racon-what-the-jacon-must-copy) | Only 23 % of its replies were within ±1.5 MHz. Raw files (296 GB) are on Sorin's computer and a 4 TB drive: ask |
| Phase detector, every reading, and lookup tables per setup | [lut_per_setup](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/phase_detector_calibration/lut_per_setup) | Use `pad10hfp2`. Each table holds only for its own cables and pads |
| VCO voltage → frequency | [vco](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/vco/README.md) | One unit |

## 8. What nobody has measured

1. One real radar pulse of 50 ns to 2 µs read to ±1.5 MHz, after silence. One old test (1 Nov) sent Furuno pulses to the phase detector: flat top near 195 mV, where a steady tone at that frequency had given 243 mV. Why is not known.
2. The phase detector with a longer delay, over the whole band chosen.
3. Anything at 9 GHz on the transmit side.
4. The LO at full power at both mixers.
5. How well the transmit antenna is isolated from the receive antenna; the antennas' gains.
6. Anything against temperature (the SeaBeacon 2 is rated −40 to +70 °C).
7. The VCO's frequency over a whole reply, keyed into the real mixer.
8. False triggers from real front-end noise.

Full list: [ALL_RESULTS.md, section 12](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#12-what-nobody-knows-yet).

## 9. Not settled, and not ours to settle

- Whether S band is needed, the antennas, and how far the buoy tilts: the sponsor (Panthalassa) has not said.
- How many antennas: 3 or 4 per band around the radome was mentioned on 10 Dec, not decided.
- What was discussed with Prof. Gallicchio on 10 Dec, not decided: the limiter, LNA, image filter, power amplifier and antennas may stay off the first board as connectorized parts;
  the first board would hold at least one X-band and one S-band channel; every stage should be testable without disturbing it, perhaps with a test version of the board.
- We have no S-band radar. The ADALM-Pluto can make test pulses at 2.9–3.1 GHz [D].
- Whether the standard counts its 0.7 µs from the start or the end of the pulse: it does not say.
- Signal levels in [simulations](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/simulations/README.md) and the old power tables are out of date: they assume +3 dBm from the PLL, and we estimate about −16 dBm.
