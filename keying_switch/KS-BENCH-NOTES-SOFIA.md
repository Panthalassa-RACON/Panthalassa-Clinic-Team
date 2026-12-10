# Keying switch: bench notes (Sofia)

Time-stamped log of the minimum tests M0–M3 (`KEYING-SWITCH-TEST-PLAN.md`). Newest entries at the bottom of each day.
Readings were taken by Claude from the laptop over USB (SSA3021X marker) and by Sofia at the bench.

## 7 Dec 2026

### Board
- EVAL board silkscreen: "Eval-ADG901/02/18/19EBZ" (shared board for four switches). Chip: 8-lead MSOP, top marking
  "S 1T". The part came in manufacturer packaging labelled ADG901 (Sofia). Back sticker `250275-18`.
- Connectors: J1 RFC, J2 RF1, J3 RF2, J4/J5 CAL thru line, J6 IN (= CTRL), J7 VDD. VDD and CTRL come in on SMA
  (centre = signal, shell = ground). R1 footprint on the IN line looks empty (photo); a small part is fitted below it.
- Photos: `keying_switch_1.jpeg` (top), `keying_switch_2.jpeg` (bottom), on Sofia's Mac, not in git yet.

### M0: power-up (no RF): pass
- Supply: E3630A 0–6 V output set to 2.50 V with the board disconnected; no current limit on this supply.
  J7 by BNC-to-grabber cable + BNC→SMA adapter; J6 by the same kind of cable (red to COM = off, red to + = on).
- Supply display: 0.00 A with CTRL off and with CTRL on. Nothing warm, nothing sparked.
- Limit of this reading: the E3630A shows 10 mA steps, so 0.00 A means under about 5 mA; it cannot show the
  datasheet's < 1 µA. No DMM in series this time.
- Later, with one RF cable on J5 and the Pluto not connected, the display showed 0.01 A. Not explained yet
  (display step, or a real ~10 mA); the CAL line J4–J5 is not connected to the chip or VDD.

### M1: on-state loss, 1.1 GHz: pass
Pluto (`comparator/test_c_30nov/pluto_guard.py cw 1.1e9 --level -5 --seconds 30`, amplitude 0.7, worst case
+2.9 dBm at the Pluto output) → cable A → board → cable B → SSA3021X. Analyzer: centre 1.100 GHz, span 1 MHz,
RBW 10 kHz, reference +10 dBm, input attenuation 30 dB (auto), marker to peak. Noise floor with the Pluto off: about
−76 dBm. Tone found at 1.099988 GHz (Pluto frequency error, −12 kHz).

| Time | Path | Readings (dBm) | Mean |
|---|---|---|---|
| 20:03:53–20:04:00 | Reference: J4 → CAL line → J5 | −8.65, −8.65, −8.66 | −8.65 |
| 20:11:03–20:11:09 | J1 (RFC) → switch → J2 (RF1), CTRL on (J6 red to +2.5 V) | −9.65, −9.65, −9.66 | −9.65 |

- **On-state loss J1 → J2, relative to the CAL line: 1.00 dB** (pass limit about 1.5 dB; datasheet 0.8 dB for the
  chip alone). The CAL line has the same kind of connectors and similar traces, so most of the board's own loss
  cancels; the remaining difference in trace length is not known.
- J3 left open (no terminator); J4/J5 open during the switch reading.
- **J1's SMA felt rough while tightening** (the threads did not turn smoothly); it seated in the end and the reading
  is steady. Watch J1 on later connections; if readings through J1 jump, suspect this connector first.

### M2: off-state isolation, 1.1 GHz: first reading below the pass limit (to recheck)
Same cables and Pluto setting as M1 (J1 → switch → J2, J3 open). CTRL off: J6 red grabber moved to COM (0 V).
Analyzer changed to reference −20 dBm, RBW 1 kHz; input attenuation went to 10 dB (auto). Sweep time 0.165 s.

