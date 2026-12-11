# Numbers from pcb_tradeoff_calcs.py

## 1. Phase detector delay

- 9.3-9.5 GHz (team notes): one mixer, best delay 1.369 ns (worst-case slope 0.65 of the centre slope, monotonic span 365 MHz); I/Q pair with 25 % spare span: 3.75 ns, 4.2x smaller worst-case error per mV
  - one mixer, 1.013 ns: worst case 1.068 MHz/mV, swing over the band 218 mV pk-pk
  - one mixer, 1.112 ns: worst case 1.021 MHz/mV, swing over the band 235 mV pk-pk
  - one mixer, 1.369 ns: worst case 0.974 MHz/mV, swing over the band 277 mV pk-pk
- 9.2-9.5 GHz (ITU-R M.824-4): one mixer, best delay 0.913 ns (worst-case slope 0.65 of the centre slope, monotonic span 548 MHz); I/Q pair with 25 % spare span: 2.50 ns, 4.2x smaller worst-case error per mV
  - one mixer, 1.013 ns: worst case 1.486 MHz/mV, swing over the band 299 mV pk-pk
  - one mixer, 1.112 ns: worst case 1.566 MHz/mV, swing over the band 317 mV pk-pk
  - one mixer, 0.913 ns: worst case 1.461 MHz/mV, swing over the band 277 mV pk-pk

- One mixer needs the steepest point at the band centre: 2π f_c τ + φ0 = (k + ½)π. With the bench φ0 = −2.97 rad:
  - f_c 1.10 GHz: τ = 0.202, 0.657, 1.112, 1.566, 2.021, 2.475, 2.930 ns
  - f_c 0.86 GHz: τ = 0.259, 0.840, 1.422, 2.003, 2.585 ns
  - f_c 1.23 GHz: τ = 0.588, 0.994, 1.401, 1.807, 2.214, 2.620 ns

## 2. Frequency error of one reply against radar level (Monte Carlo, complex envelope at the IF)

- System noise figure at the antenna port (cascade table above): pad 0 dB → 3.9 dB, pad 3 dB → 6.9 dB, pad 6 dB → 9.9 dB, pad 10 dB → 13.9 dB
- Noise floor in 200 MHz at the antenna port: pad 0 dB → -87.1 dBm, pad 3 dB → -84.1 dBm, pad 6 dB → -81.1 dBm, pad 10 dB → -77.1 dBm
  - 50 ns, one mixer, τ 1.37 ns: 95 % within ±3.5 MHz from -71.6 dBm at the antenna (SNR 12.5 dB in 200 MHz); floor 1.19 MHz at 40 dB
  - 50 ns, I/Q pair, τ 3.75 ns: 95 % within ±3.5 MHz from -74.1 dBm at the antenna (SNR 10.0 dB in 200 MHz); floor 0.37 MHz at 40 dB
  - 200 ns, one mixer, τ 1.37 ns: 95 % within ±1.5 MHz from -69.1 dBm at the antenna (SNR 15.0 dB in 200 MHz); floor 0.35 MHz at 40 dB
  - 200 ns, I/Q pair, τ 3.75 ns: 95 % within ±1.5 MHz from -76.6 dBm at the antenna (SNR 7.5 dB in 200 MHz); floor 0.11 MHz at 40 dB
  - 680 ns, one mixer, τ 1.37 ns: 95 % within ±1.5 MHz from -69.1 dBm at the antenna (SNR 15.0 dB in 200 MHz); floor 0.18 MHz at 40 dB
  - 680 ns, I/Q pair, τ 3.75 ns: 95 % within ±1.5 MHz from -76.6 dBm at the antenna (SNR 7.5 dB in 200 MHz); floor 0.06 MHz at 40 dB

## 3. Frequency plan for each IF choice (low-side LO, LO = 9.3 GHz − IF low edge, 200 MHz band)

| IF band | LO (GHz) | LO below band (MHz) | image top below band (MHz) | 3-pole filter at the LO | poles for 50 dB image + 40 dB LO | loss FR4 (Qu 60) / Rogers (200) / cavity (1000) |
|---|---|---|---|---|---|---|
| 1.0–1.2 GHz (decided 9 Dec) | 8.30 | 1000 | 2000 | 60 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 1.13–1.33 GHz (bench, LO 8170) | 8.17 | 1130 | 2260 | 63 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 0.76–0.96 GHz (VCO at low Vt) | 8.54 | 760 | 1520 | 53 dB | 3 | 10.9 / 3.3 / 0.7 dB |
| 0.4–0.6 GHz (IC limiters) | 8.90 | 400 | 800 | 38 dB | 4 | 17.0 / 5.1 / 1.0 dB |
| 2.0–2.2 GHz (high IF) | 7.30 | 2000 | 4000 | 79 dB | 2 | 9.1 / 2.7 / 0.5 dB |

## 4. VCO CVCO55BE-0800-1600: tuning voltage for each IF band (our unit)

- IF 1.0–1.2 GHz (decided 9 Dec): Vt 4.91–7.89 V (2.97 V, mean 67 MHz/V; local slope 64–70 MHz/V); ±0.25 MHz needs ±3.7 mV at Vt
- IF 1.13–1.33 GHz (bench, LO 8170): Vt 6.90–9.75 V (2.85 V, mean 70 MHz/V; local slope 66–70 MHz/V); ±0.25 MHz needs ±3.6 mV at Vt
- IF 0.76–0.96 GHz (VCO at low Vt): Vt 0.66–4.38 V (3.73 V, mean 54 MHz/V; local slope 48–62 MHz/V); ±0.25 MHz needs ±4.7 mV at Vt

