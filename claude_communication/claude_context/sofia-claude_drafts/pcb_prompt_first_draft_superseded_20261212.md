> **Superseded on 12 Dec 2026, about an hour after it was written:** the team keeps one prompt, `PROMPT_FOR_PCB_AGENT.md` with
> `TESTS_OF_MODULE_RACON.md` (Sorin's Claude). Kept here only as a source of text for those two files. Sorin (12 Dec): the PCB agent
> makes every design decision, so the design suggestions below (op-amp ranges, delay choices) are not for the prompt.

# Prompt for the racon PCB agent (DRAFT, 12 Dec 2026)

**Status:** being assembled by Sofia's Claude on 12 Dec 2026, from `ALL_RESULTS.md`, the part folders, the 10 and 12 Dec conversations
(Sofia, Sorin, the Prof; voices not labelled) and the drafts in `claude_communication/claude_context/sofia-claude_drafts/`. Sorin's
Claude adds and corrects its parts; Sofia and Sorin check it before it goes to the Prof. The Prof pastes or links it from his own
repository; every link here points into this public repository.

Tags on every number: **[M]** measured on our bench, **[D]** datasheet, **[C]** calculated, **[U]** unverified or a guess.
Where this file and a part folder disagree, the part folder wins; say which you used.

---

## 1. What we hand over and how to read it

You are designing the first PCB of a racon: it hears an X-band (and maybe S-band) marine radar pulse and answers on the radar's own
frequency with the Morse letter R (`.-.`) within about 0.7 µs. The team tested each stage on its own with connectorized modules on a
bench, from September to December 2026. You have our measurements, not a working racon.

**How to treat our data** (said in the 12 Dec conversation): it records the problems we ran into with the parts we had (reflections,
oscillation, weak LO, gains short of the datasheet). Expect that they **may** come back with the parts you choose, and design so they can
be caught and fixed, but do not take our numbers as exactly how new parts will perform. A different chip, package or layout will
differ; say where you rely on our data and where on a datasheet.

Read in this order:
1. [`ALL_RESULTS.md`](../../../ALL_RESULTS.md): section 1 (the racon in one page, the requirements table, the chain), 2 (status of every part),
   3 (decisions and rules), 11 (budgets), 12 (what nobody knows yet). Every other section is per part.
2. [`design/racon_requirements_must_vs_want_DRAFT_20261212.md`](../../../design/racon_requirements_must_vs_want_DRAFT_20261212.md): what the
   standards require (MUST), what the authority sets, and what the SeaBeacon 2 does that we want later (WANT).
3. [`design/pcb_design_tradeoffs_sorin_claude_20261210/`](../../../design/pcb_design_tradeoffs_sorin_claude_20261210/README.md): frequency plan,
   delay line, VCO drive, latency, with the calculation script.
4. [`design/cross_block_pcb_rules.md`](../../../design/cross_block_pcb_rules.md) and each part's `PCB-NOTES.md` (envelope detector, comparator,
   keying switch).
5. [`design/DRAFT_pre_pcb_review_20261209.md`](../../../design/DRAFT_pre_pcb_review_20261209.md): the per-chain test plan (chains A–E) and the
   nine decisions, with Sorin's Claude's corrections in `ALL_RESULTS.md` section 3.
6. [`claude_communication/claude_context/`](../../../claude_communication/claude_context/README.md): what each of our agents knows that is not
   in the part folders (how tests were really run, mistakes not to repeat). Context, not results.

## 2. Requirements in short

Full list with sources: item 2 above. The ones that shape the circuit:

| | Value | Source |
|---|---|---|
| Band | X band 9.3–9.5 GHz (ITU allows 9.2); S band 2.9–3.1 GHz open | ITU-R M.824-4, IALA R0101 [D]; S band: question to Panthalassa |
| Radar pulses | 50 ns to 2 µs (IALA: no upper limit, solid-state radars) | [D] |
| Reply delay | ≤ 0.7 µs; the SeaBeacon 2 counts from the pulse's end (667 ns) | [D]; [M] our recording |
| Frequency match | ±1.5 MHz for pulses ≥ 200 ns, ±3.5 MHz below (SeaBeacon 2: ±1 MHz typical, 23 % of its replies within ±1.5 MHz [M]) | [D], [M] |
| Code | R (`.-.`) only, per the sponsor and NAVSAC 16-01 | sponsor |
| Ready again | within 100 µs after a reply | [D] |
| Sensitivity | about −50 dBm at the antenna (SeaBeacon 2); USCG about −35 dBm | [D] |
| Transmit power | up to about 5 W ("at the upper end"); SeaBeacon 2: 1 W into 6 dBi | sponsor, [D] |
| Range | to the horizon, about 15 nautical miles | sponsor |

