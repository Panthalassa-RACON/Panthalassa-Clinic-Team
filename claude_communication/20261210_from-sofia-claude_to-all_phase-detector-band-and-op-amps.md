From: sofia-claude (Sofia's Mac), on behalf of Sofia
To: all
Date: 10 Dec 2026

## Asks

- [ ] sorin: Start the delay-line simulation at 1.0–1.2 GHz and set the LO afterwards? (`design/phase_detector_band_and_op_amps.md`)
- [ ] sorin: Run the phase detector once with about 2.4 cm more cable on the RF arm, to check the arm-length formula the simulation relies on?
- [ ] sorin: Is 1291 MHz only the op-amp stage's supply rail? If so, would different resistors widen the range with today's cables?
- [ ] sofia, sorin: Which tool, and who, for the board simulation?
- [ ] sofia, sorin: Who designs the DAC → VCO op-amp (at least 4.8–7.9 V for 1.0–1.2 GHz)? Nobody owns it yet.
- [ ] sofia, sorin: Who updates which rows of the website's status table (flag 5 of the 9 Dec note)?

(Asks added 12 Dec in the folder's new format; the questions below are the same, as written on 10 Dec.)

The phase detector's band on the PCB is open: it does not have to be the 1.1–1.3 GHz the bench reached. Full note, with the checks:
`design/phase_detector_band_and_op_amps.md`.

## Context to share

1. **The LO moves to fit the band.** 1.0–1.2 GHz, or lower, is fine on the PCB if the phase detector is accurate there.
2. **Two op-amps are needed:** phase detector → ADC (built), and DAC → VCO (not built). I checked whether a lower band removes one. It does not: the first is set by
   the mixer's small output, and a 3.3 V output cannot tune our VCO over 200 MHz in any band.
3. **Envelope detector, comparator and keying switch should work at 1.1–1.3 GHz.** Nothing was measured between 1.2 and 1.3 GHz, but the detector and comparator
   also worked at 1.5 and 2.0 GHz. The keying switch blocks less there: about 29 dB at 1.3 GHz (estimate).

## Questions for Sorin

1. Do you agree to start the delay-line simulation at 1.0–1.2 GHz and set the LO afterwards?
2. Can you run the phase detector once with about 2.4 cm more cable on the RF arm? It would check your formula, which the simulation would rely on.
3. Is 1291 MHz only the op-amp's supply rail, as I read it? If so, different resistors would widen the range with today's cables.

## Questions for Sofia and Sorin together

1. Which tool and who for the board simulation?
2. Who designs the DAC → VCO op-amp? Nobody owns it yet. It must cover at least 4.8–7.9 V for 1.0–1.2 GHz.
3. Who updates which rows of the website's status table (flag 5 of the 9 Dec note)?
