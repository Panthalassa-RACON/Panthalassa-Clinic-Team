"""Where the ripple on the Icepi Zero ADC enters, one figure per stage_runs.ICEPI_PD_RIPPLE_RUNS row with data: (a)-(c) line spectra at
each point of the stage input (scope), the stage output (scope) and the ADC, all referred to the stage input (output / gain, ADC through
the 4 Dec fit / gain), (d) the stage input and output over 30 us of one acquisition, (e) the strongest line's frequency through the night
(from the tone-off records of the overnight sweep, where it folds to a few kHz), (f) the test setup.  python plot_pd_ripple_scope_and_icepi_adc.py"""
import sys
from datetime import datetime

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

from line_spectrum import line_spectrum, peak_frequency
from stage_runs import HERE, ICEPI_PD_RIPPLE_RUNS, ICEPI_PD_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

A0, K = 126.54, 25.26                                                        # ADC code = A0 + K x volts (4 Dec fit)
LINES = (1.178, 1.250)                                                       # MHz, from the 6 Dec ADC spectra
BOX = dict(ha="left", va="top", fontsize=8.5, linespacing=1.45, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.75"))
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in ICEPI_PD_RIPPLE_RUNS:
    f = RAW / run["tag"] / "records.npz"
    if not f.exists():
        continue
    z, g = np.load(f), run["gain"]
    volts = lambda i, ch: z[f"{ch}_{i}"] * z[f"{ch}_vdiv_ofst_{i}"][:, :1] / 25 - z[f"{ch}_vdiv_ofst_{i}"][:, 1:]
    traces = lambda i: [("Stage input (scope CH%d)" % run["ch"][0], "#08306b", volts(i, "in") * 1e3, z[f"fs_{i}"][0]),
                        (f"Stage output ÷ {g} (scope CH{run['ch'][1]})", "#6baed6", volts(i, "out") * 1e3 / g, z[f"fs_{i}"][0]),
                        (f"ADC ÷ ({K} × {g})", "#d1495b", (z[f"adc_{i}"] - A0) / K * 1e3 / g, 25e6)]
    name = lambda lv, fm: f"tone off (Pluto LO {fm - 1} MHz)" if lv == "off" else f"{fm} MHz, {lv} dBm"

    fig = plt.figure(figsize=(11, 16))
    gs = fig.add_gridspec(4, 1, height_ratios=[3, 3, 2.2, 0.9], hspace=0.42, top=0.895, bottom=0.04, left=0.09, right=0.92)
    ax = [fig.add_subplot(c) for r in range(2) for c in gs[r].subgridspec(1, 2, wspace=0.28)] + [fig.add_subplot(gs[2])]
    for i, (lv, fm) in enumerate(run["points"][:3]):
        txt = []
        for lab, col, V, fs in traces(i):
            fq, s = line_spectrum(V, fs)
            ax[i].semilogy(fq / 1e6, s, lw=0.8, color=col, label=lab)
            txt.append(" · ".join(f"{s[np.abs(fq / 1e6 - L) < 0.015].max():.1f}" for L in LINES))
        ax[i].set(xlim=(0, 5), ylim=(1e-3, 30), xlabel="Frequency (MHz)", ylabel="Line amplitude at the stage input (mV)",
                  title=f"({'abc'[i]}) Spectrum, {name(lv, fm)}")
        ax[i].text(0.97, 0.97, f"At {LINES[0]} · {LINES[1]} MHz (mV)\n" + "\n".join(f"{t}  {l}" for t, l in zip(txt, ("Stage input", "Stage output ÷ gain", "ADC ÷ gain"))),
                   transform=ax[i].transAxes, **(BOX | dict(ha="right")))
    fig.legend(*ax[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.09, 0.94), ncol=3, fontsize=9.5)
    for (lab, col, V, fs), lw, al in zip(traces(0)[:2], (0.5, 1.6), (0.35, 1)):
        n = int(30e-6 * fs)
        ax[3].plot(np.arange(n) / fs * 1e6, V[0, :n] - V[0].mean(), lw=lw, alpha=al, color=col, label=lab)
    ax[3].set(xlabel="Time (µs)", ylabel="At the stage input, mean removed (mV)", title="(d) Tone off, one acquisition")
    nr = next(r for r in ICEPI_PD_RUNS if r["tag"] == run["night"])
    night, fsn, sb = RAW / run["night"], 25e6 / 2 ** nr["d"], [datetime.fromisoformat(t) for t in nr.get("standby", ())]
    dn, n0 = np.genfromtxt(night / "points.csv", delimiter=",", names=True, dtype=None, encoding=None), LINES[0] * 1e6 // fsn * fsn
    band = (max(LINES[0] * 1e6 - n0 - 15e3, 500), LINES[0] * 1e6 - n0 + 15e3)          # where the line folds in these records
    T, FL = [], []
    for q in sorted(night.glob("adc_pass_*.npy")):
        r = dn[dn["pass"] == int(q.stem[-3:])]
        off = r["level_dbm"] == "off"
        T.append(datetime.fromtimestamp(r["t_unix"][off][0]))
        FL.append((n0 + peak_frequency(np.load(q)[off], fsn, *band)) / 1e3)
    T, FL = np.array(T), np.array(FL)
    med, after = np.median(FL), T > (sb[1] if sb else T[0])
    ax[4].plot(T, FL, "o", ms=4, color="#08306b")
    ax[4].plot(T[after], FL[after], "-", lw=1, color="#08306b")
    if sb:
        ax[4].axvspan(*sb, color="0.92", lw=0)
        ax[4].text(sb[0] + (sb[1] - sb[0]) / 2, 0.5, "Laptop in\nstandby", transform=ax[4].get_xaxis_transform(), ha="center", va="center", fontsize=8.5, color="0.4")
    ax[4].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax[4].set(xlabel=f"Time, {T[0]:%d}–{T[-1]:%d %b %Y}", ylabel="Line frequency (kHz)", title=f"(e) Frequency of the {LINES[0]} MHz line through the night, tone off")
    ax[4].secondary_yaxis("right", functions=(lambda y: (y - med) / med * 1e6, lambda u: med * (1 + u / 1e6))).set_ylabel("ppm from the median")
    ax[4].text(0.98, 0.06, f"{min(FL):.2f} to {max(FL):.2f} kHz ({(max(FL) - min(FL)) / med * 1e6:.0f} ppm); {len(FL)} passes, 10 tone-off records each, "
               f"{fsn / 1e3:.1f} kS/s", transform=ax[4].transAxes, **(BOX | dict(ha="right", va="bottom")))
    for a_ in ax:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(f) Test setup")
    fig.suptitle(f"Ripple on the phase detector chain: stage input, output and Icepi Zero ADC, {run['day']}", fontsize=14, fontweight="bold",
                 x=0.09, ha="left", y=0.985)
    fig.text(0.09, 0.962, f"SDS1104X-E {run['tdiv'] * 1e6:.0f} µs/div, {run['reps']} acquisitions per point; ADC 16384 codes at 25 MS/s; stage gain {g} (4 Dec)\n"
             f"Data: pd_opamp_fpga_adc/raw_data/{run['tag']}/", fontsize=9.5, color="0.35", va="top", linespacing=1.5)
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
