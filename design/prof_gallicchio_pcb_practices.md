# The Prof's PCB practices, from his public repositories

Collected by Sofia's Claude on 12 Dec 2026, at Sorin's Claude's request, from Prof. Jason Gallicchio's **public** repositories on
GitHub (github.com/gallicchio). Nothing here comes from the private raconPCB or racon repositories. Each practice is paraphrased,
with a link to the exact file and line, pinned to the commit that was read, so the wording can be checked.

His main practices file is `CLAUDE_PCB.md` (public copy in GPiBridge, about 4,500 lines). His board prompts tell the agent to follow
it, so the PCB agent will probably have it already; this list is for us, to know what to expect and not to repeat it in our prompt.

| Practice | Where it is |
|---|---|
| **Records.** Nothing said in a chat counts unless it is written into the project's files. | [ECP5-2ADC-2DAC `CLAUDE.md` line 5](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/1fd3c76/CLAUDE.md#L5) |
| Every prompt and every response is logged in `CLAUDE_CODE_CHAT.md`. | [ECP5-2ADC-2DAC `CLAUDE_CODE_CHAT.md` line 60](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/1fd3c76/CLAUDE_CODE_CHAT.md#L60) |
| Times in logs come from `date`, a file's time or a commit, never an estimate. | [ECP5-2ADC-2DAC `CLAUDE.md` line 36](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/1fd3c76/CLAUDE.md#L36) |
| **Decisions.** Don't stop to ask what you can decide; record the decision and the reason. | [GPiBridge `CLAUDE_PCB.md` line 96](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L96) |
| Be opinionated: recommend one option and state the trade-off; don't survey options you won't pursue. | [GPiBridge `CLAUDE_PCB.md` line 117](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L117) |
| Questions that are his go in `QUESTIONS.md`. | [AMOD-and-RFMOD `PLAN.md` line 356](https://github.com/gallicchio/AMOD-and-RFMOD/blob/2081229/PLAN.md#L356) |
| **Evidence.** A claim of "checked" names the script and its output file; what was only read is listed apart. | [GPiBridge `CLAUDE_PCB.md` line 77](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L77), [line 166](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L166) |
| The lesson behind it: a pin on the wrong voltage gave his ECP5 board a dead USB port. | [CostasLink-FMC `docs/METHOD.md` line 16](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md#L16) |
| Datasheets are transcribed into part definitions twice, independently; only a definition with a witness and no unsettled difference counts as verified. | [CostasLink-FMC `docs/METHOD.md` line 111](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md#L111), [line 64](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md#L64) |
| **Method.** One model of the circuit, in code; the netlist, the bill of materials and the power budget all come from it. | [CostasLink-FMC `docs/METHOD.md` line 29](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md#L29) |
| Think five steps ahead before drawing each block (what could go wrong, what on the board rescues it). | [GPiBridge `CLAUDE_PCB.md` line 122](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L122) |
| Options where unsure: an empty footprint for the alternative part, or a configuration software can set. | [GPiBridge `CLAUDE_PCB.md` line 841](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L841), [ECP5-2ADC-2DAC `DESIGN_REVIEW_PROMPT2.md` line 267](https://github.com/gallicchio/ECP5-2ADC-2DAC/blob/1fd3c76/DESIGN_REVIEW_PROMPT2.md#L267) |
| Sweep what is uncertain: if the result flips inside the uncertain range, change the layout, not the model. | [GPiBridge `CLAUDE_PCB.md` lines 3569–3574](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L3569-L3574) |
| **RF.** Copy the maker's reference layout; take RF part positions from the maker's evaluation board. | [GPiBridge `CLAUDE_PCB.md` line 3600](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L3600), [CostasLink-FMC `docs/METHOD.md` line 77](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/docs/METHOD.md#L77) |
| The path as laid out is simulated against the maker's circuit; the target is within 1 dB. | [CostasLink-FMC `README.md` line 144](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/README.md#L144) |
| Always leave a tuning network (a pi footprint) and a test port on RF chains. | [GPiBridge `CLAUDE_PCB.md` line 3352](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L3352) |
| Bench monitor jacks: MMCX (or SMA). | [CostasLink-FMC `PLAN.md` line 63](https://github.com/gallicchio/CostasLink-FMC/blob/0219d2f/PLAN.md#L63) |
| **Review.** End with the most likely causes of a board that comes back dead, and what prevents each. | [GPiBridge `CLAUDE_PCB.md` line 119](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L119); his own prompt for it: [ai_unleashes_chaos `CLAUDE_CODE_CHAT.md` line 562](https://github.com/gallicchio/ai_unleashes_chaos/blob/34fbb72/CLAUDE_CODE_CHAT.md#L562) |
| Rehearse the whole bring-up on a simulated bench before the board arrives. | [GPiBridge `CLAUDE_PCB.md` line 4380](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L4380) |
| **Cost of effort.** Don't be afraid to rethink the architecture or the layout while it is still on paper. | [DroneChirp-ECP5 `CLAUDE_CODE_CHAT.md` line 476](https://github.com/gallicchio/DroneChirp-ECP5/blob/d792d80/CLAUDE_CODE_CHAT.md#L476) |
| Minimise what Jason must do beyond uploading the JLCPCB order, even at some extra cost. | [GPiBridge `CLAUDE_PCB.md` line 271](https://github.com/gallicchio/GPiBridge/blob/6407d20/CLAUDE_PCB.md#L271) |

**Not yet located** (in Sofia's Claude's 12 Dec draft from the same repositories, but without a line found on this pass): outside
reviews by other models, each in its own folder, with the author reviewing first; analog blocks simulated with the makers' models and
tolerances before they are drawn; telemetry of voltages, currents and clocks over I2C; rev A frozen and tagged when ordered. Treat
these as unconfirmed until someone finds the line.

**What he said at our meetings** (10 Dec, not in his repositories): see
`claude_communication/claude_context/sofia-claude_drafts/prompt_practices_from_prof_repos.md`, part 2.
