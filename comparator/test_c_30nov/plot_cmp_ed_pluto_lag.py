"""Raw comparator output (OUT+ - OUT-, CGR at 40 MS/s) from the Pluto lag test, 30 Nov 2026.

    python3 plot_cmp_ed_pluto_lag.py data/cmp_ed_pluto_lag_20261130_200154.npz
"""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

npz = sys.argv[1]
rows = list(csv.DictReader(open(npz.replace(".npz", ".csv"))))
z = np.load(npz)
keys = sorted(z.files, key=lambda k: int(k.split("_")[-1]))
sel = {(float(r["on_us"]), float(r["off_us"])): z[k] for k, r in zip(keys, rows)
       if r["section"] == "lag" and r["window"] == "0"}
show = [(5.0, 5.0), (2.5, 2.0), (2.5, 1.0), (2.5, 0.5)]
t = np.arange(4096) * 25e-3
fig, ax = plt.subplots(len(show), 1, figsize=(11, 9), sharex=True)
for a, key in zip(ax, show):
    w = sel[key]
    a.plot(t, 1e3 * (w[0] - w[1]), lw=1, color="#2a6fdb")
    a.axhline(0, color="0.6", lw=0.8, ls=":")
    a.set_title(f"Pluto RF on {key[0]:g} µs / off {key[1]:g} µs (1.1 GHz, 0 dB, threshold +20 mV)", loc="left", fontsize=9.5)
    a.set_ylabel("OUT+ − OUT− (mV)")
    a.grid(alpha=0.3)
ax[-1].set_xlabel("time in the capture (µs), CGR-201 at 40 MS/s")
ax[-1].set_xlim(0, 40)
fig.suptitle("Pluto lag test: output stays HIGH ~0.45 µs past RF off (WB-SG1: ~1.05 µs); short spikes at every edge",
             x=0.01, ha="left", fontsize=11.5)
fig.tight_layout()
out = npz.replace(".npz", "_raw.png")
fig.savefig(out, dpi=120)
print("saved", out)
