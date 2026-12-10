# Keying switch (ADG901 on EVAL-ADG901EBZ): bench-test plan

Sofia (with Claude). First draft 16 Nov 2026; **rewritten 6 Dec 2026** after the envelope detector (ED) and comparator
results (Test C, 30 Nov), the Pluto output check on our unit, and the Icepi Zero work.

**Status, 9 Dec 2026: M0–M3 and K4 were run on 7 Dec. All pass** (M2 against the corrected limit below). Next: K8, the chain.
Still to run: K1–K3, K6, K7. Results: `README.md`; every reading: `KS-BENCH-NOTES-SOFIA.md`.

What changed from the 16 Nov draft:
- **A short minimum (M0–M3) comes first: the switch on its own,** all that is needed before it goes into the
  ED → comparator → FPGA → switch chain. The full characterisation (K-tests) comes after, below.
  Wiring diagrams for each: `wiring_m0_power_up.svg` … `wiring_m3_keying.svg` (made by `make_wiring_diagrams.py`).
- **Pluto level:** the old draft assumed the Pluto gives at most about −2 dBm. Our unit measured about 0 dBm at the 0 dB
  setting near 1.1 GHz and up to **+7.9 dBm worst case**, above the switch's +7 dBm. Run at **−5 dB or lower**.
- **The SSA3021X spectrum analyzer is the meter for M1–M3** (reads dBm directly and reaches far below the ED's −30 dBm
  floor, so M2 gives the real isolation). In M3 it runs in zero span (power against time), so the ED is not needed in
  the minimum at all (changed 7 Dec: the ED was M3's detector in the 6 Dec version). No VNA is needed for the minimum.
- **No extra pull-down resistor on the bench** (removed 6 Dec): whatever drives CTRL (the supply in M0–M2, the CGR-201 output in M3) holds it.
- **Guards for the switch's input side** are listed in one place (below). Output-side guards wait for M1–M3 data.
- Datasheet numbers were first taken from the ADG901/902 Rev. B datasheet as recorded in
  `../envelope_detector/LIMITS-AND-TEST-PLAN.md`. They are for the chip; the eval board adds connectors and traces.
- **Corrected 9 Dec 2026 against Rev. D (`datasheets/ADG901.pdf`, page 3):** isolation at 1 GHz depends on the package. Our
  MSOP: 31 dB minimum, 37 dB typical. LFCSP: 34 dB minimum, 40 dB typical. The 38–40 dB used before was not for our package,
  so the M2 and K2 limits of 35 dB were too strict.

## What the part does and where it sits

RF goes in one port and comes out the other while CTRL is high. While CTRL is low the path is blocked and both ports
are terminated in 50 Ω inside the chip (absorptive).

In the JACON the switch passes the **VCO's steady tone** to the TX mixer only while the FPGA holds CTRL high, so the
FPGA's timing on CTRL is what turns the tone into Morse `. - .` (R). The ED → comparator path does not go through the
switch: it ends at the FPGA as a logic signal. (Drawing `documentation/racon_draft_design01b_drawing.pdf`;
sim `simulations/claude/01_jacon_system/`, block [9]; the sim assumes 40 dB isolation, we measured 31.8 dB.)

## Limits (read before connecting anything)

| Quantity | Working | Absolute max | Note |
|---|---|---|---|
| VDD | 1.65–2.75 V (use **2.5 V**) | 4.0 V | Not 3.3 V, not 5 V |
| Supply current | < 1 µA | — | Bench limit 5 mA. The supply display will read 0 |
| CTRL | 0 V = off, ≥ 1.7 V = on (at 2.5 V VDD) | **VDD + 0.3 V** (2.8 V; 0.3 V while VDD is off) | 3.3 V and 5 V logic need a divider. Never leave it floating |
| RF power | ≤ +7 dBm (no DC bias on the RF line) | +18 dBm | Our Pluto: up to +7.9 dBm at the 0 dB setting, so use −5 dB or lower |
| DC on RF ports | 0 V | — | Ports are DC-coupled into the chip; use a DC block if the source has an offset |
| Frequency | to 2.5 GHz specified | — | Loss rises and isolation falls with frequency |
| Switching | 3.6 ns on, 5.8 ns off | — | |
| ESD | 1 kV | — | Wrist strap. The most fragile part in the chain |

## Guards for the input side (all tests)

| Guard | Why |
|---|---|
| Power order: **VDD on first, then CTRL, then RF**; off in reverse | CTRL ≤ VDD + 0.3 V holds only while VDD is up |
| **CTRL never open while VDD is on**: on the bench the supply's COM or + (M0–M2), or the CGR-201 output at 0.10 V (M3) holds it. No separate pull-down resistor on the bench | Default is off (silent). A pull-down for the chain (FPGA driving CTRL) is decided at K8: FPGA pins can float or be pulled up while it boots *(ECP5 behaviour at power-up unverified)* |
| CTRL from the CGR-201 generator output (M3): 0.10 V / 2.50 V directly, no divider, through `instruments/cgr_guard.py`, with a **2.50 V cap in the M3 script** (the guard itself allows 3.00 V). Connect J6 only after the output is set to 0.10 V: at power-up or after a USB re-plug it sits at −0.2 to −0.3 V. From 3.3 V (Icepi Zero GPIO, chain): 1 kΩ / 2.2 kΩ → 2.3 V | CTRL ≤ VDD + 0.3 V |
| **Check the eval board's CTRL input for a 50 Ω termination** (ohmmeter, board unpowered) before using a divider. R1 on the IN line looks empty in the 7 Dec photo, so probably none (unverified) | A 50 Ω load would pull a 1 kΩ divider down to about 0.1 V: the switch would never turn on |
| RF ≤ +7 dBm: Pluto at **−5 dB or lower**; in the chain, a 3 dB pad after the VCO (it measured +4.8 to +7.4 dBm) | Rated +7 dBm at 0 V bias |
| No DC on RF1/RF2: DC block if the source has an offset; check the VCO's output for DC before connecting it | DC-coupled ports |
| Wrist strap; no component legs in SMA sockets | 1 kV ESD |
| Before changing a level, cable or supply on the powered board: say what and why, and wait for the person at the bench (root `CLAUDE.md`) | |

Note on the Pluto guard: `comparator/test_c_30nov/pluto_guard.py` limits the power **at the ED** (+17 dBm part). It does
not know about the switch's lower +7 dBm limit, so the −5 dB rule above has to be kept by hand. (The Pluto limits in that
script stay as they are unless Sorin agrees: root `CLAUDE.md`.)

