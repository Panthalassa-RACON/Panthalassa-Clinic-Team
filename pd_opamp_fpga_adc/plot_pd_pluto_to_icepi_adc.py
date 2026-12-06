"""Phase detector driven by the Pluto, read by the Icepi Zero ADC through the OPA2356 stage: one figure per
stage_runs.ICEPI_PD_RUNS row with data. (a) ADC code against frequency at every Pluto level (mean over passes), the
1130-1330 MHz window shaded and the tone-off reading dashed; (b) ADC code against Pluto level at five frequencies across
the window; (c) pass-to-pass spread and in-record noise; (d) the ADC against the scope on the stage output (cross-check); (e) a map of ADC code over level and frequency (blank: not measured yet);
(f) the test setup. Presentation-ready.  python plot_pd_pluto_to_icepi_adc.py"""
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize

from stage_runs import HERE, ICEPI_PD_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

A0, A1 = 126.54, 25.26             # ADC code = A0 + A1 * volts (4 Dec, through the OPA2356 stage sweep)
WIN = (1130, 1330)                 # MHz: the window the stage was designed for (pad10hfp2)
CMAP = LinearSegmentedColormap.from_list("lv", ["#c6dbef", "#08306b"])   # one hue, light (low level) to dark (high level)
BOX = dict(ha="left", va="top", fontsize=9.5, linespacing=1.5, bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="0.75"))
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})

