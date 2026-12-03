"""Plots for the 30 Nov CGR-only sweeps: each sweep on its own, then against every scope-era sweep.

    python3 plot_cmp_cgr_compare.py

Writes data/cmp_cgr_sweeps_separate_20261130.png and data/cmp_cgr_vs_scope_20261130.png.

x axis = IN+ - IN-:
  - CGR-only sweeps: DMM at the board before the sweeps (J1 1.096 V, J3 1.207 V -> -111 mV at code 2750)
    plus 1.868 mV per code (C2BJ0VL calibration). Uncertainty: a few mV (DMM, CGR warm-up drift).
  - Scope-era sweeps: scope CH1 - CH2 means, as recorded (19 Nov sweeps 4-5 had no CH1 and are left out).
"in between" = a step whose output is neither >99 % LOW nor >99 % HIGH.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
import glob  # noqa: E402
import json  # noqa: E402

# (code0, IN+ - IN- at code0 in mV, mV per code)
CAL_START = (2750, -111.0, 1.8679)  # DMM J1/J3 before the first sweeps, 19 Nov slope (CGRs still warming up)
_b = json.load(open(os.path.join(D, "cmp_board_cal_20261130.json")))
CAL_BOARD = (_b["code0"], _b["diff_mv_at_code0"], _b["diff_mv_per_code"])  # direct J2-J4 DMM, CGRs warm

FIRST = ["cmp_cgr_sweep_20261130_144747.csv", "cmp_cgr_sweep_20261130_145953.csv", "cmp_cgr_sweep_20261130_151158.csv"]
RERUN = sorted(os.path.basename(f) for f in glob.glob(os.path.join(D, "cmp_cgr_sweep_20261130_*.csv"))
               if os.path.basename(f) > FIRST[-1])
lab = lambda f: f"30 Nov {f[-10:-8]}:{f[-8:-6]}"  # noqa: E731
CGR = [(f, lab(f), CAL_START) for f in FIRST] + [(f, lab(f) + " recal.", CAL_BOARD) for f in RERUN]
SCOPE = [("cmp_sweep_20261119_122720.csv", "19 Nov 12:27"), ("cmp_sweep_20261119_123216.csv", "19 Nov 12:32"),
         ("cmp_sweep_20261123_142549.csv", "23 Nov 14:25"), ("cmp_sweep_20261123_150456.csv", "23 Nov 15:04"),
         ("cmp_sweep_20261123_150934.csv", "23 Nov 15:09"), ("cmp_sweep_20261123_151822.csv", "23 Nov 15:18"),
         ("cmp_sweep_20261123_153128.csv", "23 Nov 15:31"), ("cmp_sweep_20261123_154607.csv", "23 Nov 15:46"),
         ("cmp_sweep_20261123_155121.csv", "23 Nov 15:51"), ("cmp_sweep_20261123_155549.csv", "23 Nov 15:55"),
         ("cmp_sweep_20261123_172916.csv", "23 Nov 17:29"), ("cmp_sweep_20261123_173336.csv", "23 Nov 17:33"),
         ("cmp_sweep_20261123_173752.csv", "23 Nov 17:37"), ("cmp_sweep_20261123_202640.csv", "23 Nov 20:26"),
         ("cmp_sweep_20261124_104048.csv", "24 Nov 10:40"), ("cmp_sweep_20261124_105143.csv", "24 Nov 10:51"),
         ("cmp_sweep_20261124_105955.csv", "24 Nov 10:59")]
CLEAN = ("LOW", "HIGH")


def load(name, cal):
    rows = list(csv.DictReader(open(os.path.join(D, name))))
    for r in rows:
        r["x"] = cal[1] + (int(r["code"]) - cal[0]) * cal[2] if cal else float(r["diff_in_mv"])
        r["y"] = 1e3 * float(r["out_diff"])
        r["mid"] = 1 - float(r["frac_low"]) - float(r["frac_high"])
    return rows


def separate(runs, out_name, title):
    fig, axs = plt.subplots(2, len(runs), figsize=(4.7 * len(runs), 7), sharey="row", squeeze=False)
    for k, (name, lab, cal) in enumerate(runs):
        rows = load(name, cal)
        for d, ls, c in (("up", "-", "C0"), ("down", "--", "C3")):
            s = [r for r in rows if r["dir"] == d]
            axs[0, k].plot([r["x"] for r in s], [r["y"] for r in s], ls, color=c, lw=1.5, marker=".", ms=3, label=d)
            axs[1, k].plot([r["x"] for r in s], [r["mid"] for r in s], ls, color=c, lw=1.5, marker=".", ms=3, label=d)
        bad = [r["x"] for r in rows if r["state"] not in CLEAN]
        for ax in axs[:, k]:
            ax.axvspan(min(bad), max(bad), color="orange", alpha=0.15, lw=0)
            ax.axvline(0, color="0.6", lw=0.8)
            ax.grid(alpha=0.3)
        axs[0, k].set_title(f"{lab}: in between {min(bad):+.0f} to {max(bad):+.0f} mV ({len(bad)} of {len(rows)} steps)",
                            fontsize=10.5)
        axs[1, k].set_xlabel("IN+ − IN− (mV)")
        # zoom inset-like second view: full range on top, the band on the bottom
        axs[1, k].set_xlim(-20, 40)
    axs[0, 0].set_ylabel("OUT+ − OUT−, 26 ms mean (mV, CGR)")
    axs[1, 0].set_ylabel("fraction of samples in between\n(zoom −20 to +40 mV)")
    axs[0, 0].legend(fontsize=9)
    fig.suptitle(title, fontsize=13)
    fig.tight_layout()
    out = os.path.join(D, out_name)
    fig.savefig(out, dpi=130)
    print("saved", out)


def compare():
    runs = [(n, l, None) for n, l in SCOPE] + list(CGR)
    fig, ax = plt.subplots(figsize=(13, 9))
    yt, yl = [], []
    for i, (name, lab, cgr) in enumerate(runs):
        rows = load(name, cgr)
        y = len(runs) - i
        for d, dy in (("up", 0.17), ("down", -0.17)):
            s = sorted((r for r in rows if r["dir"] == d), key=lambda r: r["x"])
            for r in s:
                col = "#2a78d6" if r["state"] == "LOW" else "#1f9d6b" if r["state"] == "HIGH" else "#d43c3c"
                ax.plot(r["x"], y + dy, "|", color=col, ms=7, mew=1.6)
        bad = [r["x"] for r in rows if r["state"] not in CLEAN]
        w = f"{max(bad) - min(bad):.0f} mV" if bad else "none"
        allbad = all(r["state"] not in CLEAN for r in rows if r["x"] > 60)
        yt.append(y)
        yl.append(f"{lab}{'  (CGR, no scope)' if cgr else ''}   [red span {w}{', never clean HIGH' if allbad else ''}]")
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=9)
    ax.axhline(len(CGR) + 0.5, color="k", lw=1)
    ax.axvline(0, color="0.5", lw=0.8)
    ax.set_xlabel("IN+ − IN− (mV)   [scope runs: scope CH1 − CH2;  CGR runs: DMM map + code steps (recal. = direct J2–J4 DMM, CGRs warm)]")
    ax.set_xlim(-120, 125)
    ax.grid(axis="x", alpha=0.3)
    ax.legend(handles=[Patch(color="#2a78d6", label="clean LOW"), Patch(color="#1f9d6b", label="clean HIGH"),
                       Patch(color="#d43c3c", label="in between (toggling / oscillating)")],
              loc="upper left", fontsize=9)
    ax.set_title("Every Test B staircase: where the output was not clean (each row: upper ticks = going up, lower = going down)\n"
                 "19–24 Nov: scope probes on all four nodes, grabber inputs;  30 Nov: no scope, coax inputs, CGR read-out",
                 fontsize=11)
    fig.tight_layout()
    out = os.path.join(D, "cmp_cgr_vs_scope_20261130.png")
    fig.savefig(out, dpi=130)
    print("saved", out)


if __name__ == "__main__":
    first = [r for r in CGR if r[2] is CAL_START]
    rerun = [r for r in CGR if r[2] is CAL_BOARD]
    separate(first, "cmp_cgr_sweeps_separate_20261130.png",
             "CGR-only staircases, 30 Nov 2026, first three (axis from the start DMM readings; CGRs still warming)")
    if rerun:
        separate(rerun, "cmp_cgr_sweeps_recal_20261130.png",
                 "CGR-only staircases, 30 Nov 2026, after recalibration (axis: direct J2–J4 DMM map, CGRs warm)")
    compare()
