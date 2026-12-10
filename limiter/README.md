# limiter/: power limiter (Marki EVAL-HLM-20P)

Block: **power limiter**, between the RX antenna and the LNA.

- **Datasheets:** [HLM-20PSM](../datasheets/HLM-20PSM.pdf) (chip), [EVAL-HLM-20P](../datasheets/EVAL-HLM-20P.pdf) (board).
- **Who and when:** Sorin (with Claude): over the air with the Furuno radar 25 and 26 Oct 2026, VNA 31 Oct 2026.
- **Data and plots, not moved:** VNA in `radar_test/vna/limiter_*` (numbers in `limiter_S_params.csv`); radar tests 8, 12 to 14, 26a and 27 in `radar_test/test_log.md`.
- **Raw data:** the recordings stay with the radar tests, in `radar_test/`.
- **PCB notes:** not written yet.

---

*Below: the website's text, copied word for word on 9 Dec 2026. Edit it in `site/tabs/content_parts.py` (`LIMITER`), not here; if the two ever differ, the website is the newer one.*

## Limiter

Marki Microwave EVAL-HLM-20P: the HLM-20PSM limiter chip on an SMA evaluation board. Between the RX antenna and the LNA. Keeps strong radar pulses from damaging the LNA.

### Specs

| Quantity | Min | Typical | Max | Unit |
|---|---|---|---|---|
| Frequency range | DC | — | 20 | GHz |
| Insertion loss, DC–20 GHz | — | 0.5 | 1.5 | dB |
| Insertion loss at 10 GHz (features list) | — | 0.7 | — | dB |
| Return loss | — | 15 | — | dB |
| Input power at 1 dB compression | — | +15 | — | dBm |
| Flat leakage (output while clamping), at 1 GHz | — | +17 | — | dBm |
| Flat leakage, at 20 GHz | — | +13 | — | dBm |
| Flat leakage at 9.4 GHz (straight line between the two) | — | ≈ +15 | — | dBm |
| Spike leakage (energy let through at a pulse’s leading edge) | — | 0.1 | — | erg |
| Recovery time after a pulse | — | 8 | — | ns |
| RF power, average, absolute max | — | — | 5 (+37.0 dBm) | W |
| RF power, peak (pulsed), absolute max | — | — | 50 (+47.0 dBm) | W |

