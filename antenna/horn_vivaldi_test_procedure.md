# Antenna tests: unmarked SMA horn and DeepAce R120 Vivaldi at 9.3–9.5 GHz

Written 8 Dec 2026 by Emmy (with Claude). Not run yet.

## Why

Both receive antennas used in the radar and racon recordings have only **assumed** gains:

| Antenna | Assumed | Where it is used |
|---|---|---|
| Horn (no markings) | 15 dBi | `radar_test/racon/setups_9nov.py` (`HORN_G`): horn recordings of 9 Nov 21:51–22:28 |
| DeepAce R120 Vivaldi | 8 dBi | `radar_test/racon/racon_setup.py` (`G_RX_DBI`) |

Every EIRP worked out from those recordings moves 1 dB for each dB these numbers are off (note in both files).
These tests measure, at 9.3–9.5 GHz: the match (S11), the gain, the beam width, the polarization, and how much
one antenna leaks into another placed beside it (the TX-to-RX isolation the JACON will need).

## What we know before testing

**Horn** (no model number found; maker and listing unknown):
- SMA female connector at the back; grey body; a white cover inside the mouth (radome or dielectric lens, not identified).
- Mouth 4.5 × 3.5 cm (outside edges); square base 4 × 4 cm; about 10.5 cm long; stepped metal inside.
- The box has Orange Connex and SPX shipping labels, which suggests an eBay order from abroad (guess, not checked).
- The 4 × 4 cm base is about the size of a WR-90 (X-band) waveguide flange, so it may be a WR-90 standard gain horn with
  an SMA adapter (guess, not checked).
- **Gain estimate (calculation, not measured):** the mouth limits the gain to at most 12.9 dBi at 9.4 GHz
  (10·log₁₀(4π·A/λ²), A = 15.75 cm², λ = 3.19 cm). Real horns reach 50–80 % of that: **about 10–12 dBi**.
  So the 15 dBi used for the 9 Nov horn recordings is probably about 3–5 dB too high.
- **Beam width estimate (rule of thumb, not measured):** about 35–50°.

