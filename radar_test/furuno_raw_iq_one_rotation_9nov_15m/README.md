# One full turn of the Furuno radar: raw I/Q, every sample, radar only (9 Nov 2026)

One complete rotation of the Furuno 1722C/NT antenna, received over the air. This is the SM200B's I/Q exactly as it was
recorded: nothing filtered, decimated or rescaled, and the noise between pulses kept. Use it to test, measure and
simulate the receive chain.

![Whole turn, main-beam pass, strongest pulse, wiring](furuno_one_rotation_power_mainbeam_pulse.png)

## Setup

```
Furuno 1722C/NT, long pulse (24 nm range)  ~~ 15 m of air ~~  Vivaldi R120 -> SMA cable (about -1 dB) -> Marki limiter (-0.8 dB)
  -> 20 dB pad -> ZX60-5123LN+ LNA at 6 V (about +23 dB) -> 29 dB of pads -> Signal Hound SM200B (I/Q, 50 MS/s)
```

- Net gain from the antenna port to the SM200B is -27.8 dB. **dBm at the antenna port = dBm at the SM200B + 27.8.**
- The SeaBeacon 2 racon was on, 18 m away. It did not reply at this spot (test 53 in `radar_test/test_log.md`). Checked in this turn: the 5-80 us after each of the 27 strongest pulses peaks at -62.8 dBm, which is just the peak of noise over that length.
- Recording `20261109_211913`, 9 Nov 2026, starting 21:19:30 Pacific. This turn is samples 383,401,896 to 517,650,530 (7.668 to 10.353 s into the recording). The first sample is at 21:19:37.867 Pacific (05:19:37.867 UTC, 10 Nov). No samples were lost in this stretch: the recording's first loss comes at 19.81 s.

## Files

| File | What |
|---|---|
| `iq_part00.c64` ... `iq_part11.c64` | The turn in 12 consecutive pieces (GitHub refuses files over 100 MB). Join them in order. |
| `meta.json` | Sample rate, centre frequency, the chain, where the turn sits in the recording, and SHA-256 checksums of each part and of the whole |
| `furuno_one_rotation_power_mainbeam_pulse.png` | Whole turn, main-beam pass and strongest pulse, with the wiring |
| `../furuno_rotation.py` | `load(folder)` returns the joined samples and checks the SHA-256; run it to redraw the plot |
| `../furuno_rotation_export.py` | How the turn was cut from the full recording |

## Format

- Each `.c64` file holds little-endian complex64 samples: float32 I, then float32 Q, repeated. This is the same layout as GNU Radio's complex file sink.
- 50,000,000 samples/s, centre 9408.5 MHz, 41.5 MHz bandwidth, SM200B reference level -10 dBm.
- **I^2 + Q^2 = power in mW at the SM200B input.** dBm = 10 log10(I^2 + Q^2).
- The radar carrier in this turn is 9405.21 MHz, so it sits at -3.29 MHz in this baseband. That is the median phase step across the flat top of the 13 pulses within 3 dB of the strongest, with a 16 kHz standard deviation. On 25 Oct the same radar measured 9402.6 MHz.
- 134,248,634 samples = 2.68497 s = one turn. That is 22.35 rpm, from the autocorrelation of the 1 ms peak power over the first 19.8 s. The 25 Oct measurement gave 2.5885 s, so the rotation speed was not the same on the two days.
- The main beam is centred in the file: sample 67,124,317 (1.3425 s), -27.2 dBm at the SM200B (+0.6 dBm at the antenna port).
- Noise floor: median -73.5 dBm per sample. The SM200B delivers its samples on fine steps, and at this reference level the noise covers only a few of them. So 0.31 % of the samples are exactly 0 (I and Q both), in runs of 1-3 samples. These are real noise samples rounded to zero, not dropouts. The lowest non-zero level is -92.1 dBm.

## Loading

Python (from `radar_test/`):

```python
from furuno_rotation import load
x, meta = load("furuno_raw_iq_one_rotation_9nov_15m")   # complex64, 134,248,634 samples; raises if a part is missing or changed
p_dbm = 10 * np.log10(np.abs(x) ** 2)                    # instantaneous power at the SM200B
```

MATLAB:

```matlab
x = [];
for k = 0:11
    f = fopen(sprintf('iq_part%02d.c64', k), 'r', 'ieee-le'); v = fread(f, Inf, 'float32=>single'); fclose(f);
    x = [x; complex(v(1:2:end), v(2:2:end))];
end
fs = 50e6;   % abs(x).^2 is mW at the SM200B input
```

GNU Radio: join the parts first (`copy /b iq_part00.c64+iq_part01.c64+...+iq_part11.c64 turn.c64` on Windows, `cat iq_part*.c64 > turn.c64` elsewhere), then use a File Source of type complex at 50 MS/s.

## Not in git

The full recording (`20261109_211913/iq.c64`, 8.2 GB, about 20 s) and the other 9 Nov recordings are in `clinic\racon_raw_9nov` on Sorin's computer (the duplicate `C:\racon_raw` was deleted on 11 Dec 2026 after a SHA256 check of all 24 files on 10 Dec) and on the 4 TB backup drive.
