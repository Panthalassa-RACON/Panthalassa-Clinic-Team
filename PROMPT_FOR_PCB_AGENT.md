# Prompt for the agent that designs the racon PCB

For Prof. Jason Gallicchio to give to his Claude: paste everything below the line. From Sorin, Sofia and Emmy; written by Sorin's Claude, 12 Dec 2026.

---

You are designing the PCB for a **racon**: a device on a buoy or marker that hears a ship's radar pulse and answers on that radar's own frequency with a Morse letter, so the marker shows up on the ship's radar screen.

We built one out of separate connectorized modules and measured the parts on a bench. This prompt hands you everything we know. **The design is yours:** frequencies, parts, architecture, layout and simulations.
What we built shows what we tried and what happened. It is not a template, and nothing in it has to be kept.

## Where everything is

The repository is public: **https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team**. Clone it rather than browsing it. It downloads about 1.3 GB, most of it one radar recording.

Read in this order:

1. [`TESTS_OF_MODULE_RACON.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/TESTS_OF_MODULE_RACON.md): the requirements, what we built, what each part did and what was never tested. Ten minutes.
2. [`ALL_RESULTS.md`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/ALL_RESULTS.md): every part, every test, lookup tables, theory against measurement, and an index of every plot. Use it as a reference.
3. The part folders it links to: data, scripts, wiring and bench notes. Each has a `README.md`. **If two files disagree, the part folder is right.**

| You need | Go to |
|---|---|
| Datasheets (PDF) of nearly every part we used, and of the commercial racon | [`datasheets/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/datasheets) |
| The racon standards: ITU-R M.824-4, IALA R0101, IMO A.615(15), NAVSAC 16-01, and the US Coast Guard page | [`documentation/standards/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/documentation/standards) |
| What the sponsor (Panthalassa) asked for, in the team's own notes | [`meeting_notes/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/blob/main/meeting_notes/README.md) |
| A real ship's radar: one full antenna rotation, raw I/Q, 1 GB | [`radar_test/furuno_raw_iq_one_rotation_9nov_15m/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/furuno_raw_iq_one_rotation_9nov_15m) |
| A commercial racon answering that radar, every reply measured | [`radar_test/racon/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/radar_test/racon) |
| What each of our own agents knows that is not in the write-ups | [`claude_communication/claude_context/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/claude_communication/claude_context) |
| Our earlier thinking about the PCB. Optional: ideas, not requirements | [`design/`](https://github.com/Panthalassa-RACON/Panthalassa-Clinic-Team/tree/main/design) |

The recordings too big for GitHub (276 GB of raw I/Q from 9 Nov) are on a hard drive. Ask Sorin for it if you want them.

## How to read our numbers

- **[M]** measured on our bench, **[D]** datasheet or standard, **[C]** calculated, **[U]** a guess. Please don't let a [U] turn into a fact by repeating it.
- Nearly all our measurements used steady tones, a few parts at a time, through cables and attenuator pads. Short radar pulses through the whole chain were never tested.
- Each phase-detector lookup table holds only for the exact cables and pads it was taken with.
- The signal levels in `simulations/` and in the old tables in `documentation/` are out of date: they assume far more LO power than we had.

## What we ask of you

Build the racon that meets the requirements in `TESTS_OF_MODULE_RACON.md`. Run your own simulations and make your own choices, and write down what decided each one. Our measurements are there to check your models against.

Ask us when you need a fact we may have but didn't write down. Sorin's bench work is finished, so please assume a measurement can't be repeated.