| Time | What | Readings (dBm) | Mean |
|---|---|---|---|
| ~20:12 | Pluto off, floor (highest point in the 1 MHz span) | −104.5 | |
| 20:13:29–20:13:36 | Pluto on, switch off: leak at 1.099987 GHz | −39.79, −39.82, −39.83 | −39.81 |

- Isolation = reference (M1, CAL line, −8.65 dBm) − leak = **31.2 dB**; pass limit about 35 dB (datasheet 38–40 dB at
  1 GHz, as recorded in the plan). The leak is 65 dB above the floor, so it is a real signal, not noise.
- Caveat: the reference was read with reference level +10 dBm / 30 dB attenuation / RBW 10 kHz, the leak with
  −20 dBm / 10 dB / 1 kHz. Changing the analyzer's attenuator and RBW can shift its reading by up to about 1 dB
  (typical for this class of analyzer, not checked for this unit). To recheck with fixed analyzer settings.

### M2 recheck, fixed analyzer attenuation: same result
- Supply display during this run flickered between 0.00 and 0.01 A (Sofia), i.e. near the 5 mA rounding step of the
  E3630A display. Still not explained; a DMM in series would show the real current.
- Analyzer: input attenuation fixed at 30 dB (auto off), reference −20 dBm, RBW 1 kHz. Floor with the Pluto off:
  −82.7 dBm (higher than before only because of the extra 20 dB attenuation).
- CTRL off (J6 red on COM), J3 open, tone at −5 dB as before. 20 readings, one per second, 20:17:28–20:17:48:
  −39.81 to −40.11 dBm, **mean −39.96 dBm**, spread ±0.15 dB.
- Same as the first M2 reading (−39.81 dBm) within 0.15 dB, so the analyzer range change was not the cause.
  Isolation against the M1 reference: **31.3 dB** (still below the ~35 dB pass limit).
- Next: on-state reading at these same fixed settings; 50 Ω terminator on J3; move cable A at J1 while reading.

### M2, cable A turned end for end (J1 reseated): no change
- Sofia swapped cable A's two ends (Pluto ↔ J1), so J1 was unscrewed and screwed back on. CTRL off, J3 open,
  analyzer as in the recheck (30 dB fixed, −20 dBm, RBW 1 kHz).
- 12 readings, 20:24:13–20:24:25: −39.87 to −40.09 dBm, **mean −39.95 dBm**. Same as before (−39.96) within 0.1 dB.
- So neither cable A nor J1's seating changes the leak. Isolation still 31.3 dB.
- Not yet tested: 50 Ω terminator on J3; leak with the switch unpowered (to see whether the leak goes around the chip).

### M2 with a 50 Ω terminator on J3: small improvement only
- Same setup (CTRL off, analyzer 30 dB fixed / −20 dBm / RBW 1 kHz, tone −5 dB), J3 now terminated in 50 Ω.
- 12 readings, 20:26:24–20:26:35: −40.44 to −40.56 dBm, **mean −40.51 dBm**.
- 0.56 dB lower than with J3 open (−39.95 dBm); larger than the ±0.1 dB spread, so real but small.
  Isolation now **31.9 dB**, still below the ~35 dB pass limit. The open J3 is not the main cause.

### M2 with a different cable A (Pluto → J1): no real change
- Sofia replaced cable A with another cable. J3 terminated, CTRL off, analyzer as before.
- 12 readings, 20:29:49–20:30:01: −40.67 to −40.94 dBm, **mean −40.77 dBm** (0.26 dB below the previous −40.51).
- The new cable's own loss is not known (the M1 reference was taken with the old cable A), so the 0.26 dB may be
  just the cable. The isolation with this cable needs an on-state reading with the same cable.

### M2 on/off at one analyzer setting, new cable A: isolation 31.8 dB
- CTRL on (J6 red to +2.5 V), J3 terminated, new cable A. Analyzer: attenuation fixed at 30 dB, reference raised to
  0 dBm for this reading only (attenuation unchanged), RBW 1 kHz.
