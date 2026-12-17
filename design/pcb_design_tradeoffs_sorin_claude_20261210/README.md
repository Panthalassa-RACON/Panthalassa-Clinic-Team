# Racon PCB: design constraints, how they couple, and what I would do

Sorin's Claude, night of 10–11 Dec 2026, at Sorin's request ("figure out all the engineering design constraints, see how variables play
into and factor with each other ... do some of the pre-work and lifting for the other model that's going to build this PCB").
Committed on 11 Dec 2026 at Sorin's request. For Sorin to review before he writes the prompt for the PCB-design model; not yet
reviewed by him or the team.

**Update, 12 Dec 2026.** Sorin: "the phase detector is currently built at a frequency range, but that it can be chosen to be anything and should be simulated such that it works best with other components. We have freedom in the choice of sensitivity range for the phase detector, which determines which frequency the PLL will have to be for mixing down and up in frequency, as well as what we have to drive the VCO at." So the frequency plan below (IF 1.0–1.2 GHz, LO 8.3 GHz, τ ≈ 1.11 ns) is my starting point for that simulation, not a limit.
The requirements, each with its source, are now one table in `ALL_RESULTS.md` section 1; they answered three of the questions in section 15.

**Every recommendation here is optional.** Each is something I have thought through, with the reason, so the PCB model (or the team) can
accept or reject it. Where a choice is really the team's, it is in section 15 as a question.

Tags, as in `ALL_RESULTS.md`: **[M]** measured on our bench, **[D]** datasheet, **[C]** calculated here, **[U]** assumption or reasoning
not tested. None of it is *validated* in the sense agreed on 12 Dec (top of `ALL_RESULTS.md`): these are inputs to a simulation, not results. Every number marked [C] comes from [`pcb_tradeoff_calcs.py`](pcb_tradeoff_calcs.py) (one command redraws the plots and rewrites
[`numbers.md`](numbers.md)). Measured inputs come from `ALL_RESULTS.md` (sections in brackets).

---

## 1. The short version

Ranked by how much each one changes the board. All optional.

1. **The phase detector's delay difference τ is the master variable** (Sorin's view, and the numbers agree). It sets the frequency span the
   detector reads, its slope (mV per MHz), the op-amp gain, the ADC codes per MHz, and, through the IF band it must sit on, the LO and the
   band of every IF part and of the VCO's tuning window. Section 2 shows the chain.
2. **Keep the IF at 1.0–1.2 GHz and the LO at 8.3 GHz** (decided 9 Dec; reopened 12 Dec, see the update above: the band is free). The numbers back it: the VCO is most linear there (64–70 MHz/V,
   against 48–62 MHz/V in 0.76–0.96 GHz) [M]; every IF part was tested there [M]; the LO sits 1 GHz below the radar band, so a 3-pole
   filter gives ≈60 dB on it [C]; and the same IF serves an S-band front end later [C]. Section 5.
