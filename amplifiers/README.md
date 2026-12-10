# amplifiers/: LNA and IF amp

Blocks: **LNA** (after the limiter) and **IF amp** (after the RX mixer). Two more amplifiers have their own place: the LO buffer in `lo_buffer_test/`,
and the limiting amplifier in front of the phase detector in `phase_detector_calibration/`.

- **Datasheets:** [ZX60-5123LN+](../datasheets/ZX60-5123LN+.pdf) (LNA); [ZX60-P103LN+](../datasheets/ZX60-P103LN+.pdf), [ZX60-P162LN+](../datasheets/ZX60-P162LN+.pdf), [ZX60-2534MA+](../datasheets/ZX60-2534MA+.pdf) (IF amp candidates).
- **Who and when:** LNA: supply current 12 Oct 2026; over the air by Sorin (with Claude), 25 and 26 Oct 2026. IF amp: not tested on its own.
- **Data and plots, not moved:** radar tests 10, 18, 26a to 28 in `radar_test/test_log.md`.
- **Raw data:** the recordings stay with the radar tests, in `radar_test/`.
- **PCB notes:** not written yet.

---

*Below: the website's text, copied word for word on 9 Dec 2026. Edit it in `site/tabs/content_parts.py` (`LNA`, `IFAMP`), not here; if the two ever differ, the website is the newer one.*

## LNA

Mini-Circuits ZX60-5123LN+. First amplifier after the antenna and limiter. 9.3–9.5 GHz.

### Specs

| Quantity | Min | Typical | Max | Unit |
|---|---|---|---|---|
| Frequency range | 5.5 | — | 12.5 | GHz |
| Gain | 19.0 | 22.0 | — | dB |
| Gain flatness | — | ±0.6 | — | dB |
| Noise figure | — | 1.4 | — | dB |
| Output power at 1 dB compression | — | +17.0 | — | dBm |
| Output IP3 | — | +29.5 | — | dBm |
| Input return loss | — | 10.5 | — | dB |
| Output return loss | — | 14.0 | — | dB |
| Supply voltage | +5 | +6 | +10 | V |
| Supply current | — | 80 | 95 | mA |
| RF input power, absolute max | — | — | +15 (31.6 mW, 1.26 V rms) | dBm |
| Supply voltage, absolute max | — | — | +12.0 | V |
| Power dissipation, absolute max | — | — | 1.2 | W |

> The design drawing says “12 V DC operating voltage”. The datasheet operating range is 5 to 10 V, typical 6 V. 12 V is the absolute maximum. Run it at 6 V.

[Datasheet](../datasheets/ZX60-5123LN+.pdf). Connectors: SMA female in and out. Internal regulator, reverse-voltage protected.

### Expected behavior

- Draws about 80 mA at 6 V.
- Adds 22 dB at 9.3–9.5 GHz, flat within ±0.6 dB.
- Weak radar: −50 dBm in gives −28 dBm out.
- Strong radar: −10 dBm in gives +12 dBm out. This is below the +17 dBm compression point.
- Gain starts to drop when the output reaches +17 dBm, which is an input of about −4 dBm.
- With the input terminated in 50 Ω, output noise is about −150.6 dBm/Hz.

$$
P_\text{out} = P_\text{in} + G \qquad N_\text{out} = -174\ \text{dBm/Hz} + NF + G = -174 + 1.4 + 22 = -150.6\ \text{dBm/Hz}
$$

### Test plan

Needs a 9.3–9.5 GHz source, the SM200B, fixed attenuators good to 10 GHz, and a supply set to 6.0 V with a 120 mA current limit.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Supply current | LNA powered, input and output on 50 Ω loads | set 6.0 V; read the current | nothing | 80 mA | under 95 mA |
| 2 | Gain vs frequency | source → attenuators (so input is −30 dBm) → LNA → 20 dB attenuator → SM200B | connect; then remove the LNA for the reference run | sweep 9.3–9.5 GHz with and without the LNA; subtract | 22 dB | 19 dB or more; flat within ±1 dB |
| 3 | Compression | same | swap attenuators so the input steps from −30 to −2 dBm | read output at each step; find where gain is 1 dB below its low-power value | +17 dBm out | +15 dBm or more |
| 4 | Noise figure | 50 Ω load → LNA → SM200B, no attenuator | connect | read noise density at 9.4 GHz with the LNA on and off | 1.4 dB (−150.6 dBm/Hz out) | under 2.5 dB. Only valid if the SM200B floor is well below −150 dBm/Hz |
| 5 | Stray signals | same as 4 | nothing | sweep 1–20 GHz | noise only | no lines above the noise |

