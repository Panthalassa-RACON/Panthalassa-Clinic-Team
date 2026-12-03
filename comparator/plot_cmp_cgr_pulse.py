"""Plot example windows from a CGR pulse test (test_c_30nov/cmp_cgr_only.py pulse).

    python3 plot_cmp_cgr_pulse.py data/cmp_cgr_pulse_20261130_152422.npz data/cmp_cgr_pulse_20261130_152422.csv

IN+ - IN- per level: DMM at the start (-111 mV at code 2750) + 1.868 mV per code.
"""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

npz, csvf = sys.argv[1], sys.argv[2]
z = np.load(npz)
fs = float(z["fs"])
rows = list(csv.DictReader(open(csvf)))
# setting volts -> C2BJ0VL code -> IN+ - IN- (mV). Optional 3rd argument: board map JSON (direct J2-J4 DMM).
code_of = lambda v: round(2161.35 + v / 0.0018679)  # noqa: E731
if len(sys.argv) > 3:
    import json
    _b = json.load(open(sys.argv[3]))
    CAL = (_b["code0"], _b["diff_mv_at_code0"], _b["diff_mv_per_code"])
else:
    CAL = (2750, -111.0, 1.8679)  # DMM J1/J3 before the first sweeps
mv = lambda v: CAL[1] + (code_of(v) - CAL[0]) * CAL[2]  # noqa: E731
cases = sorted({int(r["case"]) for r in rows})
fig, axs = plt.subplots(len(cases), 3, figsize=(15, 2.0 * len(cases)), sharey=True)
for i, k in enumerate(cases):
    r0 = next(r for r in rows if int(r["case"]) == k)
    lo, hi = float(r0["idle_v"]), float(r0["top_v"])
    for j, key in enumerate((f"c{k}_static_top", f"c{k}_pulsing_1", f"c{k}_after_0")):
        a, b = z[key]
        t = np.arange(len(a)) / fs * 1e3
        ax = axs[i, j]
        ax.plot(t, 1e3 * (a - b), lw=0.7, color="C0")
        ax.axhline(0, color="0.6", lw=0.6)
        ax.set_ylim(-450, 450)
        ax.grid(alpha=0.3)
        if j == 0:
            ax.set_ylabel(f"idle {mv(lo):+.0f}\ntop {mv(hi):+.0f} mV", fontsize=9)
        if i == 0:
            ax.set_title(["held at top (static)", "pulsing (10 ms / 10 ms)", "back at idle, after"][j], fontsize=11)
    edges = [r["transitions"] for r in rows if int(r["case"]) == k and r["phase"] == "pulsing"]
    axs[i, 1].text(0.99, 0.05, f"edges per window: {', '.join(edges)}", transform=axs[i, 1].transAxes,
                   ha="right", fontsize=8)
for ax in axs[-1]:
    ax.set_xlabel("time (ms), CGR-201 at 156 kS/s")
fig.suptitle("CGR-only pulse test, 30 Nov 2026: OUT+ − OUT− (mV). IN+ − IN− levels approximate (DMM + code steps)", fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.975))
out = npz.replace(".npz", ".png")
fig.savefig(out, dpi=110)
print("saved", out)
