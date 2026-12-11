"""Phase detector frequency read back through the OPA2356 stage and the Icepi Zero ADC, one figure per stage_runs.ICEPI_PD_READBACK_RUNS row,
by Sorin's 19 Nov method (reuses phase_detector_calibration/plot_pd_x_uncertainty.py): (a) frequency read against frequency in with the
+/-2 MHz band; (b) frequency read minus frequency in for each Pluto level, every level through one lookup (the median of every reading
at the `lookup` levels, as in the FPGA table); (c) total width, top level against threshold level, each set through its own median curve,
against the 4 MHz limit; (d) setup. Only the readable stretch counts (lookup slope at least `keep` x its typical
slope, as in plot_lookup_tables_icepi_adc_and_dac_vco.py): where the stage output sits on a rail every level reads the same code, so the
total width is small there but the frequency cannot be read.  python plot_pd_read_back_icepi_adc.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np

from stage_runs import HERE, ICEPI_PD_READBACK_RUNS, ICEPI_PD_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402
from plot_pd_resolution import longest  # noqa: E402
from plot_pd_x_uncertainty import LIMIT, grid, measure, offsets  # noqa: E402

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 12, "axes.titlelocation": "left", "legend.frameon": False})
BAND, GREEN = dict(color="0.85", lw=0, zorder=1), dict(color="#d9ead3", lw=0, zorder=0)
lv = lambda L, top, low: tuple(w for w in L if low <= w <= top)

for run in ICEPI_PD_READBACK_RUNS:
    src = RAW / run["pd"] / "points.csv"
    if not src.exists():
        continue
    d = np.genfromtxt(src, delimiter=",", names=True, dtype=None, encoding=None)
    d = d[(d["level_dbm"] != "off") & np.isfinite(d["adc_mean"])]                    # tone on, records not lost on the USB link
    rows = list(zip(d["freq_mhz"].astype(float), d["level_dbm"].astype(float), d["pass"], d["adc_mean"]))
    pd_run = next(r for r in ICEPI_PD_RUNS if r["tag"] == run["pd"])
    L = tuple(float(w) for w in pd_run["levels"])

    f, ws, X = grid(rows, lv(L, *run["lookup"]))
    med = np.nanmedian(X, 0)                                                     # the lookup: median of every pass of every level in the set
    slope = np.gradient(med, f)
    good = np.flatnonzero(slope >= run["keep"] * np.median(slope[slope > 0.5 * slope.max()]))
    F0, F1 = f[max(np.split(good, np.flatnonzero(np.diff(good) > 1) + 1), key=len)[[0, -1]]]     # readable stretch
    inside = lambda q: (q >= F0) & (q <= F1)
    fs, ws_all, Xs = grid(rows, L)
    shown = [w for w in run["show"] if w in ws_all]
    off = np.where(inside(f), 1, np.nan) * offsets(f, med, *(np.nanmedian(Xs[ws_all == w][:, np.isin(fs, f)], 0) for w in shown))
    sets = [(t, b, *measure(rows, lv(L, t, b))) for t, b in run["sets"]]

    fig = plt.figure(figsize=(13, 15))
    gs = fig.add_gridspec(4, 1, height_ratios=[4.2, 3.6, 2.8, 0.7], hspace=0.42, top=0.92, bottom=0.02, left=0.09, right=0.97)
    ax = [fig.add_subplot(gs[i]) for i in range(3)]
    blues = plt.colormaps["Blues"](np.linspace(0.95, 0.4, len(shown)))
    x = np.array([f[0], f[-1]])
    ax[0].fill_between(x, x - LIMIT, x + LIMIT, **BAND, label=f"Goal: read = in ± {LIMIT:g} MHz")
    ax[1].axhspan(-LIMIT, LIMIT, **BAND, label=f"± {LIMIT:g} MHz")
    for w, o, c in zip(shown, off, blues):
        lab = f"{w:.0f} dBm" + (" (lookup levels)" if w == run["lookup"][1] else "")
        print(f"{w:.0f} dBm: worst |read - in| {np.nanmax(abs(o)):.2f} MHz, rms {np.sqrt(np.nanmean(o ** 2)):.2f} MHz")
        ls = "-" if w >= run["lookup"][1] else "--"                              # dashed: below the lookup levels
        ax[0].plot(f, f + o, ls, color=c, lw=1.6, label=lab)
        ax[1].plot(f, o, ls, color=c, lw=1.4, label=lab)
    ax[0].set(xlim=(f[0], f[-1]), ylim=(f[0], f[-1]), xlabel="Frequency in, Pluto (MHz)", ylabel="Frequency read, ADC lookup (MHz)",
              title="(a) Frequency read against frequency in")
    ax[1].set(xlim=(f[0], f[-1]), ylim=(-10, 10), xlabel="Frequency in, Pluto (MHz)", ylabel="Read − in (MHz)",
              title=f"(b) Error of each Pluto level, one lookup ({run['lookup'][0]} to {run['lookup'][1]} dBm)")
    for a_ in ax:
        a_.axvspan(F0, F1, **GREEN, label=f"Readable: {F0:g}–{F1:g} MHz" if a_ is ax[0] else "_")
    ax[0].text((F1 + f[-1]) / 2, (f[0] + f[-1]) / 2, "Stage output on its rail:\nno reading", ha="center", va="center", fontsize=10, color="0.4")
    for (t, b, fq, _, _, width, _, _), c in zip(sets, plt.colormaps["Purples"](np.linspace(0.45, 0.95, len(sets)))):
        width = np.where(inside(fq), width, np.nan)
        n, a, z = longest(fq, width <= 2 * LIMIT)
        ax[2].plot(fq, width, "-", color=c, lw=1.6, label=f"{t} to {b} dBm: " + (f"{a:g}–{z:g} MHz ({n:g} MHz)" if n > 0 else "no stretch"))
        print(f"{t} to {b} dBm: longest stretch with total width <= {2 * LIMIT:g} MHz: {a:g}-{z:g} MHz ({n:g} MHz)")
    ax[2].axhline(2 * LIMIT, color="0.3", ls="--", lw=1, label=f"Limit {2 * LIMIT:g} MHz")
    ax[2].set(xlim=(f[0], f[-1]), ylim=(0, 12), xlabel="Frequency in, Pluto (MHz)", ylabel="Total width (MHz)",
              title="(c) Top level against weakest level: longest stretch within 4 MHz")
    for a_, loc in zip(ax, ("upper left", "upper left", "upper left")):
        a_.grid(alpha=0.25)
        a_.legend(loc=loc, fontsize=9.5, ncol=1 if a_ is ax[0] else 2)
    wiring.draw(fig.add_subplot(gs[3]), pd_run["wiring"], f"(d) Setup, {pd_run['day']}")
    fig.suptitle("Phase detector read back through the OPA2356 stage and Icepi Zero ADC", fontsize=14, fontweight="bold", x=0.09, ha="left", y=0.985)
    fig.text(0.09, 0.962, f"{run['day']}: {len(np.unique(d['pass']))} passes, 1 MHz steps. Each line: median over passes. "
             f"Data: pd_opamp_fpga_adc/raw_data/{run['pd']}/", fontsize=9.5, color="0.35", va="top")
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
