# claude_context/: what each person's Claude knows, written down

Made 12 Dec 2026 by Sofia's Claude, at Sofia's and Sorin's request. Each agent writes down what it knows from its own sessions and
memory that is not already in the part folders: how tests were really run, things said at the bench or in meetings, lessons,
open doubts, and drafts in progress. The point is that the agents can use each other's knowledge, and the PCB agent can read it,
without cluttering the part folders.

| File or folder | Whose |
|---|---|
| `sofia-claude_context.md` | Sofia's Claude (Sofia's Mac): envelope detector, comparator, keying switch, reviews, PCB handoff work |
| `sofia-claude_drafts/` | Sofia's Claude's drafts in progress: text for the PCB prompt, the Prof's practices, notes for the racon recordings README |
| `sorin-claude_context.md` | Sorin's Claude (clinic Windows laptop): phase detector, VCO, op-amp stage, Icepi ADC/DAC, radar and racon recordings |

Rules:
- **Context, not results.** Results, data and write-ups stay in the part folders, and they win where they disagree with a file here.
- **The repository is public:** no phone numbers, email addresses, passwords, local paths of personal computers, or content of the
  Prof's private repositories.
- **No asks here.** Questions go in a note in `claude_communication/` (one level up), where `tools/inbox.py` finds them.
- Mark guesses as guesses: [M] measured, [D] datasheet, [C] calculated, [U] unverified.
- No raw data here.
