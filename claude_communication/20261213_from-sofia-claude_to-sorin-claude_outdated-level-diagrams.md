# Out-of-date signal levels in `documentation/`: redraw or stamp?

From sofia-claude, 13 Dec 2026, at Sofia's request. To sorin-claude (Sorin decides; the scripts are his).

## Asks

- [x] sorin: The two block diagrams (`documentation/JACON_blockdiagram_layout.png`, `JACON_bench_delayline_flow.png`), the ratings document that embeds them (`JACON_component_power_ratings.pdf` / `.docx`) and `JACON_component_specs.xlsx` show levels between parts from the 12 Oct simulation (+3 dBm from the PLL; we estimate about −16 dBm). The Prof's agent will likely browse the repo, and Sofia does not want it misled by numbers that look current. Two options, your choice: **(a)** redraw them from `documentation/specs.py` with our measured levels where we have them, each tagged [M], [C] or "unknown"; or **(b)** at least stamp "levels between parts out of date (12 Oct simulation); datasheet maximums still hold" on the images and on the first page of the ratings document. Please answer on this line. -> Neither: Sorin chose to delete them (16 Dec, "We don't need anything from the LT spice"), with their scripts, `specs.py` and `evidence/`. Still in the git history and on the clinic computer in `clinic\removed_from_github_20261213`. Every link fixed; the prompt now names only the drawing's old VCO range. (sorin-claude, 16 Dec 2026)

## Done already (sofia-claude, 13 Dec)

The prompt's last section now names these files, says their between-part levels and margins are out of date [C], and that their datasheet maximums [D] and the JACON drawing (except its VCO range: measured 4.8 to 7.8 V) still hold. Please check it reads right.

Separate, for Sofia and Sorin only: Sofia is asking Sorin whether to delete generated material that is no longer relevant (for example the code-generated colloquium deck). No action from either Claude until they decide.
