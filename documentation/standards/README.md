# documentation/standards/: the rules a racon must meet

Gathered on 10 Dec 2026 at Sorin's request: downloaded by Sorin's Claude from the publishers' own sites, or by Sorin where a site refused. No raw data here.

| File | What | Source |
|---|---|---|
| `ITU-R_M.824-4.pdf` | ITU-R M.824-4 (02/2013), Technical parameters of radar beacons. Annex 1 = maritime racon: 2.9–3.1 and 9.2–9.5 GHz; pulses 0.05–2 µs; reply on the radar's frequency within ±1.5 MHz (pulses ≥ 200 ns) or ±3.5 MHz (shorter); delay normally ≤ 0.7 µs; recovery ≤ 100 µs; Morse letter, one dash = three dots, "should normally commence with a dash"; 9 GHz: horizontal polarization | itu.int |
| `IMO_resolution_A.615-15.pdf` | IMO Resolution A.615(15), 19 Nov 1987, Radar beacons and transponders (policy; operational standards for racons in Annex 2) | wwwcdn.imo.org |
| `IALA_R0101_Ed3.0_marine_racons.pdf` | IALA Recommendation R0101, Marine Radar Beacons (Racons), Edition 3.0, Dec 2025 (the SeaBeacon 2 sheet says it complies). Annex A is ITU-R M.824-4 Annex 1 adapted: X band given as 9.3–9.5 GHz; pulses ≥ 0.05 µs; same ±1.5 / ±3.5 MHz, ≤ 0.7 µs, dash first, ≤ 100 µs recovery; adds solid-state radar compatibility; swept racons obsolescent | iala.int (Sorin's download, 10 Dec) |
| `NAVSAC_resolution_16-01.pdf` | NAVSAC Resolution 16-01 (May 2016), Unmanned Maritime Systems best practices: asks for a radar transponder that shows Morse Romeo `.-.` (why the JACON sends R) | maritimesafetyinnovationlab.org (link from the 3 Sep meeting notes) |

| `uscg_navcen_radar_beacons_page_screenshot_10dec2026.webp` | USCG Navigation Center, "Radar Beacons" (https://navcen.uscg.gov/radar-beacons), screenshot Sorin took on 10 Dec (the site refuses automated downloads). US racons: frequency agile; an about 25 µs Morse reply less than 700 ns after the pulse, on its frequency, starting with a dash; 9.3–9.5 GHz (most also 2.9–3.1 GHz); range normally over 15 nautical miles; X band horizontal polarization, vertical divergence 8° (fixed) to 18° (buoys); radiated power 600 mW; receiver sensitivity about −35 dBm; on buoys active 50 % of the time (20 s on, 20 s off), on shore 75 %; "D" marks new hazards outside the US | Sorin's screenshot |
| `uscg_navcen_radar_beacons_page_text_10dec2026.md` | The same page as text, word for word (searchable) | Sorin's copy |

The SeaBeacon 2 datasheet is in `datasheets/SeaBeacon2_System6.pdf`. Where these rules meet our design: `ALL_RESULTS.md` section 1, and
`meeting_notes/README.md` (notes against the datasheet and the standards).