for run in ICEPI_PD_RUNS:
    f = RAW / run["tag"] / "points.csv"
    if not f.exists():
        continue
    d = np.genfromtxt(f, delimiter=",", names=True, dtype=None, encoding=None, invalid_raise=False)   # the run may be writing a line
    off = d["level_dbm"].astype(str) == "off"
    on = ~off & np.isfinite(d["adc_mean"])
    lv, fm, ad = d["level_dbm"][on].astype(float), d["freq_mhz"][on].astype(float), d["adc_mean"][on]
    levels = sorted(L for L in run["levels"] if (lv == L).any())          # low to high: bottom to top in (e)
    fs = np.unique(fm)
    M = np.array([[ad[(lv == L) & (fm == x)].mean() if ((lv == L) & (fm == x)).any() else np.nan for x in fs] for L in levels])
    passes = np.unique(d["pass"][on])                                     # passes with tone-on data
    zero = np.nanmean(d["adc_mean"][off])
    norm = Normalize(min(run["levels"]), max(run["levels"]))

    fig = plt.figure(figsize=(11, 15))
    gs = fig.add_gridspec(4, 1, height_ratios=[4.2, 3.0, 2.8, 0.9], hspace=0.45, top=0.925, bottom=0.04, left=0.1, right=0.88)
    ax = [fig.add_subplot(gs[0])] + [fig.add_subplot(g) for g in gs[1].subgridspec(1, 2, wspace=0.3)] + [fig.add_subplot(g) for g in gs[2].subgridspec(1, 2, wspace=0.3)]
    ax[0].axvspan(*WIN, color="0.93", lw=0, label=f"{WIN[0]}–{WIN[1]} MHz window")
    for L, row in zip(levels, M):
        ax[0].plot(fs, row, lw=1.2, color=CMAP(norm(L)))
    ax[0].axhline(zero, color="0.4", ls="--", lw=1, label=f"Tone off ({zero:.1f})")
    for c in (0, 255):
        ax[0].axhline(c, color="0.75", lw=0.8)
    ax[0].set(xlabel="Pluto frequency (MHz)", ylabel="Icepi Zero ADC code", ylim=(-5, 260), title="(a) ADC code against frequency, every Pluto level")
    ax[0].secondary_yaxis("right", functions=(lambda c: (c - A0) / A1, lambda v: A0 + A1 * v)).set_ylabel("Stage output (V)")
    ax[0].legend(loc="upper left", fontsize=9.5)
    cb = fig.colorbar(ScalarMappable(norm, CMAP), ax=ax[0], pad=0.09, fraction=0.03)
    cb.set_label("Pluto level (dBm)")
    for i, j in enumerate(np.unique([np.argmin(np.abs(fs - x)) for x in np.linspace(*WIN, 5)])):   # five frequencies across the window
        ax[1].plot(levels, M[:, j], "o-", ms=4, lw=1, color=plt.cm.tab10(i))
        ax[1].annotate(f"{fs[j]:.0f} MHz", (levels[-1], M[-1, j]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax[1].set(xlabel="Pluto level (dBm)", ylabel="ADC code", title="(b) ADC code against Pluto level", xlim=(None, levels[-1] + 0.2 * (levels[-1] - levels[0] + 5)))
    for a_ in ax[1:3]:
        a_.xaxis.set_major_locator(plt.MaxNLocator(6, integer=True))
    sd_in = np.array([np.nanmedian(d["adc_sd"][on][lv == L]) for L in levels])
    ax[2].plot(levels, sd_in, "o-", ms=4, color="#1f4e9c", label="Within one record (median sd)")
    if len(passes) > 1:
        P = {p: np.array([[ad[(lv == L) & (fm == x) & (d["pass"][on] == p)].mean() if ((lv == L) & (fm == x) & (d["pass"][on] == p)).any() else np.nan
                           for x in fs] for L in levels]) for p in passes}
        S = np.array(list(P.values()))
        spread = np.where(np.isfinite(S).sum(0) > 1, np.nanstd(S, axis=0), np.nan)   # only cells read in two passes or more
        ax[2].plot(levels, [np.nanmedian(r) if np.isfinite(r).any() else np.nan for r in spread], "s-", ms=4, color="#d1495b", label="Between passes (median sd)")
    ax[2].set(xlabel="Pluto level (dBm)", ylabel="ADC codes", title="(c) Noise and repeatability")
    ax[2].legend(fontsize=8.5)
    s = np.isfinite(d["scope_out_v"]) & np.isfinite(d["adc_mean"])
    vv = np.array([-2.6, 2.6])
    ax[3].plot(d["scope_out_v"][s], d["adc_mean"][s], "o", ms=2, color="#1f4e9c", alpha=0.5, label="Each point")
    ax[3].plot(vv, A0 + A1 * vv, "k-", lw=1, label="4 Dec ADC fit")
    r = d["adc_mean"][s] - (A0 + A1 * d["scope_out_v"][s])
    ax[3].set(xlabel="Stage output on the scope (V)", ylabel="ADC code", title="(d) ADC against the scope")
    ax[3].legend(fontsize=8.5, loc="upper left")
    ax[3].text(0.97, 0.04, f"ADC − fit: {r.mean():+.2f} ± {r.std():.2f} codes\n{s.sum()} points", transform=ax[3].transAxes, **(BOX | dict(ha="right", va="bottom")))
    im = ax[4].imshow(M, aspect="auto", origin="lower", cmap="viridis", vmin=0, vmax=255, interpolation="nearest",
                 extent=(fs[0] - 0.5, fs[-1] + 0.5, -0.5, len(levels) - 0.5))
    fig.colorbar(im, ax=ax[4], pad=0.02).set_label("ADC code")
    ax[4].set_yticks(range(len(levels)), [f"{L:g}" for L in levels], fontsize=8)
    ax[4].axvline(WIN[0], color="w", lw=1), ax[4].axvline(WIN[1], color="w", lw=1)
    ax[4].set(xlabel="Pluto frequency (MHz)", ylabel="Pluto level (dBm)", title="(e) ADC code over level and frequency")
    for a_ in ax[:4]:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(f) Test setup")
    fig.suptitle(f"Phase detector to Icepi Zero ADC, Pluto {fs[0]:.0f}–{fs[-1]:.0f} MHz at {len(levels)} levels, {run['day']}", fontsize=14,
                 fontweight="bold", x=0.1, ha="left", y=0.985)
    span = " to ".join(time.strftime("%d %b %H:%M", time.localtime(t)) for t in d["t_unix"][[0, -1]])
    fig.text(0.1, 0.962, f"{len(passes)} pass{'es' if len(passes) != 1 else ''}, {span} · data: pd_opamp_fpga_adc/raw_data/{run['tag']}/points.csv",
             fontsize=9.5, color="0.35")
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
