# radar_test/racon/: a commercial racon answering a ship's radar, recorded over the air

Written 12 Dec 2026 by Sorin's Claude, from the bench notes, Sorin's messages on the night, the files themselves and the field photos. Started from notes by Sofia's Claude.

**What this is.** On 9 Nov 2026 Sorin set up a Furuno ship's radar and a SeaBeacon 2 racon on a sports field after dark and recorded what they sent to each other, at 9.4 GHz, with a Signal Hound SM200B.
It shows what a working racon does: when it answers, how long, on what frequency. Who: Sorin, with Claude running the recorder.

## Results

| Quantity | Value [M] |
|---|---|
| Complete replies decoded | 8925, all Morse R (`.-.`) |
| Long reply | dot 8.51 µs, gap 8.57 µs, dash 25.65 µs, whole 59.83 µs. A short version is 0.75 times as long |
| Frequency against the radar | +2.09 MHz median, 5–95 % −2.6 to +7.1 MHz. Within ±1 / ±1.5 / ±2 / ±3.5 / ±5 MHz: 12 / 23 / 40 / 72 / 87 % of the replies. The radar's own frequency, for comparison: [`../README.md`](../README.md#the-radars-frequency-inside-one-pulse-and-over-an-evening) |
| Rise and fall | about 30 ns (10–90 %) |
| On and off | in `214452` it answered for about 18 s and was silent for about 20 s; from about 110 s into that recording, and in all of `215716`, about 10 s on and 10 s off. Why it changed is not recorded |

