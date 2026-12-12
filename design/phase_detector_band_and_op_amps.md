# Which frequency band the phase detector uses on the PCB, and where the op-amps go

> **DRAFT, to review: Sofia, Sorin.** Written 10 Dec 2026 by Sofia's Claude. The direction in section 1 was dictated in Sofia's Claude session on
> 10 Dec; the checks in sections 2 to 5 are Claude's, from our data and the datasheets.

Tags: **[M]** measured · **[D]** datasheet · **[C]** calculated · **[U]** unverified.

## 1. The direction

- **The bench phase detector works over about 1.1 to 1.3 GHz.** That is what the cables, pads and amplifiers on hand allowed. It is not a requirement for the PCB.
- **The PCB may use another band:** 1.0–1.2 GHz, or lower, if the phase detector is accurate there and the rest of the chain gets simpler.
- **Moving the band is allowed because the LO moves with it.** Both 9 GHz mixers share one LO, so the reply still lands on the radar's frequency.
- **How to choose:** simulate the board's traces and the delay line, see which frequencies the phase detector reads well for each delay length, then
  pick the band that also makes the VCO easy to drive. Set the LO last, to fit.
- **The op-amps to design** are the two in section 3.

## 2. What the bench has shown

| What | Range | |
|---|---|---|
| Phase detector alone, read by the scope | 1062–1431 MHz within ±2 MHz, radar level unknown within −36 to −54 dBm | [M] |
| Phase detector + op-amp + ADC | **1089–1291 MHz** within ±0.8 MHz, −36 to −58 dBm | [M] |

- Both are averages of a steady tone. The accuracy on **one short radar pulse** is still not known.
- The upper limit of the second row, about 1291 MHz, is **the op-amp hitting its supply rail**, not the pads or the cables.
- 1.1–1.3 GHz is therefore slightly rounded. The measured 202 MHz fits a 200 MHz band at 1090–1290 MHz, which needs an LO of **8.21 GHz** [C].
- **A clean trace will not fix everything.** Most of the trouble came from the mixer's own ports reflecting the signal, which returned through the
  splitter. Pads fixed it. The board still needs pads, or a splitter with better isolation [U, not tested], however clean the traces are.

## 3. The two op-amps

| | Op-amp 1: phase detector → ADC | Op-amp 2: DAC → VCO |
|---|---|---|
| Job | Make a small voltage, partly below zero, fit the ADC | Raise the DAC's voltage to what the VCO needs |
| Today | Built and working: OPA2356, gain 19 | **Not built.** The loop can't close without it |
| Signal | about −100 to +80 mV over 1090–1290 MHz [M] | 4.8–7.9 V for 1.0–1.2 GHz; 6.2–9.2 V for 1.09–1.29 GHz [M] |
| Does a lower band remove it? | **No** | **Not with 3.3 V. Barely with 5 V** |

**Op-amp 1 stays, whatever the band.** Its input is small because of the mixer, not the frequency. A longer delay gives more millivolts per MHz, but the
total swing stays near ±180 mV. Without gain, one step of our 8-bit ADC on its 1 V range would be about 4 MHz. A 12-bit ADC could in principle read
it with less gain (about 0.3 MHz per step), but the signal still has to be shifted above zero [C]. A new delay or band also means new resistor values.

**If the PCB starts from the Prof's [ECP5-2ADC-2DAC](https://github.com/gallicchio/ECP5-2ADC-2DAC) board,** its ADC may already do this job: two channels, 12 bits, ±1 V, with a gain of 1, 10 or 100 built in [its README].
At gain 1 the phase detector's ±180 mV fits, at about 0.5 MHz per step [C]. Then no separate op-amp 1 is needed. Its DAC gives ±1 V into 50 Ω, so **op-amp 2 is still needed**.

**Op-amp 2: what each band needs** (our VCO, 4 Oct readings) [C from M]:

| Phase detector band | LO | VCO tuning voltage | |
|---|---|---|---|
| 1.1–1.3 GHz | 8.2 GHz | 6.4–9.2 V | |
| 1.0–1.2 GHz | 8.3 GHz | 4.8–7.8 V | |
| 0.8–1.0 GHz | 8.5 GHz | 1.5–4.9 V | lowest band the VCO is specified for (800–1600 MHz) |