> Never put more than +15 dBm into the LNA. In test 3 stop at 0 dBm input. Keep the 20 dB attenuator on the output whenever the SM200B is connected.

### Results

| Test | Result | Expected | Pass? | Date |
|---|---|---|---|---|
| 1. Supply current | 0.08 A at 6.0 V | 80 mA, max 95 mA | pass | 12 Oct |
| 2. Gain vs frequency | partial: one frequency (9.4047 GHz), over the air from the radar: ≈ 23 dB (±2 dB) | 22 dB | pass at 9.4 GHz | 26 Oct |
| 3. Compression | not run | +17 dBm out |  |  |
| 4. Noise figure | not run | 1.4 dB |  |  |
| 5. Stray signals | not run | none |  |  |

Test 1: read from the display of an Agilent E3630A supply, 6 V output. Input and output each had a 50 Ω termination. The display reads to 0.01 A, so the current is between 75 and 85 mA.

#### Over the air with the Furuno radar, 25 and 26 Oct (Radar tab test numbers)

| Test | Chain | Distance | SM200B (max) | Result | Date |
|---|---|---|---|---|---|
| 10 | open cable → LNA (6 V, 0.08 A) → 29 dB | 11.3 m | nothing on screen | USB dropout of the SM200B, not the LNA. Current 0.08 A matched the datasheet. No damage. | 25 Oct |
| 18 | Vivaldi → limiter → LNA **unpowered** → 29 dB | 3.96 m | −10 dBm (Sorin) | Not powered: the limiter can pass +17 dBm, above the LNA’s +15 dBm absolute max input. A 10 dB pad was added before the LNA. | 26 Oct |
| 26a | 50 Ω load → limiter → 10 dB → LNA off → 29 dB | 11.5 m | −31 dBm (Sorin) | leak floor, same as the load alone | 26 Oct |
| 26b | same, LNA on | 11.5 m | −28 dBm (Sorin) | +3 dB: radar pickup before the LNA, amplified, about equals the leak after it. No oscillation. | 26 Oct |
| 26c | 50 Ω load → limiter → 20 dB → LNA on → 19 dB | 11.5 m | −24.06 dBm (Sorin) | leak floor for tests 27 and 28 | 26 Oct |
| 27 | Vivaldi → limiter → 20 dB → LNA on → 19 dB | 11.5 m | **−7.94 dBm** (Spike) | LNA output +11.1 dBm. Input ≈ −12.1 dBm (antenna +8.7 dBm from test 7, −0.8 dB limiter, −20 dB pad). **Gain ≈ 23 dB** (datasheet 22). 16 dB over the leak floor. Linear: input 7 dB under the compression point. | 26 Oct |
| 28 | same, LNA off | 11.5 m | −25.85 dBm (Spike) | 17.9 dB below test 27. At the leak floor, so 17.9 dB is only a lower bound on the on/off difference. | 26 Oct |

> Rules learned: at least 10 dB of pad between the limiter and the LNA (limiter output up to +17 dBm, LNA absolute max input +15 dBm). At 11.5 m from this radar, 20 dB before the LNA keeps it linear. Always measure the leak floor (a 50 Ω load in place of the antenna) for the same wiring first.

## IF amp

Amplifies the 1.0–1.2 GHz signal after the RX mixer. Three candidates.

### Specs