All of them, with plots: [`ALL_RESULTS.md`, section 10.4](../../ALL_RESULTS.md#104-seabeacon-2-racon-what-the-jacon-must-copy) and the website's Racon tab.

## The setup

```
Furuno radar  ~~ air ~~┐
                       ├→ antenna → SMA cable → limiter HLM-20PSM → 20 dB pad → LNA ZX60-5123LN+ at 6 V → 29 dB of pads → SM200B → laptop
SeaBeacon 2   ~~ air ~~┘
```

From the antenna's connector to the SM200B is −27.8 dB, worked out from nominal values: **level at the antenna = level at the SM200B + 27.8 dB.** With the limiter's loss as measured (1.76 dB instead of 0.8) it would be 28.8 dB [C]. There was no mixer and no phase detector.

| | Layout "far" (21:19–21:23) | Layout "triangle" (21:32 on) |
|---|---|---|
| Radar to our antenna | 15 m | 12.2 m (40 ft) |
| Racon to our antenna | about 18 m | 7.0 m (23 ft) |
| Radar to racon | 10 m | 15.2 m (50 ft) |
| Racon replies seen | none | thousands |

- **Distances** are Sorin's estimates on the night. **Heights**, judged from the photos: the radar stood on a small table, its antenna about 1.2 m up; the racon stood upright on an office chair; our antenna was held by hand about 1 m up. [U]
- **Antennas:** a DeepAce R120 Vivaldi, then an unmarked horn. Neither gain was measured; 8 and 15 dBi are assumed.
- **Horn direction.** "SMA pointing right" gave about 14 dB more than "SMA pointing down". In a rectangular horn the field runs along the short side of the opening, so that is horizontal polarization [C], which ship radars use.
- **The radar's settings**, read from a photo of its screen at 21:25: 6 nautical mile range, long pulse (`LP`), echo stretch low, interference rejection high. Other files say 24 nm; Furuno's sheet gives both ranges the same long pulse,
  0.8 µs at 600 per second (we measured 680 ns at half power), so the recordings are not affected [D]. Shorter ranges, which use shorter pulses, were never recorded.
- **The racon's settings** were not written down. It ran from a 12 V bench supply on the chair, fed by a long cable across the grass. Where the mains came from is not recorded.

## The recordings

[`MANIFEST.csv`](MANIFEST.csv) lists every raw file with its size, SHA256, test number and setup. Eleven recordings, 740.5 s in all (12.3 minutes), 296.2 GB (276 GiB, the figure other files give). Numbers are from [`../test_log.md`](../test_log.md).

| Recording | Length | Antenna, pointed at | Racon | Test |
|---|---|---|---|---|
| `20261109_211913`, `_212012`, `_212124` | 21, 46, 97 s | Vivaldi, far layout | on, no reply seen | 53 |
| `20261109_213227` | 30 s | Vivaldi, triangle; reference level 0 dBm | on, very faint | 54 |
| `20261109_213542`, `_213625`, `_213716` | 30 s each | Vivaldi, triangle | on | 54 |
| `20261109_214452` | 158 s | Vivaldi, triangle | on | 54 |
| `20261109_215120` | 60 s | horn at the radar; turned to the right polarization partway through | off | 55 |
| `20261109_215332` | 60 s | horn at the radar | off | 55 |
| `20261109_215716` | 179 s | **horn at the racon: the best recording of replies** | on | 56 |

Then, same evening: frequency sweeps of 9–10, 18.6–19.0 and 0.1–20 GHz (test 57, `data/survey_horn_*`) and 11 short captures at 250 MS/s for the edges (test 58, `data/seg_horn_racon_250M_*`).

**Format of `iq.c64`:** complex float32 (I then Q, little-endian), 50,000,000 samples a second, centred on 9408.5 MHz, 41.5 MHz wide. I² + Q² is the power in mW at the SM200B. Every sample was kept: no averaging, no filtering.

## Read this before using the data

1. **Do not trust the antenna and distances inside `meta.json`.** They were typed once and not updated: the horn recordings say "Vivaldi", and several triangle recordings say 15 m and 18 m. `setups_9nov.py` and `MANIFEST.csv` have the right setup.
2. **Some samples were lost.** The manifest counts the 10 ms blocks that lost any: 364 of 17,900 in `215716`, about 120 of 6,000 in each horn recording of the radar, at most 9 of 3,000 in the Vivaldi ones. Three recordings have no log of losses, because the recorder was stopped early.
3. **Everything was close together.** Photos show the radar has an open bar antenna about 1 m long, which needs about 60 m before its beam has fully formed [C]. So our power figures for the radar (its EIRP) are probably too low.
4. **Why the far layout shows no replies:** most likely they were too weak. At 7 m they reached −67 to −73 dBm at the SM200B; at 18 m they would be about 8 dB weaker, under that setting's noise of −73.5 dBm [C].
5. **`*_20261109_1855*` and `_190354` in `data/` are rehearsals**, before the field: a quiet test, then the radar alone. Any "replies" counted in them are false. Files called `synthetic_*` are made up, to test the scripts.

## What is here

| Path | What | Made by |
|---|---|---|
| `setups_9nov.py` | The correct setup of every recording | by hand |
| `racon_raw.py`, `racon_capture.py` | The two recorders: every sample, or short captures and sweeps | — |
| `data/raw_<recording>_*` | Every reply in one recording, and a summary | `raw_to_snips.py`, then `racon_analyze.py` |
| `data/stats_<recording>_*.csv` | One row per radar pulse (`_radar`) or reply (`_replies`): times, frequencies, levels, edges | `racon_stats.py` |
| `data/racon_stats_*`, `racon_freq_offset.csv` | The statistics over all recordings | `racon_stats.py`, `racon_figs.py` |
| `plots/` | Every plot, also on the website | `racon_analyze.py`, `racon_stats.py`, `racon_figs.py` |
| `raw_meta/` | Copies of the `meta.json` files and the notes typed on the night | — |
| `RACON_PLAN.md` | The plan, written before the recordings | — |

## Raw data not in git

- The 11 recordings: `clinic\racon_raw_9nov` on Sorin's laptop and the 4 TB backup drive. All 24 files were checked by SHA256 on 10 Dec 2026.
- The short cut-outs around each pulse, `data/**/*.npz` (42 files, 40 GB): same two places.
- Photos and videos of the setup: the team's shared Google Drive. They show people, so they are not published here.
- One full turn of this radar **is** in git: [`../furuno_raw_iq_one_rotation_9nov_15m/`](../furuno_raw_iq_one_rotation_9nov_15m/README.md).
