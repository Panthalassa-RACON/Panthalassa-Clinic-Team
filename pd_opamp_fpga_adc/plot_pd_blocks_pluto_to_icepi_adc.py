"""Extra tests on the Pluto -> phase detector -> OPA2356 -> Icepi Zero ADC chain, one figure per stage_runs.ICEPI_PD_BLOCK_RUNS row with data:
(a) spectrum of the ADC at 25 MS/s with the tone off and on, (b) the same with the tone off at each Pluto LO frequency, (c) noise of the
averaged reading against averaging time (Allan deviation; right axis in MHz through the slope from (e)), (d) ADC code against Pluto level in
1 dB steps, (e) ADC code against frequency in 0.1 MHz steps, (f) the test setup. Presentation-ready.  python plot_pd_blocks_pluto_to_icepi_adc.py"""
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize

from line_spectrum import line_spectrum
from stage_runs import HERE, ICEPI_PD_BLOCK_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring  # noqa: E402

FS = 25e6                                                    # ADC samples per second at d = 0
CMAP = LinearSegmentedColormap.from_list("lo", ["#c6dbef", "#08306b"])
BOX = dict(ha="left", va="top", fontsize=9.5, linespacing=1.5, bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="0.75"))
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "legend.frameon": False})


def adev(R, ms):
    """Allan deviation of the mean over m samples, for each m in ms, rms over the records R."""
    return np.array([np.sqrt(np.mean([0.5 * np.mean(np.diff(r[:len(r) // m * m].reshape(-1, m).mean(1)) ** 2) for r in R])) for m in ms])


for run in ICEPI_PD_BLOCK_RUNS:
    out = RAW / run["tag"]
    if not (out / "freq_fine.npy").exists():
        continue
    B = {b["name"]: b for b in run["blocks"]}
    R = {n: np.load(out / f"{n}.npy").astype(float) for n in B}
    pts = lambda n: [p for p in B[n]["points"] for _ in range(B[n]["reps"])]      # point of every record
    sel = lambda n, p: R[n][[q == p for q in pts(n)]]

    ff = np.array([p[1] for p in pts("freq_fine")])
    ym = R["freq_fine"].mean(1)
    k, c0 = np.polyfit(ff, ym, 1)                                                    # ADC codes per MHz near 1205 MHz
    res = (ym - (k * ff + c0)) / k                                                   # MHz

    fig = plt.figure(figsize=(11, 15.5))
    gs = fig.add_gridspec(4, 1, height_ratios=[3, 3, 3, 0.9], hspace=0.42, top=0.925, bottom=0.04, left=0.09, right=0.95)
    ax = [fig.add_subplot(g) for i in range(2) for g in gs[i].subgridspec(1, 2, wspace=0.42)] + [fig.add_subplot(gs[2])]
    fq = np.fft.rfftfreq(16384, 1 / FS) / 1e6
    spectrum = lambda X: line_spectrum(X, FS)[1]
    lines = []
    for p, col, lab, short in ((("off", 1230), "0.45", "Tone off (LO 1229 MHz)", "Off"), ((-45, 1230), "#08306b", "1230 MHz, −45 dBm", "−45 dBm"),
                               ((-68, 1230), "#6baed6", "1230 MHz, −68 dBm", "−68 dBm")):
        s = spectrum(sel("full_rate", p))
        ax[0].semilogy(fq, s, lw=0.8, color=col, label=lab)
        j = np.argmax(s * (fq > 0.05))
        lines.append(f"{short}: {fq[j]:.3f} MHz, {s[j]:.2f}")
    ax[0].set(xlim=(0, 5), ylim=(1e-3, 300), xlabel="Frequency in the ADC record (MHz)", ylabel="Line amplitude (ADC codes)",
              title="(a) ADC spectrum at 25 MS/s, tone off and on")
    ax[0].legend(loc="upper right", fontsize=8.5)
    ax[0].text(0.03, 0.97, "Strongest line (codes)\n" + "\n".join(lines), transform=ax[0].transAxes, **(BOX | dict(fontsize=8)))
    los = [p[1] for p in B["ripple_vs_lo"]["points"]]
    norm = Normalize(min(los) - 1, max(los) - 1)
    top = []
    for f_ in los:
        s = spectrum(sel("ripple_vs_lo", ("off", f_)))
        ax[1].semilogy(fq, s, lw=0.8, color=CMAP(norm(f_ - 1)))
        top.append(s[np.abs(fq - 1.178) < 0.003].max())
    ax[1].text(0.03, 0.97, f"The same at every LO:\n1.178 MHz line {min(top):.2f}–{max(top):.2f} codes", transform=ax[1].transAxes, **(BOX | dict(fontsize=8)))
    fig.colorbar(ScalarMappable(norm, CMAP), ax=ax[1], pad=0.02).set_label("Pluto LO (MHz)")
    ax[1].set(xlim=(0, 5), ylim=(1e-3, 300), xlabel="Frequency in the ADC record (MHz)", ylabel="Line amplitude (ADC codes)",
              title="(b) Tone off, at each Pluto LO frequency")
    ms = 2 ** np.arange(0, 13)
    for n, p, col, lab in (("full_rate", ("off", 1230), "0.45", "Off, every sample (25 MS/s)"), ("long", ("off", 1230), "0.45", "Off, every 1024th sample"),
                           ("full_rate", (-45, 1230), "#08306b", "−45 dBm, every sample"), ("long", (-45, 1230), "#08306b", "−45 dBm, every 1024th")):
        ax[2].loglog(ms * 2 ** B[n]["d"] / FS, adev(sel(n, p), ms), "o-" if n == "long" else "-", ms=3, lw=1, color=col, label=lab)
    ax[2].axhline(abs(k), color="#d1495b", ls="--", lw=1, label="1 MHz")
    ax[2].axvline(680e-9, ymin=0.42, color="0.5", ls=":", lw=1.2)
    ax[2].text(800e-9, 0.97, "680 ns\n(one pulse)", transform=ax[2].get_xaxis_transform(), va="top", fontsize=8, color="0.35")
    ax[2].set(xlabel="Averaging time (s)", ylabel="Allan deviation (ADC codes)", title="(c) Noise of the averaged reading")
    ax[2].secondary_yaxis("right", functions=(lambda c: c / abs(k), lambda m: m * abs(k))).set_ylabel("MHz")
    ax[2].legend(loc="lower left", fontsize=7.5)
    lf = B["level_fine"]["points"]
    for i, f_ in enumerate(sorted({p[1] for p in lf})):
        L = [p[0] for p in lf if p[1] == f_]
        y = [sel("level_fine", (l_, f_)).mean() for l_ in L]
        ax[3].plot(L, y, "o-", ms=3, lw=1, color=plt.cm.tab10(i))
        ax[3].annotate(f"{f_} MHz", (L[0], y[0]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax[3].set(xlabel="Pluto level (dBm)", ylabel="ADC code", title="(d) ADC code against Pluto level, 1 dB steps", xlim=(None, max(p[0] for p in lf) + 5))
    ax[4].plot(ff, ym, "o", ms=2.5, color="#1f4e9c", alpha=0.6, label="Each record")
    ax[4].plot(ff, k * ff + c0, "k-", lw=1, label="Straight line")
    ax[4].set(xlabel="Pluto frequency (MHz)", ylabel="ADC code (record mean)", title="(e) ADC code against frequency, 0.1 MHz steps, −45 dBm")
    ax[4].legend(loc="lower right", fontsize=8.5)
    ax[4].text(0.02, 0.97, f"{k:.3f} codes per MHz ({1 / k:.2f} MHz per code)\nRecord minus line: {np.sqrt(np.mean(res ** 2)):.2f} MHz rms, "
               f"worst {np.abs(res).max():.2f} MHz\nRecord {16384 * 2 ** B['freq_fine']['d'] / FS * 1e3:.1f} ms, {B['freq_fine']['reps']} per step",
               transform=ax[4].transAxes, **BOX)
    for a_ in ax:
        a_.grid(alpha=0.25)
    wiring.draw(fig.add_subplot(gs[3]), run["wiring"], "(f) Test setup")
    fig.suptitle(f"Phase detector to Icepi Zero ADC: noise, ripple, level, fine steps, {run['day']}", fontsize=14, fontweight="bold",
                 x=0.09, ha="left", y=0.985)
    fig.text(0.09, 0.962, f"Data: pd_opamp_fpga_adc/raw_data/{run['tag']}/", fontsize=9.5, color="0.35")
    fig.savefig(HERE / run["png"], dpi=150)
    print("wrote", run["png"])
