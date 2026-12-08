# antenna/: horn and Vivaldi antenna tests

Measurements of the two receive antennas used in the radar and racon recordings, at 9.3–9.5 GHz: an unmarked SMA horn
and the DeepAce R120 Vivaldi. Their gains are only assumed so far (horn 15 dBi in `radar_test/racon/setups_9nov.py`,
Vivaldi 8 dBi in `radar_test/racon/racon_setup.py`). Also measures how much one antenna leaks into another beside it,
for the JACON's TX and RX antennas.

## Who and when

| What | Who | Date |
|---|---|---|
| Test procedure (`horn_vivaldi_test_procedure.md`) | Emmy (with Claude) | 8 Dec 2026, not run yet |
| Design note: requirements, options, questions (`design_options.md`) | Emmy (with Claude) | 8 Dec 2026, draft |

## Files

| File | What |
|---|---|
| `horn_vivaldi_test_procedure.md` | Tests A–F on the HP 8720ES VNA: match, gain (two-antenna and metal-plate methods), beam pattern, polarization, side-by-side isolation |
| `design_options.md` | JACON antenna: requirements to fill in with Panthalassa, what the SeaBeacon 2 racon uses, options (omni, four horns combined or switched, phased array), questions for Prof Gallicchio |

No scripts or data yet. Planned: VNA photos and exports in `antenna/data/`, results in `antenna/antenna_results.md`.

## Raw data

None yet. VNA traces are small and will go in git under `antenna/data/`.