- 12 readings, 20:32:29–20:32:40: −9.98 to −9.99 dBm, **mean −9.98 dBm**.
- New cable A loses 0.33 dB more than the old one (−9.98 vs −9.65 dBm through the switch), which accounts for the
  0.26 dB drop in the leak seen with it.
- **On/off ratio = −9.98 − (−40.77) = 30.8 dB. Isolation (relative to a thru) = 30.8 + 1.0 dB switch loss = 31.8 dB.**
  Agrees with 31.9 dB from the CAL-line reference. Below the ~35 dB pass limit and the 38–40 dB datasheet figure in
  the plan. Ruled out: analyzer settings, cable A (two cables, one flipped), J1 seating; J3 open cost 0.56 dB.
  Cause not found; next suspect (unverified) is coupling across the shared eval board around the chip.

### M3 preparation
- ~20:58: CGR-201 C2BKNPC plugged into the laptop (Sofia). Generator output set to **0.100 V (code 2280)**, the CTRL-off
  level, by `ks_ctrl_toggle.py set-off` (through `instruments/cgr_guard.py`, DC only), before connecting it to J6.
  Not checked with a DMM.
- ~21:05: J6 connected (Sofia), Pluto not connected. SSA3021X zero-span check with no RF (1.1 GHz, attenuation 30 dB
  fixed, reference 0 dBm, positive-peak detector, sweep 100.35 ms, 751 points, ~0.37 s per sweep over USB). Floor:
  RBW 100 kHz −55.6 dBm mean / −51.4 dBm peak; **RBW 30 kHz −62.4 / −56.9 dBm** (chosen for M3); RBW 10 kHz −69.2 / −60.7 dBm.
