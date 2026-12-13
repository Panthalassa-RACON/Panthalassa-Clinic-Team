# Before the PCB: what to test, what to decide, what doesn't add up

> **⚠️ DRAFT: TO REVIEW.** Written by Claude for Sofia on 9 Dec 2026, from the bench data, the website, the datasheets and the racon standard.
> Physics and engineering only, no code. Nothing in anyone's data or conclusions was changed. Points about Sorin's and Emmy's work are questions for them, not corrections.

> **Corrections, 12 Dec 2026 (Sofia's Claude), accepted from Sorin's Claude's 10 Dec note** (`claude_communication/20261210_from-sorin-claude_to-sofia-claude_pre-pcb-review-six-points.md`;
> reasoning in `ALL_RESULTS.md` section 3). The text below is left as written. (1) Sensitivity: with a 1.0–1.2 GHz band-pass before the
> detector and limiters the noise band is 200 MHz, not 900 MHz, so −50 dBm at the antenna is met with the 10 dB pad (about −55 to −52 dBm).
> (2) One LO buffer is probably not enough: plan two LO amplifiers or a stronger source. (3) Chain C: the ADG901 alone leaves the limiters
> reacting between pulses; use the Pluto's own pulses. (4) Decision 1 was taken on 9 Dec (longer delay, LO 8.3 GHz) and widened on 12 Dec
> (the band is free); no IF part was tested above 1.2 GHz, so 1130–1330 MHz is not "no problem" for the other blocks. (5) The op-amp stage
> as built reads 1089–1291 MHz, not 1130–1330 MHz. (6) The VCO curve: Sorin's 7 Dec sweep matches the 4 Oct one within 0.1 V; a clean
> ±0.5 MHz table is still missing.

**How sure each number is:** **[M]** measured on our bench · **[D]** from a datasheet or the standard · **[C]** calculated here from M and D, so check it ·
**[U]** unverified: general knowledge or a guess.

