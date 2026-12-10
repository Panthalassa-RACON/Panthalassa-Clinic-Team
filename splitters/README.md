# splitters/: IF and delay-line splitters (ZFRSC-42-S+)

Blocks: **IF splitter** and **delay-line splitter**, the same part; and the **LO splitter**, a different one.

- **Datasheets:** [ZFRSC-42-S+](../datasheets/ZFRSC-42-S+.pdf); LO splitter: [ZX10-2-1252-S+](../datasheets/ZX10-2-1252-S+.pdf).
- **Who and when:** mostly Sorin (with Claude); the loss measurement is from 6 Oct 2026.
- **Data and plots, not moved:** the splitter inside the phase detector chain: `phase_detector_calibration/` (Sorin) and the website's Phase detector tab.
  LO splitter: it has no page of its own; its readings are on the LO buffer tab.
- **Raw data:** the loss readings were taken by hand and are in the table below.
- **PCB notes:** not written yet.

---

*Below: the website's text, copied word for word on 9 Dec 2026. Edit it in `site/tabs/content_parts.py` (`SPLITTER`) and `site/content.py`, not here; if the two ever differ, the website is the newer one.*

## Splitter

Mini-Circuits ZFRSC-42-S+. Resistive 2-way. Used twice: after the IF amp, and as the delay-line split before the phase detector.

### Specs

| Quantity | Typical | Max | Unit |
|---|---|---|---|
| Frequency range | DC to 4200 | — | MHz |
| Loss per output (6 dB split + insertion loss) | 6.0 | 6.5 (100–2100 MHz) | dB |
| Loss per output at 1000 MHz (typical data) | 5.99 and 6.02 | — | dB |
| Isolation between outputs | 6.5 (5.94 at 1000 MHz) | — | dB |
| Amplitude unbalance | 0.02 | 0.2 | dB |
| Phase unbalance | 0.63 at 1000 MHz | 3 | degrees |
| VSWR at 1000 MHz | 1.02 to 1.03 | — | :1 |
| Input power, absolute max | — | 0.75 W (+28.8 dBm, 6.12 V rms) |  |
| Internal dissipation, absolute max | — | 0.375 W |  |

[Datasheet](../datasheets/ZFRSC-42-S+.pdf). No supply needed. Ports: sum = 3, outputs = 1 and 2.

### Expected behavior

- Each output is 6.0 dB below the input, the same at 1.0 and 1.2 GHz.
- The two outputs match within 0.2 dB.
- A signal put into one output appears at the other output 6 dB lower.
- After the IF amp with a strong radar: +18.6 dBm in gives +12.6 dBm at each output. This is far below the 0.75 W limit.

### Test plan

Needs the Pluto, an analyzer and one 50 Ω load.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Loss at one frequency | source → splitter port 3; port 1 → analyzer; port 2 → 50 Ω load. Then swap ports 1 and 2. | connect; swap | read power with and without the splitter | 6.0 dB | under 6.5 dB. Done 6 Oct at 1.04 GHz |
| 2 | Loss vs frequency | same | swap outputs | step 1.0–1.2 GHz; read both outputs | 6.0 dB, flat | under 6.5 dB; outputs within 0.2 dB |
| 3 | Isolation | source → port 1; port 2 → analyzer; port 3 → 50 Ω load | connect | step 1.0–1.2 GHz | 6 dB | recorded |

### Results

| Test | Result | Expected | Date |
|---|---|---|---|
| 1. Loss, right output, 1.0388 GHz | 6.70 dB | 6.0 typical, 6.5 max | 6 Oct |
| 1. Loss, left output, 1.0388 GHz | 6.72 dB | 6.0 typical, 6.5 max | 6 Oct |
| 2. Loss vs frequency | not run |  |  |
| 3. Isolation | not run |  |  |

The measured loss is 0.2 dB over the datasheet maximum. The measurement includes the connectors and was made with the VCO as the source.

### Loss measurement

#### Result

| Path | Power at analyzer (dBm) | Loss of the added part (dB) |
|---|---|---|
| VCO → cable A → analyzer | 7.30 | — |
| + splitter, right output | 0.60 | 6.70 |
| + splitter, left output | 0.58 | 6.72 |
| + cable B | 0.54 | 0.04 |
| + cable C | 0.33 | 0.21 |
| + cable D | 0.51 | 0.09 |

#### How it was made

1. 6 Oct. VCO at 5.38 V, 1.0388 GHz.
2. The VCO was connected to the analyzer through cable A and the power was read.
3. The splitter was added. The unused output had a 50 Ω load. The power was read again.
4. Loss = power before minus power after.
5. Each extra cable was added one at a time and measured the same way.

### Delay calculation

$$
\tau = \frac{\Delta L}{v} = \frac{0.114\ \text{m}}{0.7 \times 3\times10^{8}\ \text{m/s}} = 0.55\ \text{ns}
$$

$$
\Delta\phi = 360^\circ \times f\tau = 360^\circ \times 1.1\times10^{9} \times 0.55\times10^{-9} = 216^\circ
$$

- 4.5 in = 0.114 m. Signal speed in the cable is taken as 0.7 times the speed of light.
- From 1.0 to 1.2 GHz the phase goes from 196° to 236°.
- The design drawing asks for 0.2 ns (3 to 4 cm), which gives 90° at 1.1 GHz.

### Notes

- A resistive splitter loses 6 dB per output, not 3 dB. The 6.7 dB measurement is correct. The earlier 1.5 dB reading on 5 Oct was a measurement error.
- 0.75 W is the maximum rating, not the power flowing. The note of 15 Sep (“750 → 188 → 50 mW”) used the rating as the signal power.
- Isolation between the outputs is about 6 dB. A reflection from one mixer port reaches the other mixer port 6 dB lower.
- Not tested: the mixer curve has more turning points than a 0.55 ns delay gives. One possible cause is reflections between the mixer ports through the splitter. A splitter with higher isolation, or attenuators on the mixer ports, would test this.
