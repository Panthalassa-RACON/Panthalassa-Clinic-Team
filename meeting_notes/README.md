# meeting_notes/: meetings with Panthalassa and Prof. Gallicchio, and the team's log

What the sponsor asked for, what the professor advised, and what the team decided week by week, from 2 Sep to 30 Nov 2026.
Written by Emmy, Sofia and Sorin (notetaker named in each entry where the notes name one; "team log" = the second part, author not stated); the 12 Nov entry is Cody's (Panthalassa) notes after the meeting.
Sorin gave the text on 10 Dec 2026; Sorin's Claude added it here word for word. No raw data here.

| File | What |
|---|---|
| [`jacon_meeting_notes_20260902_to_20261130.md`](jacon_meeting_notes_20260902_to_20261130.md) | The notes, word for word, in the order given: meeting notes first (newest on top, then two older entries), then the team log |

## Date index

| Date | Who | Main points |
|---|---|---|
| 2 Sep | Sorin | Goal: Morse dots and dashes as fake radar echoes behind the buoy; at most 700 ns delay (200–400 ns ideal); cheap; learn SDR, PLL, VCO, I/Q mixing |
| 3 Sep | Sorin | First meeting with Panthalassa: X and S band; letter R (Romeo) only (NAVSAC 16-01); 5 W at most; power saving; budget; contacts; SeaBeacon 2 sheet |
| 10 Sep | Emmy | Questions for the liaison: size (same as theirs or smaller), modules first then a PCB, only R required, proof of concept is the milestone |
| 13, 15 Sep | team log | First phase detector set-up; a mixer probably burnt (dBm confused with power); horn antenna for another band |
| 15 Sep | Sorin | Questions for Prof. Gallicchio: the phase detector set-up does not work yet; losses through cables and splitter |
| 17 Sep | Emmy, Sorin | With Prof. Gallicchio: cascade gain blocks until saturation, limiting amp then phase detector, envelope detector and comparator for amplitude; powering the Furuno at 24 V, stand well away |
| "9/17/2025" | Sorin | 50 Ω termination on the open splitter port; measure every loss; the RX chain explained (the year is probably a typo for 2026: guess, not checked) |
| 24 Sep | not stated | Furuno power-up debug; racon needs about 5–6 A at 24 V; two tracks (circuitry, racon); presentation |
| 3–6 Oct | team log | VCO soldered and first tests (slow by eye, 2 discrete values); a part maybe burnt at 12 V; test every part alone |
| 11–12 Oct | team log | Claude artifact with datasheets and results; split the remaining tests; new VNA |
| 15 Oct | not stated | Sponsor to send a racon signal; take the Furuno outside; PCBs are easy; envelope detector: DC first, then RF |
| 26–28 Oct | team log | PLL and envelope detector tests; questions on the comparator, cable lengths, temperature, S-parameters |
| 29 Oct | not stated | Pivot from modules to a PCB + FPGA; design Nov–Dec, order over winter break |
| 5 Nov | not stated | Phase detector calibration; record a real racon and many ships at LA / Long Beach; antenna size and NAVSAC 16-01; S band maybe not needed |
| 12 Nov | Cody | Panthalassa equally puzzled by the two Romeo lengths; their racon and Furuno differ from ours; our racon came straight from repair, untested; range = horizon, 15 nautical miles (USCG) |
| 16 Nov | team log | No notes; USCG radar beacon page, 15 nautical miles |
| 24 Nov | not stated | Comparator tests stalled; assemble the systems |
| 30 Nov | team log (Sofi) | Last try on the comparator, then the whole chain from envelope detector to keying switch |

## Notes by Sorin's Claude (10 Dec 2026), checked against the documents now in the repository

Not part of the notes above; each one says where it comes from.

- **Response delay.** The 3 Sep notes say "Response Rate: 677 nanoseconds". The SeaBeacon 2 datasheet
  ([`datasheets/SeaBeacon2_System6.pdf`](../datasheets/SeaBeacon2_System6.pdf), July 2026) says "Response Delay – Maximum (100 metres) 667
  nanoseconds" and "Response Rate – Maximum 10KHz". So 677 is probably 667, and it is a delay, not a rate (guess, not asked). ITU-R M.824-4
  ([`documentation/standards/ITU-R_M.824-4.pdf`](../documentation/standards/ITU-R_M.824-4.pdf)) says "normally not more than 0.7 μs".
- **Power.** The notes say "5 watts at the upper end for the transmit pulses". The SeaBeacon 2 sheet: 1.0 W (30 dBm) to the antenna,
  6 dBi antenna, 4.0 W effective radiated power (X band).
- **Frequency match.** SeaBeacon 2 sheet: ±1 MHz. ITU-R M.824-4: ±1.5 MHz for pulses of 200 ns or longer, ±3.5 MHz for shorter ones.
  Our bench measurement of the SeaBeacon 2: only 23 % of replies within ±1.5 MHz (`ALL_RESULTS.md`, decision 9).
- **Sensitivity.** SeaBeacon 2 sheet: −50 dBm in both bands.
- **Morse code.** NAVSAC 16-01 ([`documentation/standards/NAVSAC_resolution_16-01.pdf`](../documentation/standards/NAVSAC_resolution_16-01.pdf))
  asks unmanned systems for "a radar transponder that displays Morse code Romeo (“.-.”)". ITU-R M.824-4 says the coding "should normally
  commence with a dash" and sets one dash = three dots. Romeo starts with a dot, so the two documents pull in different directions; not resolved.
- **Response length.** ITU-R M.824-4: about 20 % of the beacon's maximum range, at most five miles. SeaBeacon 2 sheet: 4–80 µs, scaled
  with the radar's pulse length. The 12 Nov notes report Panthalassa puzzled by the two Romeo lengths we recorded.
- **Range and the US practice.** USCG radar beacon page ([`documentation/standards/uscg_navcen_radar_beacons_page_text_10dec2026.md`](../documentation/standards/uscg_navcen_radar_beacons_page_text_10dec2026.md)):
  range normally over 15 nautical miles; an about 25 µs reply less than 700 ns after the pulse (the 3 Sep notes: "700 start, + 25 microseconds");
  Morse starting with a dash; 600 mW radiated; receiver about −35 dBm; on buoys 20 s on, 20 s off.
- **S band.** The 3 Sep notes say the racon must answer S band (2.9–3.1 GHz) too; the 5 Nov notes say it might not be needed. Open.

## Links in the notes

- Assembly doc (Google Docs, team only): https://docs.google.com/document/d/1oyG4s8yb2S3KMmJZc6ucHgXtcMmkfcjamAuYq316LBI
- VCO tests spreadsheet (Google Sheets, team only): https://docs.google.com/spreadsheets/d/1mfUQSYprS75tbLpbCWUEuA8UbJOdlALKzNK8IqnDMEw
- Datasheets and current results (Claude artifact, 11 Oct): https://claude.ai/artifact/Mhroon11v2Q9DAvcYNaqL6
- SeaBeacon 2 datasheet, as linked on 3 Sep (2021 copy): https://www.tidelandsignal.com/wp-content/uploads/2021/12/seabeacon-2-datasheet-4.pdf;
  the July 2026 version is in [`datasheets/SeaBeacon2_System6.pdf`](../datasheets/SeaBeacon2_System6.pdf)
- NAVSAC Resolution 16-01: in [`documentation/standards/`](../documentation/standards/README.md)
