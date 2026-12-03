"""Summarize and plot CGR-only staircase sweeps (test_c_30nov/cmp_cgr_only.py sweep).

    python3 plot_cmp_cgr.py data/cmp_cgr_sweep_A.csv [data/cmp_cgr_sweep_B.csv ...] --out data/cmp_cgr_sweeps.png

IN+ - IN- is estimated from the code: the DMM gave IN+ - IN- = DIFF0 at code CODE0 (30 Nov,
J1 1.096 V, J3 1.207 V), and C2BJ0VL moves 1.868 mV per code. Warm-up drift adds a few mV.
"""
import argparse
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CODE0, DIFF0, MV_PER_CODE = 2750, -111.0, 1.8679


def load(path):
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        r["d_mv"] = DIFF0 + (int(r["code"]) - CODE0) * MV_PER_CODE
        for k in ("out_diff", "out_cm", "out_rms_mv", "frac_low", "frac_mid", "frac_high"):
            r[k] = float(r[k])
    return rows


def edges(rows, direction):
    """First step (in sweep order) that is not LOW, and first that is HIGH (up); mirror for down."""
    seq = [r for r in rows if r["dir"] == direction]
    if direction == "up":
        a = next((r["d_mv"] for r in seq if r["state"] != "LOW"), None)
        b = next((r["d_mv"] for r in seq if r["state"] == "HIGH"
                  and all(x["state"] == "HIGH" for x in seq[seq.index(r):])), None)
    else:
        a = next((r["d_mv"] for r in seq if r["state"] != "HIGH"), None)
        b = next((r["d_mv"] for r in seq if r["state"] == "LOW"
                  and all(x["state"] == "LOW" for x in seq[seq.index(r):])), None)
    return a, b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--out", default="data/cmp_cgr_sweeps.png")
    a = ap.parse_args()
    fig, ax = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
    for i, p in enumerate(a.csv):
        rows = load(p)
        name = p.split("_sweep_")[-1].replace(".csv", "")
        n = {s: sum(r["state"] == s for r in rows) for s in ("LOW", "HIGH", "MID", "MIXED")}
        up, dn = edges(rows, "up"), edges(rows, "down")
        fmt = lambda v: "never" if v is None else f"{v:+.0f} mV"  # noqa: E731
        print(f"{name}: {n}  up: leaves LOW at {fmt(up[0])}, clean HIGH from {fmt(up[1])};  "
              f"down: leaves HIGH at {fmt(dn[0])}, clean LOW from {fmt(dn[1])}")
        for d, ls in (("up", "-"), ("down", "--")):
            s = [r for r in rows if r["dir"] == d]
            x = [r["d_mv"] for r in s]
            ax[0].plot(x, [1e3 * r["out_diff"] for r in s], ls, color=f"C{i}", lw=1.4,
                       label=f"{name} {d}")
            ax[1].plot(x, [r["frac_mid"] + 0.5 * (1 - r["frac_low"] - r["frac_high"] - r["frac_mid"]) for r in s],
                       ls, color=f"C{i}", lw=1.4)
    ax[0].set_ylabel("OUT+ − OUT− mean (mV, CGR)")
    ax[0].axhline(0, color="0.6", lw=0.8)
    ax[0].legend(fontsize=8, ncol=3)
    ax[0].set_title("CGR-only staircase, 30 Nov 2026 (no scope; CGR-201 sees ≲5 MHz: oscillation reads as 'mid')")
    ax[1].set_ylabel("fraction of samples in between")
    ax[1].set_xlabel("IN+ − IN− (mV, from DMM at start + code steps)")
    for x in ax:
        x.grid(alpha=0.3)
        x.axvline(0, color="0.6", lw=0.8)
    fig.tight_layout()
    fig.savefig(a.out, dpi=130)
    print("saved", a.out)


if __name__ == "__main__":
    main()
