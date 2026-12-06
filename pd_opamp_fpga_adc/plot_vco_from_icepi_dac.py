"""VCO frequency against the Icepi Zero DAC code that tunes it, one figure per stage_runs.ICEPI_VCO_RUNS row with data:
(a) frequency against DAC code, every complete up/down pass, (b) frequency step per DAC code (the resolution of driving Vt
straight from the DAC), (c) the same code read on the way up minus on the way down, and between passes, (d) VCO output power,
(e) the test setup. Presentation-ready.  python plot_vco_from_icepi_dac.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np

from stage_runs import HERE, ICEPI_VCO_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

DIRS = (("up", "#1f4e9c", "Codes up"), ("down", "#d1495b", "Codes down"))
BOX = dict(ha="left", va="top", fontsize=10, linespacing=1.5, bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="0.75"))
V0, LSB = -3.918, 0.03071          # DAC volts at code 0 and per code (4 Dec, raw_data/20261204_icepi_dac_dc_codes_scope_ch3)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in ICEPI_VCO_RUNS:
    f = RAW / run["tag"] / "points.csv"
    if not f.exists():
        continue
    d = np.genfromtxt(f, delimiter=",", names=True, dtype=None, encoding=None)
    n = run["hi"] - run["lo"] + 1
    full = [p for p in np.unique(d["pass"]) if (d["pass"] == p).sum() == 2 * n]          # complete up + down passes
    k = np.arange(run["lo"], run["hi"] + 1)
    F = {(p, w): np.array([d["f_hz"][(d["pass"] == p) & (d["direction"] == w) & (d["dac_code"] == c)].mean() for c in k]) / 1e6
         for p in np.unique(d["pass"]) for w, *_ in DIRS if ((d["pass"] == p) & (d["direction"] == w)).sum() == n}
    fm = np.mean([F[q] for q in F], axis=0)                                                 # every complete direction, averaged
    step = np.diff(fm)
    ud = np.array([F[(p, "up")] - F[(p, "down")] for p in full]) * 1e3                      # kHz
    rep = {f'Pass {q[0]} {q[1]}': (F[q] - fm) * 1e3 for q in F}

    fig = plt.figure(figsize=(11, 13.5))
    gs = fig.add_gridspec(4, 1, height_ratios=[4.0, 2.4, 2.6, 1.0], hspace=0.42, top=0.875, bottom=0.04, left=0.1, right=0.9)
    ax = [fig.add_subplot(gs[0]), fig.add_subplot(gs[1])] + [fig.add_subplot(g) for g in gs[2].subgridspec(1, 2, wspace=0.3)]
    for w, col, lab in DIRS:
        s = d["direction"] == w
        ax[0].plot(d["dac_code"][s], d["f_hz"][s] / 1e6, "o", ms=2.5, color=col, mfc=col if w == "up" else "none", mew=0.8, label=lab)
    ax[0].set(xlabel="DAC code", ylabel="VCO frequency (MHz)", title="(a) VCO frequency against the DAC code on Vt")
    sec = ax[0].secondary_xaxis("top", functions=(lambda c: V0 + LSB * c, lambda v: (v - V0) / LSB))
    sec.set_xlabel("Tuning voltage Vt (V, from the 4 Dec DAC calibration)")
    ax[0].legend(loc="lower right")
    ax[0].text(0.02, 0.97, f"{fm[0]:.2f} MHz at code {k[0]} ({V0 + LSB * k[0]:+.2f} V)\n{fm[-1]:.2f} MHz at code {k[-1]} ({V0 + LSB * k[-1]:+.2f} V)\n"
               f"{len(full)} complete up/down pass{'es' if len(full) != 1 else ''}, VCO Vcc {run['vcc']} V", transform=ax[0].transAxes, **BOX)
    ax[1].plot(k[1:] - 0.5, step, "o-", ms=3, lw=0.8, color="#1f4e9c")
    ax[1].axhline(4, color="0.5", ls="--", lw=1)
    ax[1].set(xlabel="DAC code", ylabel="MHz per DAC code", ylim=(0, max(4.5, step.max() * 1.1)), title="(b) Frequency step per DAC code")
    ax[1].text(0.02, 0.97, f"{step.min():.2f} to {step.max():.2f} MHz per code\nHalf a step: worst {step.max() / 2:.2f} MHz "
               f"(dashed: 4 MHz step = ±2 MHz)", transform=ax[1].transAxes, **BOX)
    for (p, w), r in zip(F, rep.values()):                                                # one colour per direction, every pass
        ax[2].plot(k, r, lw=0.8, alpha=0.7, color=dict((q, c) for q, c, _ in DIRS)[w], label=dict((q, lab) for q, _, lab in DIRS)[w])
    u = dict(zip(*ax[2].get_legend_handles_labels()[::-1]))                               # one legend entry per direction
    ax[2].legend(u.values(), u.keys(), loc="lower left", fontsize=8.5, ncol=2)
    ax[2].axhline(0, color="k", lw=0.8)
    ax[2].set(xlabel="DAC code", ylabel="Frequency − mean (kHz)", title="(c) Repeatability: each direction − mean")
    if ud.size:
        ax[2].text(0.02, 0.97, f"Up − down  {np.sqrt(np.mean(ud ** 2)):.0f} kHz rms\nAll readings  {np.sqrt(np.mean(np.square(list(rep.values())))):.0f} kHz rms from the mean",
                   transform=ax[2].transAxes, **(BOX | dict(fontsize=9.5)))
    ax[3].plot(d["f_hz"] / 1e6, d["p_dbm"], "o", ms=2, color="#1f4e9c")
    ax[3].set(xlabel="VCO frequency (MHz)", ylabel="Analyzer reading (dBm)", title="(d) VCO output power")
    for a_ in ax:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(e) Test setup")
    fig.suptitle(f"VCO (CVCO55BE) frequency vs Icepi Zero DAC code, {run['day']}", fontsize=14, fontweight="bold", x=0.1, ha="left", y=0.985)
    fig.text(0.1, 0.962, f"Data: pd_opamp_fpga_adc/raw_data/{run['tag']}/points.csv", fontsize=9.5, color="0.35")
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
