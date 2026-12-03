"""Sent vs received for one 200 kHz pulsed capture from the 30 Nov Test C rerun.

    python3 plot_cmp_ed_lag.py [key] [rate_hz]     # default R_rate_29, 200000 (1.1 GHz, timebase 0)

Writes data/cmp_ed_lag_<key>_20261130.png.

Received = CGR samples of OUT+ - OUT- (40 MS/s, 25 ns per sample).
Sent = NOT measured. The generator's ON/OFF modulation (50 % duty at the CH1 rate) is drawn as an ideal
square wave whose rising edges are placed on the received rising edges, i.e. it assumes the rising
edge arrives with no delay. Any real rise delay would shift the sent trace left and make the lag longer.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")  # comparator/data
key = sys.argv[1] if len(sys.argv) > 1 else "R_rate_29"
rate = float(sys.argv[2]) if len(sys.argv) > 2 else 200e3
DT = 25e-9  # timebase 0

w = np.load(os.path.join(D, "cmp_ed_rerun_20261130_191155.npz"))[key]
d = 1e3 * (w[0] - w[1])  # mV
t = np.arange(d.size) * DT * 1e6  # us
hi = d > 0
rise = t[np.where(~hi[:-1] & hi[1:])[0] + 1]
fall = t[np.where(hi[:-1] & ~hi[1:])[0] + 1]
T = 1e6 / rate
on = T / 2

# window: from 1 us before the 2nd rising edge, three periods long
t0 = rise[1] - 1.0
t1 = t0 + 3 * T
m = (t >= t0) & (t <= t1)

sent = np.zeros_like(t)
starts = np.concatenate([[rise[0] - T], rise])  # sent ON starts (one extra period before the first edge)
for r in starts:
    sent[(t >= r) & (t < r + on)] = 1

falls_in = [f for f in fall if t0 < f < t1]
lag = [f - (max(r for r in starts if r < f) + on) for f in fall if f > rise[0]]
lag_us = float(np.median(lag))

INK, MUTED, SENT, RECV, LATE = "#1f2328", "#6b7280", "#3a3f47", "#2a6fdb", "#e8833a"
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True, gridspec_kw=dict(height_ratios=[1, 1.4], hspace=0.12))

a1.plot(t[m], sent[m], color=SENT, lw=2, drawstyle="steps-post")
a1.set_yticks([0, 1], ["RF off", "RF on"])
a1.set_ylim(-0.25, 1.35)
a1.set_title(f"Sent: generator RF on/off, {rate / 1e3:g} kHz, 50 % duty ({on:g} µs on / {on:g} µs off), 1.1 GHz carrier",
             loc="left", fontsize=10.5, color=INK)

a2.plot(t[m], d[m], color=RECV, lw=1.6, drawstyle="steps-post")
a2.plot(t[m], d[m], ".", color=RECV, ms=2.2)
a2.axhline(0, color=MUTED, lw=0.8, ls=":")
a2.set_ylabel("OUT+ − OUT− (mV)")
a2.set_xlabel("time in the capture (µs)   ·   CGR-201 at 40 MS/s, one dot = 25 ns")
a2.set_title("Received: comparator output read by the CGR (threshold +20 mV)", loc="left", fontsize=10.5, color=INK)
a2.set_ylim(-420, 520)

for f in falls_in:
    s = f - lag_us
    for ax in (a1, a2):
        ax.axvspan(s, f, color=LATE, alpha=0.22, lw=0)
        ax.axvline(s, color=LATE, lw=1, ls="--")
    a2.annotate("", xy=(f, 470), xytext=(s, 470), arrowprops=dict(arrowstyle="<->", color=LATE, lw=1.4))
    a2.text((s + f) / 2, 485, f"{lag_us * 1e3:.0f} ns late", ha="center", va="bottom", fontsize=9, color=INK)

for ax in (a1, a2):
    ax.grid(axis="x", alpha=0.25)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=MUTED)
a2.set_xlim(t0, t1)

fig.suptitle(f"RF turns off, but the output stays HIGH {lag_us:.2f} µs longer  (30 Nov 2026 rerun, capture {key})",
             x=0.01, ha="left", fontsize=12.5, color=INK)
fig.text(0.01, 0.005,
         "Sent trace is reconstructed, not measured: an ideal 50 % square wave lined up on the received rising edges "
         "(assumes the rising edge has no delay).\nOrange = sent says OFF, received still HIGH.",
         fontsize=8.5, color=MUTED)
fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.17)
out = os.path.join(D, f"cmp_ed_lag_{key}_20261130.png")
fig.savefig(out, dpi=140)
print("saved", out, "lag us", round(lag_us, 3), "high width us", round(on + lag_us, 3))
