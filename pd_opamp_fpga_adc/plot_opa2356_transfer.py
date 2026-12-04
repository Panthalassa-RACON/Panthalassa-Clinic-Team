"""Measured transfer characteristic of the OPA2356 stage, one figure per stage_runs row with data:
(a) output vs input with the fitted line, the design line and the phase detector's operating range; (b) deviation from the
line over the unclipped range; (c) noise referred to the input; (d) the test setup. Presentation-ready (Sorin, 4 Dec).
python plot_opa2356_transfer.py [--check]   (--check plots the short check sweeps, raw_data/<tag>_check)"""
import sys

import matplotlib.pyplot as plt
import numpy as np

import opa2356_stage as S
from stage_runs import HERE, RAW, RUNS

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

PD = np.array([-62.3, 120.3])          # mV, phase detector output over 1130-1330 MHz, pad10hfp2 at -36 dBm (19-20 Nov)
LSB = 1e3 / 25.35                      # mV per Icepi ADC code at the ADC input (Gallicchio's fit)
DIRS = (("up", "o", "#1f4e9c", "Sweep up"), ("down", "o", "#d1495b", "Sweep down"))
sfx = "_check" if "--check" in sys.argv else ""
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in RUNS:
    f = RAW / (run["tag"] + sfx) / "points.csv"
    if not f.exists():
        continue
    d = np.genfromtxt(f, delimiter=",", names=True, dtype=None, encoding=None)
    x, y = d["vin_v"] * 1e3, d["vout_v"]
    lo, hi = y.min(), y.max()
    lin = (y > lo + 0.03 * (hi - lo)) & (y < hi - 0.03 * (hi - lo))      # off both rails
    m, b = np.polyfit(x[lin], y[lin], 1)                                 # V per mV
    G = m * 1e3                                                           # V/V
    r, off = (y - (m * x + b)) * 1e3, -run["rail"] * S.RF / S.RO
    xc = (np.array([lo, hi]) - b) / m

    adc = "adc_code_mean" in d.dtype.names                                # Icepi Zero ADC read at the same time
    H = 13.5 + 3.6 * adc                                                  # figure height (in); margins fixed in inches
    fig = plt.figure(figsize=(11, H))
    gs = fig.add_gridspec(4 + adc, 1, height_ratios=[4.6, 2.2, 2.2] + [2.9] * adc + [1.0], hspace=0.42, top=1 - 1.42 / H,
                          bottom=0.54 / H, left=0.1, right=0.89)
    ax = [fig.add_subplot(gs[i]) for i in range(3)]
    for a in ax:
        a.axvspan(*PD, color="#e9eef5", zorder=0, lw=0)
        a.set_xlabel("Input voltage (mV)")
        a.grid(alpha=0.25)
    for w, mk, c, lab in DIRS:
        k = d["direction"] == w
        ax[0].plot(x[k], y[k], mk, ms=3.5, color=c, mfc=c if w == "up" else "none", mew=0.9, label=lab)
        ax[1].plot(x[k & lin], r[k & lin], mk, ms=3.5, color=c, mfc=c if w == "up" else "none", mew=0.9, label=lab)
    xx = np.array([x.min(), x.max()])
    ax[0].set_xlim(x.min() - 10, x.max() + 10)
    for a in ax[1:]:
        a.set_xlim(xc[0] - 25, xc[1] + 25)
    ax[0].plot(xx, m * xx + b, "k-", lw=1.2, label="Linear fit")
    ax[0].plot(xx, S.G * xx / 1e3 + off, "--", color="0.5", lw=1.2, label="Design")
    ax[0].set_ylim(-2.9, 2.9)
    ax[0].text(PD.mean(), 2.7, "Phase-detector\noperating range", ha="center", va="top", fontsize=9.5, color="#4a5d78")
    ax[0].text(0.985, 0.04, f"Gain  {G:.2f} V/V  (design {S.G:.2f})\nOffset  {b:+.3f} V  (design {off:+.3f})\n"
               f"Linear input  {xc[0]:+.0f} to {xc[1]:+.0f} mV\nMax deviation  {np.abs(r[lin]).max():.0f} mV  "
               f"({np.abs(r[lin]).max() / LSB:.1f} ADC code)", transform=ax[0].transAxes, ha="right", va="bottom", fontsize=10.5,
               linespacing=1.5, bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="0.75"))
    ax[0].set_ylabel("Output voltage (V)")
    ax[0].secondary_yaxis("right", functions=(S.CODE, lambda c: (c - 126.7) / 25.35)).set_ylabel("Predicted ADC code")
    ax[0].legend(loc="upper left")
    ax[0].set_title("(a) Transfer characteristic")

    for s in (-1, 1):
        ax[1].axhline(s * LSB, color="0.55", ls="--", lw=0.9)
    ax[1].text(ax[1].get_xlim()[1], LSB, "±1 ADC code ", ha="right", va="bottom", fontsize=9.5, color="0.4")
    ax[1].set_ylim(-1.6 * LSB, 1.6 * LSB)
    ax[1].set_ylabel("Deviation (mV)")
    ax[1].secondary_yaxis("right", functions=(lambda v: v / LSB, lambda c: c * LSB)).set_ylabel("ADC codes")
    ax[1].legend(loc="lower left", ncol=2)
    ax[1].set_title("(b) Deviation from the linear fit (unclipped range)")

    ax[2].plot(x, d["vin_sd_v"] * 1e3, "o", ms=3, color="#2a9d8f", label="Stage input (CH2)")
    ax[2].plot(x[lin], d["vout_sd_v"][lin] * 1e3 / G, "o", ms=3, color="#6a4c93", label="Stage output ÷ gain (CH1)")
    if adc:
        q = d["adc_code_mean"]
        k, c0 = np.polyfit(x[lin], q[lin], 1)                             # end to end: ADC codes per mV at the stage input
        a1, a0 = np.polyfit(y, q, 1)                                      # the ADC alone: codes per volt at its input
        ax[2].plot(x[lin], d["adc_code_sd"][lin] / k, "o", ms=3, color="#e09f3e", label="Icepi ADC ÷ gain")
        e = [fig.add_subplot(g) for g in gs[3].subgridspec(1, 2, wspace=0.32)]
        e[0].axvspan(*PD, color="#e9eef5", zorder=0, lw=0)
        for w, mk, c, lab in DIRS:
            kk = d["direction"] == w
            e[0].plot(x[kk], q[kk], mk, ms=3, color=c, mfc=c if w == "up" else "none", mew=0.9, label=lab)
        e[0].plot(xc + [-15, 15], k * (xc + [-15, 15]) + c0, "k-", lw=1.1, label="Linear fit")
        e[0].set(xlabel="Input voltage (mV)", ylabel="ADC code", xlim=ax[0].get_xlim(), title="(d) Stage input to ADC code")
        e[0].text(0.97, 0.05, f"{k:.3f} codes/mV\n1 code = {1 / k:.2f} mV in\ncode {c0:.1f} at 0 mV", transform=e[0].transAxes,
                  ha="right", va="bottom", fontsize=9.5, linespacing=1.4, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.75"))
        e[0].legend(loc="upper left", fontsize=9)
        vv = np.array([y.min() - 0.2, y.max() + 0.2])
        e[1].plot(y, q, "o", ms=3, color="#1f4e9c", label="Measured")
        e[1].plot(vv, a0 + a1 * vv, "k-", lw=1.1, label=f"Fit  {a0:.1f} + {a1:.2f}·V")
        e[1].plot(vv, 126.7 + 25.35 * vv, "--", color="0.5", lw=1.1, label="Gallicchio  126.7 + 25.35·V")
        e[1].set(xlabel="ADC input voltage (V, scope CH1)", ylabel="ADC code", title="(e) Icepi Zero ADC calibration")
        e[1].text(0.97, 0.05, f"Max deviation\n{np.abs(q - a0 - a1 * y).max():.2f} code", transform=e[1].transAxes, ha="right",
                  va="bottom", fontsize=9.5, linespacing=1.4, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.75"))
        e[1].legend(loc="upper left", fontsize=9)
        for a in e:
            a.grid(alpha=0.25)
    ax[2].axhline(LSB / G, color="0.55", ls="--", lw=0.9)
    ax[2].text(ax[2].get_xlim()[1], LSB / G, "1 ADC code ", ha="right", va="bottom", fontsize=9.5, color="0.4")
    ax[2].set_ylim(0, 1.45 * max(max(ln.get_ydata().max() for ln in ax[2].lines[:2 + adc]), LSB / G))   # headroom for the legend
    ax[2].set_ylabel("Noise (mV rms)")
    ax[2].legend(loc="upper left", ncol=2 + adc)
    ax[2].set_title("(c) Noise referred to the input (28 ms record, 2.5 MSa/s)")

    wiring.draw(fig.add_subplot(gs[3 + adc]), run["wiring"], f"({'df'[adc]}) Test setup")
    fig.suptitle(("OPA2356 amplifier into the Icepi Zero ADC: measured transfer" if adc else
                  "OPA2356 phase-detector amplifier: measured transfer characteristic"), fontsize=15, fontweight="bold", x=0.1,
                 y=1 - 0.27 / H, ha="left")
    fig.text(0.1, 1 - 0.81 / H, f"{run['day']}  ·  CGR-201 DC sweep, up then down  ·  " + ("SDS1104X-E and Icepi Zero ADC read at the same time"
             if adc else "SDS1104X-E, input and output from the same frame"), fontsize=10.5, color="0.35")
    fig.text(0.1, 0.16 / H, f"Data: claude/pd_opamp_fpga_adc/raw_data/{run['tag'] + sfx}/", fontsize=8.5, color="0.5")
    png = HERE / (run["png"].replace(".png", "_check.png") if sfx else run["png"])
    fig.savefig(png, dpi=200)
    print("saved", png)
