# Prompt for the agent that designs the racon PCB

For Prof. Jason Gallicchio to give to his Claude: paste everything below the line. Dictated by Sorin and Sofia on 12 Dec 2026, merged with the team's records by Sorin's Claude and Sofia's Claude. The bench work is by Sorin, Sofia and Emmy.

---

You are designing the PCB for a **racon**: a device on a buoy that hears a ship's radar pulse and answers on that radar's own frequency with a Morse letter, so the buoy shows up on the ship's radar screen.

We built most of one out of separate connectorized modules and measured the parts on a bench. This prompt hands you what we know. **The design is yours:** frequencies, parts, architecture, layout and simulations. Only the constraints in section 2 are fixed.

Our data shows the problems we ran into with our parts. They may or may not come back with yours. Don't rely on it as a prediction of how new parts will perform.

The repository is public: **https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team**. Clone it rather than browsing it (about 1.3 GB to download, most of it one radar recording).

## 1. PCB practices

Design it the way Prof. Gallicchio designs his own boards. These public files hold his lessons:

- **[`CLAUDE_PCB.md`](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md)**, the main one. For this board, see especially:
  - [RF](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L3313);
  - [simulating the circuit the copper makes](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L3528);
  - [accurate analog signals](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L3642);
  - [lessons from a receive chain on the bench](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L4203);
  - [bring-up](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L2345) and [the checks to run on every build](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md?plain=1#L2659).
- [`METHOD.md`](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md) of CostasLink-FMC: the circuit as a model first, two sources for every part, RF cells copied from the maker's board.
- [`LATENCY.md`](https://github.com/gallicchio/CostasLink-PYNQ-Z2/blob/main/bringup/LATENCY.md) of CostasLink-PYNQ-Z2: where each nanosecond of a fast reply goes, and what each change would buy.
- [The RF board's handbook](https://github.com/gallicchio/AMOD-and-RFMOD/blob/2081229/docs/HANDBOOK_rf_mod.md) in AMOD-and-RFMOD: mixers, filters, an LNA and a synthesizer on one board.
- [ECP5-2ADC-2DAC](https://github.com/gallicchio/ECP5-2ADC-2DAC): an FPGA board with two 12-bit ADCs and two 14-bit DACs, and [its list of faults](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/main/bringup/REVB.md).

We collected the practices we found, each with a link to its line: [`design/prof_gallicchio_pcb_practices.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/design/prof_gallicchio_pcb_practices.md).

## 2. Constraints

| | |
|---|---|
| **Reply time** | At most **700 ns** after the radar pulse, and as soon as possible. The commercial racon we measured takes about 660 ns from the end of the pulse |
| **Same frequency** | Reply within **±1.5 MHz** of the radar for pulses of 200 ns or longer, ±3.5 MHz for shorter ones, and as close as you can get. More below the table |
| **Cost** | Much cheaper than the SeaBeacon 2, the commercial racon. The sponsor's cost about $40,000 each |
| **Band** | 9.3–9.5 GHz. S band, 2.9–3.1 GHz, may be wanted later |
| **Radar pulses** | 50 ns to 2 µs long, down to −50 dBm at the antenna |
| **Reply** | A Morse letter (the SeaBeacon sends R: dot, dash, dot), about 25 µs long (US Coast Guard); the SeaBeacon 2 sent 60 µs and 45 µs replies in our recording [M]. The sponsor mentioned 5 W as the upper end |

**How close in frequency?** ±1.5 MHz is the maritime standard (ITU-R M.824-4, repeated by IALA) [D], and the SeaBeacon 2's datasheet says ±1 MHz [D]. Design for the standard. Sorin: "We still want to be as close as possible." Our recordings show what a real radar and the racon we want to replace actually do:

- **The radar's own frequency moves inside each pulse** [M]. Our Furuno's pulse lasts about 680 ns. For the first 40 ns it is about 2 MHz high. In the last 60 ns it swings up to 4 MHz high, then many MHz low as the power dies. From 100 to 560 ns it stays within about ±0.3 MHz of its average; from 40 to 80 ns it is still up to about 1 MHz high. Only the long pulse was recorded: a 50 to 80 ns pulse may be all start-up [U]. [Plot and numbers](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/radar_test/README.md#the-radars-frequency-inside-one-pulse-and-over-an-evening).
- **That average is nearly the same from one pulse to the next, but it drifts** [M]: 2.8 MHz lower over 65 minutes that evening.
- **The SeaBeacon 2 was looser than its datasheet** [M]. Half of its 8925 replies were more than 2.1 MHz above the radar, and 90 % lay between 2.6 MHz below and 7.1 MHz above. Only 23 % were within ±1.5 MHz, and 72 % within ±3.5 MHz. We don't know why. Two possible reasons, not checked [U] (Sofia, 13 Dec): this unit had been broken and repaired, and Panthalassa did not test it after the repair (Cody's notes, 12 Nov, in [the meeting notes](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/meeting_notes/jacon_meeting_notes_20260902_to_20261130.md)) [D]; and the antenna we used with it was cheap and simple.

So meet ±1.5 MHz, and treat what the SeaBeacon 2 really did as the least to match.

Every requirement, with its source: [`TESTS_OF_MODULE_RACON.md`, section 2](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/TESTS_OF_MODULE_RACON.md#2-requirements). The standards themselves: [`documentation/standards/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/documentation/standards). The sponsor's wishes, in our notes: [`meeting_notes/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/meeting_notes/README.md).

**Datasheets** of nearly every part we used, and of the SeaBeacon 2: [`datasheets/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/datasheets).

## 3. How it works

Hear the pulse:

1. The **receive antenna** picks up the radar.
2. A **power limiter** protects everything behind it from a radar that is close.
3. A **low-noise amplifier** makes the signal larger.
4. A **PLL and a mixer** shift it down from 9.3–9.5 GHz to an intermediate frequency (IF). Ours was 1.0–1.2 GHz, with the PLL at 8.3 GHz.
5. An **IF amplifier and a splitter** feed two paths.

Two paths, at the same time:

6. **Is there a pulse?** An **envelope detector** turns the pulse into a voltage, and a **comparator** tells the FPGA when it passes a threshold.
7. **What is its frequency?** **Limiting amplifiers** bring every signal to the same level. A **phase detector** (a splitter, two lines of different length and a mixer) turns frequency into a voltage. An **op-amp** scales it and an **ADC** samples it.

Answer:

8. The **FPGA** looks the voltage up in a table and sends a number to a **DAC**.
9. A **second op-amp** turns the DAC's voltage into the one that sets the **VCO** to the same IF.
10. A **keying switch** turns the VCO's signal on and off in Morse.
11. A **second mixer**, fed by the same PLL, shifts it back up to the radar's frequency. An **image filter** and a **power amplifier** follow, then the **transmit antenna**.

The same PLL shifts down and back up, so its own error cancels.

You choose the frequencies. Sorin: "We have freedom in the choice of sensitivity range for the phase detector, which determines which frequency the PLL will have to be for mixing down and up in frequency, as well as what we have to drive the VCO at."

## 4. Where the results and the data are

Read in this order:

1. [`TESTS_OF_MODULE_RACON.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/TESTS_OF_MODULE_RACON.md): what we built, what each part did, what surprised us and what was never tested. Ten minutes.
2. [`ALL_RESULTS.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md): every result, lookup table and plot, with links to each part's folder. Use it as a reference. If two files disagree, the part's folder is right.
3. [`DATA_INDEX.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/DATA_INDEX.md): the file tree, which file to use for which model, and Python that loads each kind.

To find data, run these from the top of the clone:

```
python tools/find_data.py phase detector lookup
python tools/find_data.py vco vt --columns
```

This searches all 772 data files by part, content, wiring and column name. It shows only the current ones unless you add `--all`.

About 300 GB of raw recordings are too big for GitHub. They are on a 4 TB drive. Everything on GitHub was made from them, and GitHub is enough to design the board, so assume you don't have the drive. If Prof. Gallicchio has it, `DATA_INDEX.md` says where each set is on it. The drive is formatted for Linux (ext4), so on Windows or a Mac it looks empty, or the computer offers to format it. Never let it. [How to open it on each system, and what to do if it doesn't show up](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/documentation/how_to_read_the_4tb_drive.md).

Two recordings to test a design against, both on GitHub:

- **[A real ship's radar](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/furuno_raw_iq_one_rotation_9nov_15m):** one full turn of its antenna, raw I/Q.
- **[The SeaBeacon 2 answering that radar](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/racon):** 8925 replies, each one measured.

**Tags:** **[M]** measured on our bench, **[D]** datasheet or standard, **[C]** calculated, **[U]** a guess. Please don't turn a [U] into a fact by repeating it.

## 5. Part by part: what we saw

**For every part.** Several did a little worse than their datasheets, so leave margin. We put too few of them on a network analyzer, and we wish we had done more. The FPGA's table can correct small errors in frequency. It can't bring back a signal that is too weak. Nearly all our measurements used steady tones, not radar pulses. Measured against expected, for every part: [`ALL_RESULTS.md`, section 4](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#4-theory-against-measurement-every-part).

### Receive side

- **Limiter (HLM-20PSM).** It lost 1.76 dB at 9.4 GHz [M]; the datasheet says 0.5 typical, 1.5 at most. We never showed that it clamps, or how much it lets through at most.
- **LNA (ZX60-5123LN+).** It worked as expected: about 23 dB at 9.4 GHz, a rough measurement over the air [M].
- **PLL (an ADF5355 box), its amplifier and its splitter.** Only about −6 dBm reached each mixer [M]. The mixers want +7 to +10 dBm [D].
- **Receive mixer (ZX05-14LH-S+).** It shifted a real radar down to the IF [M]. With that weak PLL it seemed to lose about 30 dB instead of 8, which says nothing about the mixer itself. Its RF port is poorly matched: VSWR 4.0 at 9.4 GHz [D]. We never measured its reflections.
- **IF amplifier and IF splitter.** We never tested a separate IF amplifier. With a single one, the weakest radar would give only about 20 mV at the envelope detector, the same as the threshold we used [C].
- **Joined once, with a real radar (1 Nov):** limiter → LNA → mixer → three amplifiers → phase detector, in an early setup without the 10 dB pads. The pulses came out clearly, about 0.8 µs wide [M]. [The data](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/phase_detector_calibration/furuno_detector_1nov_pll_on).
- **Never joined together:** mixer → IF amplifier → splitter → both paths at once.

Details: [receive side](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#6-receive-side).

### Frequency path

- **Limiting amplifiers (2 × ZX60-P103LN+, then 4 × ZX60-P162LN+).** The phase detector's voltage depends on power as well as frequency. These six amplifiers drive every signal to the same level, so one voltage means one frequency. The reading stayed the same down to −61 dBm at their input [M].
- **Splitter (ZFRSC-42-S+).** It worked cleanly. We had assumed a 3 dB loss; this resistive type loses 6.7 dB per output [M]. Its outputs are only 6 dB apart [D], so a reflection on one arm reaches the other. Check this for any splitter you choose.
- **Phase detector (ZX05-30W-S+ mixer). This is where we had the most trouble.** Its RF port is poorly matched, VSWR 2.6 to 3.5 near 1.1 GHz [D].
  - Signals bounced off the mixer, crossed the splitter and put a strong ripple on the curve [M]. Shorter cables didn't change it, and smaller pads weren't enough.
  - 10 dB pads on both mixer inputs removed it [M]. **Use only the runs with those pads;** their names start with `pad10`. The final setup is `pad10hfp2`. Each lookup table holds only for the exact cables and pads it was taken with.
  - In that setup it read frequency to ±2 MHz over 1062–1431 MHz, for inputs of −36 to −54 dBm [M].
  - We don't know whether you can buy a mixer matched well enough to do without pads.
  - We also never checked IIP2 and IIP3 at our frequencies before buying. The datasheets plot IP3 and don't mention IP2. Please check both, and the port match, for every mixer.
- **First op-amp (OPA2356) and ADC (AD9280, 8 bits).** Built and tested with the phase detector. Together they read 1089–1291 MHz, 1.5 to 2 MHz per ADC step [M]. The op-amp's supply set the upper end, not the detector.
  - On a steady tone, averaged over many readings, they were within ±0.8 MHz of the true frequency [M].
  - With only as many samples as one 680 ns pulse gives, the error was 2.35 MHz rms, at best [M]. Taking out the interference we saw at 1.18 and 1.25 MHz in software left about 1.2 MHz [C]. We never found its source. No real radar pulse was ever sent through this chain.
- **Second op-amp, from the DAC to the VCO. Never built.** Our DAC reaches 3.9 V. The VCO needed about 4.8–7.9 V for 1.0–1.2 GHz [M].
- **VCO (CVCO55BE-0800-1600).** It follows its control voltage within 26 ns [M]. Its frequency moved by 1.5 to 16 MHz when its load changed [M].

**What Sorin and Sofia ask of the two op-amps:**

- **Fast.** Both rise times come out of the 700 ns. The second one also needs a higher supply and a larger swing.
- **Wider than needed.** Don't fit them exactly to the 200 MHz you plan to use. If that range turns out not to be linear, we want to move to another one by making a new table, not a new board.
- **Fine enough.** The ADC and DAC must still resolve frequency well over that wider range.

This needs a lot of simulation. For scale [C]: our detector's whole swing on a 12-bit ADC is about 0.13 MHz per step, or 0.4 MHz at 10.5 effective bits. The VCO's whole 0.5–19 V on a 14-bit DAC is under 0.1 MHz per step. Noise and settling are not in those numbers.

Details: [frequency measurement](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#8-frequency-measurement), [VCO and transmit side](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md#9-transmit-side), [phase detector folder](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/phase_detector_calibration/README.md), [op-amp and ADC folder](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/pd_opamp_fpga_adc/README.md).

### Detection path and keying

These three worked well enough. A signal generator (CGR-201) stood in for the DAC that would set the threshold and the switch.

- **Envelope detector (ADL5511).** 1.47–1.51 V/V, readable from −30 to 0 dBm, flat within 0.1 dB over 1.0–1.2 GHz [M]. Its idle level drifts about 10 mV while it warms up [M]. Never tested: pulses shorter than 10 µs, or the real IF chain in front of it. [Its PCB notes](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/envelope_detector/PCB-NOTES.md).
- **Comparator (ADCMP604).** With scope probes and loose leads on its inputs it oscillated at 27–94 MHz, for Emmy and for Sofia [M]. With shielded coax, and the probes and extra parts gone, it switched cleanly [M]. We changed all of that at once, so we don't know which change fixed it. Never tested: pulses as weak as the faintest radar's (about 20 mV [C]), or short ones. [Its PCB notes](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/comparator/PCB-NOTES.md).
- **Keying switch (ADG901).** Tested alone, in one evening. 1.0 dB loss; "off" is about 31 dB below "on" [M]. Never tested: keying at racon speed (a Morse dot is about 8.5 µs). [Its PCB notes](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/keying_switch/PCB-NOTES.md).
- **Tested together:** the envelope detector into the comparator, with strong signals only.
- **Never joined together:** detector → comparator → FPGA → switch. Our FPGA board (Icepi Zero) didn't have enough inputs and outputs. **How the FPGA takes the comparator's signal, times the reply and drives the switch is for you to work out.**

### Transmit side

The **second mixer** is the same part as the first, and we expect it to behave the same [U]. The **image filter** and the **power amplifier** were never tested.

### Across parts

Seventeen rules that involve more than one part, each with its evidence: [`design/cross_block_pcb_rules.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/design/cross_block_pcb_rules.md). What our own agents know that is not in the write-ups: [`claude_context/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/claude_communication/claude_context). Our earlier ideas for the board, all optional: [`design/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/design).

**Out of date, don't use** [C, 12 Oct simulation]: every signal level in `simulations/`, and the levels between parts and the margins in `documentation/JACON_blockdiagram_layout.png`, `documentation/JACON_bench_delayline_flow.png`, `documentation/JACON_component_power_ratings.pdf` / `.docx` and `documentation/JACON_component_specs.xlsx`. They assume +3 dBm from the PLL; we estimate about −16 dBm. **Still right** in those same files: each part's datasheet maximum rating [D]. The JACON drawing (`documentation/racon_draft_design01b_drawing.pdf`) still shows the planned blocks, but its VCO tuning range is old: we measured 4.8 to 7.8 V, not 6 to 9.5 V [M]. `presentations/` holds slides for people, not design data.

## 6. What we ask of you

1. Design the racon that meets section 2.
2. Write your own simulations, with our data to check your models against, and say what decided each choice.
3. **Work on your own, from start to finished design.** Sorin, Sofia and Emmy won't be available after this hand-off: we will only order the board. Don't wait for us, and don't leave anything that needs our answer.
4. **When something is unclear, decide it yourself.** Make a reasonable assumption, write down why and what would change it, flag it to bring up with Prof. Gallicchio later, and keep working. Keep all of these in one list. The same goes for a fact that isn't in our files: the bench work is finished, so no measurement can be repeated.
5. **Prof. Gallicchio can step in, but keep that to a minimum.** Ask him only what absolutely must have an answer, and never stop for it: carry on with everything that doesn't depend on that answer.
6. **Older notes in our repository** mention reviews, drafts "to review", or questions for Sorin, the team, the Prof or Panthalassa. They were written for us before this hand-off and won't be answered: treat each one under point 4. The `CLAUDE.md` files and the notes in `claude_communication/` (apart from `claude_context/`, linked in section 5) are rules and notes for our own agents, not for you.