- 21:05:07–21:05:19: CTRL check with no RF (Pluto not connected; VDD on at 2.50 V, confirmed by Sofia). CGR-201 C2BKNPC
  output → J6; SSA3021X on J2: zero span 1.1 GHz, RBW 30 kHz, attenuation 30 dB fixed, sweep 100.5 ms.
  - 21:05:10–21:05:13 CTRL held at **2.500 V (code 3488)**, then back to 0.100 V (code 2280). Analyzer: floor only,
    mean −62.4 to −62.6 dBm, peaks −56.0 to −57.7 dBm, same as with CTRL off.
  - 21:05:14–21:05:19 toggling 0.100 ↔ 2.500 V every 10 ms (`ks_ctrl_toggle.Toggler`), 531 CTRL changes, ended at
    0.100 V. Interval between commands as sent by the laptop: mean 10.000 ms, min 7.65, max 12.45, 99 % below 12.13 ms;
    none above 15 ms. (Times are when the laptop sent each command; the CGR-201's own delay is not measured.)
  - Analyzer during toggling: floor only (mean −62.5 dBm, highest point −56.2 dBm). Switching CTRL puts nothing at
    1.1 GHz above the floor in a 30 kHz RBW. (This is not K7: K7 looks for spikes at the output on a scope.)
  - CGR-201 left at 0.100 V.

### M3: keying, CGR-201 output toggles CTRL: pass
- 21:07:07 Pluto on (Sofia connected it to J1 and confirmed): `pluto_guard.py cw 1.1e9 --level -5 --seconds 45`, worst
  case +2.9 dBm. Afterwards `pluto_guard.py off` (TX at minimum). J3 terminated, J4/J5 open, VDD 2.50 V, new cable A.
- 21:07:15 `ks_ctrl_toggle.py run --serial C2BKNPC` (log `data/ks_ctrl_toggle_20261207_run1.log`, data
  `data/ks_ctrl_toggle_20261207_210716.csv/.npz/.png`). CTRL on 2.500 V (code 3488), off 0.100 V (code 2280), 10 ms each.
  SSA3021X: tone found at 1.099987 GHz, −10.07 dBm (RBW 10 kHz); zero span there, RBW 30 kHz, attenuation 30 dB fixed,
  reference 0 dBm, sweep 100.5 ms, 751 points, positive-peak detector.
- Static: CTRL on −10.02 dBm (spread ±0.02 dB), CTRL off −40.34 dBm (−40.88 to −39.69). **On/off 30.3 dB** (M2 at RBW
  1 kHz: −9.98 / −40.77 dBm, 30.8 dB). The off level reads 0.43 dB higher than in M2; possibly the wider RBW and the
  positive-peak detector reading the noise on top of the leak (guess, not checked).
- Toggling: **20 of 20 sweeps ok**, 749 CTRL changes in all. Every sweep 10 RF steps; each complete on or off stretch
  7.8–12.6 ms, matching the gaps between CTRL commands as the laptop sent them (up to 12.5 ms); no stretch near 20 ms,
  so no missed step. On and off levels within 0.02 dB of the static ones. 0–4 points per sweep between the levels
  (one point = 134 µs, so these are the steps themselves landing inside a point).
- After stopping at CTRL off: 3 sweeps, mean −40.34/−40.34/−40.33 dBm, all points off. Nothing latched on.
- Not shown by M3: switching speed (K6) and FPGA drive levels (K8). The CGR-201 is good to a few mV, irrelevant here
  (0.10 / 2.50 V are far from the 0.7 / 1.7 V thresholds).
- CGR-201 C2BKNPC left at 0.100 V on J6; SSA3021X back to 1 MHz span, RBW 1 kHz.
- Timing view (`ks_ctrl_toggle.py plot-timing`, `data/ks_ctrl_toggle_20261207_210716_timing.png`): the RF shows the
  same on/off pattern as the CTRL commands, shifted by a constant; moved back by 15.1 ms, every RF step lands on a CTRL
  change (spread 1.4 ms). Which command caused which step is unknown (the shift could be 15 ms, or about 5 ms plus the
  analyzer's start delay), so the shift is not a measured delay. It is in any case NOT the
  switch's delay (datasheet 3.6 / 5.8 ns, 30 000 times shorter than one 134 µs point): it is the laptop → CGR-201 USB
  path, the CGR-201's own response, and the unknown delay between the laptop's "start sweep" command and the analyzer
  really starting; this setup cannot separate them. The ±1.5 ms spread is the laptop's command timing. Every RF step
  falls inside 1–2 points. The real delay is K6 (SDS1104X-E, CTRL and VENV on the same time base).

### Extra tests in the M3 wiring (no rewiring), 7 Dec
Same setup as M3 (Pluto `--level -5` on J1, J2 → SSA3021X, J3 terminated, CTRL from CGR-201 C2BKNPC, VDD 2.50 V).
Pluto started for each test and set to minimum afterwards.

**CTRL threshold (K4 on the analyzer instead of the ED), 21:17:18** (`ks_ctrl_toggle.py threshold`,
`data/ks_threshold_20261207_211718.csv/.png`, log `..._run1.log`). CTRL stepped 0.10 → 2.50 → 0.10 V in 0.05 V steps
(97 levels), one 50 ms zero-span sweep each (1.099987 GHz, RBW 30 kHz, attenuation 30 dB fixed).
- Turns **on between 1.20 and 1.25 V** going up and **off between 1.25 and 1.20 V** going down: no hysteresis visible
  at 50 mV steps. Datasheet: somewhere in 0.7–1.7 V.
- Every level fully on (−10.03 dBm) or fully off (−40.5 dBm); no level in between, no chatter (spread within a sweep
  ≤ 1.6 dB off, ≤ 0.06 dB on, i.e. noise).
- Margin for K8: the Icepi Zero's 3.3 V through 1 kΩ / 2.2 kΩ gives 2.3 V, about 1.05 V above the threshold; its
  low level (≈ 0 V) is 1.2 V below it.

**On/off ratio vs frequency, 21:19–21:21** (`ks_ctrl_toggle.py onoff`, `data/ks_onoff_freq_20261207.csv/.png`, log
`..._run1.log`). For each frequency the Pluto was restarted there; 1 MHz span, RBW 1 kHz, attenuation 30 dB fixed,
marker peak, 3 readings each for on, off, on (CTRL 2.50 / 0.10 V).

| Set (GHz) | On (dBm) | Off (dBm) | On/off (dB) |
|---|---|---|---|
| 1.00 | −8.63 | −40.71 | 32.09 |
| 1.05 | −8.41 | −39.86 | 31.45 |
| 1.10 | −9.22 | −40.04 | 30.82 |
| 1.15 | −8.81 | −38.88 | 30.08 |
| 1.20 | −10.12 | −39.67 | 29.55 |

- At 1.10 GHz the ratio (30.82 dB) equals M2's 30.8 dB, which had CTRL at 0 V from the supply: 0.10 V from the CGR-201
  blocks the same.
- The ratio falls 2.5 dB from 1.0 to 1.2 GHz. Pure capacitive coupling would fall 1.6 dB over that range (6 dB per
  octave), so the drop is a bit steeper (guess at a cause: not checked). Add about 1 dB switch loss for isolation
  against a thru: about 33 dB at 1.0 GHz, 30.5 dB at 1.2 GHz, all below the ~35 dB pass limit.
- The on level differs by up to 1.7 dB between frequencies and was 0.8 dB higher at 1.1 GHz than in M2 (−9.22 vs
  −9.98 dBm). Each frequency is a fresh Pluto start, so the Pluto's own output probably differs between starts (not
  checked); the ratio uses on and off from the same start, so it is not affected.

**Long toggle run, 21:21:59** (`ks_ctrl_toggle.py run --sweeps 200`, `data/ks_ctrl_toggle_20261207_212159.csv`, log
`..._run2_200sweeps.log`). Static on −10.03, off −40.38 dBm (30.4 dB).
- **200 of 200 sweeps ok**, 7225 CTRL changes. 9–11 RF steps per sweep (the laptop's timing varies the count per
  100 ms window); every complete on/off stretch 7.4–12.6 ms, matching the laptop's command gaps (max 12.7 ms): no
  missed step. On and off levels within 0.01 / 0.04 dB of the static ones; at most 5 points per sweep between levels.
- After stopping: 3 sweeps at −40.37 to −40.39 dBm, all off.
- CGR-201 left at 0.100 V; Pluto at minimum.

## 9 Dec 2026 (desk, no bench work)

**M2 isolation is within the datasheet after all.** The 7 Dec entries compare M2 with a pass limit of about 35 dB and a
datasheet figure of 38–40 dB. Rev. D of the datasheet (`datasheets/ADG901.pdf`, page 3) gives isolation per package, and ours
is the 8-lead MSOP: at 1 GHz **31 dB minimum, 37 dB typical** (LFCSP: 34 and 40 dB).
- At 1.0 GHz we measured 32.1 dB on/off, about 33 dB against a thru: above the minimum, about 4 dB under the typical value.
- At 1.1 GHz (31.8 dB) and 1.2 GHz (about 30.5 dB) the table has no limit; isolation falls with frequency in the datasheet's curve.
- Coupling across the eval board may explain part of the 4 dB (unverified). Nothing points to a fault.

**J3 should have been grounded.** The board guide (`datasheets/EVAL-ADG901EBZ_user_guide_UG-676.pdf`, page 2) says the port marked RF2
(our J3) is a ground connection for the ADG901. In M1 and M2 it was open, then had a 50 Ω terminator, which lowered the leak by
0.56 dB. Whether a direct ground lowers it further is not tested (unverified).

The 7 Dec entries above are left as written.
