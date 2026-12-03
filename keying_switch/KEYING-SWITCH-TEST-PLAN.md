# Keying switch (ADG901 on EVAL-ADG901EBZ): bench-test plan

Draft, 16 Nov 2026. Not run yet. Datasheet numbers are from the ADG901/902
Rev. B datasheet as recorded in `LIMITS-AND-TEST-PLAN.md`; re-check the
isolation and insertion-loss figures against the datasheet plots before using
them as pass limits.

## What the part does

RF goes in one port and comes out the other while CTRL is high. While CTRL is
low the path is blocked and the ports are terminated in 50 Ω inside the chip
(absorptive). In the JACON the FPGA drives CTRL to key the reply on and off.

## Limits (read before connecting anything)

| Quantity | Working | Absolute max | Note |
|---|---|---|---|
| VDD | 1.65–2.75 V (use **2.5 V**) | 4.0 V | Not 3.3 V, not 5 V |
| Supply current | < 1 µA | — | Bench limit 5 mA. The supply display will read 0 |
| CTRL | 0 V = off, ≥ 1.7 V = on (at 2.5 V VDD) | **VDD + 0.3 V** (2.8 V) | 3.3 V and 5 V logic need a divider. Never leave it floating |
| RF power | ≤ +7 dBm (no DC bias on the RF line) | +18 dBm | Pluto + long cable gives at most about −2 dBm, so it is safe |
| DC on RF ports | 0 V | — | Ports are DC-coupled into the chip; use a DC block if the source has an offset |
| Frequency | to 2.5 GHz specified | — | Loss rises and isolation falls with frequency |
| Switching | 3.6 ns on, 5.8 ns off | — | |
| ESD | 1 kV | — | Wrist strap. The most fragile part in the chain |

CTRL drivers on the bench:
- CGR-201 digital out is **5 V**: use a 1 kΩ / 1 kΩ divider (2.5 V).
- Icepi Zero GPIO is 3.3 V: 1 kΩ / 2.2 kΩ divider (2.3 V).
- CGR-201 generator output can swing negative (±3 V): only through 1 kΩ, with
  the waveform set to 0–2.5 V and checked on the scope *before* connecting.

## Tests

| # | Test | Setup | Measure | Expected (datasheet) | Pass |
|---|---|---|---|---|---|
| K0 | Power and control | VDD 2.5 V, 5 mA limit. CTRL to GND, then to VDD, by a jumper | Supply current | < 1 µA | reads 0 mA; nothing warm |
| K1 | Insertion loss (on) | VNA if free: S21 with CTRL = VDD, 0.5–2.5 GHz. Otherwise Pluto → switch → ED, compared with the same cables joined by a thru | S21, or the ED power difference | 0.8 dB at 1 GHz | ≤ 1.2 dB at 1.0–1.2 GHz including the board |
| K2 | Isolation (off) | VNA S21 with CTRL = GND. Otherwise Pluto → switch → 30 dB pad → spectrum analyzer or Pluto RX. The ED cannot see this low | S21, or on-level minus off-level | about 38–40 dB at 1 GHz | ≥ 35 dB at 1.0–1.2 GHz |
| K3 | Match, both states | VNA S11 and S22, on and off | Return loss | absorptive: good in both states | ≥ 15 dB at 1.0–1.2 GHz |
| K4 | Control thresholds | CW through the switch into the ED; raise CTRL slowly 0 → 2.5 V from a pot | CTRL voltage where VENV jumps | between 0.7 and 1.7 V | switches once, no chatter |
| K5 | Keying, slow | CTRL = 1 kHz square from the CGR-201 (via the divider); CW into the switch; ED on the output; CGR-201 A = CTRL, B = VENV | VENV on/off levels | on = CW level − loss, off = no-RF level | off level within 5 mV of no RF |
| K6 | Keying, fast | Same, on the Siglent scope with a fast CTRL edge | Delay CTRL → VENV 50 %, rise and fall | 3.6 ns / 5.8 ns, plus 2–4 ns from the ED | under 15 ns total; record |
| K7 | Control feedthrough | No RF in, input terminated in 50 Ω; scope on the output (50 Ω) while CTRL toggles | Spike at each edge | a few mV | record |
| K8 | Chain | ED → comparator → computer/FPGA → CTRL | One keyed burst per detected pulse | — | no missed or extra bursts |

K1–K3 on the VNA take one sitting and cover the frequency range at once; do
those first. K4–K7 reuse the envelope-detector setup from Test A.

## Open items

- Confirm the eval-board connector names and whether it has a calibration thru
  line (photo needed).
- Confirm the RF frequency and power at the switch in the JACON drawing. If
  the VCO delivers more than +7 dBm, a pad is needed in front of the switch.
- What drives CTRL in the final design: the FPGA bank voltage must be ≤ 2.75 V
  or go through a divider or level shifter.
