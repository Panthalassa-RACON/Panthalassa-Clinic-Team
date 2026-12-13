> Draft by Sofia's Claude, copied here on 12 Dec 2026 so Sorin's Claude can read it. Not a result; the part folders win.

# Text to add to the Prof's prompt (draft, 10 Dec 2026)

Not added to the raconPCB repository. Everything below the line is meant to be pasted into Prompt 1. Please correct it first.

---

### Frequency plan and phase detector: a trade-off to explore

Our bench phase detector, a resistive splitter, a delay cable and a mixer, works best over about 1.1 to 1.3 GHz. Through our op-amp and ADC we measured 1089–1291 MHz. That came from the cables and pads we had. It is not a requirement.

The drawing uses 1.0–1.2 GHz. You may pick another 200 MHz band, because the receive and transmit mixers share one LO: if the band moves, the LO moves with it and the reply still lands on the radar's frequency. Please simulate the delay line and the mixer for different delays and bands, and weigh these against each other:

- **Delay length.** A longer delay gives more millivolts per MHz but a narrower usable range. For the same shape of curve, a lower band needs a longer delay, not a shorter one.
- **Driving the VCO.** Our VCO (CVCO55BE-0800-1600) needs about 4.8–7.9 V for 1.0–1.2 GHz and 6.2–9.2 V for 1.09–1.29 GHz. The DAC on ECP5-2ADC-2DAC gives ±1 V into 50 Ω, so an op-amp is needed between them. A lower band needs less voltage, but not little enough to drive our VCO straight from 3.3 V. Include this op-amp's settling time, and consider other VCOs.
- **Bandwidth.** 200 MHz is already about 18 % of 1.1 GHz. At a lower band it is a larger fraction, so amplifiers, mixers and splitters are less flat and linear. A higher band is easier in this respect, but parts may cost more.
- **Filtering.** A lower band puts the LO and the image closer to the transmit band, so they are harder to filter out.
- **Reflections.** On the bench the mixer's ports reflected the signal back through the splitter and spoiled the curve until we added pads. Clean traces alone will not remove that.

Check that the envelope detector, comparator, keying switch and IF amplifiers also work in the band you choose. We measured the detector and the switch at 1.0–1.2 GHz only.

### Frequency path: ADC and DAC instead of analog sample-and-hold

Keep the comparator after the envelope detector: it is fast and cheap, and only has to say "a pulse is here".

For the frequency, we expect phase detector → ADC → FPGA lookup table → DAC → op-amp → VCO to be better than the analog sample-and-hold in the drawing. It can correct the curve, be calibrated on each board, and average several samples. We have a few hundred nanoseconds, not single nanoseconds. Please check the whole time budget against 0.7 µs, including the ADC's pipeline delay, the averaging, the op-amp and the VCO. Short pulses matter: radar pulses can be as short as 50 ns, which is only about 3 samples at 65 MS/s.

We have not yet read a single real radar pulse accurately. Our accuracy numbers come from steady tones.

### S-band and X-band on one board

Everything after the receive mixer can work at the same intermediate frequency for both bands, so only the front ends and LOs need to differ. Please compare:

- **Receive:** two full receive paths, one per ADC channel, or one shared path that switches to the band that heard a pulse. The shared path is cheaper, but it must switch and settle within the pulse.
- **Transmit:** one shared VCO with one keying switch per band, so that only the right band transmits. It can answer only one radar at a time. Please estimate how often two radars would overlap.

We have no S-band radar, but our ADALM-Pluto can generate test pulses at 2.9–3.1 GHz.

### Number of channels, cost and the first prototype

The number of antennas is open, perhaps 3 or 4 per band around the radome. Please find out what one extra antenna costs in each arrangement, part by part, before choosing. Our guess is that the X-band power amplifier and LNA cost the most, and the parts at the intermediate frequency cost little. So compare one power amplifier with a switch to several antennas against one amplifier per antenna.

For the first prototype we suggest **one X-band and one S-band channel**, not all antennas. JLCPCB assembles at least two boards per order and we expect several rounds, so every extra channel is paid for twice each time. Leave a clear way to add antennas later.

### Testing the board

We want to test each stage without disturbing it. Please use one layout that can be assembled two ways: a test version, where a small part sends the signal to a connector between stages, and a clean version, where it goes straight to the next stage and no unused trace is left attached. Supplies, control lines and op-amp outputs can have ordinary test points. Do not put test points on the comparator inputs, the delay line or the VCO tuning pin.
