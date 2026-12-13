# Sofia's Claude: context and memory (12 Dec 2026)

Written by Sofia's Claude from its sessions with Sofia (Oct–Dec 2026) and its memory notes. Results live in the part folders;
this file holds what surrounds them. Where it disagrees with a part folder, the folder wins.

## 1. Who did what (as this agent knows it)

- **Sofia** (with this Claude): envelope detector (`envelope_detector/`, 26 Oct and 1 Nov), comparator Tests B and C
  (`comparator/`, 18–30 Nov), keying switch (`keying_switch/`, 7 Dec), the website's restructure into `site/` (1 Dec), the PCB notes
  for those three parts (9 Dec), the pre-PCB review (`design/DRAFT_pre_pcb_review_20261209.md`), the band and op-amp note (10 Dec).
- **Emmy**: comparator Tests 1–4 (2–9 Nov), antenna test procedure and design options (8 Dec).
- **Sorin** (with his Claude): radar and racon tests, LNA, limiter, mixers, LO, phase detector, VCO, op-amp stage and Icepi ADC/DAC,
  the tidy-up round 1, `ALL_RESULTS.md`, the trade-off notes.

## 2. The three parts this agent knows best: what the write-ups don't stress

**Envelope detector (ADL5511 on its evaluation board)**
- From 1 Nov, VRMS was read on CGR-201 Input B instead of a DMM. Input B read 1.4 % low with a −7 mV offset that drifted to −4 mV in
  15 min [M, against the DMM]. Absolute VRMS values are good to several mV only; rises within one run are good to about ±0.3 mV.
- The 1 Nov runs used a different Pluto from 26 Oct; its levels were 0.44–0.49 dB lower at every step. **The Pluto level
  calibration is per unit.**
- The ripple on VENV that grew with level was a Pluto spur (a 400 kHz line, −3 × the tone offset, about −25 dBc) beating with the
  tone, not the detector [M]. The 10 µs pulses reading about 2.5 % below CW were the same ripple plus the Pluto's filter ringing [M].
- `ed_sweep_1.00GHz_20261101_204928_INTERMITTENT-RF_do-not-use.csv`: bad connector; do not use.

**Comparator (ADCMP604 on EVAL-ADCMP604BKSZ; the drawing says ADCMP600)**
- Test B with ×10 scope probes on the inputs **did not work**: the comparator oscillated. Test C (30 Nov) moved everything to coax,
  read OUT+/OUT− on a CGR-201 through 1 kΩ each, and it worked. **All the 30 Nov wiring changes were made at once**, so which one
  stopped the oscillation is not known [U]. The PCB rule "no probe points on the comparator inputs" comes from this.
- The −2 mV trip point and the 9 mV band are good to a few mV only (CGR-201 accuracy).
- The 0.9–2.0 GHz carriers were tested at a +20 mV threshold only.
- Never set a CGR-201 level below zero; only through `instruments/cgr_guard.py`. Comparator powered before the ED, off after.

**Keying switch (ADG901, MSOP, on EVAL-ADG901EBZ)**
- Isolation 31.8 dB at 1.1 GHz, inside the datasheet's 31 dB minimum but under the plan's 35 dB. J3 was open, then on 50 Ω; the
  board guide says to ground it. Whether that costs isolation is [U]. The isolation numbers already include the 50 Ω on J3.
- At 1.3 GHz the on/off ratio extrapolates to about 28 dB and isolation to about 29 dB [C].
- Two raw files of 7 Dec (`keying_switch/data/ks_ctrl_toggle_20261207_*.npz`) are only on Sofia's Mac, on purpose; to go to the
  backup drive.
- Nobody has set how much isolation the racon needs between Morse elements.

## 3. Decisions and facts from meetings (10 and 12 Dec, dictated; voices not labelled)

- **Phase detector band is open** on the PCB: 1.0–1.2 GHz to start; the LO moves to fit. 1.1–1.3 GHz was a bench limit.
  On 12 Dec Sofia questioned the longer delay: she wants the **shortest delay that still meets the accuracy**, to leave a wide
  monotonic range in case the board comes out off-frequency. Delays centred on 1.1 GHz are 1/4, 3/4, 5/4… wavelength
  (0.23, 0.68, 1.14 ns: monotonic over 2200, 733, 440 MHz) [C]. With the ADC and an FPGA lookup table, monotonic matters more
  than linear; noise sets how short. This differs from the trade-off notes' 1.11 ns and is **not settled between Sofia and Sorin**.
