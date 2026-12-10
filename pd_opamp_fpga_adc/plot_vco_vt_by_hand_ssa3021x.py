"""VCO frequency against Vt from a bench supply turned by hand, one figure per stage_runs.VCO_VT_SUPPLY_RUNS row with data:
(a) frequency against Vt (readings taken while Vt held still in dark, while it moved in light), with the 5 Dec DAC sweep and the
band the phase detector reads; (b) output power; (c) Vt through the run; (d) the setup.
python plot_vco_vt_by_hand_ssa3021x.py [--live]   (--live: a window that redraws every 2 s while the run is taken)"""
import sys
from datetime import datetime

import matplotlib
import numpy as np

if "--live" not in sys.argv:
    matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from stage_runs import HERE, ICEPI_LUT_RUNS, RAW, VCO_VT_SUPPLY_RUNS  # noqa: E402

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

STILL = 0.01                                          # V: Vt moved less than this between the two scope reads
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})
lut = ICEPI_LUT_RUNS[0]
dac = np.genfromtxt(HERE / lut["csv"][1], delimiter=",", names=True, skip_header=1)
band = np.genfromtxt(HERE / lut["csv"][0], delimiter=",", names=True, skip_header=1)["freq_mhz"][[0, -1]]


def draw(fig, run):
    d = np.genfromtxt(RAW / run["tag"] / "points.csv", delimiter=",", names=True, ndmin=1, invalid_raise=False)   # the logger may be mid-line
    d = d[np.isfinite(d["f_hz"])]
    fig.clf()
    gs = fig.add_gridspec(3, 2, height_ratios=[4.2, 2.4, 0.8], hspace=0.45, wspace=0.25, top=0.88, bottom=0.04, left=0.08, right=0.97)
    ax = [fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    v, f, s = (d["vt_before_v"] + d["vt_after_v"]) / 2, d["f_hz"] / 1e6, abs(d["vt_after_v"] - d["vt_before_v"]) < STILL
    ax[0].axhspan(*band, color="#d9ead3", lw=0, zorder=0, label=f"Phase detector reads {band[0]:.0f}–{band[1]:.0f} MHz")
    ax[0].plot(dac["vt_v"], dac["freq_mhz"], "-", color="#a50f15", lw=2, label="5 Dec, from the Icepi Zero DAC")
    ax[0].plot(v[~s], f[~s], ".", ms=3, color="#9ecae1", label="Vt moving")
    ax[0].plot(v[s], f[s], "o", ms=3.5, color="#08306b", label=f"Vt still (within {STILL * 1e3:.0f} mV)")
    k = s & (f > band[0] - 30) & (f < band[1] + 30)
    if k.sum() > 5:                                   # quadratic through the still readings around the band -> Vt at its edges
        p = np.polyfit(v[k], f[k], 2)
        ve = [min((r.real for r in np.roots(p - [0, 0, b]) if abs(r.imag) < 1e-9 and 0 < r.real < 20), key=lambda r: abs(r - v[k].mean())) for b in band]
        for x in ve:
            ax[0].axvline(x, color="#2ca25f", ls="--", lw=1)
        ax[0].text(0.97, 0.06, f"Band needs Vt {ve[0]:.1f}–{ve[1]:.1f} V\n{np.polyval(np.polyder(p), ve[0]):.0f}–{np.polyval(np.polyder(p), ve[1]):.0f} MHz/V there\n"
                   f"Spread about the fit {np.std(f[k] - np.polyval(p, v[k])):.1f} MHz rms", transform=ax[0].transAxes, ha="right", va="bottom",
                   fontsize=9.5, linespacing=1.45, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.75"))
    ax[0].set(xlim=(0, run["vmax"] + 0.5), ylim=(700, 1400), xlabel="Vt (V), scope CH%d" % run["ch"], ylabel="VCO frequency (MHz)",
              title="(a) Frequency against tuning voltage")
    ax[0].legend(loc="upper left", fontsize=9.5)
    ax[1].plot(v, d["p_dbm"], ".", ms=3, color="#08306b")
    ax[1].set(xlim=ax[0].get_xlim(), xlabel="Vt (V)", ylabel="Output power (dBm)", title="(b) Output power, SSA3021X")
    t = [datetime.fromtimestamp(x) for x in d["t_unix"]]
    ax[2].plot(t, v, "-", lw=1, color="#08306b")
    ax[2].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    ax[2].set(xlabel=f"Time, {t[0]:%d %b %Y}" if t else "Time", ylabel="Vt (V)", title="(c) Vt through the run")
    for a_ in ax:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[2, :]), run["wiring"], "(d) Test setup")
    fig.suptitle(f"CVCO55BE frequency against Vt, bench supply turned by hand, {run['day']}", fontsize=14, fontweight="bold", x=0.08, ha="left", y=0.985)
    last = f"   Latest: {v[-1]:.3f} V, {f[-1]:.3f} MHz, {d['p_dbm'][-1]:+.1f} dBm" if len(d) and not (RAW / run["tag"] / "SHA256SUMS").exists() else ""   # live only
    fig.text(0.08, 0.955, f"{len(d)} readings, SSA3021X 4 MHz sweep per reading, Vt = scope mean before and after it.{last}\n"
             f"Data: pd_opamp_fpga_adc/raw_data/{run['tag']}/", fontsize=9.5, color="0.35", va="top", linespacing=1.5)


for run in VCO_VT_SUPPLY_RUNS:
    if not (RAW / run["tag"] / "points.csv").exists():
        continue
    fig = plt.figure(figsize=(12, 11))
    if "--live" in sys.argv:
        plt.ion()
        while plt.fignum_exists(fig.number) and not (RAW / run["tag"] / "SHA256SUMS").exists():
            draw(fig, run)
            plt.pause(2)
    draw(fig, run)
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
