# Racon requirements: what we must meet, and what we want later (DRAFT)

Sofia's Claude, 12 Dec 2026, at Sofia's request. **Draft, to review: Sofia, Sorin.** Read from the standards in
[`documentation/standards/`](../documentation/standards/README.md) (each PDF read directly, 12 Dec), the SeaBeacon 2 sheet
([`datasheets/SeaBeacon2_System6.pdf`](../datasheets/SeaBeacon2_System6.pdf)) and the meeting notes. It sorts the requirements
table in [`ALL_RESULTS.md`](../ALL_RESULTS.md) section 1 by how strict each one is; it does not replace it. Once agreed, the level
column should move into that table, so each requirement lives in one place.

**The idea (Sofia, 12 Dec):** the first prototype meets every **MUST**. Its design keeps a path open to every **WANT**, so later
versions can come close to the SeaBeacon 2 ("Each is $40k", said of the sponsor's racons: `meeting_notes/jacon_meeting_notes_20260902_to_20261130.md` line 232; corrected 12 Dec from a wrong $20,000, which was a project-budget figure on line 231) without starting again.

Levels:
- **MUST**: a standard says it, for every racon. The design may not trade it away.
- **SET BY THE AUTHORITY**: the standards leave the number to the country's authority; our target is the sponsor's or the SeaBeacon's.
- **WANT**: the SeaBeacon 2 or the USCG does it; not required for the prototype. The PCB should not make it impossible.
- **LEGAL**: about permission and paperwork, not the circuit. Panthalassa's job; listed so nobody is surprised.

## 1. MUST (ITU-R M.824-4 Annex 1, IALA R0101 Ed. 3.0 Annex A, IMO A.615(15) Annex 2)

| # | Requirement | Source | Note for the PCB |
|---|---|---|---|
| M1 | Receive and reply in the X band, **9300–9500 MHz** (IALA). ITU says 9200–9500; IMO says any radar on 9320–9500 must trigger it | IALA A.2.1; ITU item 2; IMO 2.1 | 9.3–9.5 GHz covers all three. 9.2 would widen the IF band to 300 MHz (open question to Panthalassa) |
| M2 | S band 2900–3100 MHz **"and/or"** X band | ITU item 2; IALA A.2.1 | One band is enough by the standard. Both = WANT (W1) |
| M3 | Trigger on radar pulses from **0.05 µs**; ITU stops at 2 µs, IALA has no upper limit (solid-state radars) | ITU item 2; IALA A.2.3, A.4.4 | Detection must work for 50 ns pulses. Long chirped pulses: see M11 |
| M4 | Reply **on the radar's frequency within ±1.5 MHz** for pulses ≥ 0.2 µs, **±3.5 MHz** below 0.2 µs | ITU item 3; IALA A.3 | The frequency path. The swept alternative exists but is "obsolescent and not recommended for new installations" (IALA Note 3) |
| M5 | **Delay "normally not more than 0.7 µs"**; IMO: the gap on the radar's screen "does not normally exceed approximately 100 m" (≈ 0.67 µs) | ITU item 4; IALA A.4.1; IMO 5.1 | From the pulse's end, as the SeaBeacon does (ALL_RESULTS 10.4). Our target ≤ 650 ns |
| M6 | **Morse letter**, one dash = three dots, one dot = one space, the code fills the whole reply | ITU item 4; IALA A.4.2; IMO 6 | Firmware |
| M7 | Code "should normally commence with a dash" | same | **Conflicts with R (`.-.`)**, which NAVSAC asks for. "Normally" leaves room; make the letter configurable and ask Panthalassa |
| M8 | Reply length about 20 % of the racon's maximum range, at most 5 nautical miles (≈ 62 µs) | ITU item 4; IMO 5.2 | 15 nmi range gives ≈ 37 µs [C] |
| M9 | **Ready again ≤ 100 µs** after the reply ends | ITU item 2; IALA A.2.2 | Easy with an FPGA |
| M10 | X band: **horizontal polarization**. S band: horizontal and vertical | ITU item 1; IALA A.1 | Antenna, not PCB |
| M11 | "Compatible with all types of magnetron and solid-state radars" | IALA A.4.4 (new in Ed. 3.0) | Solid-state radars send long, low-power, chirped pulses: detection and frequency reading must not fail on them [U: not tested] |
| M12 | Leading edge "sufficiently sharp to permit satisfactory range determination" | IMO 5.3 | Keying switch rise time (measured ns, fine) |
| M13 | Response visible "at least once every 2 mins" | IMO 3 | Met by any frequency-agile racon |
| M14 | "Operationally compatible" with ships' radars: do not degrade their displays | IMO Annex 2, 1.2; IMO Annex 1, 1.1 | **No transmission outside a reply.** Our LO and VCO leak (ALL_RESULTS, transmitter off-state) is the risk. Exact emission limits not looked up [U] |
| M15 | "High availability when installed permanently in a marine environment" | IMO 8 | Later (enclosure, temperature, power) |

## 2. SET BY THE AUTHORITY (the standards leave the number open)

ITU Note 1 and IALA Note 2: antenna gain and aperture, receiver sensitivity, transmitter power, response duration, on/off periods,
side-lobe suppression and solid-state compatibility are "determined by administrations".

| # | Quantity | Our target and where it comes from |
|---|---|---|
| A1 | Sensitivity | −50 dBm (SeaBeacon sheet); USCG racons about −35 dBm. Prototype: −35 must, −50 want [proposal] |
| A2 | Transmit power | Sponsor: "5 watts at the upper end for the transmit pulses"; SeaBeacon 1 W into 6 dBi (4 W ERP); USCG 600 mW |
| A3 | Range | Sponsor: horizon, 15 nautical miles; USCG: normally over 15 nmi |
| A4 | On and off periods | USCG buoys 20 s on, 20 s off; SeaBeacon programmable. Firmware |
| A5 | Antenna | X band 6 dBi, 22° vertical (SeaBeacon); USCG 18° vertical on buoys; 360° around. Depends on buoy tilt (asked of Panthalassa) |
| A6 | Side-lobe suppression | Not set by us yet. The SeaBeacon recording showed replies to side-lobe pulses (ALL_RESULTS, two lengths of Romeo) [U] |

## 3. WANT (the SeaBeacon 2 does it; the prototype must leave room for it)

| # | Want | SeaBeacon 2 (sheet) | What the prototype PCB should keep possible |
|---|---|---|---|
| W1 | Both bands | 9.3–9.5 and 2.9–3.1 GHz | A place for an S-band front end at the shared IF (decided direction, 10 Dec) |
| W2 | Frequency match | ±1 MHz | Calibration table and averaging in the FPGA |
| W3 | Delay | ≤ 667 ns | Time budget with margin |
| W4 | Reply length scaled to the radar's pulse length | 100 / 75 / 50 / 25 % by pulse length | Pulse-length measurement in the FPGA |
| W5 | Recovery and rate | 20 µs; up to 10,000 replies/s | FPGA |
| W6 | Power use | 0.24 W idle, 1.0 W in heavy traffic; 9–36 V supply | Power gating of the PA and LO between replies |
| W7 | Environment and size | −40 to +70 °C, IP68, 353 mm × 807 mm, 13.6 kg | Temperature drift of the delay line (own-reply loop, Sorin's notes) |

## 4. LEGAL (for Panthalassa, not the circuit)

- **Every racon must be authorized by the country's authority** (IMO Annex 1, 4.1), which also checks how many racons are nearby.
- **United States:** an applicant must first get written permission from the Coast Guard District before applying to the FCC, and
  racons in 2900–3100 and 9300–9500 MHz must meet ITU-R M.824 (47 CFR 80.605, read in 2006–2017 copies; check the current eCFR).
  The USCG says a racon may be used only as an aid to navigation. Private aids to navigation are covered by 33 CFR Part 66 [not read].
- **New Zealand / the Pacific:** not found. Radio Spectrum Management (rsm.govt.nz) issues radio licences, and equipment must be
  approved for New Zealand; Maritime NZ handles aids to navigation. No racon-specific rule was found [U].
- **Racon or transponder?** IMO A.615(15) reserves "racon" for navigation marks on fixed structures or **anchored** floating aids.
  It says "radar beacons should not be used to enhance the detection of marine craft"; for that it calls the device a
  **transponder**, which also needs authorization. NAVSAC 16-01 (US) asks unmanned maritime systems to carry "a radar transponder
  that displays Morse code Romeo". If Panthalassa's platforms drift or move, the device may legally be a transponder, not a racon.
  The circuit is the same; the paperwork and possibly the letter differ. **A question for Panthalassa.**

## 5. How to give this to the PCB agent

- In the prompt: the MUST rows as hard limits, each with its source. Then "set by the authority" rows with our targets, and the WANT
  rows with "do not make these impossible". Plus the instruction: if a design choice blocks a WANT, say so in the decisions table.
- Ask it to show, for each MUST, how the design meets it: a script and its output, or a test on the first board.
- Keep the legal section out of the PCB agent's job. It only needs: "authorization is Panthalassa's".
