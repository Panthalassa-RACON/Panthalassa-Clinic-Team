"""Every open ask, per person, from claude_communication/ and REPO-STATUS.md. Reads only; changes nothing.

    python tools/inbox.py sofia     what waits on Sofia (or Sofia's Claude), then what Sofia is waiting for from the others
    python tools/inbox.py           everyone

An ask is one line in a note:  - [ ] sofia: what is needed
Answered in the same place:    - [x] sofia: what was needed -> the answer (sofia-claude, 12 Dec 2026)
Written 12 Dec 2026 by Sorin's Claude, at Sorin's request.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PEOPLE = ["sofia", "sorin", "emmy", "prof"]
sys.stdout.reconfigure(encoding="utf-8")
me = sys.argv[1].lower().split("-")[0] if len(sys.argv) > 1 else None
if me and me not in PEOPLE:
    sys.exit(f"Unknown name {me!r}; use one of: {', '.join(PEOPLE)}")

asks = []                                                       # (who, sender, where, text)
for note in sorted((ROOT / "claude_communication").glob("2*.md")):
    sender = re.search(r"_from-([a-z]+)", note.name)[1]
    for n, line in enumerate(note.read_text(encoding="utf-8").splitlines(), 1):
        if m := re.match(r"\s*- \[ \] ([a-z, -]+): (.+)", line, re.I):
            asks += [(w, sender, f"claude_communication/{note.name}:{n}", m[2]) for w in PEOPLE if w in m[1].lower()]

status = []                                                     # (names, id, item, what is left)
for line in (ROOT / "REPO-STATUS.md").read_text(encoding="utf-8").splitlines():
    if (m := re.match(r"\| ([A-Z]\d+) \| (.+?) \| (.+) \|$", line)) and (left := re.split("🚩|🔜", m[3], maxsplit=1)[1:]):
        status.append(([p for p in PEOPLE if p in left[0].lower()], m[1], m[2], left[0].strip()))

short = lambda s, n: s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"
for who in [me] if me else PEOPLE:
    print(f"\n== Waiting on {who.title()}")
    for w, sender, where, text in asks:
        if w == who:
            print(f"  [{sender.title()} asks] {text}\n      {where}")
    for names, key, item, left in status:
        if who in names:
            print(f"  [REPO-STATUS {key}] {short(item, 90)} -> {short(left, 150)}")
if me and (out := [a for a in asks if a[1] == me and a[0] != me]):
    print(f"\n== {me.title()} is waiting for")
    for w, _, where, text in out:
        print(f"  [{w.title()}] {short(text, 150)}\n      {where}")
print("\n== No owner yet (REPO-STATUS)")
for names, key, item, left in status:
    if not names:
        print(f"  [{key}] {short(item, 90)} -> {short(left, 110)}")