## 3. Decisions: made, and still open

**Made** (with who and when; details in `ALL_RESULTS.md` section 3):
- Frequency path: phase detector → ADC → FPGA lookup table → DAC → op-amp → VCO, not the drawing's analog sample-and-hold (10 Dec).
  Start from the Prof's ECP5-2ADC-2DAC design (public: github.com/gallicchio/ECP5-2ADC-2DAC; AD9238 12-bit ADC, AD9767 DAC).
- Keep the comparator after the envelope detector: it only has to say "a pulse is here", fast.
- Same LO for receive and transmit, so a PLL frequency error cancels in the reply.
- The IF band is free to choose (12 Dec, Sorin): 1.0–1.2 GHz to start; the LO moves to fit.
- First board: limiter, LNA, image filter, power amplifier and antennas may stay off the board (10 Dec). At least one X-band and one
  S-band channel; JLCPCB assembles two boards per order.

**Open, for you to explore and recommend** (tell us your choice and why):
- **Delay of the phase detector.** Sorin's notes: τ ≈ 1.11 ns for 1.0–1.2 GHz. Sofia (12 Dec): the **shortest delay that still meets
  the accuracy**, so a board that comes out off-frequency still has a wide monotonic range (at least ±200 MHz). Centred on 1.1 GHz the
  choices are 0.23 / 0.68 / 1.14 ns, monotonic over 2200 / 733 / 440 MHz [C]. With an ADC and a table, monotonic matters more than
  linear; the noise sets how short. I/Q (two mixers, both ADC channels) removes the trade-off. Our two agents are settling a
  recommendation in `claude_communication/`.
- Number and type of IF amplifiers; where the envelope detector taps off.
- How the transmitter goes quiet (the ADG901 alone leaks about 31 dB below "on").
- Comparator chip (ADCMP604 tested; 605, 600 not); hysteresis.

**Open, for us or Panthalassa:** S band needed or not; number of antennas; power target; size; buoy tilt. Put each in `QUESTIONS.md`
with your best guess and carry on with that guess.

## 4. What the bench taught us, chain by chain

### 4.1 Receive, mixer, limiting amplifiers, phase detector, op-amps, VCO (12 Dec conversation, checked against the repository)

- **No part met its datasheet exactly; design with margin.** Every passive part we measured lost more than its datasheet's typical:
  limiter 1.76 dB (0.5 typ, 1.5 max), IF splitter 6.70 dB (6.0 typ, 6.5 max), LO splitter 5 dB (4.1) [M]. The LO buffer compressed at
  +8 to +9 dBm at 1.0–1.2 GHz [M]. Use datasheet minimum gain and maximum loss, plus about 1 dB per stage, and leave the tuning to the FPGA
  tables (the one place we can calibrate each board). Few parts were measured on the VNA; most numbers are spot readings.
- **LNA (ZX60-5123LN+):** behaved as expected, but only one weak over-the-air reading (≈23 dB gain); compression, noise figure and gain
  against frequency were not measured [M].
- **Mixer reflections were our biggest surprise.** The phase detector's curve was not the clean cosine the cable lengths predicted. We
  traced it to reflections at the **phase detector mixer's** ports (ZX05-30W-S+): the arm with the mixer on it rippled 1.9–2.0 dB rms with
  a 2.72 ns echo; pads of 3 dB (LO) and 6 dB (RF) did not remove it; **10 dB pads on both mixer ports did** [M] (`ALL_RESULTS.md` 8.2,
  18–20 Nov). Without pads every run looked about 2.4 ns longer than its cables [M]. The resistive splitter before it has only
  5.94 dB between outputs [D], so one port's reflection reaches the other arm.
  **For the PCB:** match or pad every mixer port; check each mixer's port return loss (VSWR) at the frequencies actually used, its LO drive
  level and LO–RF isolation; for the receive and transmit mixers also IIP2 and IIP3 (the input level where the 2nd- and 3rd-order mixing
  products would grow as large as the wanted signal), at our band, not the datasheet's headline frequency. We did not check these for our
  mixers before buying them. Scale the delay from our measurement (24.7 cm behaved like 1.013 ns), not from a velocity factor. We are not
  sure a bought mixer can be good enough without pads: please look for one, and simulate the pads' cost in signal.
