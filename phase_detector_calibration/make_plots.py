"""Redraw every phase detector plot from the CSVs.
  python make_plots.py            once
  python make_plots.py --watch    again whenever a data file changes
The website builds itself on GitHub from the committed plots (since 9 Dec 2026): commit the plots by hand, by name."""
import subprocess as sp
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = [HERE / "pd_dither_14nov.csv", HERE / "pd_overnight_13nov.log", HERE / "amp_chain_18nov.csv", HERE / "amp_chain_18nov.log", HERE / "amp_ramp_18nov.csv",
        *HERE.glob("arm_probe_*_18nov.csv"), *HERE.glob("arm_probe_18nov.log"), *HERE.glob("pd_*_18nov.log"), *HERE.glob("pd_*_19nov.log"), HERE / "pd_zoom_readings_18nov.csv"]
JOBS = ["plot_amp_chain.py", "plot_pd_hd_night.py", "plot_pd_ifs.py", "plot_pd_vs_pluto_level.py", "plot_pd_all_config.py", "plot_pd_key.py", "plot_day_summary.py", "plot_pd_repeats.py", "plot_pd_x_uncertainty.py", "plot_pd_design_limits.py", "plot_pd_furuno_link_budget.py", "plot_pd_level_response.py", "plot_pd_theory.py"]


def once():
    for j in JOBS:
        r = sp.run([sys.executable, j], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"{j}: {'ok' if r.returncode == 0 else 'FAILED ' + r.stderr.strip().splitlines()[-1]}")


if __name__ == "__main__":
    watch, seen = "--watch" in sys.argv, 0
    while True:
        m = max(p.stat().st_mtime for p in DATA if p.exists())
        if m != seen:
            seen = m
            once()
        if not watch:
            break
        time.sleep(300)