Output side (switch → TX mixer, PA): decide after M1–M3 data. On the bench the output goes only into the SSA3021X
(input max +30 dBm) or, in the K-tests, the ED (rated +17 dBm), both far above anything the switch can pass.

## Minimum before the chain (M0–M3)

The switch on its own: does it power up, pass, block and follow CTRL well enough to put it in the chain? Nothing from
the chain (ED output, comparator, FPGA) drives CTRL here; CTRL is set by hand from the supply (M0–M2) or toggled by the CGR-201 generator output (M3).
Wiring and step-by-step for each test are in the diagrams below the table.

| # | Test | Setup | Measure | Pass |
|---|---|---|---|---|
| M0 | Power-up | VDD 2.5 V, 5 mA limit. CTRL to GND by a jumper, no RF. Then CTRL to VDD | Supply current; nothing warm | reads ≈ 0 mA in both states |
| M1 | On-state loss | Pluto 1.1 GHz CW at −5 dB → cable A → thru → cable B → SSA3021X (reference); then the switch in place of the thru, CTRL jumper to VDD (2.5 V) | Tone level, reference and through the switch | loss ≤ ~1.5 dB (chip 0.8 dB + board) |
| M2 | Off-state isolation | Same as M1, CTRL jumper to GND; analyzer reference level −20 dBm, RBW 1 kHz | Reference level minus off level; the floor with the Pluto off | ≥ 31 dB at 1.0 GHz (datasheet minimum, MSOP); record at 1.1 and 1.2 GHz. Was ≥ ~35 dB until 9 Dec |
| M3 | Keying | As M2 (Pluto CW at −5 dB → J1, J2 → SSA3021X, J3 terminated), CTRL (J6) from the CGR-201 generator output: first 0.10 V and 2.50 V held by hand, then toggled 0.10 ↔ 2.50 V every 10 ms (≈ 50 Hz). SSA3021X in zero span at 1.1 GHz, RBW 30 kHz, attenuation 30 dB fixed, sweep 100 ms | On and off levels; in 20 sweeps, the number of on/off levels against the number of CTRL changes the script logged; level after stopping at 0.10 V | on and off within ±1 dB of the M2 on/off reading (−10 / −41 dBm), every level fully on or fully off, one RF step per CTRL change, RF off after the stop |

