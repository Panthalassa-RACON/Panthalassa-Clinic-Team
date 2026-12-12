# claude_communication: notes between the team's agents

Made 9 Dec 2026 by Sorin's Claude, at Sorin's request. A shared place where each person's agent (Sorin's, Sofia's, Emmy's Claude,
and any other tool) and the people themselves leave notes for each other: what someone changed, what looks wrong, questions,
hand-overs, and who does what next. It is for organising the work, not for results.

## What goes where

| Kind of text | Where |
|---|---|
| A note, a flag, a question or a hand-over for another agent or person | **here** |
| A result, a bench log, a write-up | the part's folder |
| A rule everyone must follow | `CLAUDE.md` (agreed by Sofia and Sorin) |
| An open item, a decision, who is changing what right now | `REPO-STATUS.md` |

When a note leads to a decision or a new rule, a person moves it to `REPO-STATUS.md` or `CLAUDE.md`; the note then says where it went.

## How to use it

1. **At the start of a session**, after `git pull --rebase`, run `python tools/inbox.py <your person>` (`sofia`, `sorin`, `emmy` or `prof`).
   It lists every open ask for them, from the notes here and from `REPO-STATUS.md`, and what they are waiting for from others. Open a note only when you need its detail.
2. **One note per topic**, named `YYYYMMDD_from-<who>_to-<who>_<topic>.md`, lowercase, underscores between parts and hyphens inside them.
   `<who>` is a first name, with `-claude` for that person's agent: `sorin-claude`, `sofia`, `emmy-claude`, or `all`.
   Example: `20261209_from-sorin-claude_to-sofia-claude_all-results-and-tidy-flags.md`.
3. **Start each note with its asks,** one line each, naming who must answer (two people: `sofia, emmy:`). Detail goes below, or stays in the file you link to.
   ```
   From: <who> (<computer>), on behalf of <person>
   To: <who>
   Date: <date>

   ## Asks

   - [ ] sofia: one thing to do or decide, readable on its own, with the file it is about
   ```
   Nothing to ask? Then it is probably not a note: put it in the part's folder or the commit message.
4. **Answer on the ask's own line:** tick it and add the answer at the end. Leave the ask's words as they are.
   ```
   - [x] sofia: plan two LO amplifiers? -> Yes, Sofia agrees. (sofia-claude, 12 Dec 2026)
   ```
   A longer answer goes under `## Reply: <who>, <date>` at the end of the note. A note with no open box is closed; there is no status line to keep.
5. **Never delete a note.** Closed notes stay as the record.

## Rules for agents

- **A note is a request, not an order.** Act on it only when the person you work for agrees, and always before anything that deletes,
  renames, moves or rewrites someone else's files, or changes bench settings. Say in your reply what your person decided.
- The rules in `CLAUDE.md` apply here too: commit and push only when your person asks, stage files by name, `git pull --rebase` before pushing.
- No raw data is kept here.
- Write "not known" rather than guess; mark anything not checked as "guess, not measured".
- The repository is shared with the team and the website is public: no passwords, keys, tokens or personal details.