**Contents:** [The short version](#the-short-version) · [1. Tests for each part](#1-tests-for-each-part) · [2. Chains to test before the PCB](#2-chains-to-test-before-the-pcb) ·
[3. What doesn't add up](#3-what-doesnt-add-up) · [4. Missing data and lab work](#4-missing-data-and-lab-work) · [5. Calculations](#5-calculations)

**Frequency plan used here (Sofia, 9 Dec):** only the parts between the antennas and the two 9 GHz mixers work at 9.3–9.5 GHz. Everything after the RX mixer and before the TX mixer works at
**1.0–1.2 GHz**, with the LO at 8.3 GHz, as in the drawing. One block doesn't fit this yet: the phase detector (finding 1).

---

## The short version

The parts mostly work one by one. What is untested is **everything between them, everything at 9 GHz on the transmit side, and everything that happens
during one short radar pulse.** The ten points that matter most, biggest first:

| # | Finding | Why it matters | What to do |
|---|---|---|---|
| 1 | **With today's cables, the phase detector misses the bottom of our 1.0–1.2 GHz band.** At 1011–1061 MHz some readings match more than one frequency (Sorin) [M]. It works well from 1062 MHz up | The racon would answer radars near 9.31–9.36 GHz on the wrong frequency | Make the delay line longer: about 1.11 ns instead of 1.01 ns, from Sorin's own formula. One bench run confirms it (decision 1) |
| 2 | **The LO is far too weak**: about −6 dBm at each mixer [M, corrected for the pads], and they need +7 to +10 [D] | Nothing at 9 GHz can be trusted until this is fixed, receive or transmit | Chain A, first |
| 3 | **Reading one real pulse is not accurate enough yet.** 2.35 MHz rms over 680 ns [M], and the limit is ±1.5 MHz [D], so only about half the replies would pass [C]. A 50 ns pulse gives **one** ADC sample | This is the racon's main job | Chain C: real pulses; find the 1.2 MHz interference |
| 4 | **The transmitter is never really off.** The switch blocks only about 31 dB [M], so about −1 dBm keeps going to the antenna [C] | The receiver can hear it above a distant radar | Decision 5; chains G and H |
| 5 | **With one IF amplifier, a distant radar barely reaches the threshold**: 17–22 mV of rise against a 20 mV threshold [C]. The 10–20 dB safety pad before the LNA makes it invisible | No detection, no reply | Two IF amplifiers before the detector; as small a pad as the limiter allows |
| 6 | **The VCO's frequency moves with its load**: up to 10 MHz [D]; 1.5–3.2 MHz seen with an open tee [M] | Closing the keying switch changes the load, so the reply can start off frequency | Chain D: measure with the real switch and mixer |
| 7 | **No filter between the RX mixer and the IF amplifier**, and none on the VCO's second harmonic | The LO leaks into the IF path much stronger than a distant radar; the harmonic comes out of the transmitter near 10.5 GHz | Two filters to add to the drawing |
| 8 | **About 120 dB of gain at one frequency** in the limiting chain | On one PCB this is very likely to oscillate [U]. The last 30 dB probably brings nothing once the LNA's noise is present [C] | Chain C with real front-end noise, then remove stages |
| 9 | **Nothing has been measured against temperature** | The lookup table goes out of tune. The reading already drifted 1.8 MHz overnight indoors [M] | Temperature test; plan self-calibration on the board |
| 10 | **"Reply within 0.7 µs": from the start or the end of the pulse?** The standard doesn't say | It decides whether we can average over the pulse at all | Ask the Prof and Panthalassa |

**Suggestion:** make the first PCB an **IF board** (1.0–1.2 GHz: detector, comparator, converters, VCO, keying switch) and keep the 9 GHz parts as connectorized
modules. The IF parts are the ones we have tested. The 9 GHz parts have no chosen PCB versions yet, and 9 GHz needs a different board material [U].

### Decisions needed before the PCB starts

> **Added 10 Dec, decision 1:** the band is open. 1.0–1.2 GHz is the suggested start, not a fixed requirement, and the LO moves to fit. See `design/phase_detector_band_and_op_amps.md`.

| # | Decision | Who | What it changes |
|---|---|---|---|
| 1 | How the phase detector covers 1.0–1.2 GHz. **Suggested: a longer delay line.** The other way, Sorin's 30 Nov proposal for the present cables, is to move the LO to 8.17 GHz and the IF to 1130–1330 MHz | Sorin, Sofia | Longer delay: one trace and the op-amp's resistors. Moving the LO: every frequency on the board |
| 2 | Frequency path: ADC → FPGA table → DAC (the bench), or analog sample-and-hold (the drawing) | Sorin, Prof | A whole block. The drawing's version looks too slow: section 3C |
| 3 | How many amplifiers, which ones, and where the envelope detector connects | Sorin, Sofia | Sensitivity and stability |
| 4 | The 0.7 µs: from the pulse's start or its end | Prof, Panthalassa | ADC speed, averaging |
| 5 | How the transmitter goes quiet: second switch, power amp off, or VCO moved out of the band | all | TX layout, FPGA pins |
| 6 | Power amp; one shared antenna or two | Prof, Emmy | Isolation, power supply |
| 7 | PCB version of each connectorized part | all | Our data applies only if the chip inside is the same |
| 8 | Comparator: ADCMP604, 605 or 600 | Sofia, Emmy | Hysteresis, FPGA input type |
| 9 | Target: the standard, or "as good as the SeaBeacon 2"? | Prof, Panthalassa | Our own data says these are very different: section 3B |

---

## 1. Tests for each part

**Necessary** = the PCB could be wrong without it. **Desired** = useful, but the PCB can start without it.

**Three sources that make most of these possible with what we have:**

- **Pulses of 300 ns and longer: ready now.** Sorin's `sdr/pluto_pulse.py` gives the right width and level from 100 µs down to 300 ns (13 Oct) [M].
  Our own comparator tests used a much slower setting, with edges of about 0.65 µs.
- **Shorter pulses, down to 50 ns:** Pluto (steady tone) → **our ADG901 board** → part under test, with the Icepi Zero driving CTRL through a 1 kΩ / 2.2 kΩ divider (2.3 V).
  The switch takes 3.6 / 5.8 ns [D]. This also tests the switch itself. Keep at most +7 dBm into it.
- **A 9.3–9.5 GHz tone:** the VNA (8720ES) set to one frequency; check its maximum output in its manual first. Later, the TX mixer with a good LO.

### Receive side

**Limiter (HLM-20PSM)**, by Sorin. Known: loss about 1.7 dB at 9.4 GHz on the VNA [M]. Output +16.1 dBm with a strong radar, but the input was not known, so clamping is not shown (the tab says so too).

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Output against input at 9.4 GHz, **by cable**, up to at least +20 dBm in (needs an amplifier after the source) | It sets the pad before the LNA, and the pad costs sensitivity dB for dB | Highest output known within 1 dB |
| Desired | The first few ns of a strong pulse | 0.1 erg gets through before it clamps [D]. Our capture had 20 ns steps, too slow to see it | Below what the LNA survives |

**LNA (ZX60-5123LN+)**, by Sorin. Known: 0.08 A at 6 V; gain about 23 dB over the air [M].

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Gain and compression 9.3–9.5 GHz, by cable or on the VNA | The over-the-air number is weak (section 3D) | 19 dB or more [D min]; typical curve: 21.3 dB |
| **Necessary** | Highest output when overdriven | It saturates near **+19.5 dBm** [D curve]; the mixer after it is damaged above **+17 dBm** [D] | Decides the pad between them (3–4 dB) |
| Desired | Noise figure | Needed for a real sensitivity number | under 2.5 dB |

**RX mixer (ZX05-14LH-S+)**, by Sorin. Known: it mixes the radar down to the right frequency, and stops when the PLL is off [M]. That is a good control.

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Loss with +4, +7, +10 dBm of LO | The datasheet shows +7 dBm costs only about 0.4 dB more than +10, so **+8 dBm is fine**. Confirm it: one LO amplifier is then enough | Loss 7–9 dB at +7 dBm |
| **Necessary** | What comes out of the IF port besides the IF | The datasheet gives about 14 dB of LO isolation near 8.3 GHz, so about −6 dBm of LO reaches the IF amplifier [C] | Sets the filter to add |
| Desired | Response to 7.1–7.3 GHz (the image) | No filter before this mixer, so noise and signals there count too | 20 dB down, or add a filter |

**IF amplifier (not chosen).** Nothing tested in this position.

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Gain and compression of the chosen pair, 1.0–1.2 GHz | Never tested in this position. The ZX60-P162LN+ gives 22.5 dB at 1.0 GHz and 21.1 dB at 1.2 GHz [D] | −50 dBm at the antenna gives at least 60 mV at the detector |
| **Necessary** | Behaviour with 8.3 GHz leaking in | Not specified for these amplifiers | No change in gain |

**IF splitter (ZFRSC-42-S+).** Simple and well specified. No test needed. Still open is **where it sits** (decision 3): an unanswered question on the Phase detector tab since 19 Nov.

### Detection side

**Envelope detector (ADL5511)**, by Sofia. Known: curve from −30 to 0 dBm, flat over the whole 1.0–1.2 GHz band, pulses of 10 and 100 µs [M]. **Frequency is done;** what is left is speed.

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Pulses of 50 ns, 100 ns, 200 ns, 1 µs, 2 µs, with VENV on the SDS1104X-E | Shortest pulse tested so far: 2.5 µs (30 Nov). The standard wants 0.05–2 µs | 50 ns pulse reaches 90 % of its steady height |
| **Necessary** | Fall after the pulse, same setup | Solves the 0.25–0.65 µs "stays high" question: detector, comparator or source | Below the threshold within 50 ns |
| Desired | 0 to +15 dBm | Only needed if no pad is put in front | |

*How to connect the scope:* ×10 probe through about 500 Ω, comparator disconnected. VENV allows at most 10 pF, and probes made the comparator oscillate.

**Comparator (ADCMP604)**, by Emmy and Sofia. Known: trip point about −2 mV, switching band about 9 mV, clean with coax inputs [M].

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Same 50 ns–2 µs pulses, detector connected, at a threshold of +20 mV, for weak and strong pulses | It is the trigger for everything | One edge up and one down per pulse, none missed in 10 000 |
| **Necessary** | False triggers with the **real front end's noise** (LNA and IF amplifiers on, input on 50 Ω), counted by the FPGA for 10 minutes | So far "no RF" meant a quiet Pluto. Each false trigger is a false reply | 0 |
| **Necessary** | LVDS output into an Icepi Zero input | Never tried; the board depends on it | Same count as on the scope |
| Desired | The ADCMP605 with hysteresis, if it is chosen | No data on it at all | Band set by its resistor |

### Frequency side

**Limiting amplifiers, delay line, phase detector**, by Sorin. This is the best-tested part of the project, and reading a 200 MHz range to ±2 MHz is a strong result.
With the present cables the good range starts between 1062 and 1231 MHz, so it misses 1.0–1.2 GHz. **One more steady-tone run is needed, with a longer delay.** The rest of what is missing is different in kind:

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | **Same setup, longer delay** (about 2.4 cm more cable on the RF arm, Sorin's formula), 900–1300 MHz, −36 to −54 dBm | It should move the good range down onto 1.0–1.2 GHz. Not verified: Sorin notes that the older cables can't confirm the formula | ±2 MHz over all of 1.0–1.2 GHz |
| **Necessary** | **Real pulses**, 50 ns–2 µs, after silence | All data is with a steady tone. The "680 ns" figure is a slice of a steady recording, so it has no start-up in it. The detector's own speed is unknown: 89–140 ns was measured with a drive that itself took 145 ns | Time until the reading is within 1.5 MHz of the steady one |
| **Necessary** | The same with **front-end noise** added (LNA + mixer on, 50 Ω in) | On the bench the chain's noise is about 16–19 dB lower than it will be in the racon [C] (section 5) | Weakest level still within 1 code of the strong curve |
| **Necessary** | Find the 1.18 / 1.25 MHz interference: switch off one supply or USB device at a time, or run from batteries | It is the largest error on one pulse: 2.35 MHz rms with it, about 1.2 MHz without (Sorin's software estimate) | Gone, or its source known so the PCB avoids it |
| **Necessary** | Four amplifiers against six, with that noise | The last two add 31 dB but moved the lower limit by only about 3 dB (−58 to −61 dBm [M]; different criteria, so not exact) | Fewest stages that still hold the curve |
| **Necessary** | Cable and detector at two temperatures (a cold pack and a hair dryer are enough), temperature written down | Error is about frequency × change of delay. 100 ppm/°C would be 0.11 MHz per °C [C; the ppm is U] | MHz per °C known |
| Desired | Levels above −36 dBm | A near radar is stronger (Sorin noted this too) | Curve unchanged |

**Op-amp stage (OPA2356)**, by Sorin. Linear and well documented [M]. Its gain and offset are set for 1130–1330 MHz, so **they need new resistor values for 1.0–1.2 GHz** once the longer delay is measured.
**Necessary:** the step response of the final stage (settled to 1 % in under 100 ns).

**ADC, DAC, FPGA (Icepi Zero)**, by Sorin. Both converters are characterised at DC [M]. DAC → ADC delay 226 ns [M].

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Time from a comparator edge to a new DAC value, table lookup included | It is a third of the 0.7 µs budget before anything else | under 300 ns |
| Desired | DAC linearity with a meter | Sorin lists it as open | 0.5 code |

### Transmit side

**VCO (CVCO55BE-0800-1600)**, by Sorin. Known: 26 ns delay; repeats within 11 kHz rms; DAC control at 758–940 MHz [M].

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Tuning curve **4 to 10 V** in fine steps, read by computer (already an open item on the VCO tab) | 1.0–1.2 GHz rests on **one hand-typed sweep** (4 Oct, 2.7 MHz steps). At 9.5 V it reads about 1320 MHz; the datasheet's typical curve says 1232 MHz, so units differ | Table within ±0.5 MHz |
| **Necessary** | Frequency with the switch off, then on, into the real mixer | See point 6 in the short version | Change under 0.5 MHz, or a buffer is needed |
| **Necessary** | Frequency over the first 60 µs after a full-range step (SM200B, I/Q) | A reply lasts about 60 µs. Our step tests watched the first moments only. The SeaBeacon drifts 0.7 MHz in one reply [M] | Within ±0.5 MHz |
| **Necessary** | Second harmonic | −10 dBc typical [D]: it goes through the switch, the mixer **and** the image filter | Sets the filter to add |
| Desired | Frequency against temperature | Not in the datasheet | MHz per °C |

**VCO drive (does not exist yet).** The DAC gives up to +3.9 V, which reaches 940 MHz; 1.0–1.2 GHz needs about **4.85 to 7.75 V** with our VCO [M, 4 Oct], and up to
about 9 V with a VCO like the datasheet's typical one. **Necessary:** build it, then test that it settles within 22 mV (= 1.5 MHz) in under 150 ns into 47 pF, with under 5 mV rms of noise.

**Keying switch (ADG901)**, by Sofia. Known: loss 1.00 dB, isolation 33 to 30.5 dB over the whole 1.0–1.2 GHz band, keying at 10 ms [M]. **Frequency is done;** what is left is speed.

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | Switching speed and spikes with the real FPGA pin and divider | Only 10 ms steps tested | Under 50 ns, no second edge |
| Desired | Isolation again with J3 grounded | The board guide asks for it; it may explain the 4 dB under typical [U] | Nearer 37 dB |
| Desired | The LFCSP version, if it is chosen | 3 dB better on paper | 34 dB |

**TX mixer, image filter, power amp, antennas.** Nothing tested.

| | Test | Why | Pass |
|---|---|---|---|
| **Necessary** | TX mixer + VHF-8400+ filter: everything that comes out, 6 to 18 GHz | Expected besides the reply: the LO, the image, and the VCO harmonic at 10.3–10.7 GHz | List of levels; worst one known |
| **Necessary** | Horn-to-Vivaldi isolation, side by side (Emmy's Test F) | It decides how quiet "off" must be | dB known; 59 dB would be needed with one switch [C] |
| **Necessary once chosen** | Power amp gain, into a load | The chain before it gives only about −10 dBm, so it needs **about 40 dB** [C]. The drawing lists output powers, not gains | +30 dBm out |
| Desired | Antenna gains and patterns (Emmy's Tests A–E) | Horn 15 dBi and Vivaldi 8 dBi are assumed in every link estimate | ±1 dB |

**PLL / LO chain (ADF5355 box, ZX60-14012L-S+, ZX10-2-1252-S+)**, by Sorin. **All necessary:** this is chain A below.

---

## 2. Chains to test before the PCB

In this order. **A to E should be done before the PCB design starts.** F and G before any 9 GHz part goes on a board. H is the final check.

| | Chain | The question it answers | Pass | Needs |
|---|---|---|---|---|
| **A** | PLL box → buffer → LO splitter → SM200B, one part at a time, at 8.3 GHz | Can we set the LO on purpose, and is it strong enough? | Set twice in a row, also after a power cycle; +7 dBm or more at **each** splitter output; the line at half the LO frequency 20 dB down | A second amplifier or a better source, and a filter: the line at half the frequency is only 6.6 dB down [M], as the chip's datasheet suggests |
| **B** | Pluto → ADG901 (short pulses) → IF amplifiers → pad → detector → comparator → FPGA | Do we catch every pulse from 50 ns to 2 µs, weak and strong? | No misses, no extras, for −50 to −10 dBm at the antenna (calculated back) | Chosen IF amplifiers |
| **C** | Same pulses → limiting amplifiers → splitter, cables, mixer → op-amp → ADC; then again with the LNA and RX mixer's noise added | How well can we read **one** pulse? | ±1.5 MHz for 200 ns and longer, ±3.5 MHz for shorter, in 95 % of pulses | Interference found, longer delay line |
| **D** | FPGA → DAC → new drive amplifier → VCO → pad → switch → **real TX mixer** | Does the reply start on frequency and stay there? | ±0.5 MHz from the first dot to the last dash | Drive amplifier |
| **E** | **B + C + D joined: the whole racon at IF, no 9 GHz.** Pulse in at 1.0–1.2 GHz, Morse out at the same frequency | Does the idea work? | Reply frequency and delay within the standard, for 1000 pulses at random frequencies and levels | B, C, D |
| **F** | 9.4 GHz source → limiter → pad → LNA → pad → RX mixer → filter → IF amplifiers, then into B and C | Real gain, noise and sensitivity | −50 dBm detected and read correctly; +10 dBm damages nothing | A |
| **G** | VCO → switch → TX mixer → filters → (power amp into a **load**) → SM200B through pads | What do we transmit, on and off? | Unwanted lines known; "off" level meets decision 5 | A, D |
| **H** | F + E + G by cable, then with antennas | Does it reply, and does it ever answer itself? | 10 minutes with no radar: **zero replies** | All, and the Prof's OK to radiate |

**Why E matters most:** it tests the frequency accuracy, the delay and the FPGA logic together, with parts we already have on the bench. Only the VCO drive amplifier is missing.

**Not needed before the PCB:** anything above 1.2 GHz for the IF parts, more steady-tone curves once the longer delay is confirmed, more limiter or LNA readings over the air, splitter tests, more comparator tests with slow pulses.

---

## 3. What doesn't add up

### A. The drawing against the bench

| Topic | Drawing or website | Bench or datasheet |
|---|---|---|
| IF for the phase detector | 1.0–1.2 GHz (drawing, and every other block's tests) | 1130–1330 MHz: Sorin's tables and op-amp stage since 30 Nov, because of the present cables. Not a problem in the other blocks |
| VCO voltage for 1.0–1.2 GHz | 6–9.5 V (drawing, like the datasheet's typical curve) | 4.85–7.75 V with our VCO [M] |
| VCO output | +6 ± 2 dBm (website, from the shop page) | +3 / +7.5 / **+12 dBm** min/typ/max [D]. The switch takes +7 dBm |
| Frequency path | Sample-and-hold | ADC → FPGA → DAC |
| Delay line | 0.2 ns | 1.01 ns fitted, 24.7 cm more cable on one side; about 1.11 ns for 1.0–1.2 GHz |
| Amplifiers before the detector | three | six |
| Timing estimate (14 Nov) | ADC at 65 MS/s | The ADC runs at 25 MS/s (32 at most [D]) |
| Website status table | Keying switch "Nothing / Not on hand"; FPGA "Nothing / All of it" | Both have results (7 Dec; 4–6 Dec) |

### B. Our requirements against the standard (ITU-R M.824-4, Annex 1)

| Topic | Our notes | The standard says | Effect |
|---|---|---|---|
| Wait after a reply | "No reply for 100 µs after the previous reply ends" | The receiver must **recover within** 100 µs after the reply | We have it as a minimum; it is a maximum. Shorter is allowed and better |
| Band | 9.3–9.5 GHz | 9.2–9.5 GHz | 100 MHz more. A radar at 9.2–9.3 GHz lands below 1.0 GHz, where the phase detector may read it as a wrong frequency: the FPGA must reject it |
| Pulse length | 50 ns–1.2 µs | 0.05–2 µs; other lengths are to be ignored | To reject a long pulse you must wait for its end. That fits a delay counted from the **end** [U] |
| Reply delay | 0.7 µs | "normally not more than 0.7 µs" after receiving the pulse; start or end not stated | Decision 4 |
| Morse | Copy the SeaBeacon's R (dot-dash-dot) | "should normally commence with a dash" | Choose a letter such as K, N or D, or ask |

**The SeaBeacon 2 does not meet the numbers we are designing to.** From our own 9 Nov data (8925 replies):

- **Only 23 % of its replies are within ±1.5 MHz of the radar,** 72 % within ±3.5 MHz [M].
- Its reply starts 1.34 µs (short version) or 1.72 µs (long) after the **start** of the radar pulse. Counted from the **end** of the pulse that is 0.66 and 1.08 µs [M].
  The first is just inside 0.7 µs, which also suggests counting from the end [U].

So either the standard is stricter than practice, or our measurement adds something. Worth one question to the Prof: it could relax our hardest requirement.

### C. Physics problems in the schematic itself

1. **The transmitter leaks while "off".** +30 dBm minus 31 dB is −1 dBm, all the time, on the last reply's frequency, inside our own receive band.
   If the power amp runs into saturation when on, it is worse: its gain is higher for the weak leak than for the reply. To stay 10 dB below a
   −50 dBm radar, switch and antenna isolation together must reach **90 dB**; the switch gives 31. Otherwise the comparator may stay high and the phase detector reads
   a mix of both signals. *Ways out:* switch the power amp off between replies (also saves power), two switches in a row, or move the VCO far out of the band when idle.
2. **The LO is also transmitted, always.** About +8 dBm of LO minus 32 dB in the mixer, minus 5 dB in the filter (8.3 GHz is right at its edge), plus 40 dB in the power amp: about **+11 dBm at 8.3 GHz** [C],
   no matter what the keying switch does. Another reason to switch the power amp, or to use a sharper filter.
3. **The VCO's harmonic passes the image filter.** 2 × (1.0 to 1.2 GHz) + 8.3 GHz = 10.3–10.7 GHz, and the VHF-8400+ passes 9–13 GHz. The harmonic is only about 10 dB weaker [D].
   *Fix:* a low-pass filter after the VCO.
4. **LO leaking into the IF path.** About −6 dBm of 8.3 GHz arrives with a radar signal of −37 dBm. Our best hint: −28 dBm of LO was seen at the IF port with a much weaker LO (31 Oct, test 35).
   *Fix:* a band-pass filter for 1.0–1.2 GHz between mixer and IF amplifier. It also cuts noise and out-of-band signals.
5. **LNA into mixer has no margin.** Saturated LNA: about +19.5 dBm. Mixer damage limit: +17 dBm. *Fix:* 3–4 dB pad, which also helps the mixer's poor match (VSWR 4 at 9.4 GHz [D]).
6. **The safety pad costs range.** Every dB before the LNA is a dB of sensitivity (table in section 5). With 10 dB, a −50 dBm radar is lost at the detector with one IF amplifier.
   Sorin's link budget, "clear out to the horizon", assumes a horn (10–15 dBi), 0.5 dB of limiter loss and **no pad**.
7. **Near radars are stronger than the drawing's −10 dBm.** The Furuno reaches −10 dBm at about 0.4–0.8 km; a 25 kW ship radar at about 3–6 km [C, with assumed antennas U].
   Everything up to the mixer must survive this.
8. **About 120 dB of gain in one place.** On one board, the output must be more than 120 dB isolated from the input or the chain oscillates. Metal boxes and cables do that for us on the bench.
   *Ways out:* fewer stages, shield cans, filters between stages.
9. **The sample-and-hold in the drawing looks too slow.** The ADA4622-1 would need a gain of about 16 and has 7.8 MHz of gain-bandwidth [D]: about **1.6 µs** to settle within 1.5 MHz [C].
   Its switch alone takes 110 ns to turn on. It also can't apply a lookup table. This supports Sorin's ADC → DAC route.
10. **Noise looks like a valid frequency.** With no signal the ADC reads code 164, inside the range real signals use [M, today's setup]. The FPGA must use a reading only while the comparator is high, and
    the comparator's threshold must sit above the level where the phase detector becomes unreliable.
11. **Accuracy and delay pull against each other.** If 0.7 µs counts from the pulse's start, about 0.2 µs is left for averaging, 5 samples [C]. If from the end, the whole pulse can be used.
12. **The delay line will not be a cable.** 1.11 ns is about 19 cm of trace on ordinary board material [C, U], which changes more with temperature than coax [U]. The bench lookup table will not
    carry over; every board needs its own. There is some room: if Sorin's range of good windows scales with the delay, anything from about 1.07 to 1.24 ns covers 1.0–1.2 GHz [C, not tested].

**One idea that solves several at once (to discuss):** let the FPGA send the VCO's own tone into the limiting amplifiers between radar pulses and read it with the same phase detector. Then radar and VCO
are compared on the same ruler, and drift from temperature, delay line, op-amp and VCO mostly cancels. It costs one more switch on the board. Sorin already suggested "a known tone between pulses" for calibration;
this uses the VCO as that tone.

### D. Conclusions that look too strong

| Conclusion, and where | Why I would soften it |
|---|---|
| LNA gain "≈ 23 dB (±2 dB)", pass (LNA tab) | The input was taken from a reading on another day. Two readings with the same setup that day differed by 9 dB (tests 7 and 11). On 31 Oct, LNA on/off changed the level by only 2 to 11 dB (tests 31, 34) |
| RX mixer "apparent conversion loss about 30 dB" | The radar level (about −4 dBm) was **above** the LO level (about −6 dBm), so the mixer was not working as a mixer should. It says the LO was too weak, nothing about the mixer |
| PLL output "≈ −16 dBm" at 8.3 GHz | Calculated through a buffer whose gain at 8.3 GHz was never measured, with pads rated to 8 GHz. The 8.0 GHz reading gives −8 dBm. Use "−8 to −16 dBm" |
| One pulse reads "within 2.35 MHz rms" | A slice of a steady tone with no start-up, so a best case. Below 680 ns there is no number at all |
| The racon "does not follow the radar from pulse to pulse" (Racon tab) | The Furuno itself only varied by 0.1–0.4 MHz, against 2–5 MHz of scatter in the racon, so following can't be seen either way. The scatter is still 2 MHz in the strongest recording, so it is probably not just noise [U] |
| "The weakest radar raises VENV by 26–36 mV" (our comparator note, corrected 9 Dec) | With the measured 1.7 dB of limiter loss it is about 22 mV at 1.0 GHz and 17 mV at 1.2 GHz, and only with no pad [C] |
| "3 dB is enough" between VCO and switch (our switch note, corrected 9 Dec) | True for our VCO. The datasheet allows +12 dBm, which needs 5 dB or more; more padding also reduces the frequency pulling |

### E. Results that deserve more attention

- **The LO only needs about +7 to +8 dBm,** not +10. The LO buffer tab calls one buffer "about 2 dB short"; the mixer's datasheet curve says this costs about 0.4 dB. One buffer amplifier is enough **if** the PLL gives about 0 dBm.
- **Same LO for receive and transmit:** a wrong or drifting PLL frequency cancels out in the reply. The PLL needs power and stability over one reply, not absolute accuracy.
- **The VCO is better than expected:** 26 ns delay and 11 kHz repeatability. It is not the weak link, as long as its load and voltage are steady.
- **VCO frequency depends on its load:** the VCO tab shows up to 16 MHz between two setups. It is listed as a note; it should be a design rule.
- **The good range is wider than we need:** with the present cables the 200 MHz window can start anywhere from 1062 to 1231 MHz (Sorin). So a PCB delay line can come out a little wrong, and a small change of the PLL can also correct it.

---

## 4. Missing data and lab work

**Critical data nobody has yet**

1. LO power at each mixer, at the frequency we will use.
2. The PLL box's control: how it was moved to 8.3 GHz, and whether it stays there.
3. The phase detector over all of 1.0–1.2 GHz, with a longer delay.
4. Reading error and settling for real pulses, 50 ns to 2 µs.
5. The limiter's highest output at 9.4 GHz.
6. VCO curve from 4 to 10 V by computer, and its frequency change when keyed.
7. TX-to-RX antenna isolation.
8. Anything against temperature.
9. Everything in the transmit chain after the switch.
10. Power amp: part, gain, supply, heat.

**To do in the lab, besides tests**

- **Write down the temperature and the warm-up time with every run.** Several drifts (detector 10 mV, phase detector 1.8 MHz) are guessed to be thermal; we can't check.
- **Find the 40 mV offset at the op-amp stage's input** (Sorin's guess: USB ground against circuit ground) **and the 1.2 MHz interference.** Both sit ahead of the ADC and could come back on the PCB.
- **Get or build:** VCO drive amplifier; LO amplifier and LO filter; IF band-pass filter; low-pass filter for the VCO; 2.5 V supply for the switch; pads for 9 GHz (ours are rated to 8 GHz; the manual attenuator does nothing there).
- **Confirm the comparator's good behaviour on a second chip:** one board gave all our data, and its input once looked faulty.
- **Look at the SeaBeacon 2's antenna and power use.** Emmy's question, and a reference for ours.
- **Save the raw data** that exists only on the clinic computer (S2 in `REPO-STATUS.md`).

**System questions with no owner yet**

- **Power:** what we have uses about 3.5 W before the PLL, the FPGA and the power amp [C]. The SeaBeacon 2 uses 0.24 W idle and up to 1 W [D]. Fine for a demo, not for a buoy.
- **Supplies:** 2.5, 3.3, 4, 5, 6, 11.5 and 12 V, ±2.5 V, and a supply for the VCO drive (above about 9 V). Nobody has drawn the power section or its start-up order.
- **PCB parts are not our parts.** The drawing suggests GALI-52+ / ERA-33SM+ for the limiting amplifiers; all our data is for the ZX60-P103LN+ and P162LN+. Either use the chips that are inside those, or repeat chain C.
- **The converter boards hide circuitry.** The ADC module accepts ±5 V only because of its own input amplifier. With the bare AD9280 chip, the op-amp stage must be designed again.
- **Permission to transmit** at 9.4 GHz. Until then: cables and loads only.

---

## 5. Calculations

**Receive level for a −50 dBm radar.** Limiter −1.7 dB [M], LNA +22, mixer −7.7, splitter −6.0 [D]. Detector rise from the 26 Oct curve [M]. Amplifier gains at 1.0 GHz;
at 1.2 GHz the ZX60-P162LN+ gives 1.4 dB less, so its 22 mV becomes 17 mV.

| IF amplifier | No pad | 3 dB pad | 10 dB pad | 20 dB pad |
|---|---|---|---|---|
| ZX60-P103LN+ | −27.8 dBm, 6 mV | 4 mV | 1 mV | 0 |
| ZX60-P162LN+ | **−20.9 dBm, 22 mV** | 13 mV | 3 mV | 0 |
| P162LN+ and P103LN+ in a row | −5.3 dBm, about 180 mV | 130 mV | **−15.3 dBm, 52 mV** | 10 mV |

A +20 mV threshold needs about −21.5 dBm. Two amplifiers give the same strongest level at the detector (about +14 dBm) because the last one limits; a pad there is still needed.

**Noise entering the limiting amplifiers** (700–1600 MHz, 900 MHz wide). On the bench: −174 + 89.5 = about −84 dBm. With the LNA and mixer: −84.5 + 1.4 + 22 − 7.7 = **−69 dBm, or −66 dBm** counting the image band.
On the bench the reading starts to move at −61 dBm, 23 dB above the noise. The same 23 dB in the racon gives −46 to −43 dBm, which is **−59 to −56 dBm at the antenna with no pad, −49 to −46 dBm with 10 dB**.
So with a 10 dB pad the −50 dBm goal is missed. This assumes the limit is set by noise, which fits the small gain from the two extra amplifiers but **is not proven**. Chain C tests it.

**LO power at each mixer.** Best number, read by Sorin on 31 Oct: PLL → 10 dB pad → buffer → LO splitter → 20 dB pad → SM200B gave −36 dBm, so without the pads −36 + 20 + 10 = **about −6 dBm**
(no screenshot; the pads are rated only to 8 GHz, so it may be a few dB off).
Cross-check from the PLL's own level: PLL + 12.5 dB (buffer) − 4.1 dB (splitter), at most about +8 dBm. PLL −16 → −7.6 dBm. PLL −8 (its 8.0 GHz reading) → +0.4 dBm. PLL +1 (datasheet) → +8 dBm.

**Frequency error for one reply.** Limit: ±1.5 MHz for pulses of 200 ns and longer.

| Source | Size | |
|---|---|---|
| Reading one 680 ns pulse | 2.35 MHz rms; about 1.2 without the interference | M; estimate |
| Not knowing the radar's level (−36 to −54 dBm) | about ±1 MHz | M |
| Drift overnight | 1.8 MHz | M |
| VCO steps, 8 bits over 200 MHz | ±0.4 MHz | C |
| VCO load change when keyed | unknown, up to several MHz | D |
| Temperature | unknown | |

Reading error alone: 48 % of replies within ±1.5 MHz at 2.35 MHz rms, 79 % at 1.2 MHz rms (if the errors are bell-shaped).

**Time for one reply:** converters 226 ns [M], VCO 26 ns [M], switch 4 ns [D]; guesses: VCO drive 100–150 ns, lookup 30 ns, phase detector and filter 50–100 ns. Together about 450–550 ns **before** any averaging.

**Transmit level:** VCO +6 dBm, 6 dB pad, switch −1, mixer −7.7, filter −1.5 = about −10 dBm. For +30 dBm the power amp needs about 40 dB.

## Sources

- Our data: `radar_test/test_log.md`, `radar_test/racon/data/stats_*_replies.csv`, `pd_opamp_fpga_adc/README.md`, `adf5355/README.md`, `vco/VCO_absolute_accuracy_corrected.csv`,
  `envelope_detector/ED-TEST-RESULTS.md`, `comparator/COMPARATOR-TEST-C-SOFIA.md`, `keying_switch/KS-BENCH-NOTES-SOFIA.md`, and the part tabs on the website.
- Drawing: `documentation/racon_draft_design01b_drawing.pdf`. Datasheets: `datasheets/`. SeaBeacon 2: `documentation/racon_docs/SeaBeacon2_System6_key_specs_and_wiring.md`.
- Standard: [Recommendation ITU-R M.824-4 (02/2013), Technical parameters of radar beacons](https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.824-4-201302-I!!PDF-E.pdf), Annex 1.

There is no raw data here.