**Vivaldi:** DeepAce R120. Maker's page: 5–13 GHz, **10 dBi typical**, return loss ≤ −10 dB, linear polarization, SMA
([deepace.net](https://deepace.net/product/deepace-r120-vivaldi-ultra-wideband-directional-antenna/)); no gain-vs-frequency
curve published. Already measured on the HP 8720ES on 31 Oct: **S11 = −14.2 dB at 9.4 GHz**
(`radar_test/vna/vivaldi_S11.csv`).

## Equipment

- **HP 8720ES** VNA (2 ports, 50 MHz–20 GHz; the one used on 31 Oct) and its SMA (3.5 mm) calibration kit.
- Two SMA cables, 1–2 m. **Use the same two cables for every test** and don't bend them more than needed after calibrating.
- One SMA female–female adapter (for the through calibration).
- A flat metal plate, **at least 60 × 60 cm** (aluminium sheet; a flat board covered smoothly in foil if nothing else), for Test C.
- Two non-metal stands at the same height (cardboard boxes, wooden stool), tape measure, protractor printout, tape.
- The team's absorber foam (AN-72), if available.
- Phone camera for setup photos and VNA screen photos.

## Safety and care

- The VNA's own output is low (about −10 to 0 dBm): no RF exposure concern. **No power amplifier, no Pluto, no WB-SG1 in these tests.**
- Never connect anything with DC on it to a VNA port. Touch the VNA chassis before handling cables (static).
- SMA: turn the nut, not the cable body; finger-tight plus a light torque-wrench click if one is available.

## General setup rules

- Antennas at the same height, centred on each other, at least **1 m** from walls, tables, metal and people.
  People stay out of the beam while recording.
- Distances are measured **mouth to mouth** (front edge of the horn to front tip of the Vivaldi). Write down exactly how.
- Far field: the horn needs about 0.2 m and the Vivaldi about 0.5 m (2·D²/λ, calculation); all distances below are more.
- **Each setup gets a photo** (with the tape measure visible) before recording.

## VNA settings (all tests unless noted)

- Start 8 GHz, stop 11 GHz, 801 points. IF bandwidth 1 kHz (lower = less noise, slower). Averaging 8.
- Before starting, check whether the 8720ES has **time domain** (option 010): look for a TRANSFORM menu under SYSTEM.
  Write the answer here: ____. Test C is much easier with it.

---

## Test A: match (S11), one antenna at a time

1. 1-port calibration (open, short, load) at the end of the port 1 cable.
2. First a **wide sweep, 2–18 GHz**, horn pointing at empty space or foam: note where S11 is below −10 dB.
   This shows the horn's working band.
3. Back to 8–11 GHz. Record S11 at 9.3, 9.4 and 9.5 GHz for the horn, then the Vivaldi.

| Antenna | Band with S11 < −10 dB (wide sweep) | S11 9.3 GHz | 9.4 GHz | 9.5 GHz | Photo |
|---|---|---|---|---|---|
| Horn | | | | | |
| Vivaldi (31 Oct: −14.2 dB at 9.4) | | | | | |

Pass: below −10 dB at 9.3–9.5 GHz.

## Test B: gain sum, horn facing the Vivaldi (S21)

1. Full 2-port calibration (or response "thru" calibration) with the two cables joined by the female–female adapter.
2. Horn on port 1, Vivaldi on port 2, facing each other, same height, polarizations lined up: turn one antenna about
   its pointing axis until S21 is highest.
3. Record S21 at 9.4 GHz at three distances. Then

   **G_horn + G_vivaldi (dB) = S21 (dB) + path loss (dB)**, path loss = 20·log₁₀(4π·d/λ):

| Distance d | Path loss at 9.4 GHz (calc) | S21 measured | G_horn + G_vivaldi |
|---|---|---|---|
| 1.0 m | 51.9 dB | | |
| 1.5 m | 55.4 dB | | |
| 2.0 m | 57.9 dB | | |

Check: the three sums should agree within about 1 dB. If not, reflections from the room are spoiling it (move, add foam).
Expect about −31 dB at 1 m if the gains are 11 + 10 dBi (estimate).

## Test C: each antenna on its own, facing a metal plate (S11 echo)

The plate acts as a mirror, so the antenna sees a copy of itself at twice the distance. This gives each antenna's gain
**alone**, with no datasheet value needed. (Known as the image or one-antenna method.)

1. 1-port calibration as in Test A.
2. Plate upright, square to the antenna's pointing direction, centred on it, at distance d (mouth to plate).
3. Record S11 **without** the plate, then **with** it, at each distance.
4. Get the echo size |e| (linear, then dB):
   - **With time domain:** gate around the echo at a delay of about 2d/c (6.7 ns at 1 m) and read its level.
   - **Without time domain:** sweep 9.0–9.8 GHz with 801 points. The plate makes S11 ripple with a period of about
     c/(2d) (150 MHz at 1 m). Read the highest and lowest linear magnitudes over the ripples near 9.4 GHz:
     |e| ≈ (max − min) / 2. Save the trace.
5. **G (dBi) = echo (dB) + 20·log₁₀(8π·d/λ)**:

| d | 20·log₁₀(8π·d/λ) at 9.4 GHz (calc) | Horn echo | Horn G | Vivaldi echo | Vivaldi G |
|---|---|---|---|---|---|
| 0.75 m | 55.4 dB | | | | |
| 1.00 m | 57.9 dB | | | | |
| 1.25 m | 59.9 dB | | | | |

Checks: the gain should come out the same at all three distances (the echo drops about 2 dB from 1.0 to 1.25 m).
**Horn G + Vivaldi G should match the Test B sum within about 1–2 dB.** If both agree, both gains are measured.
Expect an echo of about −47 dB at 1 m for an 11 dBi horn (estimate).

## Test D: beam pattern (S21)

Setup as Test B at 1.5 m. Keep the Vivaldi fixed. Turn the horn about a vertical axis through its mouth, on the
protractor printout: 0° (facing), then ±10°, ±20° … ±90°; 5° steps between −30° and +30°. Record S21 at 9.4 GHz.
Then turn the horn 90° about its pointing axis (and the Vivaldi to match) and repeat for the other plane.

| Angle | S21 plane 1 | S21 plane 2 |
|---|---|---|
| 0° | | |
| … | | |

Result: the angle width where S21 is within 3 dB of its peak (beam width), for each plane. Estimate: 35–50°.

## Test E: polarization (S21)

Setup as Test B at 1.5 m, aligned for the highest S21. Turn the horn about its pointing axis to 45° and 90°.

| Horn rotation | 0° | 45° | 90° |
|---|---|---|---|
| S21 at 9.4 GHz | | | |

Expect a large drop at 90° (on 9 Nov the horn signal changed about 14 dB when turned; test 55 in `radar_test/test_log.md`).
Note which way the SMA connector points for the highest signal.

## Test F: isolation between two antennas side by side (S21)

For the JACON's separate TX and RX antennas. Both antennas pointing the **same** direction, side by side, mouths level,
gap between their nearest edges as listed. Also try one behind the other's back, and with foam between them.

| Arrangement | Gap | S21 at 9.4 GHz (isolation = −S21) |
|---|---|---|
| side by side, same polarization | 10 cm | |
| side by side | 20 cm | |
| side by side | 40 cm | |
| side by side, foam between | 20 cm | |

---

## Saving the data

- VNA screens: phone photos, named like `horn_s11_8to11ghz_20261209.jpg` (lowercase, underscores, date `YYYYMMDD`).
- Trace exports (if the 8720ES can save them), and the filled tables above, into `antenna/data/`.
- Write results in `antenna/antenna_results.md`, newest on top, with the date, who, and the setup photo for each.
- When the gains are measured, tell the team before anyone changes `HORN_G` or `G_RX_DBI` in `radar_test/racon/`.
