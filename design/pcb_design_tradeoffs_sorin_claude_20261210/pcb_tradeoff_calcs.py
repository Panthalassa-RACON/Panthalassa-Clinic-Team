"""Every number and plot in README.md of this folder, from one table-driven script (Sorin's Claude, 10-11 Dec 2026). Not committed.
Inputs are the bench results in ALL_RESULTS.md, tagged in the tables below: M measured, D datasheet, C calculated, U assumption.
  python design/pcb_design_tradeoffs_sorin_claude_20261210/pcb_tradeoff_calcs.py        (about 1 min; writes the PNGs and numbers.md here)"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
rng = np.random.default_rng(20261210)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 12, "axes.titlelocation": "left", "legend.frameon": False, "savefig.dpi": 200})
C = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]      # fixed order, never cycled
out = []                                                                     # lines of numbers.md
say = lambda *a: (print(*a), out.append(" ".join(str(x) for x in a)))

# ---------------------------------------------------------------- inputs (tags as in ALL_RESULTS.md)
A_MV, TAU_BENCH, NOISE_MV = 183.0, 1.013e-9, 0.8   # cosine-fit amplitude and delay of pad10hfp2 [M]; scope reading noise per sample [M]
FLOOR = NOISE_MV / A_MV                             # reading noise as a fraction of the swing, per ADC sample [M, bench chain]
FS_ADC = 65e6                                       # AD9238 on the ECP5-2ADC-2DAC base board [D]
BANDS = {"9.3-9.5 GHz (team notes)": (9.3, 9.5), "9.2-9.5 GHz (ITU-R M.824-4)": (9.2, 9.5)}

# receive cascade at 9.4 GHz: (name, gain dB, noise figure dB, tag)
CASCADE = [("limiter HLM-20PSM", -1.76, 1.76, "M"), ("pad before LNA", None, None, "choice"),
           ("LNA ZX60-5123LN+", 22.0, 1.4, "D"), ("pad LNA to mixer", -3.0, 3.0, "C"),
           ("RF band-pass, 3 poles, Qu 200", -3.3, 3.3, "C"), ("RX mixer ZX05-14LH-S+", -7.7, 8.0, "D"),
           ("IF band-pass 1.0-1.2 GHz", -1.5, 1.5, "U"), ("IF amp ZX60-P162LN+", 22.5, 0.52, "D")]


def noise_figure(pad_db, cascade=None):
    """Friis cascade; returns system NF in dB at the antenna port."""
    f, g = 0.0, 1.0
    for i, (_, gdb, nf, _) in enumerate(cascade or CASCADE):
        gdb, nf = (-pad_db, pad_db) if gdb is None else (gdb, nf)
        f += 10 ** (nf / 10) - (i > 0) if i == 0 else (10 ** (nf / 10) - 1) / g
        g *= 10 ** (gdb / 10)
    return 10 * np.log10(f)


def noise_floor_dbm(pad_db, bw_hz=200e6):
    return -174 + 10 * np.log10(bw_hz) + noise_figure(pad_db)


# ---------------------------------------------------------------- 1. phase detector: delay against error and range
say("## 1. Phase detector delay\n")
taus = np.linspace(0.2e-9, 6e-9, 600)
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for j, (name, (lo, hi)) in enumerate(BANDS.items()):
    B = (hi - lo) * 1e9
    ok = taus < 1 / (2 * B)
    single = 1 / (2 * np.pi * A_MV * taus * 1e6 * np.cos(np.pi * taus * B))     # MHz of worst-case error per mV of reading error
    iq = 1 / (2 * np.pi * A_MV * taus * 1e6)
    ax[0].plot(taus[ok] * 1e9, single[ok], "-", color=C[j], lw=2, label=f"one mixer, {name.split(' (')[0]}")
    ax[0].plot(taus[taus < 0.75 / B] * 1e9, iq[taus < 0.75 / B], "--", color=C[j], lw=2, label=f"I/Q pair, {name.split(' (')[0]}")
    u = 0.8603                                                                   # solves u tan u = 1: best worst case for one mixer
    t_opt = u / (np.pi * B)
    ax[0].plot(t_opt * 1e9, 1 / (2 * np.pi * A_MV * t_opt * 1e6 * np.cos(u)), "o", color=C[j], ms=7)
    say(f"- {name}: one mixer, best delay {t_opt * 1e9:.3f} ns (worst-case slope {np.cos(u):.2f} of the centre slope, monotonic span "
        f"{1 / (2 * t_opt) / 1e6:.0f} MHz); I/Q pair with 25 % spare span: {0.75 / B * 1e9:.2f} ns, "
        f"{(0.75 / B) / (t_opt * np.cos(u)):.1f}x smaller worst-case error per mV")
    for t in (TAU_BENCH, 1.112e-9, t_opt):
        if t < 1 / (2 * B):
            say(f"  - one mixer, {t * 1e9:.3f} ns: worst case {1 / (2 * np.pi * A_MV * t * 1e6 * np.cos(np.pi * t * B)):.3f} MHz/mV, "
                f"swing over the band {2 * A_MV * np.sin(np.pi * t * B):.0f} mV pk-pk")
for t, lab in ((TAU_BENCH, "bench 1.013 ns"),):
    ax[0].axvline(t * 1e9, color="0.5", ls=":", lw=1)
    ax[0].text(t * 1e9 + 0.05, 0.03, lab, color="0.4", fontsize=9)
ax[0].set(xlabel="Delay difference between the arms τ (ns)", ylabel="Worst-case error per mV of noise (MHz/mV)",
          title="Sensitivity: longer delay, smaller error", ylim=(0, 2.5), xlim=(0, 6))
ax[0].legend(fontsize=9.5)
tt = taus * 1e9
ax[1].plot(tt, 1 / (2 * taus) / 1e6, "-", color="0.2", lw=2, label="one mixer: monotonic span 1/(2τ)")
ax[1].plot(tt, 1 / taus / 1e6, "--", color="0.2", lw=2, label="I/Q pair: unambiguous span 1/τ")
for j, (name, (lo, hi)) in enumerate(BANDS.items()):
    ax[1].axhline((hi - lo) * 1e3, color=C[j], lw=1.5, label=f"band {name.split(' (')[0]}")
ax[1].set(xlabel="Delay difference between the arms τ (ns)", ylabel="Frequency span read without ambiguity (MHz)",
          title="Range: longer delay, narrower span", ylim=(0, 1200), xlim=(0, 6))
ax[1].legend(fontsize=9.5)
fig.text(0.01, 0.005, f"Calculated: V = A cos(2πfτ + φ0), A = {A_MV:g} mV (pad10hfp2 fit, 20 Nov), band centred on the steepest point.",
         fontsize=9, color="0.35")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "pd_delay_vs_worst_case_error_and_span_one_mixer_and_iq_calc_20261210.png")

# quadrature condition for one mixer: 2π f_c τ + φ0 = (k + 1/2) π, φ0 from the bench fit
phi0 = -2.97
say("\n- One mixer needs the steepest point at the band centre: 2π f_c τ + φ0 = (k + ½)π. With the bench φ0 = −2.97 rad:")
for fc in (1.1e9, 0.86e9, 1.23e9):
    ks = [(k + 0.5 - phi0 / np.pi) / (2 * fc) for k in range(-1, 6)]
    say(f"  - f_c {fc / 1e9:.2f} GHz: τ = " + ", ".join(f"{t * 1e9:.3f}" for t in ks if 0.2e-9 < t < 3e-9) + " ns")

# ---------------------------------------------------------------- 2. Monte Carlo: one reply's frequency error against level
say("\n## 2. Frequency error of one reply against radar level (Monte Carlo, complex envelope at the IF)\n")
FS, B_IF, B_LIM = 2.4e9, 200e6, 900e6        # simulation rate; IF band-pass; limiting-chain bandwidth (700-1600 MHz) [D]
PULSES = (50e-9, 200e-9, 680e-9)               # shortest, the standard's break point, the Furuno's long pulse [M]
SETTLE = 20e-9                                 # first part of each pulse not averaged [U]
DESIGNS = (("one mixer, τ 1.37 ns", 1.369e-9, "single"), ("I/Q pair, τ 3.75 ns", 3.75e-9, "iq"))
SNRS = np.arange(0, 42.5, 2.5)
TRIALS = 1200


def one_reply_errors(T, tau, kind, snr_db):
    n = int(round((T - SETTLE + 2 * tau + 40e-9) * FS))
    df = rng.uniform(-B_IF / 2, B_IF / 2, TRIALS)[:, None]
    t = np.arange(n) / FS
    f = np.fft.fftfreq(n, 1 / FS)
    noise = (rng.standard_normal((TRIALS, n)) + 1j * rng.standard_normal((TRIALS, n)))
    noise = np.fft.ifft(np.fft.fft(noise) * (np.abs(f) <= B_IF / 2))
    noise *= np.sqrt(10 ** (-snr_db / 10) / np.mean(np.abs(noise) ** 2))
    x = np.exp(2j * np.pi * df * t) + noise
    y = np.fft.fft(x / np.abs(x)) * (np.abs(f) <= B_LIM / 2)            # hard limiter, then the chain's bandwidth
    z = np.fft.ifft(y) * np.conj(np.fft.ifft(y * np.exp(-2j * np.pi * f * tau)))
    keep = slice(int(20e-9 * FS) + int(tau * FS), n - int(20e-9 * FS))  # drop the FFT wrap-around
    zbar = z[:, keep].mean(1)                                           # noise-free: exp(j 2π Δf τ), amplitude 1
    nadc = max(1, int((T - SETTLE) * FS_ADC))
    zbar += (rng.standard_normal(TRIALS) + 1j * rng.standard_normal(TRIALS)) * FLOOR / np.sqrt(nadc)
    est = (np.arcsin(np.clip(zbar.imag, -1, 1)) if kind == "single" else np.angle(zbar)) / (2 * np.pi * tau)
    return est - df[:, 0]


res = {}
for T in PULSES:
    for name, tau, kind in DESIGNS:
        res[T, name] = np.array([np.percentile(np.abs(one_reply_errors(T, tau, kind, s)), 95) for s in SNRS]) / 1e6

PAD = 3
nf_lines = {p: noise_figure(p) for p in (0, 3, 6, 10)}
say("- System noise figure at the antenna port (cascade table above): " + ", ".join(f"pad {p} dB → {v:.1f} dB" for p, v in nf_lines.items()))
say("- Noise floor in 200 MHz at the antenna port: " + ", ".join(f"pad {p} dB → {noise_floor_dbm(p):.1f} dBm" for p in nf_lines))
fig, ax = plt.subplots(figsize=(10.5, 6))
p_ant = SNRS + noise_floor_dbm(PAD)
ax.axvspan(-50.5, -45.5, color="#d9ead3", lw=0, zorder=0, label="Furuno at the 14 km horizon")
for i, T in enumerate(PULSES):
    for name, tau, kind in DESIGNS:
        e = res[T, name]
        ax.semilogy(p_ant, e, "-" if kind == "single" else "--", color=C[i], lw=2, label=f"{name}, {T * 1e9:.0f} ns pulse")
        ok = np.flatnonzero(e <= (1.5 if T >= 200e-9 else 3.5))
        say(f"  - {T * 1e9:.0f} ns, {name}: 95 % within {'±1.5' if T >= 200e-9 else '±3.5'} MHz from "
            f"{(p_ant[ok[0]] if len(ok) else np.nan):.1f} dBm at the antenna (SNR {SNRS[ok[0]] if len(ok) else np.nan} dB in 200 MHz); "
            f"floor {e[-1]:.2f} MHz at {SNRS[-1]:.0f} dB")
for lim in (1.5, 3.5):
    ax.axhline(lim, color="0.3", ls=":", lw=1)
    ax.text(p_ant[-1], lim * 1.07, f"±{lim} MHz", ha="right", fontsize=9, color="0.3")
ax.set(xlabel=f"Radar level at the antenna port (dBm), {PAD} dB pad before the LNA",
       ylabel="Frequency error, 95 % of replies (MHz)", title="One reply's frequency error, theory with the bench's reading noise")
ax.legend(fontsize=9, ncol=2, loc="upper right")
fig.text(0.01, 0.005, f"Monte Carlo: tone + noise (200 MHz) → limiter → delay τ → mixer → pulse mean. NF {noise_figure(PAD):.1f} dB; "
         f"reading noise {FLOOR * 100:.2f} % of swing per 65 MS/s sample (bench).", fontsize=9, color="0.35")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "one_reply_frequency_error_vs_radar_level_one_mixer_and_iq_monte_carlo_calc_20261210.png")

# ---------------------------------------------------------------- 3. frequency plan: where LO, image and spurs land for each IF
say("\n## 3. Frequency plan for each IF choice (low-side LO, LO = 9.3 GHz − IF low edge, 200 MHz band)\n")
IFS = [("1.0–1.2 GHz (decided 9 Dec)", 1.0), ("1.13–1.33 GHz (bench, LO 8170)", 1.13), ("0.76–0.96 GHz (VCO at low Vt)", 0.76),
       ("0.4–0.6 GHz (IC limiters)", 0.4), ("2.0–2.2 GHz (high IF)", 2.0)]
cheb = {2: [1.3403, 1.3348], 3: [1.0316, 1.1474, 1.0316], 4: [1.1088, 1.3062, 1.7704, 0.8181],
        5: [1.1468, 1.3712, 1.9750, 1.3712, 1.1468], 6: [1.1681, 1.4039, 2.0562, 1.5170, 1.9029, 0.8618]}   # 0.1 dB ripple g-values


def stop_db(n, f, f1, f2):
    f0, fbw = np.sqrt(f1 * f2), (f2 - f1) / np.sqrt(f1 * f2)
    w = abs(f / f0 - f0 / f) / fbw
    eps2 = 10 ** 0.01 - 1
    return 10 * np.log10(1 + eps2 * np.cosh(n * np.arccosh(w)) ** 2) if w > 1 else 0.0


def order(f, f1, f2, need):
    return next((n for n in cheb if stop_db(n, f, f1, f2) >= need), 99)


def loss_db(n, f1, f2, qu):
    return 4.343 * sum(cheb[n]) / ((f2 - f1) / np.sqrt(f1 * f2) * qu) if n in cheb else np.nan


rows = []
fig, ax = plt.subplots(figsize=(13, 5.2))
for r, (lab, ifl) in enumerate(IFS):
    lo = 9.3 - ifl
    img = (lo - ifl - 0.2, lo - ifl)
    h2 = (lo + 2 * ifl, lo + 2 * ifl + 0.4)
    half = (lo + ifl / 2, lo + ifl / 2 + 0.1)                           # RX spur 2RF − 2LO = IF
    y = len(IFS) - 1 - r
    ax.barh(y, 0.2, left=9.3, height=0.5, color=C[2], label="radar band" if r == 0 else None)
    ax.barh(y, 0.1, left=9.2, height=0.5, color=C[2], alpha=0.35, label="ITU extension 9.2–9.3 GHz" if r == 0 else None)
    ax.barh(y, img[1] - img[0], left=img[0], height=0.5, color=C[3], label="RX image = TX unwanted sideband" if r == 0 else None)
    ax.barh(y, h2[1] - h2[0], left=h2[0], height=0.5, color=C[4], label="LO + 2 × VCO" if r == 0 else None)
    ax.barh(y, half[1] - half[0], left=half[0], height=0.5, color=C[1], label="RX half-IF spur" if r == 0 else None)
    ax.plot([lo, lo], [y - 0.32, y + 0.32], color="0.1", lw=3, label="LO" if r == 0 else None)
    need_img, need_lo = order(img[1], 9.3, 9.5, 50), order(lo, 9.3, 9.5, 40)
    n = max(need_img, need_lo)
    rows.append((lab, lo, ifl, img, n, [loss_db(n, 9.3, 9.5, q) for q in (60, 200, 1000)], stop_db(3, lo, 9.3, 9.5)))
ax.set_yticks(range(len(IFS)), [lab for lab, _ in IFS][::-1])
ax.set(xlabel="Frequency (GHz)", xlim=(6.4, 11.6), title="Where the LO, the image and the mixer products land, for each IF band")
ax.legend(fontsize=9, ncol=6, loc="upper center", bbox_to_anchor=(0.42, -0.16))
fig.text(0.01, 0.005, "Calculated: LO = 9.3 GHz − IF low edge (LO below the band); VCO band = IF band; spur 2·RF − 2·LO = IF.",
         fontsize=9, color="0.35")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "frequency_plan_lo_image_spurs_for_each_if_band_calc_20261210.png")
say("| IF band | LO (GHz) | LO below band (MHz) | image top below band (MHz) | 3-pole filter at the LO | poles for 50 dB image + 40 dB LO | loss FR4 (Qu 60) / Rogers (200) / cavity (1000) |")
say("|---|---|---|---|---|---|---|")
for lab, lo, ifl, img, n, ls, a3 in rows:
    say(f"| {lab} | {lo:.2f} | {ifl * 1e3:.0f} | {(9.3 - img[1]) * 1e3:.0f} | {a3:.0f} dB | {n} | " + " / ".join(f"{v:.1f}" for v in ls) + " dB |")

# ---------------------------------------------------------------- 4. VCO: tuning curve, slope, and the Vt each IF needs
say("\n## 4. VCO CVCO55BE-0800-1600: tuning voltage for each IF band (our unit)\n")
d7 = np.genfromtxt(REPO / "pd_opamp_fpga_adc/raw_data/20261207_vco_vt_by_hand_nice_power_supply_scope_ch4_ssa3021x/points.csv",
                   delimiter=",", names=True)
vt7, f7 = (d7["vt_before_v"] + d7["vt_after_v"]) / 2, d7["f_hz"] / 1e6
d5 = np.genfromtxt(REPO / "pd_opamp_fpga_adc/lut_icepi_dac_code_to_vco_frequency_5dec2026.csv", delimiter=",", names=True, skip_header=1)
d4 = np.genfromtxt(REPO / "vco/VCO_absolute_accuracy_corrected.csv", delimiter=",", skip_header=1, usecols=(0, 1, 2))
o = np.argsort(vt7)
vt7, f7 = vt7[o], f7[o]
edges = np.arange(0, 12.25, 0.25)
mid = (edges[:-1] + edges[1:]) / 2
fb = np.array([np.median(f7[(vt7 >= a) & (vt7 < b)]) if np.any((vt7 >= a) & (vt7 < b)) else np.nan for a, b in zip(edges[:-1], edges[1:])])
good = np.isfinite(fb)
vt_of = lambda fm: np.interp(fm, fb[good], mid[good])
kv = np.polyval(np.polyder(np.polyfit(mid[good], fb[good], 5)), mid)      # slope of a smooth fit: the 7 Dec tone was smeared
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
ax[0].plot(vt7, f7, ".", ms=2.5, color=C[0], label="7 Dec, bench supply 0–12 V (670 readings)")
ax[0].plot(d5["vt_v"], d5["freq_mhz"], "-", color=C[1], lw=2, label="5 Dec, Icepi DAC on Vt (5 passes)")
ax[0].plot(d4[:, 0], d4[:, 1:].mean(1) * 1e3, "o", ms=5, mfc="none", color=C[2], label="4 Oct, hand readings")
ax[0].plot([0.5, 9.5, 19], [755.5, 1232.4, 1632.2], "k--", lw=1, label="datasheet typical markers")
for j, (lab, ifl) in enumerate(IFS[:3]):
    v0, v1 = vt_of(ifl * 1e3), vt_of(ifl * 1e3 + 200)
    ax[0].axhspan(ifl * 1e3, ifl * 1e3 + 200, color=C[3 + j], alpha=0.12, lw=0)
    ax[0].text(0.3, ifl * 1e3 + 100, lab.split(" (")[0], va="center", fontsize=9, color=C[3 + j])
    k = (200 / (v1 - v0))
    say(f"- IF {lab}: Vt {v0:.2f}–{v1:.2f} V ({v1 - v0:.2f} V, mean {k:.0f} MHz/V; local slope "
        f"{np.nanmin(np.interp([v0, v1], mid[good], kv[good])):.0f}–{np.nanmax(np.interp(np.linspace(v0, v1, 20), mid[good], kv[good])):.0f} MHz/V); "
        f"±0.25 MHz needs ±{0.25 / k * 1e3:.1f} mV at Vt")
ax[0].set(xlabel="Tuning voltage Vt (V)", ylabel="VCO frequency (MHz)", title="Frequency against tuning voltage", xlim=(0, 12.2), ylim=(700, 1450))
ax[0].legend(fontsize=9, loc="lower right")
ax[1].plot(mid[good & (mid <= 10.5)], kv[good & (mid <= 10.5)], "-", color=C[0], lw=2, label="7 Dec, slope of a 5th-order fit")
ax[1].plot(d5["vt_v"][2:-2], np.convolve(np.gradient(d5["freq_mhz"], d5["vt_v"]), np.ones(5) / 5, "same")[2:-2], "-", color=C[1], lw=2,
           label="5 Dec, Icepi DAC, 5-point mean")
k4 = np.genfromtxt(REPO / "vco/VCO_absolute_accuracy_corrected.csv", delimiter=",", skip_header=1, usecols=(0, 8))
ax[1].plot(k4[:, 0], k4[:, 1], "o", ms=5, mfc="none", color=C[2], label="4 Oct, hand readings")
ax[1].legend(fontsize=9, loc="lower right")
ax[1].set(xlabel="Tuning voltage Vt (V)", ylabel="Tuning slope Kv (MHz/V)", title="Tuning slope", xlim=(0, 12.2), ylim=(0, 110))
for j, (lab, ifl) in enumerate(IFS[:3]):
    ax[1].axvspan(vt_of(ifl * 1e3), vt_of(ifl * 1e3 + 200), color=C[3 + j], alpha=0.12, lw=0)
fig.text(0.01, 0.005, "Measured, Crystek CVCO55BE-0800-1600 on CEVAL-055 into the SSA3021X. "
         "Slope: 5th-order fit. Shading: Vt each IF band needs.", fontsize=9, color="0.35")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "vco_cvco55be_tuning_curve_and_slope_with_vt_for_each_if_band_20261210.png")

# drive stage: settling of a one-pole loop plus slew, into the Vt pin's 47 pF [D]
say("\n- Vt drive: time to settle a full-band step to ±0.25 MHz, one-pole loop + slew (calculated):")
for name, bw, sr in (("5 V rail-to-rail amp, 100 MHz loop, 150 V/µs", 100e6, 150e6), ("12 V amp, 60 MHz loop, 300 V/µs", 60e6, 300e6),
                     ("current-feedback amp, 200 MHz loop, 2000 V/µs", 200e6, 2000e6)):
    for lab, ifl in IFS[:3]:
        dv = vt_of(ifl * 1e3 + 200) - vt_of(ifl * 1e3)
        tset = dv / sr + np.log(200 / 0.25) / (2 * np.pi * bw)
        say(f"  - {name}, IF {lab.split(' (')[0]}: step {dv:.2f} V → {tset * 1e9:.0f} ns")

# ---------------------------------------------------------------- 5. time from the end of the radar pulse to the reply
say("\n## 5. Time from the end of the radar pulse to the reply on frequency\n")
TIMING = {  # (block, ns, tag)
    "Bench (Icepi Zero, AD9280 / AD9708)": [("detect + PD video", 75, "C"), ("ADC + DAC loopback", 226, "M"), ("table", 30, "C"),
                                             ("Vt drive", 125, "C"), ("VCO", 26, "M"), ("switch", 4, "D")],
    "PCB, one mixer (AD9238 / AD9767)": [("detect + PD video", 20, "C"), ("ADC pipeline 7 clk @ 65 MHz", 114, "D"), ("table", 32, "C"),
                                          ("DAC 2 clk + settle", 51, "D"), ("Vt drive", 45, "C"), ("VCO", 26, "M"), ("switch", 6, "D")],
    "PCB, I/Q pair + 2-D table": [("detect + PD video", 20, "C"), ("ADC pipeline 7 clk @ 65 MHz", 114, "D"), ("table", 40, "C"),
                                   ("DAC 2 clk + settle", 51, "D"), ("Vt drive", 45, "C"), ("VCO", 26, "M"), ("switch", 6, "D")],
}
STAGES = ["detect + PD video", "ADC", "table", "DAC", "Vt drive", "VCO", "switch"]
fig, ax = plt.subplots(figsize=(12, 3.4))
for y, (row, parts) in enumerate(TIMING.items()):
    x = 0
    for name, ns, tag in parts:
        k = next(i for i, s in enumerate(STAGES) if name.startswith(s.split(" ")[0]))
        ax.barh(y, ns, left=x, height=0.55, color=C[k % len(C)] if k < 6 else "0.5", edgecolor="white", lw=2,
                label=STAGES[k] if y == 1 else None)
        x += ns
    ax.text(x + 8, y, f"{x:.0f} ns", va="center", fontsize=10)
    say(f"- {row}: " + " + ".join(f"{n} {v} [{t}]" for n, v, t in parts) + f" = **{x} ns**")
for lim, ls in ((650, ":"), (700, "--")):
    ax.axvline(lim, color="0.3", ls=ls, lw=1.2)
    ax.text(lim + 4, -0.42, f"{lim} ns", fontsize=9, color="0.3")
ax.set_yticks(range(len(TIMING)), list(TIMING))
ax.invert_yaxis()
ax.set(xlabel="Time after the end of the radar pulse (ns)", xlim=(0, 760), title="Reply latency, bench against PCB")
ax.legend(fontsize=9, ncol=7, loc="upper center", bbox_to_anchor=(0.42, -0.25))
fig.text(0.01, 0.005, "Bench converters measured (4 Dec loopback); PCB converter latencies from the AD9238 / AD9767 datasheets; "
         "Vt drive and table calculated.", fontsize=9, color="0.35")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "reply_latency_after_radar_pulse_bench_vs_pcb_calc_20261210.png")

# ---------------------------------------------------------------- 6. chain of numbers that follow from τ
say("\n## 6. What τ sets downstream (one mixer at its best τ vs I/Q pair; 12-bit ±1 V ADC, 14-bit ±1 V DAC)\n")
for name, tau, swing in (("one mixer 1.369 ns", 1.369e-9, 2 * A_MV * np.sin(np.pi * 1.369e-9 * 200e6)), ("I/Q pair 3.75 ns, per channel", 3.75e-9, 2 * A_MV),
                         ("bench 1.013 ns", TAU_BENCH, 2 * A_MV * np.sin(np.pi * TAU_BENCH * 200e6))):
    gain = 0.9 * 2000 / swing
    slope = 2 * np.pi * A_MV * tau * 1e6 * gain / (2000 / 4096)
    say(f"- {name}: PD swing {swing:.0f} mV pk-pk → stage gain {gain:.1f} to fill 90 % of ±1 V → {slope:.0f} ADC codes/MHz at the centre "
        f"({1 / slope * 1e3:.0f} kHz/code)")
for lab, ifl in IFS[:3]:
    v0, v1 = vt_of(ifl * 1e3), vt_of(ifl * 1e3 + 200)
    say(f"- VCO for IF {lab.split(' (')[0]}: DAC ±1 V → Vt {v0 - 0.5:.1f}–{v1 + 0.5:.1f} V (±0.5 V for unit spread): gain {(v1 - v0 + 1) / 2:.2f}, "
        f"offset {(v0 + v1) / 2:.2f} V; 14 bits → {(v1 - v0 + 1) / 16384 * 1e3:.2f} mV = {200 / (v1 - v0) * (v1 - v0 + 1) / 16384 * 1e3:.0f} kHz per code")

# ---------------------------------------------------------------- 7. drift of the delay line, and the RF filter's place in the noise budget
say("\n## 7. Delay-line drift and RF filter loss\n")
say("- A fractional change δ of the delay difference moves every reading by f_IF × δ, whatever τ is (phase 2πfτ(1+δ) reads as f(1+δ)).")
for lab, ppm in (("Rogers RO4350B-class stripline, ≈+50 ppm/°C Dk [D, check] → ≈+40 ppm/°C delay with expansion [C]", 40),
                 ("FR4-class, a few hundred ppm/°C Dk [U] → ≈+150 ppm/°C delay [U]", 150), ("coax with PTFE, of order −50…−100 ppm/°C [U]", 75)):
    say(f"  - {lab}: over a 50 °C swing, at 1.1 GHz {1100 * ppm * 50e-6:.1f} MHz, at 0.86 GHz {860 * ppm * 50e-6:.1f} MHz")
rest = [r for r in CASCADE if not r[0].startswith("RF band-pass")]
for loss in (0.7, 3.3, 10.9):
    bpf = ("RF band-pass", -loss, loss, "C")
    after, before = rest[:4] + [bpf] + rest[4:], rest[:2] + [bpf] + rest[2:]
    say(f"- RF band-pass losing {loss} dB: system NF {noise_figure(3, after):.1f} dB after the LNA, {noise_figure(3, before):.1f} dB before it (3 dB pad)")

(HERE / "numbers.md").write_text("# Numbers from pcb_tradeoff_calcs.py\n\n" + "\n".join(out) + "\n", encoding="utf-8")
print("done")
