"""The closed loop's two lookup tables, one figure per stage_runs.ICEPI_LUT_RUNS row: (a) frequency at the phase detector against
the Icepi Zero ADC code it gives (overnight sweep: every reading from `floor` dBm up, and their median), (b) VCO frequency against the
Icepi Zero DAC code that tunes it, on the same frequency axis; (c), (d) frequency per code and the spread of the readings, in MHz,
against the +/-2 MHz goal; (e), (f) the two combined: ADC code -> DAC code (volts in -> volts out) and frequency in -> frequency out
(the DAC clamps at its ends); (g), (h) both test setups. Writes the three tables as CSV.  python plot_lookup_tables_icepi_adc_and_dac_vco.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np

from stage_runs import HERE, ICEPI_LUT_RUNS, ICEPI_PD_RUNS, ICEPI_VCO_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

V0, LSB, GOAL = -3.918, 0.03071, 2.0                 # DAC volts at code 0 and per code (4 Dec); goal +/-2 MHz
A0, K = 126.54, 25.26                                # ADC code = A0 + K x volts at the ADC input (4 Dec fit)
PULSE = (1230, 2.35)                                 # MHz, MHz rms: one 680 ns pulse at -45 dBm (6 Dec)
BOX = dict(fontsize=9.5, linespacing=1.45, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.75"))
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})
read = lambda p: np.genfromtxt(p, delimiter=",", names=True, dtype=None, encoding=None)

for run in ICEPI_LUT_RUNS:
    if not all((RAW / run[k] / "points.csv").exists() for k in ("pd", "vco")):
        continue
    d = read(RAW / run["pd"] / "points.csv")
    d = d[(d["level_dbm"] != "off") & np.isfinite(d["adc_mean"])]                  # tone on, records not lost on the USB link
    d = d[d["level_dbm"].astype(float) >= run["floor"]]
    fd, code = d["freq_mhz"].astype(float), d["adc_mean"]
    f = np.unique(fd)
    R = [code[fd == x] for x in f]                                          # every reading (pass x level) at each frequency
    med, sd = np.array([np.median(r) for r in R]), np.array([np.std(r) for r in R])
    slope = np.gradient(med, f)
    good = np.flatnonzero(slope >= run["keep"] * np.median(slope[slope > 0.5 * slope.max()]))
    a, b = max(np.split(good, np.flatnonzero(np.diff(good) > 1) + 1), key=len)[[0, -1]]
    F0, F1 = f[a], f[b]                                                     # readable stretch
    adc = np.arange(np.ceil(med[a]), np.floor(med[b]) + 1)
    lut1 = np.c_[adc, np.interp(adc, med[a:b + 1], f[a:b + 1]), 1 / np.interp(adc, med[a:b + 1], slope[a:b + 1])]

    v = read(RAW / run["vco"] / "points.csv")
    dac = np.unique(v["dac_code"])
    V = [v["f_hz"][v["dac_code"] == c] / 1e6 for c in dac]
    fv, sv = np.array([x.mean() for x in V]), np.array([x.std() for x in V])
    lut2 = np.c_[dac, V0 + LSB * dac, fv, sv * 1e3]
    out = np.round(np.interp(lut1[:, 1], fv, dac))                          # nearest DAC code; np.interp clamps at the VCO's ends
    lut3 = np.c_[lut1[:, :2], out, np.interp(out, dac, fv)]
    err = lut3[:, 3] - lut3[:, 1]
    for name, T, fmt, head in ((run["csv"][0], lut1, ("%d", "%.2f", "%.3f"),
                                f"# median of {run['pd']} at >= {run['floor']} dBm, readable {F0:g}-{F1:g} MHz\nadc_code,freq_mhz,mhz_per_code"),
                               (run["csv"][1], lut2, ("%d", "%.3f", "%.4f", "%.1f"), f"# mean of {run['vco']}\ndac_code,vt_v,freq_mhz,sd_khz"),
                               (run["csv"][2], lut3, ("%d", "%.2f", "%d", "%.2f"), "# the two tables above combined\nadc_code,freq_in_mhz,dac_code,freq_out_mhz")):
        np.savetxt(HERE / name, T, fmt=fmt, delimiter=",", comments="", header=head)

    fig = plt.figure(figsize=(13, 19))
    gs = fig.add_gridspec(5, 2, height_ratios=[4.2, 2.6, 3.6, 0.6, 0.6], hspace=0.55, wspace=0.26, top=0.91, bottom=0.02, left=0.08, right=0.97)
    ax = [fig.add_subplot(gs[r, c]) for r in range(3) for c in range(2)]
    ax[1].sharey(ax[0])
    for a_ in ax[:2]:
        a_.axhspan(F0, F1, color="#d9ead3", lw=0, zorder=0)
    ax[0].plot(code, fd, ".", ms=1.5, color="#9ecae1", alpha=0.5, label=f"Each reading ({len(code)})")
    ax[0].plot(med, f, "-", lw=2, color="#08306b", label="Lookup table (median)")
    ax[0].text(0.03, 0.97, f"Readable: {F0:g}–{F1:g} MHz\n{1 / slope[a:b + 1].max():.1f}–{1 / slope[a:b + 1].min():.1f} MHz per code",
               transform=ax[0].transAxes, ha="left", va="top", **BOX)
    ax[0].set(xlim=(0, 255), ylim=(700, 1400), xlabel="Icepi Zero ADC code", ylabel="Frequency (MHz)",
              title="(a) Phase detector → ADC code")
    ax[0].legend(loc="lower right", markerscale=6, fontsize=9.5)
    ax[1].plot(dac, fv, "-", lw=2, color="#a50f15", label="Lookup table (mean of 5 passes)")
    ax[1].text(0.03, 0.97, f"VCO reaches {fv.min():.0f}–{fv.max():.0f} MHz\nVt {lut2[0, 1]:.2f}–{lut2[-1, 1]:.2f} V: the band\nneeds a higher Vt",
               transform=ax[1].transAxes, ha="left", va="top", **BOX)
    ax[1].set(xlim=(140, 256), xlabel="Icepi Zero DAC code", title="(b) DAC code → VCO frequency")
    ax[1].tick_params(labelleft=True)
    ax[1].secondary_xaxis("top", functions=(lambda c: V0 + LSB * c, lambda u: (u - V0) / LSB)).set_xlabel("VCO tuning voltage Vt (V)")
    ax[1].legend(loc="lower right", fontsize=9.5)
    ax[2].semilogy(f, 1 / np.clip(slope, 1e-3, None), "-", color="#08306b", lw=1.6, label="Frequency per ADC code")
    ax[2].semilogy(f, sd / np.clip(slope, 1e-3, None), "-", color="#6baed6", lw=1.2, label="Spread of the readings, 1 sd")
    ax[2].plot(*PULSE, "D", color="#d1495b", ms=7, label="One 680 ns pulse, rms (6 Dec)")
    ax[2].axvspan(F0, F1, color="#d9ead3", lw=0, zorder=0)
    ax[2].set(xlim=(f[0], f[-1]), ylim=(1e-2, 100), xlabel="Frequency at the phase detector (MHz)", ylabel="MHz",
              title="(c) Phase detector table: resolution")
    ax[3].semilogy((fv[1:] + fv[:-1]) / 2, np.diff(fv), "-", color="#a50f15", lw=1.6, label="Frequency per DAC code")
    ax[3].semilogy(fv, sv, "-", color="#fc9272", lw=1.2, label="Spread between passes, 1 sd")
    ax[3].set(xlim=(fv[0], fv[-1]), ylim=(1e-3, 100), xlabel="VCO frequency (MHz)", ylabel="MHz", title="(d) VCO table: resolution")
    for a_, loc in zip(ax[2:4], ("lower right", "center right")):
        a_.axhline(GOAL, color="0.3", ls="--", lw=1, label="Goal ±2 MHz")
        a_.legend(loc=loc, fontsize=9)
    pinned = (out == dac.max()).sum()
    ax[4].plot(lut3[:, 0], lut3[:, 2], "-", lw=2, color="#54278f")
    ax[4].text(0.03, 0.06, f"{pinned} of {len(out)} codes pinned at DAC {dac.max()}\n(the VCO's top, {fv.max():.0f} MHz)",
               transform=ax[4].transAxes, ha="left", va="bottom", **BOX)
    ax[4].set(xlim=(0, 255), ylim=(dac.min() - 4, dac.max() + 8), xlabel="Icepi Zero ADC code", ylabel="Icepi Zero DAC code",
              title="(e) Combined: ADC code → DAC code")
    ax[4].secondary_xaxis("top", functions=(lambda c: (c - A0) / K, lambda u: A0 + K * u)).set_xlabel("ADC input (V)")
    ax[4].secondary_yaxis("right", functions=(lambda c: V0 + LSB * c, lambda u: (u - V0) / LSB)).set_ylabel("Vt (V)")
    x = np.array([F0, F1])
    ax[5].fill_between(x, x - GOAL, x + GOAL, color="0.8", lw=0, label="Goal: out = in ± 2 MHz")
    ax[5].plot(x, x, "--", color="0.3", lw=1)
    ax[5].plot(lut3[:, 1], lut3[:, 3], "-", lw=2, color="#54278f", label="Combined table, as wired now")
    ax[5].text(0.97, 0.06, f"Out − in: {err.min():+.0f} to {err.max():+.0f} MHz", transform=ax[5].transAxes, ha="right", va="bottom", **BOX)
    ax[5].set(xlim=(F0 - 10, F1 + 10), ylim=(700, 1400), xlabel="Frequency in, at the phase detector (MHz)",
              ylabel="Frequency out, VCO (MHz)", title="(f) Combined: frequency in → frequency out")
    ax[5].legend(loc="upper left", fontsize=9.5)
    for a_ in ax:
        a_.grid(alpha=0.25)
    pd_run, vco_run = (next(r for r in rows if r["tag"] == run[k]) for rows, k in ((ICEPI_PD_RUNS, "pd"), (ICEPI_VCO_RUNS, "vco")))
    wiring.draw(fig.add_subplot(gs[3, :]), pd_run["wiring"], f"(g) Phase detector setup, {pd_run['day']}")
    wiring.draw(fig.add_subplot(gs[4, :]), vco_run["wiring"], f"(h) VCO setup, {vco_run['day']}")
    fig.suptitle("Lookup tables for the closed loop: phase detector → Icepi Zero ADC → DAC → VCO", fontsize=14,
                 fontweight="bold", x=0.08, ha="left", y=0.988)
    fig.text(0.08, 0.968, f"(a), (c): overnight sweep, every pass and Pluto level {run['floor']} to {max(pd_run['levels'])} dBm; green: readable stretch. "
             f"(b), (d): 5 up/down passes, SSA3021X.\nData: pd_opamp_fpga_adc/raw_data/{run['pd']}/ and {run['vco']}/",
             fontsize=9.5, color="0.35", va="top", linespacing=1.5)
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"], *run["csv"], f"readable {F0:g}-{F1:g} MHz, ADC {lut1[0, 0]:.0f}-{lut1[-1, 0]:.0f}; VCO {fv.min():.2f}-{fv.max():.2f} MHz")
