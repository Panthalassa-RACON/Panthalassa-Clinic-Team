# JACON antenna: requirements, options and open questions

Draft, 8 Dec 2026, Emmy (with Claude). For discussion with the team, Panthalassa and Prof Gallicchio. Nothing here is
decided. Statements not checked on the bench or in a datasheet are marked as guesses.

## 1. Requirements (to fill in with Panthalassa)

| Requirement | Value | Source / status |
|---|---|---|
| Frequency | 9.3–9.5 GHz (X-band) | system design |
| Horizontal coverage | 360°? ____ | **ask Panthalassa** |
| Vertical coverage (buoy roll and pitch, ship distance) | ____ ° | **ask Panthalassa** |
| Range at which a ship must see the reply | ____ nm | **ask Panthalassa**; sets the gain needed |
| Polarization | horizontal? ____ | to check (ship radars; SeaBeacon 2 X-band antenna is horizontal, below) |
| TX power into the antenna | about 1 W (+30 dBm) | block diagram |
| TX-to-RX isolation needed | ____ dB | to work out from the limiter/LNA limits; Test F in `horn_vivaldi_test_procedure.md` measures it |
| Size, weight, power, cost, sea conditions | ____ | **ask Panthalassa** |

## 2. What a commercial racon does: Tideland SeaBeacon 2 (the team has one, used 9 Nov)

From Tideland's datasheets, as quoted in web search results (the PDFs themselves could not be opened from this session;
check them directly): X-band 9.3–9.5 GHz; transmitter 1.0 W (30 dBm) to the antenna; X-band antenna **about 6 dBi,
horizontal polarization, 22° vertical divergence**; effective radiated power 1.0–1.3 W (another datasheet version lists
4.0 W for the Ex model); frequency matching ±1 MHz.

Guess, not checked: 6 dBi with a 22° vertical beam is about what an antenna that covers all 360° horizontally gives
(a rough rule, 101 ÷ 22° ≈ 4.6, about 6.6 dBi). So the SeaBeacon probably uses a single omnidirectional-in-azimuth
antenna with a narrow vertical beam. Worth confirming by looking at our unit.

## 3. Options

| | Approach | How it works | For | Against (reasoning, not tested) |
|---|---|---|---|---|
| 0 | **One omnidirectional antenna** (like the SeaBeacon) | One antenna covers 360° horizontally, narrow vertically, about 6 dBi | Proven in commercial racons; no switching or steering | Need to buy or build an X-band omni; lower gain than a horn |
| A | **Four horns, combined** with a 4-way splitter | All four transmit and receive at once | Simple; full 360° | Splitting loses about 6 dB; where beams overlap they add or cancel, leaving gaps in coverage |
| B | **Four horns, switched** (sector switching) | Receive on all four, reply through the one that heard the radar loudest | Full horn gain toward the ship; tells us the ship's direction | Four receive paths or a fast switch; more logic; timing is tight |
| C | **Phased array** | Combine elements with controlled phase to steer one beam | Most flexible | Hard at 9.4 GHz: elements must sit about λ/2 = 1.6 cm apart, smaller than a 4.5 cm horn, else extra beams (grating lobes); needs phase shifters and calibration |
| D | **Separate TX and RX antennas** vs **one shared** (circulator or switch) | Applies to any option above | Separate: simple, no circulator | Separate: needs enough isolation (Test F); shared: circulator or switch cost and loss |

First impression (guess): option 0 or B is the realistic one for a clinic project; C is probably more than the
project needs.

## 4. How to decide

1. Fill in section 1 with Panthalassa, especially range and coverage.
2. For each option, put its gain into the team's link budget (`phase_detector_calibration/plot_pd_furuno_link_budget.py`)
   and check the range.
3. Measure what we can: horn and Vivaldi gain, pattern and side-by-side isolation (`horn_vivaldi_test_procedure.md`);
   look at the SeaBeacon 2's antenna.
4. Bring a shortlist to Prof Gallicchio; record the decision and why in `REPO-STATUS.md`.

## 5. Questions for Prof Gallicchio

1. Is a single omnidirectional antenna (like the SeaBeacon's) the expected answer, or is sector switching (option B) worth it?
2. Can we buy an X-band omni antenna for a prototype, or is building one (for example a slotted waveguide) reasonable for us?
3. One shared antenna with a circulator, or separate TX and RX antennas? How much isolation should we aim for?
4. How should we handle buoy motion (roll and pitch) in the vertical beam width?

## Sources

- [Tideland Signal, SeaBeacon 2](https://www.tidelandsignal.com/racons/seabeacon-2/)
- [SeaBeacon 2 datasheet (PDF)](https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet.pdf)
- [SeaBeacon 2 datasheet 2 (PDF)](https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet-2.pdf)
- [SeaBeacon 2 datasheet 3 (PDF)](https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet-3.pdf)
- [SeaBeacon 2 datasheet 4 (PDF)](https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet-4.pdf)
