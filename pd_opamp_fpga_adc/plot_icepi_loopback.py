"""Icepi Zero DAC cabled to its own ADC, one figure per stage_runs.ICEPI_RUNS row with data: (a) ADC code against DAC code
from the staircase records with the line fit, (b) deviation from that line and the single-sample noise, (c) the response to
a DAC step from the square-wave records, (d) the test setup. Presentation-ready. python plot_icepi_loopback.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np

from stage_runs import HERE, ICEPI_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

SETTLE, TS = 16, 40.0                  # samples skipped after each staircase step; ns per sample at 25 MS/s
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in ICEPI_RUNS:
    f = RAW / run["tag"] / "records.npz"
    if not f.exists():
        continue
    R = np.load(f)
    st = R["r"].reshape(len(R["r"]), 256, 64)[:, :, SETTLE:].astype(float)   # records x DAC code x settled samples
    dac, adc, sd = np.arange(256), st.mean(axis=(0, 2)), st.std(axis=(0, 2))
    m, b = np.polyfit(dac, adc, 1)
    dev = adc - (m * dac + b)
    edge = R["s"].reshape(-1, 1024).mean(axis=0)                               # 16 periods per record, averaged
    lo, hi = edge[300:500].mean(), edge[800:1000].mean()
    t = (np.arange(1024) - 512) * TS
    frac = (edge[512:600] - lo) / (hi - lo)
    cross = lambda q: np.interp(q, frac, t[512:600])                           # rising edge is monotonic after the step
    delay, rise = cross(0.5), cross(0.9) - cross(0.1)

    fig = plt.figure(figsize=(11, 13.5))
    gs = fig.add_gridspec(4, 1, height_ratios=[4.2, 2.2, 2.6, 1.0], hspace=0.42, top=0.895, bottom=0.04, left=0.1, right=0.89)
    ax = [fig.add_subplot(gs[i]) for i in range(3)]
    ax[0].plot(dac, adc, "o", ms=3, color="#1f4e9c", label=f"Measured (mean of {len(R['r'])} records)")
    ax[0].plot(dac, m * dac + b, "k-", lw=1, label="Linear fit")
    ax[0].set_xlabel("DAC code")
    ax[0].set_ylabel("ADC code")
    ax[0].secondary_yaxis("right", functions=(lambda c: (c - 126.7) / 25.35, lambda v: 126.7 + 25.35 * v)).set_ylabel("Predicted ADC input (V)")
    ax[0].text(0.985, 0.04, f"Slope  {m:.4f} ADC code per DAC code\nOffset  {b:.2f} ADC codes at DAC 0\n"
               f"Max deviation  {np.abs(dev).max():.2f} ADC code\nStep delay  {delay:.0f} ns,  10-90% rise  {rise:.0f} ns",
               transform=ax[0].transAxes, ha="right", va="bottom", fontsize=10.5, linespacing=1.5,
               bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="0.75"))
    ax[0].legend(loc="upper left")
    ax[0].set_title("(a) Transfer: DAC code to ADC code")
    ax[1].plot(dac, dev, "o", ms=3, color="#1f4e9c")
    for s in (-0.5, 0.5):
        ax[1].axhline(s, color="0.55", ls="--", lw=0.9)
    ax[1].text(255, 0.5, "±½ ADC code (quantization) ", ha="right", va="bottom", fontsize=9.5, color="0.4")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_ylim(-0.8, 0.8)
    ax[1].set_xlabel("DAC code")
    ax[1].set_ylabel("Deviation (ADC codes)")
    ax[1].set_title(f"(b) Deviation from the linear fit (single-sample noise {np.median(sd):.2f} code rms)")
    ax[2].plot(t[505:530], edge[505:530], "o-", ms=4, lw=1, color="#1f4e9c")
    ax[2].axvline(0, color="0.5", ls="--", lw=0.9)
    ax[2].text(8, hi, "DAC code 32 → 224 at t = 0", va="top", fontsize=9.5, color="0.35")
    ax[2].set_xlabel("Time after the DAC step (ns)")
    ax[2].set_ylabel("ADC code")
    ax[2].set_title(f"(c) Step response, mean of {16 * len(R['s'])} rising edges")
    for a in ax:
        a.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(d) Test setup")
    fig.suptitle("Icepi Zero DAC-to-ADC loopback: measured transfer and step response", fontsize=15, fontweight="bold", x=0.1, ha="left")
    fig.text(0.1, 0.94, f"{run['day']}  ·  Jason Gallicchio's loopback.sv  ·  AD9708 DAC to AD9280 ADC, 25 MS/s, 8 bit", fontsize=10.5, color="0.35")
    fig.text(0.1, 0.012, f"Data: claude/pd_opamp_fpga_adc/raw_data/{run['tag']}/", fontsize=8.5, color="0.5")
    fig.savefig(HERE / run["png"], dpi=200)
    print("saved", HERE / run["png"], f"slope {m:.4f} offset {b:.2f} maxdev {np.abs(dev).max():.2f} sd med {np.median(sd):.2f} delay {delay:.0f} rise {rise:.0f}")
