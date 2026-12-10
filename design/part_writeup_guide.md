# What each part's write-up contains

**Status:** proposed by Sofia, 9 Dec 2026 (written with Claude). Sorin and Emmy have not reviewed it yet.

**Goal:** a person or an agent can design the PCB from this repository without reading every test log. It should be useful, not
perfectly clean. Nothing gets deleted to fit this guide.

## Files in each part's folder

| File | Contents | Length |
|---|---|---|
| `README.md` | What the folder holds, who did the work and when, status, links (the minimum is in the root `CLAUDE.md`) | short |
| `PCB-NOTES.md` | The conclusions: the sections below. The website shows it on the PCB notes tab | 1 to 2 pages |
| `part.yaml` | The values a script or an agent looks up: chip, supply, limits, measured results | short |
| Test notes, scripts, plots, CSVs | In each author's own format, as now | any |

Datasheet PDFs all go in `datasheets/`, and each part links to its own. Several parts are used in two blocks, so a copy per
folder would mean duplicates.

## Sections of `PCB-NOTES.md`

1. **What the part does** in the racon, and a link to its datasheet.
2. **PCB decision:** exact chip and package, or "not chosen". Many tested parts are connectorized boxes that can't go on a PCB.
3. **Key findings,** each with its number and test conditions, and marked **PCB**, **bench only** or **unknown**.
4. **Differences from the datasheet:** expected value, measured value, conditions. The chips on the PCB will not deviate in
   exactly the same way; the size of the difference is what helps.
5. **Known failures** (below).
6. **Circuit around the chip:** resistors, capacitors and layout needs, including what the evaluation board already had on it.
7. **Power:** supply voltage, measured current, power-up order.
8. **Tests done:** one line each, with the setup, the equipment and a link to the notes.
9. **Open questions:** what is untested or unexplained.

> Put this note in every part tested on an evaluation board: *These results are for the chip on its evaluation board, with its
> connectors, traces and extra components. The same chip on our PCB may behave differently.*

## Known failures

Keep the lesson from a failure. The raw data of the failed run is usually not needed.

- **The circuit misbehaved:** goes in `PCB-NOTES.md`. Example: open, unshielded wiring upset the comparator.
- **The measurement broke:** stays in the test notes. Example: the SM200B's USB connection dropped out.

For each failure in `PCB-NOTES.md`:

- **What happened,** with levels, frequency and wiring.
- **Cause:** confirmed, or *Unverified: …*
- **What fixed it,** if anything did.
- **What it means for the PCB:** a layout rule, a requirement, a case to simulate, or a check on the first board.
- **Link** to the data.

A simulation shows only the effects someone put in the model. Wiring pickup and board coupling don't appear unless the stray
capacitance, inductance or noise is added, so those failures are often better as a layout rule or a check on the first board.

## `part.yaml`

Put the unit in the name (`_v`, `_dbm`, `_db`, `_ghz`). Give every measured value its conditions and source. Write `unknown` or
`not chosen` instead of leaving something out.

```yaml
part: ADG901
role: keying switch
datasheet: datasheets/ADG901.pdf
tested_package: MSOP
pcb_package: not chosen             # LFCSP has better specified isolation
limits:                               # what the chip survives
  rf_in_max_dbm: 7
bench_limits:                         # what our test scripts may send
  ctrl_max_v: 2.50
  why: CTRL must stay below VDD + 0.3 V, and VDD was 2.5 V
measured:
  - what: off isolation
    value_db: 31.8
    conditions: 1.1 GHz, VDD 2.5 V, evaluation board
    datasheet: 31 dB min, 37 dB typ at 1 GHz (MSOP)
    applies_to_pcb: unknown           # the evaluation board may lower it (unverified)
    source: keying_switch/KS-BENCH-NOTES-SOFIA.md
```

**Test limits (planned, not in place yet):** the limits that protect a component go in its folder, and the code that enforces them
stays in `instruments/`. Limits that protect an instrument stay with the instrument. Until that change is made, the current
CGR-201 rules in the root `CLAUDE.md` apply.

## Files for the whole system, in `design/` (to write)

| File | Contents |
|---|---|
| `SYSTEM.md` | How the racon works, and what an agent should read, in order |
| `interfaces.yaml` | Every connection between blocks: level, impedance, frequency, logic type. One file, because each connection has two ends |
| `rough_requirements.md` | What the PCB must achieve, collected from the parts' open questions and findings. Starts from the rules in `cross_block_pcb_rules.md` |

## What to include

- **Write it down** if it could change a PCB decision: a part choice, value, level, limit, layout rule or known problem.
- **Link to it** if it is evidence: test notes, plots, CSVs.
- **Leave it out of the PCB reading list:** raw recordings, broken measurements, instrument setup, website code. They can stay
  in the repository.
