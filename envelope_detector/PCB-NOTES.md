# Envelope detector (ADL5511): what the bench taught us for the PCB

> **⚠️ DRAFT: TO REVIEW.** Written by Claude for Sofia on 1 Dec 2026; rearranged on 9 Dec 2026 to follow `design/part_writeup_guide.md`, with each number checked against the bench notes and the datasheet. Not yet reviewed by the team.

*These results are for the chip on its evaluation board, with its connectors, traces and extra components. The same chip on our PCB may behave differently.*

## 1. What it does

Turns the 1.0–1.2 GHz IF signal into a voltage that follows its strength (VENV). The comparator compares that voltage with a
threshold to decide "radar pulse present". Datasheet: `datasheets/ADL5511.pdf` (Rev. E); board: `datasheets/ADL5511-EVALZ_user_guide_UG-312.pdf`.

## 2. PCB decision

**Chip: ADL5511** (ADL5511ACPZ, 16-lead LFCSP, 3 × 3 mm, the only package). It is in the drawing and it passed our tests; the team has not
formally confirmed it for the PCB.

## 3. Key findings

| Finding | Number and conditions | Applies to |
|---|---|---|
| Useful input range | −30 to 0 dBm measured (0 dBm was the Pluto's limit; the chip is rated to +17 dBm) | **PCB** |
| Gain | 1.47–1.51 V/V from −10 to 0 dBm, 1.1 GHz, CW | **PCB** |
| Weak signals read low | below about −15 dBm, VENV falls under the straight line: about 2 dB low at −20 dBm, 5 dB low at −30 dBm. Choose thresholds from the measured curve | **PCB** |
| Flat over the band | within 0.1 dB from 1.0 to 1.2 GHz: the **detector alone** gives the same VENV for the same IF level anywhere in that band. The chain ahead of it is not flat: with one ZX60-P162LN+ a −50 dBm radar gives about 22 mV at 1.0 GHz and 17 mV at 1.2 GHz [C, `comparator/PCB-NOTES.md` item 3], so the threshold's margin changes across the band. Which radar frequencies land on 1.0–1.2 GHz depends on the LO, now open (12 Dec) | **PCB** for the detector |
| Idle level | about 1.14 V with no RF. It fell about 10 mV while warming up (1.148 → 1.138 V), then stayed within 1–2.4 mV | **PCB** |
| Pulses | 10 and 100 µs pulses reach the CW level within 1–3 %, none missed; between pulses VENV is back within 3.5 mV of idle | **PCB** for pulses this long |
| Noise with no signal | about 2 mV rms, as read by the CGR-201 (good to a few mV) | **unknown**: much of it may be the CGR-201 |
| 400 kHz ripple, 13.7 mV at 0 dBm | came from the Pluto test source | **bench only** |

**Threshold above idle → power that trips it** (1.1 GHz, CW, 26 Oct; pulses agree within 1–3 %):

| Threshold | +10 mV | +20 mV | +50 mV | +100 mV | +200 mV |
|---|---|---|---|---|---|
| Trips at | −25.5 dBm | **−21.5 dBm** | −15.5 dBm | −10.4 dBm | −4.5 dBm |

**What this means for the board:**

1. **Put a pad in front of the detector.** The strongest signal is estimated at about +14 dBm (either IF amp: the ZX60-P162LN+ stops near
   +20 dBm, and the splitter takes 6 dB). That is close to the +17 dBm rating and the +19 dBm absolute maximum. The level has not been measured.
2. **Make the threshold follow the idle level,** for example by deriving it from the EREF pin, which drifts together with VENV.
3. **Never load VENV with 50 Ω.** It idles at 1.14 V and can drive 15 mA; 50 Ω would draw about 22 mA.

## 4. Differences from the datasheet

| | Datasheet (typical) | Measured | Conditions |
|---|---|---|---|
| Supply current | 21.5 mA | 17 mA, 20 mA with RF | 5.00 V |
| EREF | 1.1 V | 1.138–1.148 V | no RF |
| VRMS with no RF | 23 mV | 31–32 mV | no RF |
| VENV gain | 1.46–1.50 V/V | 1.47–1.51 V/V | −10 to 0 dBm, 1.1 GHz |
| VENV rise at −20 dBm | 26 mV | 25.6 mV | 1.1 GHz |

## 5. Known failures

**The output stays high after the RF stops.**
- What happened: with a +20 mV threshold, the comparator's output stayed high 0.25–0.65 µs (median about 0.45 µs) after the RF went off (Pluto, 1.1 GHz, 0 dBm, 30 Nov).
- Cause: *Unverified: it could be the detector's fall, the comparator, the Pluto's own edge (0.65 µs), or VENV driving far more than its 10 pF limit through coax (section 6); nobody has looked at VENV on a fast scope.*
- Fix: none yet.
- For the PCB: do not count on separating pulses less than about 1 µs apart until this is understood.
- Data: `comparator/COMPARATOR-TEST-C-SOFIA.md`, result 4.

**The idle level moved about 9 mV between two sources.**
- What happened: read through the comparator, idle was about 9 mV lower with the Pluto connected than with the WB-SG1, both with RF off (30 Nov).
- Cause: *Unverified: drift of the threshold generator, or a real change in VENV.*
- For the PCB: another reason to make the threshold follow the idle level. 9 mV is almost half of a +20 mV threshold.
- Data: `comparator/COMPARATOR-BENCH-NOTES-SOFIA.md`, 30 Nov 19:54.

The other problems in Test A were the measurement, not the chip (a loose RF cable, the Pluto's ripple); they are in `ED-TEST-RESULTS.md`.

## 6. Circuit around the chip

What the evaluation board has (datasheet Table 5), which is the circuit we tested:

| Where | Parts |
|---|---|
| RF input | 75 Ω to ground, then 100 pF in series into RFIN. The 75 Ω and the chip's own input make 50 Ω |
| Supply (VPOS) | 100 pF and 0.1 µF, as close to the pin as possible |
| FLT4 (VRMS averaging) | 0.1 µF to the supply |
| FLT1 | 100 pF to ground |
| FLT2, FLT3 | nothing fitted. The datasheet asks for extra capacitors below 1 GHz; our tests (1.0–1.2 GHz) start right at 1.0 GHz, and the PCB's IF band is open (12 Dec), so fit them if it goes lower |
| VENV | 0 Ω in series, with an empty place for a capacitor (R19, C8) |
| ENBL | high = on |

- VENV: at least 500 Ω and at most 10 pF of load [D], so a short trace straight to the comparator. **On the bench it was far over that:** VENV ran through coax into the CGR-201 and the comparator (on the order of 100 pF per metre of coax [U]), so our pulse edges may be slower than a PCB's (see section 5).
- Keep the R19/C8 places on the PCB: they allow a low-pass filter on VENV if the comparator needs one.
- Exposed pad to ground. Leave the NC pins (6, 7, 8, 12, 13) unconnected.

## 7. Power

- **5 V** (4.75–5.25 V; absolute maximum 5.5 V), 17–20 mA measured. The datasheet gives 44 mA at +15 dBm.
- If ENBL is tied straight to the supply, the supply must rise in under 20 ms.
- **On after the comparator, off before it:** VENV at 1.14 V is more than an unpowered comparator input can take (0.5 V).

## 8. Tests done

| Test | Setup | Notes |
|---|---|---|
| CW sweep, 1.1 GHz, 26 Oct | Pluto → board → CGR-201 (VENV), DMM (VRMS, EREF); E3630A supply | `ED-TEST-RESULTS.md` |
| Band edges 1.0 and 1.2 GHz; 10 and 100 µs pulses; ripple, 1 Nov | a different Pluto; VENV and VRMS on the CGR-201 | `ED-TEST-RESULTS.md`, session 2 |
| Detector → comparator, 30 Nov | WB-SG1, then Pluto, 1.1 GHz | `comparator/COMPARATOR-TEST-C-SOFIA.md` |

## 9. Open questions

- The strongest and weakest real signal at the detector, and so the size of the pad. Estimate for the weakest (a −50 dBm radar, one ZX60-P162LN+, no pad before the LNA): about −21 dBm,
  or 22 mV at 1.0 GHz and 17 mV at 1.2 GHz, right at the +20 mV threshold. Not measured; see `design/cross_block_pcb_rules.md`.
- Real radar pulses (50 ns to 1.2 µs): not tested. Our sources' edges were about 0.5 µs, the CGR-201 is also too slow, and the chip's 4 ns rise was never seen.
- Where the 0.45 µs after RF off comes from.
- Above 0 dBm: not tested.
