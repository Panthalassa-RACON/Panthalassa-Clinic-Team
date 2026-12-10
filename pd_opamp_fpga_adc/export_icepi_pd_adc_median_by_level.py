"""Median Icepi Zero ADC code per Pluto level and frequency over all passes of the 5-6 Dec overnight sweep, one column per level,
so the full-resolution phase detector -> ADC table is on GitHub (the raw points.csv, 6 MB, stays on the clinic computer).
Usage: python export_icepi_pd_adc_median_by_level.py -> pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw_data" / "20261205_pd_pluto_levels_opa2356_icepi_adc" / "points.csv"
R = [r for r in csv.DictReader(open(RAW)) if r["level_dbm"] != "off"]
L = sorted({float(r["level_dbm"]) for r in R}, reverse=True)
F = sorted({float(r["freq_mhz"]) for r in R})
cell = {}
for r in R:
    cell.setdefault((float(r["level_dbm"]), float(r["freq_mhz"])), []).append(float(r["adc_mean"]))
off = np.median([float(r["adc_mean"]) for r in csv.DictReader(open(RAW)) if r["level_dbm"] == "off"])
with open(HERE / "pd_icepi_adc_code_median_by_pluto_level_and_frequency_5dec2026.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    fh.write(f"# median over passes of each record's mean ADC code; tone off median {off:.2f}; source {RAW.relative_to(HERE).as_posix()} (clinic computer)\n")
    w.writerow(["freq_mhz", *[f"adc_at_{l:.0f}dbm" for l in L], *[f"n_at_{l:.0f}dbm" for l in L]])
    w.writerows([f"{f:g}", *[f"{np.median(cell[l, f]):.2f}" if (l, f) in cell else "" for l in L], *[len(cell.get((l, f), [])) for l in L]] for f in F)
print(len(F), "frequencies,", len(L), "levels")