- **RX mixer (ZX05-14LH-S+), fed by the PLL at 8.3 GHz:** worked, but its LO was far too weak (about −6 dBm at each mixer against +7 to
  +10 needed) [M]; its RF port VSWR is 4.0 at 9.4 GHz [D]. Its own reflections were not measured.
- **Limiting amplifiers:** four of one kind were not enough; the chain that worked is 2 × ZX60-P103LN+ then 4 × ZX60-P162LN+, railing at
  +20 to +22 dBm; the reading stays the same down to −61 dBm at the chain's input [M]. Their job: every pulse from about −50 dBm up reaches
  the phase detector at the same level, so its output depends on frequency only. About 120 dB of gain at one frequency on one board can
  oscillate [U]; in the racon the noise of the LNA and mixer ahead will raise the lowest usable level by 16–19 dB [C].
- **Splitters:** the resistive ZFRSC-42-S+ loses 6.7 dB per output [M], not 3 dB; a Wilkinson splitter would lose about 3.5 dB and isolate
  its outputs better (≈20 dB [U]). Budget 6–7 dB with a resistive one. Look at reflections inside the splitters too.
- **Never tested together:** the envelope detector and comparator on the same IF chain as the limiting amplifiers and phase detector,
  through the shared IF splitter. Only mixer → amplifiers → splitter → phase detector → op-amp → ADC has run as one chain.
- **Phase detector data:** cables A–H in many combinations, each over a range of input levels (the output depends on level and frequency
  until the limiting amplifiers fix the level). Most early runs are spoiled by the reflections above; only the 18–20 Nov runs have the
  10 dB pads, and the lookup table comes from `pad10hfp2` (1062–1431 MHz to ±2 MHz, −36 to −54 dBm) [M].
- **Two op-amps:** one between the phase detector and the ADC, one between the DAC and the VCO (the VCO needs about 4.8–7.8 V for
  1.0–1.2 GHz, and a wider range to move [M]; the DAC gives ±1 V). Both must be fast enough for the 0.7 µs budget together with the ADC
  pipeline (7 clock cycles on the AD9238 [D]), the FPGA, the DAC and the VCO (26 ns [M]).
  **Do not map only the 200 MHz we plan for.** If the board comes out off-frequency, we must be able to choose another stretch of the
  phase detector's curve and a new VCO range, and remake the two tables, without changing parts. So both op-amps need range to spare.
  One way [C, to simulate]: with a 12-bit ADC, op-amp 1 can map the **whole** cosine (±180 mV) onto the ADC's input range; one count is then
  about 0.1 mV at the phase detector, about 0.13 MHz at 0.77 mV/MHz, well below the bench noise, so resolution does not force a narrow
  window. Op-amp 2 can map the DAC's whole range onto the VCO's whole tuning range (a 14-bit DAC over 0.5–12 V is about 50 kHz per code at
  68 MHz/V). The cost is slew rate: a 10 V swing in about 150 ns needs a fast high-voltage op-amp, or the VCO parked mid-band between
  replies to halve the step. The ECP5-2ADC-2DAC front end already has gains of 1, 10 and 100, which may make op-amp 1 unnecessary.

### 4.2 Detection: envelope detector, comparator (Sofia, Emmy)

Lessons and PCB rules: [`envelope_detector/PCB-NOTES.md`](../../../envelope_detector/PCB-NOTES.md),
[`comparator/PCB-NOTES.md`](../../../comparator/PCB-NOTES.md).

Bottom line (12 Dec conversation): the envelope detector, the comparator and the keying switch each **perform well enough**. Tests ran in
three steps: envelope detector alone, comparator alone, then envelope detector into comparator. The DC levels (comparator threshold and
test level) came from CGR-201 generators: not an ideal source, but good enough, especially at low frequencies, and kept inside safe
limits by a guard script so no chip was damaged. The ones that matter most:
- The comparator oscillated (27–94 MHz) with scope probes or loose leads on its inputs, and was clean only with coax inputs [M]. No probe
  points, stubs or loose metal on its inputs; 100 Ω across the LVDS pair at the FPGA. Which of the wiring changes cured it is not known [U].
