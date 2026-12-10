# mixers/: RX and TX mixers (ZX05-14LH-S+)

Blocks: **RX mixer** and **TX mixer**, the same part. The phase detector is also a mixer (ZX05-30W-S+), but it is a separate block: see
`phase_detector_calibration/` (Sorin).

- **Datasheet:** [ZX05-14LH-S+](../datasheets/ZX05-14LH-S+.pdf).
- **Who and when:** Sorin (with Claude), 31 Oct 2026, as part of the receive chain.
- **Data and plots, not moved:** radar tests 35 to 39 in `radar_test/test_log.md`.
- **Raw data:** the recordings stay with the radar tests, in `radar_test/`.
- **PCB notes:** not written yet.

---

*Below: the website's text, copied word for word on 9 Dec 2026. Edit it in `site/tabs/content_parts.py` (`RXMIXER`), not here; if the two ever differ, the website is the newer one.*

## RX mixer

Mini-Circuits ZX05-14LH-S+. Converts 9.3–9.5 GHz to 1.0–1.2 GHz with an 8.3 GHz LO. The TX mixer is the same part.

### Specs

| Quantity | Min | Typical | Max | Unit |
|---|---|---|---|---|
| LO and RF frequency | 3700 | — | 10000 | MHz |
| IF frequency | DC | — | 4000 | MHz |
| LO power | — | +10 (10 mW, 0.71 V rms) | — | dBm |
| Conversion loss, 6200–10000 MHz | — | 6.7 | 9.5 | dB |
| Conversion loss at RF 9.0 GHz (typical data) | — | 6.88 | — | dB |
| Conversion loss at RF 9.4 GHz (typical data) | — | 7.72 | — | dB |
| LO–RF isolation, 6200–10000 MHz | 25 | 35 | — | dB |
| LO–IF isolation, 6200–10000 MHz | 9 | 17 | — | dB |
| RF input at 1 dB compression | — | +5 | — | dBm |
| IP3 | — | 14 | — | dBm |
| RF port VSWR at 9.4 GHz (typical data) | — | 4.01 | — | :1 |
| LO port VSWR at 8.2 GHz (typical data) | — | 2.18 | — | :1 |
| RF power, absolute max | — | — | 50 mW (+17 dBm, 1.58 V rms) |  |

[Datasheet](../datasheets/ZX05-14LH-S+.pdf). Ports: LO = 2, RF = 3, IF = 1. The datasheet conversion loss is measured at a 30 MHz IF. Ours is 1.0–1.2 GHz, so expect some difference.

### Expected behavior

- IF frequency = RF − 8.3 GHz. 9.3 GHz gives 1.0 GHz. 9.5 GHz gives 1.2 GHz.
- Output is about 7 to 8 dB below the RF input.
- Weak radar: −28 dBm in gives about −36 dBm out.
- Strong radar: +12 dBm in. This is above the +5 dBm compression point, so the output will be less than +4 dBm and distorted. It is below the +17 dBm damage limit.
- LO leaks to the IF port 17 dB down: +10 − 17 = −7 dBm at 8.3 GHz. For a weak radar this is 29 dB stronger than the wanted signal.
- LO leaks to the RF port 35 dB down: −25 dBm at 8.3 GHz going back toward the LNA.
- A signal at 7.1–7.3 GHz gives the same IF as 9.3–9.5 GHz. The drawing has no filter before this mixer.

$$
f_\text{IF} = f_\text{RF} - f_\text{LO} \qquad P_\text{IF} = P_\text{RF} - L_c \qquad f_\text{image} = 2 f_\text{LO} - f_\text{RF}
$$

### Test plan

Needs the 8.3 GHz LO at +10 dBm (measure it first), a 9.3–9.5 GHz source, and the SM200B.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | LO level | LO chain → SM200B | set the PLL to 8.3 GHz | read frequency and power | +10 dBm at 8.300 GHz | +7 to +13 dBm |
| 2 | Conversion loss vs frequency | source at −20 dBm → RF port 3; LO → port 2; IF port 1 → SM200B | connect | step RF 9.3–9.5 GHz; read the IF at 1.0–1.2 GHz; subtract from the RF level | 7 to 8 dB | under 9.5 dB |
| 3 | Conversion loss vs LO power | same, attenuators in the LO line | swap LO attenuators: +4, +7, +10, +13 dBm | repeat test 2 at 9.4 GHz | lowest loss near +10 dBm | loss changes less than 1 dB from +7 to +13 |
| 4 | Compression | same as 2 | swap RF attenuators: −20 to +5 dBm | read IF at each step | 1 dB compression at +5 dBm RF | +3 dBm or more |
| 5 | LO leakage | same as 2 | nothing | read 8.3 GHz at the IF port; move the SM200B to the RF port and read again | −7 dBm at IF; −25 dBm at RF | IF under +1 dBm; RF under −15 dBm |
| 6 | Image | same as 2, source at 7.1–7.3 GHz | retune the source | read the IF | same level as test 2 | recorded; decides if an RX filter is needed |

> RF input limit is +17 dBm. Stay at +5 dBm or below.

### Results

None of the tests above has been run as a test of this mixer on its own. It has been used to mix the radar down, Radar tab tests 35 to 39: IF about −36 to −38 dBm near 1.105 GHz, apparent conversion loss about 30 dB with about −6 dBm of LO, against 7.72 dB in the datasheet at +10 dBm LO. With the PLL off there was no 1.1 GHz signal (test 36c).
