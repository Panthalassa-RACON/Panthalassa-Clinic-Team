# Keying switch (ADG901): what the bench taught us for the PCB

> **⚠️ DRAFT: TO REVIEW.** Written by Claude for Sofia on 9 Dec 2026 from the 7 Dec bench notes and the datasheet, following `design/part_writeup_guide.md`. Not yet reviewed by the team.

*These results are for the chip on its evaluation board, with its connectors, traces and extra components. The same chip on our PCB may behave differently.*

## 1. What it does

Passes the VCO's tone to the TX mixer while the FPGA holds CTRL high, and blocks it while CTRL is low. That on/off pattern is the
racon's Morse reply. Datasheet: `datasheets/ADG901.pdf` (Rev. D); board: `datasheets/EVAL-ADG901EBZ_user_guide_UG-676.pdf`.

## 2. PCB decision

**Chip: ADG901. Package: not chosen.**

| Package | Isolation at 1 GHz (datasheet) | Status |
|---|---|---|
| 8-lead MSOP (ADG901BRMZ) | 31 dB min, 37 dB typical | tested |
| 8-lead LFCSP, 3 × 3 mm (ADG901BCPZ) | **34 dB min, 40 dB typical** | not tested; better on paper. Its exposed pad must go to ground |

## 3. Key findings

All at VDD 2.5 V, about −5 dBm or less into the switch.

| Finding | Number and conditions | Applies to |
|---|---|---|
| Loss when on | 1.00 dB at 1.1 GHz, compared with the board's through line | **PCB** |
| Isolation when off | about 33 dB at 1.0 GHz, 31.8 dB at 1.1, 30.5 dB at 1.2. The README's "on/off ratio" (32.1 → 29.6 dB) is the same measurement less the 1 dB on-state loss, not a second result | **unknown**: the evaluation board may lower it (section 5) |
| CTRL threshold | between 1.20 and 1.25 V, the same up and down, no chatter | **PCB** |
| Keying | 220 of 220 sweeps correct, CTRL changing every 10 ms | **not shown at racon speed**: a racon's Morse dot is about 8.5 µs (SeaBeacon 2 [M]), about 1000 times faster. Switching time (K6; datasheet 3.6 / 5.8 ns on / off) was not measured |

**What this means for the board:**

1. **Keep CTRL at or below VDD** (2.5 V): our margin. The datasheet's absolute maximum is VDD + 0.3 V (2.8 V), and 0.3 V while VDD is off. A 3.3 V FPGA pin needs a 2.5 V bank or a divider: 1 kΩ / 2.2 kΩ gives 2.3 V, about 1 V above the threshold.
2. **CTRL must never float.** FPGA pins may float or be pulled up during start-up, so plan a pull-down that keeps the switch off. *Unverified: what the ECP5 does at power-up.*
3. **Put a pad between the VCO and the switch.** The limit is +7 dBm with no DC on the RF line, and our VCO gave +4.8 to +7.4 dBm,
   so 3 dB is enough for **our** VCO. Its datasheet allows up to +12 dBm, so plan **5 dB or more**. A bigger pad also keeps the VCO's frequency steadier when the switch changes its load.
4. **Decide the isolation the racon needs** before choosing the package. When "off", the tone is only about 31 dB weaker, not gone.

## 4. Differences from the datasheet

| | Datasheet (MSOP, 1 GHz) | Measured | |
|---|---|---|---|
| Loss | 0.8 dB typical, 1.25 max | 1.00 dB at 1.1 GHz | within the limit |
| Isolation | 37 dB typical, 31 min | about 33 dB at 1.0 GHz | within the limit, 4 dB under typical |
| CTRL threshold | between 0.7 and 1.7 V | 1.20–1.25 V | within the limit |
| Supply current | 0.1 µA typical, 1 µA max | display showed 0.00 A, at times 0.01 A | the display's steps are 10 mA: too coarse to compare |

## 5. Known failures

**Isolation lower than typical.**
- What happened: 31.8 dB at 1.1 GHz, about 4 dB less than the typical value at 1 GHz. Changing the cable, the connection and the analyzer settings made no difference.
- Cause: not found. The board guide says connector J3 is a ground connection for this chip and should be grounded. On the bench J3 was open, then had a 50 Ω load, which gained 0.56 dB. *Unverified: that a poorly grounded J3, or coupling across the board, explains the rest.*
- For the PCB: connect **every** GND pin (3, 5, 6, 7) straight to the ground plane, and keep the input and output traces apart with ground between them.
- Data: `KS-BENCH-NOTES-SOFIA.md`, M2 entries.

**Supply display flickered to 0.01 A.**
- What happened: the chip should draw under 1 µA, but the display switched between 0.00 and 0.01 A.
- Cause: *Unverified: the display rounding, or a real current of about 5 mA.*
- For the PCB: check the current on the first board.
- Data: `KS-BENCH-NOTES-SOFIA.md`, M0 and M2.

## 6. Circuit around the chip

- What the evaluation board has: 10 µF and 10 pF on VDD, 10 pF on CTRL, the small ones close to the chip; 50 Ω traces on FR4.
- **RF pins connect straight to the chip inside,** with no DC blocking. Put a capacitor in series if the VCO or the mixer has a DC voltage on its pin.
- When off, both RF ports are terminated in 50 Ω inside the chip, so the VCO still sees a load.
- **ESD: only 1 kV,** the most fragile part of this chain. Handle it accordingly.

## 7. Power

- **2.5 V** (1.65–2.75 V; absolute maximum 4.0 V). Not 3.3 V.
- **Order: VDD, then CTRL, then RF; off in reverse.** With VDD off, CTRL may be at most 0.3 V, so the FPGA must not drive it before VDD is up.

## 8. Tests done

All by Sofia, 7 Dec 2026, on the EVAL-ADG901EBZ board: Pluto → switch → SSA3021X.

| Test | Result |
|---|---|
| M0 power-up | pass |
| M1 loss, 1.1 GHz | pass |
| M2 isolation, 1.1 GHz, and 1.0 to 1.2 GHz | within the datasheet minimum at 1 GHz |
| M3 keying from a CGR-201, 20 and 200 sweeps | pass |
| K4 CTRL threshold | pass |

Notes: `KS-BENCH-NOTES-SOFIA.md`; summary: `README.md`.

## 9. Open questions

- How much isolation the racon needs. Nobody has set the number; a first estimate is in `design/DRAFT_pre_pcb_review_20261209.md`, section 3C.
- Not tested: switching speed (datasheet 3.6 ns on, 5.8 ns off), the voltage spike when CTRL changes (datasheet 2.5 mV peak to peak), match, and the switch driven by the FPGA.
- The VCO's DC level on its RF output.
