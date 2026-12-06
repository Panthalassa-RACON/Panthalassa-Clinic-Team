"""Where the ripple on the Icepi Zero ADC enters (row in stage_runs.ICEPI_PD_RIPPLE_RUNS): at each point (Pluto dBm or "off", MHz),
`reps` times: one SDS1104X-E acquisition holding the stage input and output together (each channel centred on its mean at the finest
V/div that holds its ripple), then one ADC record of 16384 codes at 25 MS/s. Pluto limits as in run_pd_cable.att_for (never above -36 dBm)
and pluto_cw; the tone is switched off on any exit. -> raw_data/<tag>/records.npz, README.md, SHA256SUMS.
python capture_pd_ripple_scope_and_icepi_adc.py <tag>"""
import hashlib
import sys
import time

import numpy as np

from icepi_adc import NA, open_icepi, record
from stage_runs import HERE, ICEPI_PD_RIPPLE_RUNS, RAW, SCOPE

sys.path[:0] = [str(HERE.parent / "phase_detector_calibration"), str(HERE.parent / "vco_rise_time")]
import run_pluto_full_range as full  # noqa: E402
from run_pd_cable import SCALE, att_for, tone_off, tone_on  # noqa: E402
import sds  # noqa: E402

full.RETRY_S = 600.0
VDIVS = (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0)          # V/div at the probe tip (x10 probes, ATTN 10)
run = next(r for r in ICEPI_PD_RIPPLE_RUNS if r["tag"] == sys.argv[1])
out = RAW / run["tag"]
out.mkdir(parents=True)                                         # never overwrite a run
A, S = open_icepi(run["serial"], run["vt"]), sds.SDS(SCOPE)


def acquire():
    """One acquisition, both channels: [(int8 codes, V/div, offset V)], sample rate."""
    S.write("TRMD AUTO", 0.4)
    S.write("STOP", 0.2)
    w = [S.waveform_raw(c) for c in run["ch"]]
    return [x[:3] for x in w], w[0][3]


def zoom():
    """Centre each channel on its mean at the finest V/div whose +-3.5 div holds its peaks (1.3 x margin)."""
    for c, vd in zip(run["ch"], (0.1, 1.0)):
        S.write(f"C{c}:VDIV {vd}V")
        S.write(f"C{c}:OFST 0V")
    for c, (q, vd, of) in zip(run["ch"], acquire()[0]):
        v = q * vd / 25 - of
        S.write(f"C{c}:VDIV {next((d for d in VDIVS if 3.5 * d >= 1.3 * np.abs(v - v.mean()).max()), VDIVS[-1])}V")
        S.write(f"C{c}:OFST {-v.mean():.4f}V")


for cmd in [f"C{c}:{x}" for c in run["ch"] for x in ("TRA ON", "ATTN 10", "CPL D1M", "BWL OFF")] + [f"TDIV {run['tdiv']:.0E}"]:
    S.write(cmd)
rec = {}
try:
    for i, (lv, fm) in enumerate(run["points"]):
        full.retry(lambda: tone_on(fm * 1e6, 89.75 if lv == "off" else att_for(fm, lv), SCALE), f"tone {fm} MHz")
        if lv == "off":
            full.retry(tone_off, "tone off")
        time.sleep(0.2)
        zoom()
        for r in range(run["reps"]):
            (w2, w1), fs = acquire()
            a, k = record(A, 0)
            for key, val in (("in", w2[0]), ("out", w1[0]), ("adc", a if a is not None else np.zeros(NA, np.uint8))):
                rec.setdefault(f"{key}_{i}", []).append(val)
            for key, val in (("in_vdiv_ofst", w2[1:]), ("out_vdiv_ofst", w1[1:])):
                rec.setdefault(f"{key}_{i}", []).append(val)
            rec.setdefault(f"fs_{i}", []).append(fs)
        print(f"{lv} dBm {fm} MHz: in {w2[1]} V/div, out {w1[1]} V/div, fs {fs / 1e6:.0f} MS/s, {len(w2[0])} points", flush=True)
finally:
    tone_off()
    print("tone off", flush=True)
    S.write("TRMD AUTO")
    A.close()
np.savez(out / "records.npz", **{k: np.array(v) for k, v in rec.items()})
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\n{run['day']}, clinic Windows computer (Sorin's bench, Claude's script). Same chain as "
    "raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc (Pluto TX -> 2 x ZX60-P103LN+ -> 4 x ZX60-P162LN+ -> ZFRSC-42-S+ -> cables B + F | H, "
    "10 dB pads -> ZX05-30W-S+ IF -> OPA2356 stage (+-2.49 V) -> Icepi Zero ADC IN), FPGA dac_vt_capture.sv with the DAC at code "
    f"{run['vt']}. Purpose: find where the 1.178 and 1.250 MHz lines seen on the ADC enter. At each point {run['points']} (Pluto dBm from the "
    f"Pluto table, never above -36 dBm, or \"off\" = tone set there and switched off), {run['reps']} times: one SDS1104X-E acquisition at "
    f"{run['tdiv'] * 1e6:.0f} us/div with CH{run['ch'][0]} on the stage input and CH{run['ch'][1]} on the stage output (x10 probes, ATTN 10, "
    "DC 1 Mohm; each centred on its mean at the finest V/div that holds its ripple), then one ADC record of 16384 codes at 25 MS/s.\n\n"
    "records.npz, for point i: in_i, out_i (reps x samples, int8 scope codes; volts = code x V/div / 25 - offset), in_vdiv_ofst_i, "
    "out_vdiv_ofst_i (reps x 2), fs_i (scope samples per second), adc_i (reps x 16384, uint8). Taken by capture_pd_ripple_scope_and_icepi_adc.py. "
    "Raw data on the clinic Windows computer; backup in D:\\Panthalassa Backup.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out, flush=True)
