# image_filter/: image reject filter (VHF-8400+)

Block: **image filter**, after the TX mixer.

- **Datasheet:** [VHF-8400+](../datasheets/VHF-8400+.pdf).
- **Who and when:** nothing has been measured yet (9 Dec 2026).
- **Raw data:** none yet.
- **PCB notes:** not written yet.

---

*Below: the website's text, copied word for word on 9 Dec 2026. Edit it in `site/tabs/content_more.py` (`FILTER`), not here; if the two ever differ, the website is the newer one.*

## Image filter

Mini-Circuits VHF-8400+ high-pass filter. Goes after the TX mixer. Passes 9.3–9.5 GHz and reduces the 7.1–7.3 GHz image.

### Specs

| Quantity | Min | Typical | Max | Unit |
|---|---|---|---|---|
| Passband | 9000 | — | 13000 | MHz |
| Loss, 9000–9500 MHz | — | — | 3 | dB |
| Loss, 9500–12500 MHz | — | — | 2.5 | dB |
| Frequency where loss is 3 dB | — | 8400 | — | MHz |
| Rejection, DC–5700 MHz | — | 30 | — | dB |
| Rejection, DC–6000 MHz | 20 | — | — | dB |
| Rejection, 6000–8400 MHz | not specified | not specified | not specified | dB |
| Return loss, 9000–13000 MHz | — | 14 | — | dB |
| RF input power, max at 25 °C | — | — | 7 W (+38.5 dBm, 18.7 V rms) |  |
| Sections | — | 5 | — |  |

[Datasheet](../datasheets/VHF-8400+.pdf). No supply needed. DC blocked at both ports.

### Expected behavior

- Wanted signal, 9.3–9.5 GHz: loses up to 3 dB. The drawing estimates 1.4 to 1.6 dB.
- Image, 7.1–7.3 GHz: the datasheet gives no number between 6.0 and 8.4 GHz. The drawing estimates 24 to 28 dB by reading the curve.
- LO leakage, 8.3 GHz: this is 100 MHz below the 3 dB point, so it is reduced by only about 3 to 5 dB.
- The TX mixer leaks LO to its RF port 35 dB down (25 dB minimum): +8 − 35 = −27 dBm. After the filter about −31 dBm of 8.3 GHz reaches the power amp.

$$
f_\text{image} = f_\text{LO} - f_\text{IF} = 8.3 - (1.0\ \text{to}\ 1.2) = 7.1\ \text{to}\ 7.3\ \text{GHz}
$$

> This filter does little to the 8.3 GHz LO. Whether that matters depends on the power amp and on emission limits. Test 3 measures it.

### Test plan

Needs a source that can be set from 5.5 to 10 GHz (the ADF5355 PLL can, if we can retune it) and the SM200B. Each test is one run with the filter and one without; the difference is the loss.

| # | Test | Wiring | You do | Computer does | Expected | Pass if |
|---|---|---|---|---|---|---|
| 1 | Passband loss | source → filter → SM200B | connect; then replace the filter with a through adaptor | step 9.0–10.0 GHz with and without the filter; subtract | 1.4 to 1.6 dB at 9.3–9.5 GHz | under 3 dB |
| 2 | Image rejection | same | nothing | step 7.0–7.4 GHz | 24 to 28 dB (drawing estimate) | recorded; 20 dB or more wanted |
| 3 | LO rejection | same | nothing | read 8.3 GHz | 3 to 5 dB | recorded |
| 4 | Stopband | same | nothing | step 5.5–6.0 GHz | 30 dB | 20 dB or more |
| 5 | Full curve | same | nothing | step 5.5–10 GHz in 50 MHz steps | 3 dB point at 8.4 GHz | recorded as a plot |
| 6 | After the TX mixer | Pluto 1.0–1.2 GHz → TX mixer IF; LO → mixer LO; mixer RF → filter → SM200B | connect; then remove the filter | read 9.3–9.5, 8.3 and 7.1–7.3 GHz with and without the filter | wanted signal down under 3 dB; image down 24 to 28 dB | recorded |

### Results

Not run yet.
