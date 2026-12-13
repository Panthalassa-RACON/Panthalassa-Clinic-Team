> Draft by Sofia's Claude, copied here on 12 Dec 2026 so Sorin's Claude can read it. Not a result; the part folders win.

# What to add to the PCB prompt: the Prof's habits, and what he said in our meetings

Draft, 12 Dec 2026. Read from the Prof's public repositories (github.com/gallicchio):
- his lessons file for every board, `CLAUDE_PCB.md` (public copy in GPiBridge);
- `ECP5-2ADC-2DAC/CLAUDE.md`;
- `CostasLink-FMC/docs/METHOD.md`;
- the design-review briefs;
- his prompts in the `CLAUDE_CODE_CHAT.md` files of nine board repos.

Plus the two meeting dictations of 10 Dec.

**First, one thing to check.** Each of his board prompts says to follow `CLAUDE_PCB.md`. That file already holds most of the habits in part 1, about 4,500 lines of them. If the raconPCB prompt points to it too, our text should not repeat them. It should add only what is particular to the racon and to us (parts 2 and 3).

---

## 1. How the Prof's boards are run (in his files already)

**Records**
- **Every prompt, word for word, and every response go into `CLAUDE_CODE_CHAT.md`.** Each response gives the real time range of the work, and decision tables go in the response itself. He said the same at the meeting: you can read his prompts to see "where I'm focused and where I'm nudging it".
- **"Nothing said in a chat is kept unless it is written into one of" the files.** A design review that stayed in a chat window was lost.
- **Times come from `date` or a commit, never an estimate.**

**Decisions and questions**
- **"Do not stop to ask what you can decide; record the decision and why."**
- **"Be opinionated":** recommend one option and state the trade-off. Don't survey options it won't pursue.
- **Questions go in the chat and in `QUESTIONS.md`;** he answers in `ANSWERS.md`. At the meeting he added: he emails when a decision needs us, otherwise he makes his best guess.

**How uncertainty is marked**
- **"A claim of 'checked' names the script and its output file."** A note, a schematic comment or "verified" in a brief is not evidence. His ECP5 board shipped with a dead USB port after five reviews had all passed it, because a brief said "verified".
- **Every part's pins and limits need two independent witnesses,** compared by a program. Until then the part is listed as *provisional*.
- **"Options where unsure":** leave an empty footprint for the alternative part, a 0 Ω choice or a jumper, so a wrong guess can be rescued on the bench.
- **"Sweep what is uncertain":** if the result flips inside the uncertain range, change the layout. "Do not tune the model."

**Design method**
- **"Think five steps ahead":** what could go wrong and what on the board would rescue it; can JLCPCB assemble it with no hand work; worst-case heat and voltage; can one part do two jobs; is there a simpler way; fewer unique values.
- **The circuit is a model first,** in Python; the schematic is drawn from it and read back to check it. Checks run on every build, and some scripts fail the build.
- **Analog blocks are simulated before they are drawn,** with the makers' models and with tolerances varied.
- **RF is copied from the maker's evaluation board.** Then the circuit the copper actually makes is simulated before ordering: the as-laid path must be within 1 dB of the maker's circuit.

**Reviews and revisions**
- **Self-critical review:** end with the most likely causes of a board that comes back dead, and what prevents each. His phrasing: "If I got these back and told you they didn't work, what would be the most likely cause?"
- **Outside reviews by other models,** each writing into its own folder. The author reviews first, before reading the others. Differences are settled by datasheet numbers, not by majority.
- **Rev A until ordered,** then frozen and tagged; changes go in a rev B list.

**Testing and debugging (answers our question about testing each stage)**
- **"Always leave a tuning network and a test port"** on RF chains: a pi footprint, and a DNP 0402 shunt pad on each RF pin.
- **Test points should be MMCX jacks,** or U.FL only where there is no room, and they should be labelled.
- **Telemetry:** voltages, currents and clocks over I2C, for bring-up and for remote operation.
- **Bring-up is planned and rehearsed on a simulated bench before the board arrives.**