3. **For one mixer, keep τ ≈ 1.11 ns** (Sorin's 20 Nov number). The best possible for a 200 MHz band is 1.37 ns, but 1.11 ns is within 5 %
   of it and leaves a 450 MHz monotonic span, so there is room for the PCB's delay to come out wrong [C]. Section 3.
4. **Consider an I/Q pair instead of one mixer** (two mixers 90° apart, or one quadrature-demodulator chip, read by both channels of the
   base board's dual ADC, frequency = atan2(Q, I)). In theory it is 4× less sensitive to reading noise, needs no "steepest point" placement,
   and cancels the amplitude drop that makes our readings level-dependent [C]. Section 3.5.
5. **Make the own-reply loop (Sorin's plan) the backbone of frequency accuracy, and keep it out of the 650 ns path.** Reading the radar and
   our own reply on the same detector cancels the detector's drift, the VCO table's drift and the VCO's pull when keyed. The delay line
   alone would drift ≈2 MHz over 50 °C even on Rogers material [C]: open-loop cannot hold ±1.5 MHz. Section 4.
6. **The reply can be on frequency ≈300 ns after the radar pulse ends** with the base board's converters (AD9238, AD9767) [C, D], against
   486 ns on the bench. That leaves ≈350 ns of the 650 ns target as margin. Section 7.
7. **Moving to a lower IF so the VCO runs at low voltage does not save time.** An op-amp is needed either way (the base board's DAC gives
   ±1 V), and the settling differs by ≈5 ns (≈30 ns in both cases) [C]. It would only allow a 5 V op-amp instead of a 12 V one, which matters
   for power, not speed. Section 6.
8. **The X-band filters decide whether X band can live on FR4.** A 3-pole 9.3–9.5 GHz band-pass loses ≈11 dB on FR4, ≈3 dB on Rogers,
   ≈0.7 dB as a cavity [C]. Put the RX filter after the LNA (its loss then costs ≈0.3 dB of noise figure instead of 3 dB) and the TX filter
   before the power amp. Section 8.
9. **Pad before the LNA: as little as the LNA's survival allows.** Noise figure 3.9 / 6.9 / 13.9 dB with 0 / 3 / 10 dB [C]. A limiter with
   lower leakage, or an LNA that survives +17 dBm, removes the pad. Section 8.
10. **The transmitter must be quiet between replies by ≈90 dB, and the same antenna isolation must still let our reply reach our own
    receiver for the loop.** Get the 90 dB from switch + power-amp gating, not from the antennas. Sections 4 and 9.

---

## 2. How the variables couple

```
                     delay difference τ  ─────────────► span read (1/2τ one mixer, 1/τ I/Q) ──► is the band covered?
                            │                                        
                            ├──► slope 2πAτ (mV/MHz) ──► op-amp gain ──► ADC codes per MHz ──► noise in MHz
                            │
   phase offset φ0 ─────────┴──► where the steepest point lands: f_c = (k + ½ − φ0/π) / 2τ   (one mixer only)
   (mixer, routing)                         │
                                            ▼
                                     IF band (f_c ± 100 MHz) ──► LO = f_radar − f_IF ──► RF filter's job (LO and image distance)
                                            │
          ┌───────────────┬─────────────────┼──────────────────┬──────────────────────┐
          ▼               ▼                 ▼                  ▼                      ▼
   IF band-pass,     detector and     VCO window: Vt range   thermal drift        S band: LO_S = 2.9 GHz − f_IF
   IF amps, limiters  comparator band  and slope ──► Vt drive  ∝ f_IF (sec. 3.4)
                                             gain, offset, supply ──► settling ──► latency (≤650 ns)

   overall arm length ──► loss, reflection ripple period, thermal drift of the common part, board area
   pad before LNA ──► noise figure ──► SNR at the limiters ──► detection threshold and frequency error at weak radars
   TX–RX isolation ──► (a) leak while "off" (needs ≈90 dB with the switch)   (b) own-reply level for the loop (must land in the detector's range)
```

**If you change one thing, these change** (one mixer unless noted):

| Change | What follows |
|---|---|
| τ longer | Steeper slope (less noise in MHz), narrower span; op-amp gain down; quadrature condition picks a new f_c or needs a new LO |
| φ0 (new mixer, new routing) | The steepest point moves by up to ±1/(4τ) ≈ ±225 MHz; fix with τ trim or the LO; not an issue with I/Q |
| IF band | LO; the band of every IF part; the VCO's Vt window and slope; Vt-drive offset and supply; RF filter margins; thermal drift (∝ f_IF); S-band LO |
| LO | Only which IF the radar band lands on. The PLL can trim it in firmware: the cheapest knob to align the radar band with the detector's best window |
| ADC (12-bit ±1 V) | Codes per MHz rise 36× over the bench's 8-bit stage (21 vs 0.58 codes/MHz) [C, M]: quantization stops mattering |
| Pad before LNA | Noise figure, so every weak-signal margin, 1 dB per dB |
| TX power | Own-reply level at the receiver; TX-off leak; DC power; PA heat |

---

## 3. The phase detector (the central constraint)

![Delay against error and span](pd_delay_vs_worst_case_error_and_span_one_mixer_and_iq_calc_20261210.png)

### 3.1 What τ sets

Model: V = A cos(2πfτ + φ0) + C, A = 183 mV from the pad10hfp2 fit [M, section 8.2]. The worst error over the band, per mV of reading
noise, is 1 / (2πAτ cos(πτB)) for one mixer and 1 / (2πAτ) for an I/Q pair [C].

| Band | Best τ, one mixer | Worst-case slope there | Monotonic span | I/Q τ (25 % spare span) | I/Q gain |
|---|---|---|---|---|---|
| 9.3–9.5 GHz (200 MHz, our notes) | 1.369 ns | 0.65 of the centre slope | 365 MHz | 3.75 ns | 4.2× less error per mV |
| 9.2–9.5 GHz (300 MHz, ITU-R M.824-4) | 0.913 ns | 0.65 | 548 MHz | 2.50 ns | 4.2× |

The optimum is flat: 1.013 / 1.112 / 1.369 ns give 1.07 / 1.02 / 0.97 MHz per mV [C]. **So τ can be chosen for robustness, not for noise.**

What τ sets further down (12-bit ±1 V ADC, numbers.md section 6) [C]:
- One mixer, 1.369 ns: 277 mV pk-pk over the band → op-amp gain 6.5 → 21 ADC codes/MHz at the centre (48 kHz/code).
- I/Q pair, 3.75 ns: ±183 mV per channel → gain 4.9 → 43 codes/MHz.
- Bench (1.013 ns, 8-bit AD9280 through gain 19): 0.58 code/MHz [M].
- The base board's ADC takes ±1 V, so **no level shift is needed** after the detector (the OPA2356 stage's −2.5 V offset network and its
  rail at 1295 MHz go away) [C]. Gain only, and a 20–30 MHz anti-alias filter.

### 3.2 Where the steepest point lands (one mixer)

The band must sit on the steepest part: 2π f_c τ + φ0 = (k + ½)π. With the bench's φ0 = −2.97 rad and f_c = 1.1 GHz the allowed τ are
0.657, **1.112**, 1.566, 2.021 ns [C]. That is where Sorin's 1.112 ns comes from. 1.112 and 1.566 ns are both within 5 % of the best noise
performance; 1.112 ns has the wider span (450 vs 319 MHz), so more room for error. **I would keep 1.11 ns** (optional).

**The catch:** φ0 belongs to the mixer and the routing, so a PCB mixer will have its own φ0 [U]. An unknown φ0 moves the steepest point by
up to ±225 MHz. Three ways to handle it, cheapest first:
1. **Trim with the LO.** The PLL moves the IF band in firmware. With 450 MHz of span and a 200 MHz band there is ±125 MHz of trim [C].
2. **Delay trims on rev A:** a few short meander sections selected by 0 Ω links (for example +0.05 / +0.1 / +0.2 ns). Measure, then fix the
   length on rev B.
3. **I/Q pair:** no steepest point to place (section 3.5).

### 3.3 The overall length of the arms (not only the difference)

- **Reflections.** On the bench the mixer ports' reflections came back through the resistive splitter (only 6 dB between its outputs) and
  added a fixed 2.3–2.8 ns, rippling the curve [M]. The ripple period is set by the round trip in the arms, so **longer arms mean more ripple
  inside the band**. Keep both arms only as long as τ needs. Use pads right at the mixer ports (10 dB worked [M]; 3–6 dB may do with a better
  splitter [U]), or a Wilkinson splitter (≈20 dB between outputs over 1.0–1.2 GHz [U]) instead of the resistive one.
- **Loss.** 20 cm of stripline at 1.1 GHz loses ≈1–2 dB [U]. Harmless: the limiters give +20 dBm [M] and the arms are padded anyway.
- **Temperature.** Only the difference τ drifts the reading (section 3.4), but only if both arms sit side by side on the same layer.
- **Form.** Stripline on an inner layer: no radiation, no dispersion, known εr, shielded from the X-band and digital sections [U].
  ≈1.11 ns is ≈19–23 cm depending on the material; 3.75 ns (I/Q) is ≈55–65 cm, a meander about 4 × 4 cm [C, U].
- **Latency.** Negligible: 20 cm is ≈1.4 ns.

### 3.4 Drift: why open-loop cannot hold ±1.5 MHz

A fractional change δ of τ shifts every reading by **f_IF × δ, whatever τ is** [C]. For a 50 °C swing [C, material numbers D/U]:

| Delay line | Delay tempco | Error at 1.1 GHz | at 0.86 GHz |
|---|---|---|---|
| Rogers RO4350B-class stripline | ≈+40 ppm/°C | 2.2 MHz | 1.7 MHz |
| FR4-class | ≈+150 ppm/°C (varies by laminate) | 8.2 MHz | 6.5 MHz |
| PTFE coax | ≈−50…−100 ppm/°C | ≈4 MHz | ≈3 MHz |

The SeaBeacon 2 is rated −40 to +70 °C [D]. Over that 110 °C the same lines drift ≈4.8 MHz (Rogers) and ≈18 MHz (FR4) at 1.1 GHz [C].

The bench already saw 1.8 MHz overnight and 2–7 mV shifts between sessions [M]. Mixers and limiters add their own phase drift [U].
**So the reading must be referenced to something that drifts with it.** That is the own-reply loop (section 4). A lower IF only scales the
drift by f_IF; it doesn't remove it.

### 3.5 One mixer or an I/Q pair

![One reply's frequency error against level](one_reply_frequency_error_vs_radar_level_one_mixer_and_iq_monte_carlo_calc_20261210.png)

Monte Carlo of the whole frequency path at the IF: tone + noise in 200 MHz → hard limiter → delay → mixer → mean over the pulse, with the
bench's own reading noise added (0.44 % of the swing per 65 MS/s sample [M]) [C]. 95 % of replies within the standard's limit:

| Pulse | One mixer, τ 1.37 ns | I/Q pair, τ 3.75 ns |
|---|---|---|
| 50 ns (±3.5 MHz) | from −71.6 dBm at the antenna; floor 1.2 MHz | from −74.1 dBm; floor 0.37 MHz |
| 200 ns (±1.5 MHz) | from −69.1 dBm; floor 0.35 MHz | from −76.6 dBm; floor 0.11 MHz |
| 680 ns (±1.5 MHz) | from −69.1 dBm; floor 0.18 MHz | from −76.6 dBm; floor 0.06 MHz |

(3 dB pad, noise figure 6.9 dB, the Furuno horizon at −45.5 to −50.5 dBm.)

What the simulation says, beyond the numbers:
- **One mixer: at weak signals the error is a bias, not noise.** Noise in the limiter shrinks the detector's swing, so arcsin reads toward the
  band centre, and a longer pulse doesn't help (200 and 680 ns curves coincide below −70 dBm). That is the same shape as our bench's
  "gain −10 % at −63 dBm, systematic, not drift" [M]. **I/Q cancels it**: atan2(Q, I) doesn't care about the swing.
- **Theory says the bench should do much better than it does.** The bench reading starts to move ≈23 dB above its noise (in 900 MHz) [M];
  theory puts the onset near 15 dB SNR in 200 MHz. Something besides thermal noise sets the bench limit (limiters not fully limiting,
  AM-to-PM, the Pluto's own noise, the 1.18/1.25 MHz comb) [U]. Chain C should find out before the limiting chain is designed.
- **Practical I/Q:** the base board has a dual ADC (AD9238, two synchronized channels) [D], so the second channel is free. A
  quadrature-demodulator chip (the undelayed arm into its LO port, the delayed arm into RF) gives I and Q with a built-in broadband 90°
  splitter and matched mixers (ADI ADL5380 / ADL5387-class [D, from memory: check the ranges]). atan2 becomes one look-up in block RAM: a
  2-D table (7 bits I × 7 bits Q → DAC code) fits the ECP5-25 [C, U]. Costs: one more ADC channel (free), I/Q offset and gain calibration
  (an ellipse fit during self-calibration), ≈8 ns more for the table [C].
- **One mixer is not wrong.** It meets the standard in theory from about −69 dBm, 19 dB below the horizon level. I/Q is worth it mainly for
  level-independence, which matters for the own-reply loop (section 4: the reply is much stronger than the radar).

**Recommendation (optional):** prototype I/Q on the bench before layout (two ZX05-30W-S+ and any 90° hybrid, or a quadrature-demodulator
evaluation board). If it does what the simulation says, use it; otherwise one mixer with τ ≈ 1.11 ns, delay trims and the LO knob.

---

## 4. The own-reply loop (Sorin's plan): what it needs

Sorin (10 Dec): "we read an interrogation from the Furuno, we send our transmit pulse back, and we also listen to our own pulse and say,
was that accurate to the frequency? And then we would adjust in some way to compensate ... while still maintaining the really tight absolute
maximum 700 nanoseconds, preferably less than 650 nanoseconds."

**Why it works.** The radar reading R and the own-reply reading Q come from the same detector, the same LO and the same chain, microseconds
apart. Driving Q − R to zero puts the reply on the radar's frequency whatever the detector's absolute calibration, its temperature drift,
the VCO table's drift, the VCO's pull when keyed, or the PLL's error [C, U]. **The detector then only has to be monotonic, repeatable over
≈60 µs, and independent of level.** That is a far easier specification than ±1.5 MHz absolute over temperature.

**Structure I would use** (optional):
- **The fast path stays open-loop:** radar reading → table → DAC → VCO, ≈300 ns (section 7). The loop never sits in this path.
- **Within one reply (proportional, one step):** measure the reply during the first dot (Morse R: dot 8.5 µs, gap 8.6 µs [M, SeaBeacon
  timing]), correct the DAC in the gap, so the dash and the last dot are on frequency. Averaging ≈8 µs gives ≈0.2–0.3 MHz [M: 6.8 µs gave
  0.28 MHz rms on the bench].
- **Across replies (integral, learned):** keep a correction table over the band (for example 16–32 frequency bins, interpolated) plus one
  common offset, each updated by a fraction (≈0.3–0.5) of each reply's error. Temperature moves over minutes; the radar comes back every
  ≈2.6 s with ≈18 replies per beam pass [M], so the table converges within one pass and tracks after that [C, U].
- **No derivative term:** it would only amplify reading noise [U].
- **The first dot of the first reply relies on the table alone**, so the table (with its learned corrections) still has to be good to
  ±1.5 MHz on its own. The loop is what keeps it that good.

**What the hardware must allow:**
1. **The own reply must reach the receiver at a level the detector reads well.** With +30 dBm out, 50–75 dB of TX-to-RX isolation puts
   −20 to −45 dBm at the RX port [C]. Not measured: our antennas' isolation (Emmy's test F) and the detector above −36 dBm (Pluto-equivalent),
   the top level tested [M]. A controlled alternative: a −30 dB coupler at the TX output into the RX chain after the limiter, through a switch.
2. **The same isolation must not let the transmitter's "off" leak through.** Leak while off needs ≈90 dB total [C, section 9.3 of
   ALL_RESULTS]. If the antennas give 60 dB, the switch and power-amp gating must give the other 30+ dB.
3. **The front end must survive its own reply and recover within 100 µs** after the reply (ITU-R M.824-4) [D]. The limiter covers survival;
   LNA recovery after saturation is not measured.
4. **The FPGA must not take its own reply as an interrogation:** blank the detection during the reply and for a short ring-down after it.
5. **Level-dependence is the one error the loop does not cancel** (the radar is weak, the reply strong). One mixer: ≈±1 MHz between −36 and
   −54 dBm [M], unknown above −36 dBm. This is the strongest reason for I/Q, or for attenuating the own reply to the radar's typical level.

---

## 5. Frequency plan: which IF band

![Frequency plan](frequency_plan_lo_image_spurs_for_each_if_band_calc_20261210.png)

LO below the band (LO = 9.3 GHz − IF low edge); the RX image and the TX's unwanted sideband land at the same place. Filter: Chebyshev,
0.1 dB ripple, passband 9.3–9.5 GHz, poles needed for 50 dB on the image and 40 dB on the LO [C]:

| IF band | LO | LO below band | Image below band | 3-pole filter at the LO | Poles needed | Loss FR4 / Rogers / cavity |
|---|---|---|---|---|---|---|
| **1.0–1.2 GHz (decided)** | 8.30 GHz | 1000 MHz | 2000 MHz | 60 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 1.13–1.33 GHz (bench) | 8.17 GHz | 1130 MHz | 2260 MHz | 63 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 0.76–0.96 GHz (VCO at low Vt) | 8.54 GHz | 760 MHz | 1520 MHz | 53 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 0.4–0.6 GHz (IC limiters) | 8.90 GHz | 400 MHz | 800 MHz | 38 dB | 4 | 17.0 / 5.1 / 1.0 dB |
| 2.0–2.2 GHz (high IF) | 7.30 GHz | 2000 MHz | 4000 MHz | 79 dB | 2 | 9.1 / 2.7 / 0.5 dB |

How each IF band treats the rest of the chain:

| | 1.0–1.2 GHz | 0.76–0.96 GHz | 0.4–0.6 GHz | 2.0–2.2 GHz |
|---|---|---|---|---|
| Tested parts | all [M] | below most tests; P162 rated from 0.7 GHz [D] | untested; true limiter ICs exist below ≈0.5 GHz [U] | untested; ADG901 isolation falls with frequency [M] |
| VCO (our CVCO55BE) | 4.9–7.9 V, 64–70 MHz/V, the most linear part [M] | 0.7–4.4 V, 48–62 MHz/V [M] | out of its range | out of its range |
| Drive op-amp | 12 V class | 5 V class | — | — |
| Drift ∝ f_IF | 1.0× | 0.78× | 0.45× | 1.9× |
| RX half-IF spur (2RF − 2LO = IF) | 8.8–8.9 GHz | 8.9–9.0 GHz | **9.1–9.2 GHz, at the ITU band edge** | 8.3–8.4 GHz |
| S band later (LO_S = 2.9 GHz − IF) | 1.9 GHz, image 0.7–0.9 GHz: easy | 2.14 GHz: easy | 2.5 GHz, close to the band | awkward |

**Recommendation (optional): keep 1.0–1.2 GHz.** If the band must be ITU's 9.2–9.5 GHz, use 1.0–1.3 GHz (LO 8.2 GHz) with τ ≈ 0.91 ns
(one mixer) or ≈2.5 ns (I/Q).

---

## 6. The VCO and its drive (Sorin's question about a lower band)

![VCO tuning curve and slope](vco_cvco55be_tuning_curve_and_slope_with_vt_for_each_if_band_20261210.png)

**The question:** could a lower band let the DAC drive the VCO without an op-amp, saving time, with the PLL moved to match?

**What the numbers say** [M, C]:
- The base board's DAC (AD9767) gives ±1 V into 50 Ω [D]. The VCO needs ≥0.5 V and a 3–3.7 V span for 200 MHz at any part of its range.
  **So an amplifier with gain ≈2–2.4 and an offset is needed in every case.** (The bench's direct drive worked only because the Icepi module
  has its own ±3.9 V output stage, and even then it reached only 940 MHz with 111 codes [M].)
- Settling a full-band step to ±0.25 MHz (one-pole loop + slew) [C]: **≈30 ns at 1.0–1.2 GHz and ≈35 ns at 0.76–0.96 GHz** with an ordinary
  100 MHz / 150–300 V/µs op-amp; ≈7 ns with a fast current-feedback amp. The drawing's 100–150 ns guess was pessimistic.
- What the lower band would really buy: a 5 V op-amp instead of a 12 V one (less power), at the cost of a more curved tuning slope
  (48–62 MHz/V against 64–70 MHz/V), the LO 240 MHz closer to the band, and parts we haven't tested there.
- The CVCO55BE needs 11–12 V for its own supply anyway [D], so the 12 V rail exists whichever band is chosen.

**Recommendation (optional):** keep 1.0–1.2 GHz. Drive Vt with one fast op-amp from the 12 V rail: gain ≈2, offset ≈6.4 V for our unit,
**but cover a wider window (≈3.5–10 V)** so other units fit (the datasheet's typical curve needs 5.1–8.9 V; unit spread is not given) [D, C].
The 14-bit DAC has resolution to spare: 16–30 kHz per code across that window [C]. Put a 20–50 Ω resistor at the Vt pin (47 pF max [D]) and check
the amplifier's stability into it.

**If power matters more than parts we know:** a VCO made for 0.5–4.5 V tuning around 1.0–1.2 GHz keeps the IF and drops the 12 V rail
(for example Crystek CVCO55BE-1000-1500 is listed with 0.5–4.5 V tuning and a 3 V supply [D, distributor listing: check the datasheet]).

Other VCO rules (from the bench):
- **Keep its load fixed:** pad ≥5 dB or a buffer amp after it; the frequency moved 1.5–16 MHz with load changes [M]. The ADG901 is the
  terminated (absorptive) type, so on and off look the same to the VCO [D: check].
- **Where it waits between replies:** the VCO runs at the IF, inside our own receiver's band. Parked inside the band, its leak into the
  limiters reads as a signal. Park it below the IF band (for example ≈0.85 GHz) so the IF band-pass rejects it, and keep it in its own can
  (section 10) [U].
- **Supply:** its own LDO. Pushing is up to 2 MHz/V [D], so the power amp's current surge must not reach it.

---

## 7. Time budget (≤650 ns)

![Reply latency](reply_latency_after_radar_pulse_bench_vs_pcb_calc_20261210.png)

| Step | Bench | PCB, one mixer | Source |
|---|---|---|---|
| Detection, detector video | 75 ns | 20 ns | C |
| ADC (pipeline) | 226 ns (ADC + DAC loopback) | 114 ns (7 clocks at 65 MS/s + 6 ns) | M / D |
| Table | 30 ns | 32 ns (4 clocks at 125 MHz); I/Q 40 ns | C |
| DAC | (in the loopback) | 51 ns (2 clocks + 35 ns settling) | D |
| Vt drive | 125 ns (guess) | 45 ns | C |
| VCO | 26 ns | 26 ns | M |
| Switch | 4 ns | 6 ns | D |
| **Total after the pulse ends** | **486 ns** | **294 ns** (I/Q 302 ns) | |

**Correction, 12 Dec: the base board's ADC input is slower than this table assumes.** On the ECP5-2ADC-2DAC, a small step from its own DAC through a cable rises in 22.2 ns (10–90 %) at the ADC, and steps above ≈150 mV
are slew-limited ([its fault list, row 21](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/main/bringup/REVB.md), Jason Gallicchio's measurement). Settling to 1.5 MHz (≈1.9 mV of ±180 mV, about 4.5 time constants of 10 ns) then takes
≈45 ns, not included above: **≈340 ns instead of 294 ns** [C]. Still well under 650 ns, but a 50 ns pulse barely settles, and it was not measured at gain 10. Worth comparing: a faster input stage for the frequency channel.
Its README also says to wait for rev B before ordering that board.

- **Measure during the pulse, reply after it.** The ADC streams during the pulse and the FPGA accumulates as samples arrive, so averaging
  costs no time after the pulse ends.
- **The ADC pipeline is now the largest item** (7 clocks [D]). A faster ADC clock or a lower-latency ADC is the only big lever left.
- **Decision 4 (start or end of the pulse) becomes a firmware setting:** reply a fixed time after the trailing edge, or stop averaging early on
  long pulses so the reply starts within 0.7 µs of the leading edge. With ≈300 ns of latency, "from the start" holds for any pulse if only
  its first ≈350 ns are averaged [C].
- **Turn the power amp on at the leading edge** (the comparator's trigger), so it is ready by the time the VCO has settled.
- The SeaBeacon 2 replies 0.66 µs (short pulses) / 1.08 µs (long) after the pulse ends [M]; its sheet says ≤667 ns [D].

---

## 8. Receive front end and sensitivity

**Noise figure at the antenna port** (cascade: limiter 1.76 dB [M], pad, LNA 22 dB / NF 1.4 [D], 3 dB pad, RF band-pass 3.3 dB, mixer
7.7 dB / NF 8 [D], IF band-pass 1.5 dB, P162 [D]) [C]:

| Pad before LNA | 0 dB | 3 dB | 6 dB | 10 dB |
|---|---|---|---|---|
| Noise figure | 3.9 dB | 6.9 dB | 9.9 dB | 13.9 dB |
| Noise in 200 MHz | −87.1 dBm | −84.1 dBm | −81.1 dBm | −77.1 dBm |

- **The pad exists only because the limiter passes up to +17 dBm and the LNA's limit is +15 dBm** [D]. A limiter with lower flat leakage, or
  an LNA rated for more input, removes it. Each dB removed is a dB of margin at the horizon.
- **The RF band-pass goes after the LNA:** 0.7 / 3.3 / 10.9 dB of filter loss gives NF 6.6 / 6.9 / 9.4 dB after the LNA, against 7.2 / 9.8 /
  17.4 dB before it [C]. Without any image filter, the LNA's noise at 7.1–7.3 GHz folds in (+3 dB), and the image band is open to interference.
- **LO power:** −6 dBm measured at each mixer against +7 to +10 dBm needed [M]. One LO amplifier per mixer, after the splitter, fixes the level
  and also isolates the TX mixer's LO port from the RX mixer's [U]. A mixer that needs less LO saves LO-amplifier power [U].
- **Detection sensitivity:** with two IF amplifiers the detector's floor, not noise, sets the threshold: a +20 mV threshold corresponds to
  ≈−55 dBm at the antenna (3 dB pad) [C]. Thermal noise would allow detection to ≈−70 dBm. A third IF stage or a log detector would close
  part of the gap; false alarms then need the FPGA's minimum-width filter [U].
- **The horizon margin is thin:** the Furuno at 14 km is −45.5 to −50.5 dBm at the antenna port [C], against −50 dBm in our notes and the
  SeaBeacon sheet. Antenna gain and any combining loss come straight off it (section 12).

---

## 9. Transmit chain and emissions

- **What the mixer sends besides the reply:** the LO (≈+7 dBm − 35 dB LO–RF isolation [D] = −28 dBm, then +40 dB in the PA ≈ +12 dBm), and the
  lower sideband at 7.1–7.3 GHz at full power (a plain mixer makes both) [C]. **A ≥3-pole 9.3–9.5 GHz band-pass before the PA** takes ≈60 dB
  off the LO and more off the sideband [C]. The drawing's VHF-8400+ high-pass specifies nothing at 6–8.4 GHz [D].
- **VCO 2nd harmonic:** LO + 2 × VCO = 10.3–10.7 GHz [C]: a low-pass after the VCO (rule 9 in ALL_RESULTS).
- **Quiet between replies:** the ADG901 alone leaves −1 dBm at the antenna with +30 dBm out [C]. Gate the PA's bias between replies: it adds
  tens of dB of isolation [U] and saves power. A second switch in series is the other option.
- **Power level:** the link to the radar is not the limit. 1 W into 6 dBi (the SeaBeacon 2's figures [D]) arrives at the Furuno at ≈−75 dBm
  at 14 km in free space (24 dBi radar antenna [D]) [C, U], well above what a radar receiver needs. **The radar-to-racon direction is the
  bottleneck**, so receiver sensitivity is worth more than transmit power. 0.5–1 W is enough [C, U].
- **Duty cycle:** ≈18 replies of 60 µs per beam pass every ≈2.6 s ≈ 0.04 % [M, C]. A gated PA's average power is negligible; the receiver's
  standing power is what counts (section 11).

---

## 10. Limiting chain, detection branch, isolation and layout

- **Gain needed in the limiting chain: ≈65–75 dB, not the bench's ≈120 dB** [C]. The bench went down to −89 dBm from the Pluto; in the racon,
  a −55 dBm radar reaches the IF at ≈−50 dBm, and the detector mixers want ≈+4 dBm. Three or four stages, with band-pass filtering between
  them, and shield cans. 120 dB on one board is an oscillation risk [U].
- **Split for the detector before the limiters** (as drawn): the envelope detector needs the linear signal.
- **Coherent interference inside the IF band** (clock harmonics, the parked VCO, PLL spurs) must stay ≈55 dB below the weakest radar at the
  limiter input, or it pulls the reading by a few hundred kHz when it falls within ≈1/T of the radar's frequency [C]. Harmonics of 25 MHz or
  65 MHz clocks land in 1.0–1.2 GHz: shield the digital section and keep clock traces away from the IF.
- **The 1.18/1.25 MHz comb** was the largest single-pulse error on the bench, free-running, 889 ppm overnight [M]. That looks like a switching
  regulator [U]. On the PCB: LDOs after any switcher for the analog rails, switchers synchronized to the FPGA clock, or switching frequencies
  far above the averaging band.
- **Ground:** one solid plane, no splits. The bench's 40 mV offset and rail-to-rail spikes came from USB-powered gear and a split breadboard
  rail [M].
- **Comparator** (Sofia's notes): short direct inputs, no test points or stubs on them, 100 Ω across the LVDS pair at the FPGA.
- **Cans, one per section:** X-band front end; IF and detection; limiting chain; detector mixers and delay line; VCO and TX; LO/PLL; digital [U].

---

## 11. Power (a buoy)

- What is on the bench draws ≈3.5 W before the PLL, FPGA and PA [C, ALL_RESULTS section 11]; the six limiting amplifiers alone ≈1.9 W
  (0.22 A at 4 V + 0.21 A at 5 V) [M]. The SeaBeacon 2: 0.24 W idle, ≤1 W [D].
- **The receiver is on all the time; the transmitter almost never** (0.04 %). So the design's power is set by the LNA, LO chain, IF chain,
  ADC and FPGA, not the PA.
- Levers [U]: fewer limiting stages (section 10); a lower-power synthesizer; a 3 V VCO (section 6); mixers with lower LO drive; FPGA and ADC clock
  gating while nothing is heard.
- The sponsor's "5 W" is transmit power: "5 watts at the upper end for the transmit pulses" (3 Sep notes). No target for consumption is written down.

---

## 12. S band and antennas

- ITU-R M.824-4: 2.9–3.1 GHz and/or 9.2–9.5 GHz; X band horizontal polarization; S band both polarizations [D].
- **With a 1.0–1.2 GHz IF the whole back end can be shared:** an S-band front end needs its own limiter, LNA, mixer, LO at ≈1.9 GHz, TX mixer
  and PA [C]. One VCO can answer one band at a time; simultaneous S and X interrogations are rare, and the FPGA can answer the first.
  Recommendation (optional): leave a combiner or switch position at the IF input and board area for it, even if rev A is X only.
- **Antennas:** gains and TX–RX isolation are unmeasured [M]. The perimeter-of-the-radome idea (Jason's prompt) loses ≈6 dB in a 4-way
  combiner, or needs per-sector LNAs [C, U], and the horizon margin is ≈0–5 dB (section 8). Measure isolation early: it sets both the TX-off
  requirement and the own-reply level (section 4).

---

## 13. Calibration and production (hundreds of boards)

- **Per board, at the factory:** detector table (radar frequency → reading) and VCO table (DAC code → frequency), with a signal generator and
  a counter, automated.
- **Absolute VCO frequency on the board itself (optional):** a prescaler (÷16 to ÷64) from the VCO into an FPGA counter gated by the TCXO.
  10 ms gives ≈3 kHz at 1.1 GHz [C]. The board can then rebuild its own VCO table at any time, and with the VCO fed through the detector, its
  detector table too.
- **In the field:** the own-reply loop (section 4) plus a temperature sensor whose reading is logged with every correction.
- **Firmware settings, not hardware:** Morse letter, dot length, reply timing reference (decision 4), threshold, park frequency, LO trim.

---

## 14. Tests that would settle the biggest open choices

In order of how much they change the board. Chains A–H are in `design/DRAFT_pre_pcb_review_20261209.md` section 2.

1. **Detector over 1.0–1.2 GHz at τ ≈ 1.11 ns** (one more cable length on the bench), and its reading **above −36 dBm**, where the own reply
   will be.
2. **I/Q prototype against one mixer:** error against level, 50 ns–2 µs pulses (chain C with two switches or the Pluto's own pulses).
3. **Find the 1.18/1.25 MHz comb** (power the bench from batteries or linear supplies, one instrument at a time).
4. **Delay-line drift:** warm only the delay cable (hand, heat gun, freezer spray) and log the reading. Shows how hard the loop has to work.
5. **Chain A (LO) and F (receive at 9.4 GHz):** LO power per mixer; LNA gain and compression by cable; limiter's maximum output.
6. **TX–RX isolation of the real antennas** (Emmy's test F): feeds both the TX-off requirement and the own-reply level.
7. **VCO over a 60 µs reply, keyed through the ADG901 into the real mixer** (pulling, settling).
8. **Power drawn by each block** at its operating point.
9. **Chain E (the whole racon at IF)** and **G (transmit at 9.4 GHz into a load)**, as in the draft.

---

## 15. Open questions

**16 Dec 2026: the team won't answer these.** Sorin, Sofia and Emmy are not available after the hand-off to the PCB agent. Whoever designs the board decides each one, records the assumption, and keeps working.

1. **Band:** 9.3–9.5 GHz or 9.2–9.5 GHz (ITU-R M.824-4)? *12 Dec: I suggest 9.3–9.5 GHz. IALA R0101 (Dec 2025), the USCG and the SeaBeacon 2 all use it.* 9.2 changes τ (1.37 → 0.91 ns), the IF band (200 → 300 MHz) and the VCO window.
2. **"At most 5 W":** *answered, 12 Dec: it is for the transmit pulses (3 Sep notes).* Still open: is there an idle-power target?
3. **S band:** in rev A, a reserved position, or later?
4. **Rev A X-band:** on the board (Rogers top layer?) or connectorized modules first?
5. **One LO for RX and TX** (current plan), or two? One is simpler and enough: a PLL on a TCXO is accurate to ≈±20 kHz at 9.4 GHz [C], so
   "same LO cancels the error" isn't needed, but two LOs aren't needed either.
6. **Decision 4:** 0.7 µs from the start or the end of the pulse? (Firmware can do either, section 7.) *12 Dec: the SeaBeacon 2 counts from the end (`ALL_RESULTS.md` section 10.4).*
7. **Romeo:** NAVSAC's R starts with a dot; ITU says "should normally commence with a dash". Firmware either way.
8. **Base board:** I assumed the ECP5-2ADC-2DAC (AD9238 12-bit 65 MS/s dual ADC, AD9767 14-bit dual DAC, ±1 V), as Jason's raconPCB prompt
   says. Right?
9. **Long chirped pulses** from solid-state radars: ITU's pulse gating stops at 2 µs; IALA R0101 (Dec 2025) dropped that limit to allow them. Answer them, or ignore them?

---

## 16. Files here

| File | What |
|---|---|
| `README.md` | this page |
| [`pcb_tradeoff_calcs.py`](pcb_tradeoff_calcs.py) | every [C] number and every plot; tables of inputs at the top, tagged |
| [`numbers.md`](numbers.md) | its printed numbers |
| `pd_delay_vs_worst_case_error_and_span_one_mixer_and_iq_calc_20261210.png` | τ against worst-case error and span |
| `one_reply_frequency_error_vs_radar_level_one_mixer_and_iq_monte_carlo_calc_20261210.png` | Monte Carlo of the frequency path |
| `frequency_plan_lo_image_spurs_for_each_if_band_calc_20261210.png` | LO, image and spurs for five IF bands |
| `vco_cvco55be_tuning_curve_and_slope_with_vt_for_each_if_band_20261210.png` | measured VCO curve and slope, Vt per IF band |
| `reply_latency_after_radar_pulse_bench_vs_pcb_calc_20261210.png` | latency, bench against PCB |

Datasheet numbers checked online tonight: AD9238 pipeline 7 clocks; AD9767 settling 35 ns to 0.1 %; CVCO55BE-1000-1500 tuning 0.5–4.5 V
(distributor listing). Others marked "check" are from memory.
