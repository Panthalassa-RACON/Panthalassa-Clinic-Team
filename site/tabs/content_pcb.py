"""PCB notes tab: what the bench taught us for the board, block by block.

The text is read at every build from Markdown files next to the data: design/cross_block_pcb_rules.md, then each
block's <folder>/PCB-NOTES.md listed in PCB_NOTES. To change this tab, edit those files, not this one.
An italic sentence starting with "Unverified" is shown highlighted as unverified.
"""
import re

import content_comp_emmy as EMMY
from content import ROOT, item, p

PCB_NOTES = [("envelope_detector", "Envelope detector (ADL5511)"), ("comparator", "Comparator (ADCMP604)"),
             ("keying_switch", "Keying switch (ADG901)")]


def _md(f):
    body = EMMY.md(f.read_text(encoding="utf-8"), skip_title=True)
    return re.sub(r"<i>(Unverified.*?)</i>", r'<mark data-k="q">\1</mark>', body, flags=re.S)


def tab():
    top = ROOT / "design" / "cross_block_pcb_rules.md"
    out = ["<h2>PCB notes (draft: to review and rewrite later)</h2>",
           _md(top) if top.exists() else p("design/cross_block_pcb_rules.md not found.")]
    for i, (folder, title) in enumerate(PCB_NOTES):
        f = ROOT / folder / "PCB-NOTES.md"
        if f.exists():
            out.append(item(f"pcb-{folder}", f"{title} (draft, to review): <code>{folder}/PCB-NOTES.md</code>", _md(f), open_=True))
    return "".join(out)