Source: [HLM-20PSM datasheet, Rev A](https://markimicrowave.com/products/surface-mount/limiters/hlm-20psm/datasheet/) (electrical specifications, page 4; absolute maximum ratings, page 3) and the [EVAL-HLM-20P page](https://markimicrowave.com/products/evaluation-board/limiters/eval-hlm-20p/). No local PDF: Marki’s site refuses scripted downloads, so open the link in a browser.

> The board is marked with an input and an output side. The input side goes toward the antenna. Passive: no power supply.

### Expected behavior

- Below about +10 dBm in, it is a short piece of line: about 0.5–0.7 dB loss at 9.4 GHz.
- Around +15 dBm in, its diodes start to conduct and the output stops following the input (1 dB compression at +15 dBm in).
- Well above that, the output stays near the flat leakage, about +15 dBm at 9.4 GHz (+13 to +17 dBm across its band), whatever the input, up to 5 W average and 50 W peak.
- For each pulse the leading edge gets through before the diodes turn on (spike leakage, 0.1 erg). After the pulse it recovers in about 8 ns.
- What this means for the LNA (ZX60-5123LN+, absolute max input +15 dBm): the limiter alone does not keep the LNA safe. Put at least 10 dB of pad between them for testing.

$$
P_\text{out} \approx P_\text{in} - 0.5\ \text{dB} \quad (P_\text{in} \ll +15\ \text{dBm}) \qquad P_\text{out} \approx +15\ \text{dBm} \quad (P_\text{in} \gg +15\ \text{dBm at 9.4 GHz})
$$

### Test plan

Every step starts with a leak check: the same wiring with a 50 Ω load in place of the antenna. A reading only counts if it is at least 20 dB above that.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Leak floor | 50 Ω load → limiter → pads → SM200B, radar at the test distance | transmit | read the Max Hold peak | below −45 dBm | 20 dB under the readings in 2–4 |
| 2 | Loss at low level | Vivaldi → pads → SM200B, then Vivaldi → limiter → pads, radar at 11.3 m | swap the limiter in and out without moving the cable | difference of the two peaks | 0.5–0.7 dB | under 1.5 dB |
| 3 | Clamp curve | same as 2, radar at 11.3, 8, 6, 4, 3 m (or more pads in front of the limiter at one distance) | move the radar or change the front pads | limiter output (reading + pads) vs input (reading without the limiter) | follows the input to about +10 dBm, then flattens near +15 dBm | never above +17 dBm out |
| 4 | Leading edge | as 3 at the closest distance | transmit | I/Q capture at 50 MS/s or faster; look at the first 50 ns of each pulse | a short overshoot | overshoot under the LNA’s +15 dBm |

> Keep 29 dB of pads after the limiter whenever the SM200B is on it: the limiter can pass up to +17 dBm, and the SM200B’s limit is +20 dBm.

### Results

| Test (Radar tab number) | Setup | Result | Expected | Trust | Date |
|---|---|---|---|---|---|
| Direction | board markings | input side faces the antenna | — | yes | 25 Oct |
| Radar 8: low level | Vivaldi → limiter → 29 dB, 11.3 m, foam off | −20 dBm (Sorin) / −22.9 dBm (Spike) at the SM200B → +9 / +6.1 dBm out of the limiter | passes, under 1.5 dB loss | fair: about 10 dB above the leak | 25 Oct |
| Radar 12 vs 11: loss | same, with and without the limiter, 11.3 m | −30.2 vs −29.4 dBm: 0.8 dB | 0.5–0.7 dB | **no**: both at the leak floor (−31.2 dBm) | 25 Oct |
| Radar 13: strong signal | same, radar at 3.96 m (13 ft) | −12.9 dBm at the SM200B → **+16.1 dBm out of the limiter**; no leading-edge spike at 20 ns resolution | +13 to +17 dBm when clamping | partly: the input was not measured, and the leak (−21 to −23 dBm) is only 8–10 dB below | 25 Oct |
| Radar 14: strong signal, Spike | same as 13 | −15.27 dBm (Sorin’s Spike screenshot; reference level −20 dBm, may be compressed) → +13.7 dBm out | as 13 | low | 25 Oct |
| Radar 26a: pickup | 50 Ω load → limiter → 10 dB → LNA (off) → 29 dB, 11.5 m | −31 dBm, same as the load alone | — | yes | 26 Oct |
| Radar 27: in the chain | Vivaldi → limiter → 20 dB → LNA → 19 dB, 11.5 m | chain consistent with 0.8 dB limiter loss and 22–23 dB LNA gain | — | fair | 26 Oct |

#### VNA small-signal sweep (8720ES, 31 Oct): EVAL-HLM-20P board, use these

Delta markers off, cal not interpolated (C2 on screen). Includes the evaluation board’s connectors and traces.

| Marker | Frequency | S21 (loss) | S12 | S11 (in match) | S22 (out match) |
|---|---|---|---|---|---|
| 1 | 50 MHz | −0.099 dB | −0.067 dB | −36.16 dB | −39.13 dB |
| 4 | 8.008 GHz | −1.617 dB | −1.166 dB | −12.29 dB | −15.04 dB |
| 2 | 9.400 GHz (radar band) | **−1.759 dB** | **−1.670 dB** | −14.40 dB | −13.14 dB |
| 3 | 10.000 GHz | −1.697 dB | −1.943 dB | −13.40 dB | −11.36 dB |
| 5 | 20.046 GHz | −2.237 dB | −2.216 dB | −18.05 dB | −23.64 dB |

- **Loss at 9.4 GHz is about 1.7 dB**, against the datasheet’s 0.5 dB typical, 0.7 dB at 10 GHz and 1.5 dB max. The datasheet figures are for the limiter; how much of the extra is the evaluation board was not measured. This replaces the over-the-air 0.8 dB, which was already marked untrustworthy.
- Match at 9.4 GHz is 13–14 dB return loss (datasheet 15 dB typical).
- S21 and S12 agree within 0.09 dB at 9.4 GHz, but differ by up to 0.45 dB at 8 GHz. The S11 trace is noticeably noisier than S22, so the port 1 connection is worth checking.
- This is a low-level measurement. It says nothing about clamping.

![8720ES: limiter S21, absolute markers](../site/images/vna_limiter_abs_S21.png)

![8720ES: limiter S12, absolute markers](../site/images/vna_limiter_abs_S12.png)

![8720ES: limiter S11, absolute markers](../site/images/vna_limiter_abs_S11.png)

![8720ES: limiter S22, absolute markers](../site/images/vna_limiter_abs_S22.png)

#### Earlier VNA sweep: relative readings, superseded

Screens were in delta-marker mode with an interpolated cal (C2Δ, 1601 points), so these are dB relative to a fixed marker whose value is not on screen. Do not read them as loss. Differences within a column are valid: S21 falls 1.7 dB from 50 MHz to 9.4 GHz. S21 and S12 differ by 0.6–1.1 dB at every marker, more than a reciprocal part should; the 10 dB pad, taken on the same setup, shows the same offset, so suspect the setup. This low-level sweep says nothing about clamping.

| Marker | Frequency | S21 rel. | S12 rel. | S11 rel. | S22 rel. |
|---|---|---|---|---|---|
| 1 | 50 MHz | +14.025 | +13.259 | −22.463 | −26.329 |
| 4 | 8.008 GHz | +12.646 | +11.839 | +0.181 | −0.705 |
| 2 | 9.400 GHz | +12.329 | +11.742 | −1.191 | +4.604 |
| 3 | 10.000 GHz | +12.428 | +11.709 | +1.582 | −1.274 |
| 5 | 20.048 GHz | +11.860 | +10.800 | −3.543 | −0.131 |

![8720ES: limiter S21, delta markers](../site/images/vna_limiter_delta_S21.png)

![8720ES: limiter S12, delta markers](../site/images/vna_limiter_delta_S12.png)

![8720ES: limiter S11, delta markers](../site/images/vna_limiter_delta_S11.png)

![8720ES: limiter S22, delta markers](../site/images/vna_limiter_delta_S22.png)

Not yet shown: that it clamps. That needs test 3 with a leak floor at least 20 dB below the readings. Every reading is on the Radar tab, section “Power readings by test”.
