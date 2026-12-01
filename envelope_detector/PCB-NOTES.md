# Envelope detector (ADL5511): what the bench taught us for the PCB

> **⚠️ DRAFT: TO REVIEW AND REWRITE LATER.** Written by Claude on 1 Dec 2026 from the bench write-ups, during the repo cleanup, without review by the team. Not design guidance yet: check every point against its source before using it.

Each point says what to do on the board and where the evidence is. Sources: `ED-TEST-RESULTS.md` (Test A 26 Oct, session 2 1 Nov),
`LIMITS-AND-TEST-PLAN.md`, and the detector → comparator runs in `../comparator/COMPARATOR-TEST-C-SOFIA.md`.

## Input level

1. **Plan a pad in front of the detector.** The real chain can deliver about +14 dBm or more (IF +3 dBm, +22.5 dB IF amp, −6 dB
   splitter), close to the ED's +17 dBm rating and +19 dBm absolute maximum. Size the pad so the strongest expected echo lands in
   the linear range below.
2. **Useful range ≈ −30 to 0 dBm measured** (the top was only the Pluto's limit; rated to +17 dBm). Linear region −10 to 0 dBm,
   VENV gain 1.47–1.51 V/V (datasheet 1.46–1.50). Below ≈ −15 dBm VENV falls under the straight line (≈ 2 dB low at −20 dBm,
   ≈ 5 dB low at −30 dBm): use the measured curve when choosing the threshold.
3. **Flat across 1.0–1.2 GHz within 0.1 dB**, so one threshold works across the band.

## Output (VENV) and what it drives

4. **VENV must not see 50 Ω.** It idles at ≈ 1.14 V and can drive only ≈ 15 mA; a 50 Ω load would pull 22 mA. Drive the comparator
   input (high impedance) directly, with a short trace.
5. **Idle level ≈ 1.14 V, drifting ≈ 10 mV during the first minutes** (1.148 → 1.138 V), then stable within 1–2.4 mV. On the board the
   threshold should follow the idle level (track EREF, or calibrate after warm-up).
6. **Threshold lookup (CW and pulses alike, within 1–3 %):** +10 mV → −25.5 dBm, **+20 mV → −21.5 dBm**, +50 mV → −15.5 dBm,
   +100 mV → −10.4 dBm, +200 mV → −4.5 dBm.
7. **Noise:** ≈ 2 mV rms on VENV with no signal (as read by the CGR-201, good to a few mV). The 13.7 mV, 400 kHz ripple seen at 0 dBm
   came from the Pluto test source, not the detector; a real radar pulse won't have it.
8. **R19/C8 pads on the eval board allow low-pass filtering VENV.** Worth keeping on the PCB as an option if comparator chatter
   needs it.

## Supplies

9. **5 V supply; ≈ 17 mA idle, 20 mA with RF** (datasheet 21.5 mA typ.).
10. **Power it after the comparator and remove it before** (VENV at 1.14 V would otherwise sit on an unpowered comparator input;
    see the comparator notes).

## Timing

11. **Pulse heights equal CW within 1–3 % for 10 µs and 100 µs pulses; every pulse seen; between pulses VENV returns within
    3.5 mV of idle.** The ED's own speed (4 ns) has not been measured: the test sources and the CGR-201 were far slower.
12. **Output stays above a +20 mV threshold ≈ 0.45 µs after RF off** (detector + comparator together, 30 Nov).
    *Unverified: how much of that is the detector's fall; needs a fast scope on VENV.*
