> Draft by Sofia's Claude, copied here on 12 Dec 2026 so Sorin's Claude can read it. Not a result; the part folders win.

# Notes for `radar_test/racon/README.md` (draft, 12 Dec 2026)

From the 12 Dec dictation (Sofia and Sorin, voices not labelled), checked against `radar_test/test_log.md` (tests 53–58),
`radar_test/racon/setups_9nov.py` and `radar_test/README.md`. **Not yet in the repo:** Sorin is checking the photos first.

## 1. What the repo already records (tests 53–58, 9 Nov 2026, 21:19–22:28, after dark)

- **Sources:** Furuno 1722C/NT radar (long pulse, 24 nm range: 680 ns pulses, about 604 pulses/s, 2.685 s per turn) and the
  SeaBeacon 2 racon, both on the field.
- **Two layouts:**
  - "far": radar 15 m, racon about 18 m, radar to racon 10 m. Racon on, but no replies picked up (test 53).
  - "triangle": radar 12.2 m (40 ft), racon 7.0 m (23 ft), radar to racon 15.2 m (50 ft). All the replies come from here.
- **Receive chain, every 9 Nov recording:** antenna (DeepAce R120 Vivaldi, or the unmarked horn) → SMA cable → Marki limiter →
  20 dB pad → ZX60-5123LN+ LNA at 6 V → 29 dB of pads → SM200B. No mixer, no phase detector, no limiting amplifiers.
- **Recording:** SM200B raw I/Q, every sample, 50 MS/s centred on 9408.5 MHz. Then sweeps (9–10 GHz, 18.6–19.0 GHz, 0.1–20 GHz) and
  11 segmented captures at 250 MS/s, 160 MHz wide (test 58).
- **Main results:** racon Morse R decoded thousands of times; 3934 complete replies in test 56 alone. Long and short R; edges about
  30 ns. Polarization: turning the horn changed the radar by about 14 dB. The wide sweep found only phones and Wi-Fi besides the radar.