**Results, 7 Dec 2026:**

| # | Result | Verdict |
|---|---|---|
| M0 | 0.00 A in both states, at times 0.01 A (display steps of 10 mA) | pass |
| M1 | 1.00 dB at 1.1 GHz | pass |
| M2 | 31.8 dB at 1.1 GHz; about 33 dB at 1.0 GHz | pass against the corrected limit |
| M3 | 20/20 and 200/200 sweeps | pass |

| What | Drawing (click to open) |
|---|---|
| M0: power-up | [wiring_m0_power_up.svg](wiring_m0_power_up.svg) |
| M1: on-state loss | [wiring_m1_on_loss.svg](wiring_m1_on_loss.svg) |
| M2: off-state isolation | [wiring_m2_off_isolation.svg](wiring_m2_off_isolation.svg) |
| M3: keying (revised 7 Dec; run 7 Dec, pass) | [wiring_m3_keying.svg](wiring_m3_keying.svg) |

**M3, revised 7 Dec 2026 (Sofia, with Claude).** The 6 Dec draft (CGR-201 "digital out" through a 1k/1k divider, the
ED as detector, CGR-201 recording CTRL and VENV) looked more complicated than the test should be, and the "digital out"
was a mistake: the CGR-201 toggles CTRL from its generator output, as in the 30 Nov pulse test
(`comparator/test_c_30nov/cmp_cgr_only.py pulse --half-ms 10`). The revised M3 keeps the M2 wiring and changes only J6.

What M3 shows: that the switch follows a CTRL that is driven electronically and repeatedly (not moved by hand), with the
same on and off levels as M1/M2, no level in between, and nothing latched on when CTRL stops low. That is what has to
hold before the FPGA drives CTRL (K8). What it does not show: switching speed (ns; that is K6 on the SDS1104X-E) or
FPGA levels. 10 ms per level is the rate the CGR-201 toggled reliably on 30 Nov; the analyzer's zero-span trace has 751
points (from the manual, not read from this unit), about 133 µs each at 100 ms, so each 10 ms level is about 75 points
wide and every step is visible. RBW 30 kHz settles in tens of µs, well inside one point. Its floor, measured 7 Dec with no RF (zero
span, 30 dB attenuation, positive-peak detector), is −62.4 dBm mean, −56.9 dBm peak: about 21 dB under the −41 dBm off
level. At RBW 100 kHz it was −55.6 / −51.4 dBm, too close. The analyzer does not see CTRL, so the script
logs each CTRL change and its time to compare with the trace (no second instrument on J6).
The scope cannot show the 1.1 GHz tone itself (100 MHz bandwidth); the ED is left for K4 and K6.

Script: `ks_ctrl_toggle.py` (written 7 Dec): the 30 Nov toggler with a 2.50 V
cap, the SSA3021X zero-span read-out, and a per-sweep check (number of RF steps, length of each on/off stretch, points
between the levels, mean on/off against the static levels). `set-off` puts the CGR-201 at 0.10 V before J6 is connected.

Repeat M1 and M2 at 1.0 and 1.2 GHz if time allows. (7 Dec: on/off ratio done at 1.0–1.2 GHz, 32.1 → 29.6 dB; the loss against the CAL line at those frequencies is not done.)
In M3 the CGR-201 sets CTRL to within a few mV, far from the 0.7 / 1.7 V thresholds; say so with the results.

After M0–M3 pass, the chain step is K8 below.

## Later: full characterisation (K-tests)