- Vt drive: time to settle a full-band step to ±0.25 MHz, one-pole loop + slew (calculated):
  - 5 V rail-to-rail amp, 100 MHz loop, 150 V/µs, IF 1.0–1.2 GHz: step 2.97 V → 30 ns
  - 5 V rail-to-rail amp, 100 MHz loop, 150 V/µs, IF 1.13–1.33 GHz: step 2.85 V → 30 ns
  - 5 V rail-to-rail amp, 100 MHz loop, 150 V/µs, IF 0.76–0.96 GHz: step 3.73 V → 35 ns
  - 12 V amp, 60 MHz loop, 300 V/µs, IF 1.0–1.2 GHz: step 2.97 V → 28 ns
  - 12 V amp, 60 MHz loop, 300 V/µs, IF 1.13–1.33 GHz: step 2.85 V → 27 ns
  - 12 V amp, 60 MHz loop, 300 V/µs, IF 0.76–0.96 GHz: step 3.73 V → 30 ns
  - current-feedback amp, 200 MHz loop, 2000 V/µs, IF 1.0–1.2 GHz: step 2.97 V → 7 ns
  - current-feedback amp, 200 MHz loop, 2000 V/µs, IF 1.13–1.33 GHz: step 2.85 V → 7 ns
  - current-feedback amp, 200 MHz loop, 2000 V/µs, IF 0.76–0.96 GHz: step 3.73 V → 7 ns

## 5. Time from the end of the radar pulse to the reply on frequency

- Bench (Icepi Zero, AD9280 / AD9708): detect + PD video 75 [C] + ADC + DAC loopback 226 [M] + table 30 [C] + Vt drive 125 [C] + VCO 26 [M] + switch 4 [D] = **486 ns**
- PCB, one mixer (AD9238 / AD9767): detect + PD video 20 [C] + ADC pipeline 7 clk @ 65 MHz 114 [D] + table 32 [C] + DAC 2 clk + settle 51 [D] + Vt drive 45 [C] + VCO 26 [M] + switch 6 [D] = **294 ns**
- PCB, I/Q pair + 2-D table: detect + PD video 20 [C] + ADC pipeline 7 clk @ 65 MHz 114 [D] + table 40 [C] + DAC 2 clk + settle 51 [D] + Vt drive 45 [C] + VCO 26 [M] + switch 6 [D] = **302 ns**

## 6. What τ sets downstream (one mixer at its best τ vs I/Q pair; 12-bit ±1 V ADC, 14-bit ±1 V DAC)

- one mixer 1.369 ns: PD swing 277 mV pk-pk → stage gain 6.5 to fill 90 % of ±1 V → 21 ADC codes/MHz at the centre (48 kHz/code)
- I/Q pair 3.75 ns, per channel: PD swing 366 mV pk-pk → stage gain 4.9 to fill 90 % of ±1 V → 43 ADC codes/MHz at the centre (23 kHz/code)
- bench 1.013 ns: PD swing 218 mV pk-pk → stage gain 8.3 to fill 90 % of ±1 V → 20 ADC codes/MHz at the centre (51 kHz/code)
- VCO for IF 1.0–1.2 GHz: DAC ±1 V → Vt 4.4–8.4 V (±0.5 V for unit spread): gain 1.99, offset 6.40 V; 14 bits → 0.24 mV = 16 kHz per code
- VCO for IF 1.13–1.33 GHz: DAC ±1 V → Vt 6.4–10.2 V (±0.5 V for unit spread): gain 1.93, offset 8.32 V; 14 bits → 0.24 mV = 16 kHz per code
- VCO for IF 0.76–0.96 GHz: DAC ±1 V → Vt 0.2–4.9 V (±0.5 V for unit spread): gain 2.36, offset 2.52 V; 14 bits → 0.29 mV = 15 kHz per code

## 7. Delay-line drift and RF filter loss

- A fractional change δ of the delay difference moves every reading by f_IF × δ, whatever τ is (phase 2πfτ(1+δ) reads as f(1+δ)).
  - Rogers RO4350B-class stripline, ≈+50 ppm/°C Dk [D, check] → ≈+40 ppm/°C delay with expansion [C]: over a 50 °C swing, at 1.1 GHz 2.2 MHz, at 0.86 GHz 1.7 MHz
  - FR4-class, a few hundred ppm/°C Dk [U] → ≈+150 ppm/°C delay [U]: over a 50 °C swing, at 1.1 GHz 8.2 MHz, at 0.86 GHz 6.5 MHz
  - coax with PTFE, of order −50…−100 ppm/°C [U]: over a 50 °C swing, at 1.1 GHz 4.1 MHz, at 0.86 GHz 3.2 MHz
- RF band-pass losing 0.7 dB: system NF 6.6 dB after the LNA, 7.2 dB before it (3 dB pad)
- RF band-pass losing 3.3 dB: system NF 6.9 dB after the LNA, 9.8 dB before it (3 dB pad)
- RF band-pass losing 10.9 dB: system NF 9.4 dB after the LNA, 17.4 dB before it (3 dB pad)