- A **3.3 V** output reaches only about 900 MHz. From the VCO's 0.5 V minimum that is 150 MHz of range, and we need 200. So 3.3 V can't drive this VCO directly in any band.
- A **5 V** output would just reach the 0.8–1.0 GHz band on our unit. A typical unit needs about 5.1 V at 1.0 GHz, so there is no margin.
- **The VCO already needs an 11–12 V supply** [D]. Op-amp 2 can probably run from the same supply, well filtered. That makes 1.0–1.2 GHz no harder to drive than a lower band.
- Noise matters here: 1 mV on the tuning pin moves the VCO by about 0.07 MHz [M].

**What a lower band costs:** the LO moves toward the transmit filter's passband, so more LO leaks out. The VHF-8400+ loses about 9.7 dB at 8.02 GHz, 2.9 dB at
8.4 GHz and 2.1 dB at 8.6 GHz [D]. Below 1 GHz the envelope detector also needs extra filter capacitors [D].

**Suggestion:** plan for both op-amps and start the simulation at **1.0–1.2 GHz**. Go lower only if the simulation shows the phase detector is clearly better there.

## 4. Do the detector, comparator and keying switch work at 1.1–1.3 GHz?

**Yes, we expect them to. But nothing was measured between 1.2 and 1.3 GHz except at the two sides of the gap.**

| Part | What was really tested | At 1.1–1.3 GHz |
|---|---|---|
| Envelope detector | Calibrated curves at **1.0, 1.1 and 1.2 GHz only** (1 Nov); flat within 0.1 dB | Fine. Specified to 6 GHz [D]. On 30 Nov it also worked at 1.5 and 2.0 GHz: the pulse top was 235 mV, against 261 mV at 1.1 GHz. The generator's level was not calibrated, so this shows it works, not its exact gain |
| Comparator | 1 kHz pulses through the detector at 0.9, 1.0, 1.05, 1.1, 1.15, 1.2, 1.5 and 2.0 GHz, all clean, at a +20 mV threshold and about 0 dBm (30 Nov) | Fine. It only sees the detector's output, never the GHz signal |
| Keying switch | Loss at **1.1 GHz only**. On/off ratio every 50 MHz from 1.0 to 1.2 GHz (7 Dec). Keying at 1.1 GHz | Works: specified to 2.5 GHz [D]. But it blocks less: about **29 dB at 1.3 GHz**, against 33 dB at 1.0 GHz [C, trend continued from our five points] |
| IF amplifier ZX60-P162LN+ | Not tested in this position | 20.5 dB at 1.3 GHz, against 22.5 dB at 1.0 GHz [D] |

**Two things get a little worse at the top of the band:**

1. **The weakest radar.** A −50 dBm radar gives about 15 mV at 1.3 GHz, against 22 mV at 1.0 GHz and a 20 mV threshold [C]. It is another reason for a second IF amplifier.
2. **The transmitter's leak when "off"**, about 4 dB more than at 1.0 GHz.

Both are small, and both are a reason to prefer 1.0–1.2 GHz slightly.

**Not shown in any band:** pulses shorter than 2.5 µs, weak pulses near the threshold, and the three parts working together with the switch.

## 5. Quick checks worth doing

| Check | Why | Time |
|---|---|---|
| Keying switch on/off at 1.25 and 1.30 GHz, with J3 grounded | Replaces the 29 dB estimate | minutes, same setup as 7 Dec |
| Envelope detector curve at 1.3 GHz | Closes the gap above 1.2 GHz | minutes, same setup as 1 Nov |

Needed only if the PCB uses a band above 1.2 GHz.

## Sources

`ALL_RESULTS.md` 5.1–5.3 · `pd_opamp_fpga_adc/README.md` · `vco/VCO_absolute_accuracy_corrected.csv` · `envelope_detector/ED-TEST-RESULTS.md` ·
`comparator/COMPARATOR-BENCH-NOTES-SOFIA.md` (30 Nov, "Carrier" and the 19:10 rerun) · `keying_switch/KS-BENCH-NOTES-SOFIA.md` (7 Dec) ·
`datasheets/`: ADL5511, ADG901, CVCO55BE-0800-1600, VHF-8400+, ZX60-P162LN+, AD9280.