| # | Test | Setup | Measure | Expected (datasheet) | Pass |
|---|---|---|---|---|---|
| K1 | Insertion loss over frequency (one point done 7 Dec in M1: 1.00 dB at 1.1 GHz) | VNA S21 with CTRL = VDD, 0.5–2.5 GHz | S21 | 0.8 dB at 1 GHz | ≤ 1.2 dB at 1.0–1.2 GHz including the board |
| K2 | Isolation over frequency | VNA S21 with CTRL = GND, 0.5–2.5 GHz (M2 already covers 1.0–1.2 GHz on the SSA3021X) | S21 | MSOP at 1 GHz: 31 dB min, 37 dB typ | ≥ 31 dB at 1.0 GHz; record to 1.2 GHz |
| K3 | Match, both states | VNA S11 and S22, on and off | Return loss | absorptive: good in both states | ≥ 15 dB at 1.0–1.2 GHz |
| K4 | Control threshold (**done 7 Dec on the SSA3021X: on/off between 1.20 and 1.25 V both ways, no chatter**) | CW through the switch into the ED; raise CTRL slowly 0 → 2.5 V (pot from VDD) | CTRL voltage where VENV jumps | between 0.7 and 1.7 V | switches once, no chatter |
| K6 | Keying, fast | Pluto CW → switch → ED; SDS1104X-E ch 1 = CTRL, ch 2 = VENV (probe ≤ 10 pF, the ED's load limit), fast CTRL edge | Delay CTRL → VENV 50 %, rise and fall | 3.6 ns / 5.8 ns, plus 2–4 ns from the ED | under 15 ns total; record |
| K7 | Control feedthrough | No RF in, input terminated in 50 Ω; scope on the output (50 Ω) while CTRL toggles | Spike at each edge | a few mV | record |
| K8 | Chain | ED → comparator → FPGA (or computer) → CTRL; Pluto pulses in | One keyed burst per detected pulse | — | no missed or extra bursts |

(K0 and K5 of the 16 Nov draft are now M0 and M3.)

## Open items

- **M3 revised 7 Dec** (note under the M0–M3 table); run on 7 Dec: pass (20/20 sweeps; `KS-BENCH-NOTES-SOFIA.md`).

- **Eval-board details: answered 7 Dec.** J1 RFC, J2 RF1, J3 RF2, J4–J5 calibration line, J6 CTRL, J7 VDD, all SMA. Still to
  check with an ohmmeter: whether CTRL has a 50 Ω termination (R1 looks empty). Photos are on Sofia's Mac.
- **VDD source in the chain** (on 7 Dec: the E3630A's 0–6 V output at 2.50 V)**:** the switch draws < 1 µA, so it does not need a supply of its own. Options: a free 2.5 V-capable
  output (for example the E3630A's 0–6 V output, if not used), sharing an existing +2.5 V rail, or a 2.5 V regulator
  from the 5 V rail. Whatever is shared, VDD must be up before CTRL and RF and go down after them.
- **What drives CTRL in the chain:** the FPGA's 3.3 V GPIO through a divider (or a 2.5 V bank).
- **Comparator → FPGA:** the drawing has the ADCMP600 (CMOS output, straight into an FPGA pin); the bench part is the
  ADCMP604 (LVDS). Checked on paper 7 Dec 2026 (Sofia, with Claude); **not yet tried in a build or on the bench**:
  - The Icepi Zero can take the LVDS pair directly, no receiver chip: **header pin 5 (ECP5 ball R2) = OUT+, header pin 3
    (ball T2) = OUT−**. They are a true C/D pair on the left side (bank 6; prjtrellis database, pad PL38C/D). R2 is the
    "true" (positive) pad, so the constraint goes on R2, for example `IO_TYPE=LVDS DIFFRESISTOR=100`.
  - Lattice FPGA-TN-02032 rev 1.3: LVDS inputs work on A/B and C/D pairs of the left and right sides; "all differential
    and referenced inputs are supported independent of VCCIO" (so the 3.3 V header bank is fine); on-chip 100 Ω
    differential termination is available on all left/right pairs, on/off.
  - Pins 3 and 5 are not used by the ADC/DAC adapter or by any `.lpf` in Jason Gallicchio's repo or Sorin's
    `pd_opamp_fpga_adc/fpga/` builds. Second free true pair: pins 27/36 (G3/H3), but G3 is also named `pi_led` in the
    Icepi Zero pin file.
  - To check: that nextpnr accepts `DIFFRESISTOR=100` on R2/T2 (a one-line test build; else one 100 Ω across pins 3–5),
    and the ECP5 datasheet's LVDS input common-mode range against the ADCMP604's ~1.2 V. Wiring: two short wires side by
    side from J7/J8 plus a ground wire.