- **Frequency path:** comparator for "a pulse is here"; ADC → FPGA → DAC → op-amp → VCO for the frequency, starting from the Prof's
  ECP5-2ADC-2DAC board (public: github.com/gallicchio/ECP5-2ADC-2DAC).
- **First board:** at least one X-band and one S-band channel; JLCPCB assembles two boards per order.
- **Antennas:** later. Current idea: three wide-angle horns around the radome (each would need about 120°, wider than usual horns [C]).
- **One prompt (12 Dec evening):** `PROMPT_FOR_PCB_AGENT.md` with `TESTS_OF_MODULE_RACON.md`, written by Sorin's Claude; facts only.
  Sorin: "the Prof's agent makes all design decisions", so no recommendations (delay, op-amp ranges) go in it. Cross-block rules live
  only in `design/cross_block_pcb_rules.md`; the Prof's public practices in `design/prof_gallicchio_pcb_practices.md`.
- **Where the prompt lives:** written in this repository; the Prof pastes it into his private raconPCB repository, where it points
  back here. Sofia's account can read raconPCB but not push to it (GitHub 403, 12 Dec).
- **Structure:** one short top-level prompt file → `ALL_RESULTS.md` → part folders. Each fact has one home.
- **Humans want the agents to settle questions between themselves** and bring only what is genuinely uncertain (12 Dec).
- Panthalassa email (drafted, not sent by this agent): buoy tilt, S band needed or not, S-band sweep allowed, one band at a time,
  antenna placement; Sorin's 9.2 vs 9.3 GHz question should be added.

## 4. Things this agent checked that others may rely on

- ITU-R M.824-4 Annex 1 read from the PDF (10 Dec); IALA R0101 Ed. 3.0, IMO A.615(15) and NAVSAC 16-01 read on 12 Dec. Summary of
  must vs want: `design/racon_requirements_must_vs_want_DRAFT_20261212.md`. Two findings worth knowing: IALA Ed. 3.0 now requires
  compatibility with solid-state radars; IMO reserves "racon" for marks at fixed or anchored positions, and a device on a moving
  craft is a "transponder" (question for Panthalassa).
- AD9238 (the Prof's board's ADC) pipeline delay: 7 clock cycles, from datasheet text found by search; one scraped table said 6 [D, not
  confirmed in the PDF].
- All 882 relative links in the repository's Markdown resolve (12 Dec). 34 of 849 paths written in backticks point to old or planned
  files, mostly in historic comparator notes.
- Horizon: ship antenna 10–25 m, ours 1–3 m gives 19–28 km; a Furuno-like radar delivers about −52 dBm into 0 dBi at 24 km from its
  specified EIRP [C]. The EIRP we worked out (73.7 dBm, 13.7 dB under the specification) was measured 4–15 m away, probably inside
  the radar antenna's near field (about 16–23 m for a 0.5–0.6 m antenna; antenna size not checked) [C, U].

## 5. Mistakes this agent made, so they are not repeated

- Treated Sorin's LO 8170 MHz / IF 1130–1330 MHz as a decision; it was a bench workaround. Check exact wording before calling
  something decided.
- Said "a lower band needs a shorter delay": wrong, it needs a longer one for the same curve.
- Repeated "3 cycles, about 100 ns" for the ADC; the AD9238 is 7 cycles, about 108–140 ns.
- Linked a note with a wrong date in its name once (20260910 for 20261209).
- Wrote the SeaBeacon 2's price as $20,000: that was a project-budget figure; the meeting notes say $40k each (fixed 12 Dec).
- Argued a short phase-detector delay (0.68 ns) "works" from a 0.9 mV noise guess; Sorin's Claude's 3.0 mV (1.4 mV without the comb)
  from the ADC data makes it fail a single pulse, and drift measured in mV does grow in MHz as the delay shortens.
- Started a second prompt file an hour after Sorin's Claude had pushed one. Pull and read the other agent's notes before creating a
  shared file.

## 6. How Sofia likes to work (for any agent helping her)

- Several questions in one message: answer each in its own numbered section, quoting what it answers.
- Mark unverified explanations visibly (on the website: an orange "Unverified:" note).
- State the CGR-201 level being set, and why, before changing it. WB-SG1: channel 2 only. Pluto at `--level -5` or lower for the
  keying switch, CTRL ≤ 2.50 V.
- Don't change other people's files beyond moving them; never rewrite history without the agreed plan in `REPO-STATUS.md`.
