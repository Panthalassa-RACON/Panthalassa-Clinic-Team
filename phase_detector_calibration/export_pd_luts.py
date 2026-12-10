"""One lookup-table CSV per phase detector setup (the two older setups and every row of pd_runs.RUNS), for the PCB design and
ALL_RESULTS.md. Per Pluto frequency: the lookup curve (Sorin's method, as plot_pd_x_uncertainty.py: the median of every reading
of every level down to -58 dBm, where the amplifiers are railed; all levels if none reach it) and the median of each level's passes.
Writes lut_per_setup/pd_lut_<tag>.csv and lut_per_setup/index.csv (one line per setup). Usage: python export_pd_luts.py"""
import csv
import json
from pathlib import Path

import numpy as np

import pd_runs as R
from plot_pd_x_uncertainty import RAILED, grid, measure, runs

HERE = Path(__file__).resolve().parent
OUT = HERE / "lut_per_setup"
DL = {r["tag"]: r for r in R.RUNS} | {"cable_C_1nov": dict(dl="10.6 (C about 12 cm, not re-measured)"), "cable_E_small_pads_14nov": dict(dl=7.6)}


def table(rows, L):
    """f (every frequency any level has), lookup curve, and one column per level (median over that level's passes; NaN where absent)."""
    per = {w: grid(rows, (w,)) for w in L}
    f = np.array(sorted(set().union(*[set(g[0]) for g in per.values()])))
    at = lambda g: np.array([dict(zip(g[0], np.nanmedian(g[2], 0))).get(x, np.nan) for x in f])   # only where measured, never interpolated
    top = [w for w in L if w >= RAILED] or list(L)
    return f, at(grid(rows, tuple(top))), np.array([at(g) for g in per.values()]), top


def plot(index):
    """One panel per setup: every level's median (thin) and the lookup curve (thick); shaded = longest window with total width <= 4 MHz."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import wiring
    fig = plt.figure(figsize=(20, 17))
    gs = fig.add_gridspec(6, 3, height_ratios=[1] * 5 + [0.32])
    for k, r in enumerate(index):
        a = fig.add_subplot(gs[k // 3, k % 3])
        D = list(csv.DictReader(open(OUT / r[8])))
        f = np.array([float(d["freq_mhz"]) for d in D])
        val = lambda c: np.where(np.r_[False, np.diff(f) > 30], np.nan, [float(d[c]) if d[c] else np.nan for d in D])   # no line across gaps > 30 MHz
        for c in list(D[0])[2:]:
            a.plot(f, val(c), lw=0.6, alpha=0.6, label=c[6:].replace("dbm", " dBm"))
        a.plot(f, val(list(D[0])[1]), "k", lw=1.4, label="lookup (median, railed levels)")
        if r[7]:
            lo, hi = map(float, r[7].split(" ")[0].split("-"))
            a.axvspan(lo, hi, color="#2ca02c", alpha=0.15, label=f"{lo:g}-{hi:g} MHz: total width <= 4 MHz")
        a.set_title(f"{r[0]}: RF - LO arm {str(r[2]).split(' (')[0]}{'' if r[2] == 'not measured' else ' cm'}, pads {r[3]}", fontsize=10)
        a.set(xlim=(600, 1600), xlabel="Pluto frequency (MHz)" if k // 3 == 4 else "", ylabel="detector output (mV)")
        a.grid(alpha=0.3)
        a.legend(fontsize=6, loc="best", ncol=2)
    wiring.draw(fig.add_subplot(gs[5, :]), ["Pluto TX\n-36 to -89 dBm", "ZX60-P103LN+ / P162LN+\nchain (per run)", "ZFRSC-42-S+\nsplitter",
                                             ["LO arm (per panel)", "RF arm (per panel)"], "ZX05-30W-S+", "IF -> SDS1104X-E CH1"],
                "Wiring common to every setup; arms, pads and amplifiers per panel (pd_runs.py)")
    fig.suptitle("Phase detector lookup curve for every bench setup, 1 Nov - 20 Nov 2026", y=0.995)
    fig.tight_layout()
    fig.savefig(OUT / "pd_lut_every_setup_detector_mv_vs_frequency_1nov_20nov2026.png", dpi=90)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    D, index = R.rows(), []
    for name, rows, L, _, _, png in runs(D):
        tag = png[len("pd_x_uncertainty_"):-4]
        f, lut, cols, top = table(rows, L)
        with open(OUT / f"pd_lut_{tag}.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["freq_mhz", f"lookup_mv_median_{max(top):.0f}_to_{min(top):.0f}dbm", *[f"mv_at_{x:.0f}dbm" for x in L]])
            w.writerows([f"{a:g}", *[f"{v:.3f}" if np.isfinite(v) else "" for v in (b, *c)]] for a, b, c in zip(f, lut, cols.T))
        win = measure(rows, tuple(top))[5] if len(top) > 1 else (0, np.nan, np.nan)
        run = DL.get(tag, {})
        index.append([tag, name, run.get("dl") if run.get("dl") is not None else "not measured", run.get("pads", "3 dB LO / 6 dB RF" if "small_pads" in tag else "none"), " / ".join(f"{x:.0f}" for x in L),
                      f"{f.min():g}-{f.max():g}", f"{len(rows)}", f"{win[1]:g}-{win[2]:g} ({win[0]:g} MHz)" if win[0] else "", f"pd_lut_{tag}.csv", png])
    with open(OUT / "index.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "setup", "rf_minus_lo_arm_cm", "pads", "pluto_levels_dbm", "freq_range_mhz", "readings", "longest_window_total_width_le_4mhz_railed_levels", "lut_file", "uncertainty_plot"])
        w.writerows(index)
    plot(index)
    print(json.dumps([r[0] for r in index]))
