"""Icepi Zero DAC output in volts, DC, one figure per stage_runs.ICEPI_DAC_RUNS row with data: (a) volts against DAC code, up
and down, with the line fit, (b) deviation from that line (INL), (c) each code's step (DNL), (d) the ADC calibrated in volts
through the DAC (loopback.sv ADC codes from ICEPI_RUNS against these volts), (e) the test setup. Presentation-ready.
python plot_icepi_dac_dc.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np

from stage_runs import HERE, ICEPI_DAC_RUNS, ICEPI_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

DIRS = (("up", "#1f4e9c", "Codes up"), ("down", "#d1495b", "Codes down"))
BOX = dict(ha="right", va="bottom", fontsize=10, linespacing=1.5, bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="0.75"))
LOOP = RAW / ICEPI_RUNS[0]["tag"] / "records.npz"
CLEAN = 1.1   # V: under this scope offset the steps read smoothly; beyond it they alternate ~25/37 mV (scope offset, 4 Dec)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in ICEPI_DAC_RUNS:
    f = RAW / run["tag"] / "points.csv"
    if not f.exists():
        continue
    d = np.genfromtxt(f, delimiter=",", names=True, dtype=None, encoding=None)
    k, v = d["dac_code"], d["volts"]
    m, b = np.polyfit(k, v, 1)
    lsb = m * 1e3                                                        # mV per code
    vk = np.array([v[k == j].mean() for j in range(256)])                # up and down averaged, per code
    inl, dnl = (v - m * k - b) * 1e3, np.diff(vk) * 1e3 / lsb - 1
    wide = np.bincount(k, d["scope_vdiv"] > 0.1, 256) > 0                # codes the scope read at 0.2 V/div (offset beyond its +-2 V)
    n = [np.bincount(k[d["direction"] == w], minlength=256) for w, *_ in DIRS]
    vud = [np.bincount(k[d["direction"] == w], v[d["direction"] == w], 256) / np.maximum(q, 1) for (w, *_), q in zip(DIRS, n)]
    ud = (vud[0] - vud[1])[(n[0] > 0) & (n[1] > 0)] * 1e3                # same code, up pass minus down pass
    z = np.where(np.abs(vk) < CLEAN)[0]                                  # codes read with the scope's offset under CLEAN
    zi = (vk[z] - np.polyval(np.polyfit(z, vk[z], 1), z)) * 1e3 / lsb    # their deviation from their own line, codes
    zs = dnl[np.isin(np.arange(1, 256), z) & np.isin(np.arange(255), z)]

    fig = plt.figure(figsize=(11, 13.5))
    gs = fig.add_gridspec(4, 1, height_ratios=[4.0, 2.2, 2.9, 1.0], hspace=0.42, top=0.895, bottom=0.04, left=0.1, right=0.89)
    ax = [fig.add_subplot(gs[0]), fig.add_subplot(gs[1])] + [fig.add_subplot(g) for g in gs[2].subgridspec(1, 2, wspace=0.3)]
    for w, col, lab in DIRS:
        s = d["direction"] == w
        ax[0].plot(k[s], v[s], "o", ms=2.5, color=col, mfc=col if w == "up" else "none", mew=0.8, label=lab)
        ax[1].plot(k[s], inl[s], "o", ms=2.5, color=col, mfc=col if w == "up" else "none", mew=0.8, label=lab)
    ax[0].plot([0, 255], m * np.array([0, 255]) + b, "k-", lw=1, label="Linear fit")
    ax[0].set(xlabel="DAC code", ylabel="DAC output voltage (V)", xlim=(-5, 260), title="(a) Transfer: DAC code to output voltage")
    ax[0].text(0.985, 0.04, f"Slope  {lsb:.2f} mV per code\nCode 0  {vk[0]:+.3f} V,  code 255  {vk[-1]:+.3f} V\n"
               f"Max deviation  {np.abs(inl).max():.1f} mV  ({np.abs(inl).max() / lsb:.2f} code)\n"
               f"Up − down  {np.sqrt(np.mean(ud ** 2)):.1f} mV rms\n"
               f"Noise  {np.median(d['sd_v']) * 1e3:.1f} mV rms (median)", transform=ax[0].transAxes, **BOX)
    ax[0].legend(loc="upper left")
    for a_ in ax[1:3]:
        a_.fill_between(np.arange(256), 0, 1, where=wide, step="mid", transform=a_.get_xaxis_transform(), color="0.9", lw=0,
                        label="Scope at 0.2 V/div")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set(xlabel="DAC code", ylabel="Deviation (mV)", xlim=(-5, 260), title="(b) Deviation from the linear fit")
    ax[1].secondary_yaxis("right", functions=(lambda y: y / lsb, lambda c: c * lsb)).set_ylabel("DAC codes")
    ax[1].legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncol=3, fontsize=9.5)
    ax[1].text(0.015, 0.95, f"Codes {z[0]}–{z[-1]} (scope offset < {CLEAN} V):\nwithin {np.abs(zi).max():.2f} code of their own line",
               transform=ax[1].transAxes, **(BOX | dict(ha="left", va="top", fontsize=9.5)))
    ax[2].plot(np.arange(1, 256), dnl, "o", ms=2.5, color="#1f4e9c")
    ax[2].axhline(0, color="k", lw=0.8)
    ax[2].set(xlabel="DAC code", ylabel="Step error (codes)", xlim=(-5, 260), title="(c) Step size error")
    ax[2].text(0.03, 0.04, f"Codes {z[0]}–{z[-1]}:  {np.sqrt(np.mean(zs ** 2)):.2f} code rms", transform=ax[2].transAxes,
               **(BOX | dict(ha="left", fontsize=9.5)))
    if LOOP.exists():
        R = np.load(LOOP)
        a = R["r"].reshape(len(R["r"]), 256, 64)[:, :, 16:].astype(float).mean(axis=(0, 2))   # loopback ADC code per DAC code
        a1, a0 = np.polyfit(vk, a, 1)
        vv = np.array([vk.min(), vk.max()])
        ax[3].plot(vk, a, "o", ms=2.5, color="#1f4e9c", label="Measured")
        ax[3].plot(vv, a0 + a1 * vv, "k-", lw=1, label=f"Fit  {a0:.1f} + {a1:.2f}·V")
        ax[3].plot(vv, 126.7 + 25.35 * vv, "--", color="0.5", lw=1, label="Gallicchio  126.7 + 25.35·V")
        ax[3].set(xlabel="ADC input voltage (V)", ylabel="ADC code", title="(d) ADC calibrated through the DAC")
        ax[3].legend(loc="upper left", fontsize=9)
    for a_ in ax:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(e) Test setup")
    fig.suptitle("Icepi Zero DAC: measured output voltage against code", fontsize=15, fontweight="bold", x=0.1, ha="left")
    fig.text(0.1, 0.94, f"{run['day']}  ·  each code held (dac_dc.sv), up then down  ·  SDS1104X-E CH3, 1 MΩ, zoomed to each level",
             fontsize=10.5, color="0.35")
    fig.text(0.1, 0.012, f"Data: claude/pd_opamp_fpga_adc/raw_data/{run['tag']}/" + (f"  ·  (d) ADC codes: raw_data/{ICEPI_RUNS[0]['tag']}/" if LOOP.exists() else ""),
             fontsize=8.5, color="0.5")
    fig.savefig(HERE / run["png"], dpi=200)
    print("saved", HERE / run["png"], f"slope {lsb:.3f} mV/code, offset {b:+.4f} V, INL {np.abs(inl).max():.2f} mV, DNL {np.abs(dnl).max():.3f}"
          + (f", ADC {a0:.2f} + {a1:.3f} V" if LOOP.exists() else ""))