| Quantity | ZX60-P103LN+ | ZX60-2534MA-S+ | ZX60-P162LN+ |
|---|---|---|---|
| Frequency range | 50–3000 MHz | 500–2500 MHz | 700–1600 MHz |
| Gain at 1.0 GHz, typical | 15.6 dB (min 13.5) | 43.5 dB | 22.5 dB (min 20.9, max 24.5) |
| Gain at 1.1–1.3 GHz | between 15.6 (1 GHz) and 10.0 (2 GHz) | 43.7 to 43.8 dB | 20.5 dB at 1.3 GHz |
| Noise figure at 1 GHz | 0.5 dB | 2.3 dB | 0.52 dB (max 0.95) |
| Output at 1 dB compression, 1 GHz | +22.4 dBm | +19.2 dBm | +19.9 dBm (min +17.5) |
| Output IP3 at 1 GHz | +39.4 dBm | +16 dBm | +29.9 dBm |
| Input VSWR at 1 GHz | 1.65 | 1.71 | 1.19 |
| Output VSWR at 1 GHz | 1.47 | 1.20 | 1.38 |
| Supply voltage | 5.0 V | 5.0 V (or 2.8 V) | 4.0 V (3.8 to 4.2) |
| Supply current | 95 mA (max 120) | 170 mA (max 190) | 52 mA (44 to 60) |
| Supply voltage, absolute max | 5.5 V | 7 V | 5.5 V |
| **RF input, absolute max** | **+21 dBm** (126 mW, 2.51 V rms) | **−15 dBm** (0.032 mW, 0.040 V rms) | **+25 dBm** (316 mW, 3.98 V rms) |
| Power dissipation, absolute max | — | 0.5 W | — |
| Datasheet | [PDF](../datasheets/ZX60-P103LN+.pdf) | [PDF](../datasheets/ZX60-2534MA+.pdf) | [PDF](../datasheets/ZX60-P162LN+.pdf) |

> The ZX60-2534MA-S+ is damaged by more than −15 dBm at its input. The design drawing gives the IF level as −37 to +3 dBm. A strong radar would destroy it. It also compresses once its input passes about −24 dBm.

### Expected behavior

|  | ZX60-P103LN+ | ZX60-2534MA-S+ |
|---|---|---|
| Weak radar, −36 dBm in | −20 dBm out | +7.5 dBm out |
| Strong radar, +3 dBm in | +18.6 dBm out, below compression | input is 18 dB over the damage limit |
| Input where output compresses 1 dB | +7.8 dBm | −23.3 dBm |
| After the IF splitter (−6 dB), strong radar | +12.6 dBm at each output | — |

$$
P_\text{in,1dB} = P_\text{out,1dB} - (G - 1) \qquad \text{P103LN: } 22.4 - 14.6 = +7.8\ \text{dBm} \qquad \text{2534MA: } 19.2 - 42.5 = -23.3\ \text{dBm}
$$

- The P103LN handles the whole −37 to +3 dBm range without damage or compression.
- The 2534MA can only be used where the input is always below −24 dBm.
- The drawing lists the P103LN gain as 13 dB. The datasheet gives 15.6 dB typical at 1 GHz, 13.5 dB minimum.

### Test plan

Needs the Pluto as a 1.0–1.2 GHz source, the SSA3021X or SM200B, and fixed attenuators. Measure the Pluto output level first with nothing else connected.

#### ZX60-P103LN+

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Supply current | amp powered, input and output on 50 Ω loads | set 5.0 V, limit 150 mA; read the current | nothing | 95 mA | under 120 mA |
| 2 | Gain vs frequency | Pluto → 30 dB attenuator → amp → 20 dB attenuator → analyzer | connect; then remove the amp for the reference run | step 1.0–1.2 GHz with and without the amp; subtract | 15.6 dB at 1.0 GHz, about 14.5 dB at 1.2 GHz | 13.5 dB or more at 1.0 GHz |
| 3 | Compression | Pluto → attenuator → amp → 20 dB attenuator → analyzer | swap input attenuators so the input steps from −20 to +9 dBm | read output at each step | +22.4 dBm out, at +7.8 dBm in | +20 dBm or more |

#### ZX60-2534MA-S+

> Keep at least 40 dB of attenuation between the Pluto and this amp at all times. Its input limit is −15 dBm and the Pluto can put out +11 dBm.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Supply current | amp powered, input and output on 50 Ω loads | set 5.0 V, limit 220 mA; read the current | nothing | 170 mA | under 190 mA |
| 2 | Gain vs frequency | Pluto → 60 dB attenuation (input −50 dBm) → amp → 30 dB attenuator → analyzer | connect; then remove the amp for the reference run | step 1.0–1.2 GHz with and without the amp; subtract | 43.5 to 43.7 dB | 38 dB or more |
| 3 | Compression | same, less input attenuation | swap attenuators so the input steps from −50 to −20 dBm. Do not go above −20 dBm. | read output at each step | +19 dBm out, at about −23 dBm in | +17 dBm or more |

### Results

None of the tests above has been run on a single amp. In the detector chain, in the RF limiting amp position: 3 x ZX60-P103LN+ (Radar tab, test 41 on) and 4 x ZX60-P162LN+ (test 50 on). See [Look up tables](https://panthalassa-racon.github.io/Panthalassa-Clinic-Team/#lut-p162).