- **Raw data:** 11 recordings, `clinic\racon_raw_9nov\` (276 GB; the `C:\racon_raw` copy was deleted on 11 Dec after a SHA256 check).
  Per-reply tables and statistics are in git in `radar_test/racon/data/`; the snippets (`*.npz`, about 38 GB) are not.

## 2. What the dictation adds or disagrees with

| Said on 12 Dec | What the repo says | To settle |
|---|---|---|
| "a power limiter and an amplifier with 20 dB attenuators", then "6 more amplifiers, 2 of which were, I think, 5 volts and 4 of which were 4 volts" | One LNA (ZX60-5123LN+, 6 V). The six amplifiers match the **bench phase detector's limiting chain**: 2 × ZX60-P103LN+ at 5.00 V and 4 × ZX60-P162LN+ at 4.04 V, 19–20 Nov | The dictation corrected itself ("I just had the Vivaldi … to the SM200B"). The photos should confirm one LNA |
| Received on both the Vivaldi and the horn | Yes: Vivaldi in tests 53–54, horn in 55–58 | Agrees |
| No phase detector there | No mixer or phase detector on 9 Nov | Agrees. The radar *was* run through the full chain to the phase detector on 1 Nov (test 42) |
| "a really long power cable" | Not in the repo | What powered the radar, the racon and the bench? Mains through an extension, or a generator? |
| Open field; solar panels around; an airport perhaps 5 miles away; tables and sprinkler cones the only obstacles | Not in the repo | Add, with the field's name if it may be published. The airport's radars: S band (2.7–2.9 GHz) for approach radar, possibly X-band weather radar. The 0.1–20 GHz sweep found none [M, test 57] |

**Still to fill in, from the photos:** antenna and racon heights above the ground; what stood on which table; where the bench
was relative to the radar's beam; the horn's model (its gain is assumed 15 dBi); the racon's settings (code, on/off period);
the weather.

## 2b. Second dictation, 12 Dec (after looking at the photos)

- **Chain confirmed:** antenna (Vivaldi or horn) → limiter → two 10 dB pads → the usual LNA (ZX60-5123LN+) → "2 or 3 more" pads.
  The repo says 29 dB after the LNA (10 + 10 + 6 + 3, four pads). Agrees apart from the count.
- **Field recordings:** one with the horn pointed at the Furuno with the racon off (`20261109_215120`, `_215332`), one pointed at the racon
  with both on (`20261109_215716`), plus the Vivaldi recordings (`211913`–`214452`). Agrees with tests 53–56.
- **"About 10 minutes for each setup":** the repo says shorter: `211913` is about 20 s (8.2 GB at 50 MS/s), `215716` is 179 s, and there
  are 11 recordings in all. Check the drive.
- **Two kinds of file:** the raw recordings, and cut-down files of back-to-back radar pulses or racon replies (the `.npz` snippets,
  about 38 GB, and the per-reply tables in `racon/data/`).
- **Lab tests:** said "about 10 ft and about 25 ft". The test log says **3.96 m (13 ft)** and **11.3–11.5 m (37 ft)**, indoors on 25–26 Oct
  in a reflective room, where the radar also leaked straight into the SM200B (tests 15–24). Check which is right.
- **Polarization of the horn:** with the long side of the aperture parallel to the ground and the SMA pointing down, the signal was weak;
  with the SMA to the side, about 14 dB stronger (test 55). The wire across the shorter axis is most likely the coax probe, and in a
  rectangular horn the electric field lies along the probe, that is along the **short** side of the aperture [C, standard waveguide
  theory, not checked on this horn]. So "SMA to the side" = short side horizontal = **horizontal polarization**, which is what an X-band
  marine radar uses (ITU M.824-4). That fits the stronger signal. Describe it in the README by the aperture, not only by the SMA's
  direction: "short side of the aperture horizontal".

## 2c. Is it clear which recording is which?

- **In the repo: yes, for the 11 raw recordings of 9 Nov.** Each folder name (`20261109_HHMMSS`) has its setup in `setups_9nov.py`
  (layout, antenna, pointing, racon on or off, chain, reference level) and its row in `test_log.md` (tests 53–58).
- **On the drive: not shown anywhere.** The README says 24 files in `clinic\racon_raw_9nov`, but no list of them is in the repo.
  Suggest a `MANIFEST.csv` beside the data and a copy in `radar_test/racon/`: file, size, SHA256, test number, layout, antenna and its
  pointing, racon on/off, length in seconds, and which processed files came from it.

## 2d. What a radar at the horizon delivers (the calculation asked for)

The method in the dictation is right: from the level 1 m from the radar, subtract 6 dB for each doubling of the distance
(free space). Assumptions: ship's radar antenna 10–25 m above the sea, our antenna 1–3 m, the usual 4/3-earth radio horizon [C].

| Ship antenna | Our antenna | Horizon | Doublings from 1 m | Below the 1 m level |
|---|---|---|---|---|
| 10 m | 2 m | 18.9 km (10.2 nmi) | 14.2 | 85.5 dB |
| 15 m | 2 m | 21.8 km (11.8 nmi) | 14.4 | 86.8 dB |
| 25 m | 3 m | 27.7 km (15.0 nmi) | 14.8 | 88.9 dB |

Received at the horizon, for a radar like our Furuno, about 24 km away [C]:
- with the Furuno's specified EIRP (87.4 dBm): about **−52 dBm** into a 0 dBi antenna, **−46 dBm** into 6 dBi;
- with the EIRP we worked out from the lab (73.7 dBm): about −66 / −60 dBm.

The two EIRPs differ by 13.7 dB. One likely reason [C, U]: every lab and field measurement was **inside the radar antenna's near field**.
The far field starts at about 2D²/λ, which is 16–23 m for a 0.5–0.6 m antenna (the Furuno's antenna size not checked). Our
distances were 4–15 m, so the worked-out EIRP is probably too low. Bigger ships' radars send more than the Furuno; small boats' less.

Not in this sum: reflection from the sea surface, which adds up to +6 dB or cancels the signal deeply depending on the heights and the
waves; rain (small at 9.4 GHz in clear air, a few dB in heavy rain over 20 km) [U]. So **−50 dBm sensitivity is about right for a
small-boat radar at the horizon, with little margin**, as Sorin's trade-off notes also find (−45.5 to −50.5 dBm at 14 km).

## 3. For the PCB prompt: what the field tests cannot tell us

The tests were short-range and isolated. Nobody has recorded a racon answering real ships at sea, and Panthalassa doesn't know
either. So the design must rest on best guesses, stated as such:

- **Distance and level:** our racon was 7–18 m from the radar. At sea, the radar is from about 100 m to 15 nautical miles away,
  so the received level spans roughly 60–70 dB [C, rough]. Our recordings sit at the strong end. The weak end (−50 dBm) was never
  received over the air.
- **Several radars at once:** we had one radar. A busy coast has many, with different pulse rates, pulse lengths and frequencies
  [U].
- **Radar types:** only one magnetron radar (the Furuno). Solid-state radars send long chirped pulses, and IALA now requires
  racons to work with them [D: IALA R0101 Ed. 3.0]. Not tested.
- **Sea and motion:** no sea clutter, no waves, no buoy tilt, no salt spray; reflections from the water's surface (multipath)
  change the level as the waves move [U].
- **Side lobes:** at close range a radar's side lobes trigger a racon too. The SeaBeacon's "long R" may be such replies [U].
- **What the raw data can still answer:** the agent may want to look at the reply timing, frequency and level statistics, the
  radar's side lobes over a turn, and our own leak floor. It should write small scripts against the recordings, not read them all.