**What he accepts paying for**
- **"Don't be afraid to rethink things":** time spent at the design stage is cheaper than finding out after the order.
- **"Minimise what Jason must do beyond uploading the JLCPCB order,"** even at some extra cost.

## 2. What the Prof said at our meetings (10 Dec dictations)

These are not in his repositories, so they should go into the racon prompt or our handoff:

1. **Be open-ended:** "if there's a better way and you find a better way, great, use that." Some modules may have no chip version, so the agent may have to find its own part, which "will create a whole cascade of other changes". It should stay roughly close to our design.
2. **Expect about a week, mostly spent running Python** (simulation, datasheets, data), not generating text. It can run "a couple days on 32 cores".
3. **Turn the knobs in simulation:** "Spend Python time on the computer, turning all these knobs and seeing which is the best." Describe the trade-offs as we see them and let the design stage explore.
4. **Linearity:** parts are typically linear over only about 10 % of their frequency. 200 MHz at 1 GHz is already about 20 %. Higher frequencies are more linear but cost more.
5. **Comparator for "a pulse is here",** and a fast ADC → FPGA → DAC round trip for the frequency, so it can be calibrated and corrected. Start from his ECP5-2ADC-2DAC board. (His "about 100 ns" for the conversion is closer to 140 ns at 50 MHz from the ADC's 7-cycle delay; it still fits.)
6. **Give it the files, especially PDFs:** "a lot of people are blocking Claude from accessing web pages." That means the datasheets of the commercial racons and of every part.
7. **The recordings:** describe very clearly what was recorded, with which device and how. Have the raw data, the notes on when interesting things happened, the Python and the plots, so both a person and Claude can explore. It "will write little Python stuff to go through the data", so a hard drive of data is fine.
8. **Links:** in the prompt, link directly to the parts of our repo being discussed, so he can click around.
9. **Checkpoints:** at each checkpoint it pushes to GitHub and updates the READMEs and documentation.
10. **JLCPCB assembles at least 2 boards per order, and there will be several rounds,** so every channel is paid for twice each time. Design for at least one X-band and one S-band channel, and decide how many to populate in each round.
11. **The antenna is in his prompt but is vague;** it comes later. Our plan is three wide-angle horns, possibly patches.

Our side of the same meetings, also worth putting in:

- **We want to test each stage without disturbing it:** perhaps a test version of the board and a clean version. His files answer this with MMCX test ports, tuning footprints and 0 Ω choices (part 1).
- **What else to keep off the board:** for now we planned the image filter, PA and TX antenna, and the RX limiter and LNA, as separate modules. His prompt leaves this as something to explore.

## 3. Suggested text for the prompt

To paste after the racon-specific sections, if `CLAUDE_PCB.md` is already referenced:

> **How sure is each claim.** Mark every number with where it comes from:
> - [M] measured on our bench (link the data);
> - [D] datasheet (name the page or table);
> - [C] calculated (link the script);
> - [U] a guess or unverified.
>
> Do not turn a [U] into a fact by repeating it.
>
> **Decisions.** Keep one decisions table, in `DECISIONS.md` and in each response. Each row gives:
> - the choice and the options considered;
> - what decided it;
> - how sure you are;
> - what would change it;
> - whether it is yours to make or ours.
>
> Make what you can decide and record why. When a decision needs us or Panthalassa (number of antennas, S band, budget), write it into `QUESTIONS.md` with your best guess, and carry on with that guess.
>
> **"Checked" means a script and its output file.** If something was only read, say so.
>
> **Where unsure, leave a way out on the board:** a footprint for the alternative, a 0 Ω choice, an MMCX test port between stages. List each in the design notes with the question it would answer.
>
> **Our team's data is the measured truth for parts we tested.** Where our data and a datasheet disagree, say so and say which you used. Our bench used connectorized modules and cables; reflections and pads there may not carry over to a PCB.
>
> **At each checkpoint,** push, update the READMEs and say in one paragraph what changed, what is still provisional and what you need from us.
>
> **Before calling a version ready,** list the five most likely reasons it would come back not working as a racon. Name the stage, how we would see it on the bench, and what on the board lets us fix it.
