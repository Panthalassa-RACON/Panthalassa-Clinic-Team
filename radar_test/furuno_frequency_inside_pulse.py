"""How steady is the Furuno's frequency inside one pulse, from pulse to pulse, and over an evening? And how close does the SeaBeacon 2 answer?

Inside the pulse: the 2671 radar pulses of racon/data/seg_horn_racon_250M_20261109_222441 (SM200B I/Q, 250 MS/s, 160 MHz wide, 9 Nov 2026), each against its
own mean over the flat top. Those files are not in git; without them the plot is redrawn from furuno_frequency_inside_pulse_9nov.csv.
Over the evening and the racon: racon/data/stats_*.csv (racon_stats.py). Writes the CSV, plots/furuno_frequency_inside_pulse_9nov.png and prints every number quoted elsewhere."""
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
D, CSV = HERE / "racon" / "data", HERE / "furuno_frequency_inside_pulse_9nov.csv"
FS, FC, PRE, POST = 250e6, 9404e6, 50, 220                                   # samples before and after the half-power point of the rising edge
freq = lambda step: np.angle(step) / 2 / np.pi * FS / 1e6                     # MHz from the phase step between neighbouring samples


def one(z):
    p = np.abs(z) ** 2; s = p[600:1100]; k = 600 + int(np.argmax(s >= s.max() / 2)); e = k + 20 + int(np.argmax(p[k + 20:k + 400] < s.max() / 4))
    step = z[1:] * np.conj(z[:-1]); top = slice(k + 35, e - 30); f0 = freq(step[top].sum())
    return (f0 + FC / 1e6, freq(np.convolve(step, np.ones(5), "same"))[k - PRE:k + POST] - f0, p[k - PRE:k + POST] / np.median(p[top])) if 110 < e - k < 300 else None


raw = sorted(glob.glob(str(D / "seg_horn_racon_250M_20261109_222441" / "*.npz")))
if raw:
    f0, df, p = map(np.array, zip(*filter(None, (one(z) for g in raw for z in np.load(g)["snippets"]))))
    t = np.arange(-PRE, POST) / FS * 1e9
    pd.DataFrame(dict(zip(["f_minus_mean_p5_mhz", "f_minus_mean_median_mhz", "f_minus_mean_p95_mhz"], np.percentile(df, [5, 50, 95], axis=0)), t_ns=t,
                      power_median_db=10 * np.log10(np.median(p, 0)))).round(3).set_index("t_ns").to_csv(CSV)
    band = lambda a, b: np.percentile(df[:, (t >= a) & (t < b)], [5, 50, 95]).round(2)
    print(len(f0), "pulses; mean frequency 5/50/95 %", np.percentile(f0, [5, 50, 95]).round(2), "sd", f0.std().round(3))
    print("inside the pulse, 5/50/95 %:", {f"{a}-{b} ns": band(a, b) for a, b in ((0, 40), (40, 80), (80, 100), (100, 560), (560, 640), (640, 700))})
for f in sorted(D.glob("stats_*_radar.csv")):
    r = pd.read_csv(f); r = r[r.p_dbm > r.p_dbm.quantile(.7)]; print(f"{f.stem:34s} {len(r):5d} strongest pulses, median {r.f_mhz.median():.2f} MHz, sd {r.f_mhz.std():.3f}")
o = pd.concat(pd.read_csv(f) for f in D.glob("stats_*_replies.csv")).dash_off_mhz.dropna()
print(f"SeaBeacon 2 dash minus radar: n {len(o)}, median {o.median():.2f}, sd {o.std():.2f}, 5-95 % {o.quantile(.05):.2f} to {o.quantile(.95):.2f}; within " +
      ", ".join(f"±{x} MHz {100 * (o.abs() <= x).mean():.0f} %" for x in (1, 1.5, 2, 3.5, 5, 7)) + f"; spread around its own median: half within ±{(o - o.median()).abs().median():.2f}, 90 % within ±{(o - o.median()).abs().quantile(.9):.2f}")

c = pd.read_csv(CSV); c = c[c.power_median_db > -13]                          # outside the pulse there is no carrier to measure
fig, (a, b) = plt.subplots(2, 1, sharex=True, figsize=(8, 6), height_ratios=[1, 2], layout="constrained")
a.plot(c.t_ns, c.power_median_db, color="#2a78d6", lw=2); a.set(ylabel="Power (dB from the top)", ylim=(-14, 2), title="Furuno 1722C long pulse: frequency inside the pulse")
b.axhspan(-1.5, 1.5, color="#e8e8e4", lw=0, label="±1.5 MHz (ITU-R M.824-4)")
b.fill_between(c.t_ns, c.f_minus_mean_p5_mhz, c.f_minus_mean_p95_mhz, color="#2a78d6", alpha=.3, lw=0, label="5–95 % of 2671 pulses")
b.plot(c.t_ns, c.f_minus_mean_median_mhz, color="#2a78d6", lw=2, label="Median")
b.set(xlabel="Time from the rising edge (ns)", ylabel="Frequency minus the\npulse's own mean (MHz)", ylim=(-12, 6)); b.legend(frameon=False, loc="lower center")
for x in (a, b): x.grid(alpha=.25); x.spines[["top", "right"]].set_visible(False)
fig.supxlabel("Furuno at 12.2 m → horn → limiter → 20 dB → ZX60-5123LN+ → 29 dB → SM200B, I/Q at 250 MS/s, 9 Nov 2026", fontsize=8, color="#555")
fig.savefig(HERE / "plots" / "furuno_frequency_inside_pulse_9nov.png", dpi=200)