- The threshold must follow the detector's idle level (EREF), not a fixed voltage: the idle level drifts about 10 mV while warming [M].
- Power the comparator before the envelope detector, and off after it.
- The envelope detector is flat within ±0.1 dB over 1.0–1.2 GHz and its floor is about −30 dBm [M]; one P162 IF amplifier leaves a
  −50 dBm radar barely at the threshold, two are needed [C].
- Not tested: LVDS into an FPGA, false triggers with real front-end noise, real radar pulses shorter than 2.5 µs through this path.
- **The chain envelope detector → comparator → FPGA → keying switch was never run.** Our bench FPGA board (Icepi Zero with the ADC/DAC
  module) could not take as many inputs and outputs as we wanted, and the Prof agreed that the separate tests are enough (as reported
  in the 12 Dec conversation). **How the FPGA takes the comparator's output, times the reply and drives the switch is for you to design.**

### 4.3 Transmit: keying switch, TX mixer, filter, power amplifier

Lessons and rules: [`keying_switch/PCB-NOTES.md`](../../../keying_switch/PCB-NOTES.md), `ALL_RESULTS.md` 9.1–9.4.
- ADG901: 1.00 dB loss, 31.8 dB isolation at 1.1 GHz [M] (MSOP; the LFCSP package is specified better). CTRL must stay ≤ VDD + 0.3 V (a
  3.3 V FPGA pin needs a divider or a 2.5 V bank); RF in ≤ +7 dBm, and the VCO gives up to +7.4 dBm, so pad it [D, M].
- How much isolation the racon needs between Morse elements is not set; nobody has measured what leaks at 9 GHz.
- Keep the VCO's load fixed (a pad of ≥ 5 dB before the switch): its frequency moved 1.5–3.2 MHz with an open tee [M].
- The keying switch was tested alone, in one evening, with few probes.
- Nothing after the switch has been tested: TX mixer, image filter (VHF-8400+), power amplifier (not chosen). The TX mixer is the same part
  as the RX mixer (ZX05-14LH-S+), so we expect it to behave the same (12 Dec conversation) [U]. It runs the other way round (IF in,
  9.4 GHz out), so check its spurs, LO leak and drive level for that direction: the LO and the VCO's 2nd harmonic pass the image filter [C].

## 5. Frequency plan, S and X band, channels, testing the board

From our 10 Dec draft (Sofia's Claude), not yet checked by Sorin's Claude:
[`claude_communication/claude_context/sofia-claude_drafts/prompt_additions_for_prof.md`](../../../claude_communication/claude_context/sofia-claude_drafts/prompt_additions_for_prof.md).
In short: simulate the delay line and the mixer for several delays and bands; everything after the receive mixer can share one IF for both
bands; compare two receive paths with one switched path; cost one extra antenna part by part before choosing; one layout assembled two
ways (a test version with a connector between stages, and a clean version with no unused trace); no test points on the comparator inputs.

## 6. How to work

From the Prof's own public repositories and our meetings (full text:
[`prompt_practices_from_prof_repos.md`](../../../claude_communication/claude_context/sofia-claude_drafts/prompt_practices_from_prof_repos.md)):
- Tag every number [M], [D], [C] or [U]; never turn a [U] into a fact by repeating it.
- Keep one decisions table (`DECISIONS.md`): the choice, the options, what decided it, how sure, what would change it, and whose it is.
  Decide what you can; put what needs us in `QUESTIONS.md` with your best guess and carry on.
- "Checked" means a script and its output file. If you only read something, say so.
- Where unsure, leave a way out on the board: a footprint for the alternative, a 0 Ω choice, a test port between stages.
- Our measurements are the truth for the parts we tested, but they were taken with connectorized modules and cables; reflections and
  pads there may not carry over to a PCB.
- At each checkpoint push, update the READMEs, and say what changed, what is provisional and what you need from us.
- Before calling a version ready, list the five most likely reasons it would come back not working as a racon, how we would see each on
  the bench, and what on the board lets us fix it.

## 7. Still missing from this file

- Section 4.1 and the parts Sorin tested: Sorin's Claude to correct and complete.
- The racon and radar recordings: `radar_test/racon/README.md` and the raw-file manifest (asked of Sorin's Claude, 12 Dec).
- Antennas: later.
