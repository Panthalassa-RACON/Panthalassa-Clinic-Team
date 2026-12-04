"""Step the CGR-201 across one stage_runs row (up, then down) and read the stage input and output on the SDS1104X-E from the
SAME acquisition (the input wanders by tens of mV within seconds, so separate reads scramble the line). Per point: one coarse
frame for both levels, then one frame with each channel at the finest V/div that holds its noise (scope_zoom ranges), widened
if it clips. Channels at ATTN 1; the x10 probes are scaled here. Writes raw_data/<tag>/points.csv as it goes, the fine frames
(int8 codes + scale) to frames.npz, then README.md and SHA256SUMS. Leaves the CGR at 0 V and the scope running.
python sweep_opa2356_transfer.py <tag> [n_points_for_a_quick_check]"""
import csv
import hashlib
import sys
import time

import numpy as np
import serial
import serial.tools.list_ports

from cgr201_dc_windows import DC
from stage_runs import HERE, RAW, RUNS, SCOPE

sys.path[:0] = [str(HERE.parent / "vco_rise_time"), str(HERE.parent / "phase_detector_calibration")]
from scope_zoom import CLIP, VDIVS  # noqa: E402
import sds  # noqa: E402

run = next(r for r in RUNS if r["tag"] == sys.argv[1])
quick = int(sys.argv[2]) if len(sys.argv) > 2 else 0
out = RAW / (run["tag"] + ("_check" if quick else ""))
out.mkdir(parents=True, exist_ok=bool(quick))                 # a real run never overwrites an earlier one
CH, p = (run["ch_in"], run["ch_out"]), run["probe"]
COARSE = {run["ch_in"]: (0.02, 0.0), run["ch_out"]: (0.1, 0.0)}  # scope-input V/div, offset: holds +-0.8 V in, +-4 V out
S = sds.SDS(SCOPE)
for c in CH:
    S.write(f"C{c}:ATTN 1")
    S.write(f"C{c}:CPL D1M")
S.write("TDIV 2E-3")                                           # 28 ms frame: over one mains cycle
S.write("MSIZ 70K")                                            # 2.5 MSa/s, 70k points per channel
ADC, NA = run.get("adc"), 16384                                # Icepi Zero with Jason Gallicchio's capture.sv: one hex digit in, 16384 codes back
if ADC:
    A = serial.Serial(next(q.device for q in serial.tools.list_ports.comports() if (q.serial_number or "").startswith(ADC["serial"])),
                      1_000_000, timeout=1, write_timeout=2)   # a stalled write raises instead of hanging
    A.set_buffer_size(rx_size=1 << 16)                         # no flow control: the whole record must fit in the driver


def frame(setting, adc=False):
    """Set {ch: (V/div, offset)}, let the scope refresh, freeze one frame. With adc, the ADC record is started first so that
    it ends as the scope freezes. Returns ({ch: (int8 codes, V/div, offset)}, ADC codes, or None if bytes were lost)."""
    S.write("TRMD AUTO", 0.05)
    for c, (vd, of) in setting.items():
        S.write(f"C{c}:VDIV {vd:.3E}V", 0.05)
        S.write(f"C{c}:OFST {of:.4E}V", 0.05)
    time.sleep(0.25)                                           # several 28 ms frames after the last change
    if adc:
        A.reset_input_buffer()
        A.write(b"%x" % ADC["d"])
        time.sleep(NA * 2 ** ADC["d"] / 25e6)
    S.write("STOP", 0.1)
    raw = A.read(NA) if adc else b""                           # drain the ADC first; the stopped scope frame keeps
    sc = {c: S.waveform_raw(c)[:3] for c in setting}
    return sc, (np.frombuffer(raw, np.uint8) if len(raw) == NA else None)


volts = lambda k, vd, of: k * vd / 25 - of
g = DC()
up = np.arange(g.code(run["lo"]), g.code(run["hi"]) + 1, run["step"])
codes = np.r_[up, up[::-1]] if not quick else np.linspace(g.code(-0.05), g.code(0.05), quick).round().astype(int)
cols = ["t_s", "direction", "cgr_code", "cgr_cal_v", "vin_v", "vin_sd_v", "vin_scope_vdiv", "vout_v", "vout_sd_v", "vout_scope_vdiv"] \
       + (["adc_code_mean", "adc_code_sd"] if ADC else [])
frames, adcs, t0 = [], [], time.time()
with open(out / "points.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    try:
        for i, c in enumerate(codes):
            v = g.set(int(c))
            time.sleep(0.1)
            r = {ch: volts(*x) for ch, x in frame(COARSE)[0].items()}
            fine = {ch: (next((d for d in VDIVS if 4 * d >= COARSE[ch][0] / 50 + 5 * x.std()), VDIVS[-1]), -x.mean()) for ch, x in r.items()}
            for _ in range(len(VDIVS) + 20):
                fr, a = frame(fine, bool(ADC))
                if ADC and a is None:
                    continue                                   # ADC bytes lost on the USB link: take both again
                bad = [ch for ch, (k, *_) in fr.items() if np.abs(k).max() >= CLIP and fine[ch][0] < VDIVS[-1]]
                if not bad:
                    break
                fine |= {ch: (VDIVS[VDIVS.index(fine[ch][0]) + 1], fine[ch][1]) for ch in bad}
            if ADC and a is None:
                raise RuntimeError("no complete Icepi ADC record in all retries: check its USB link")
            x = {ch: volts(*fr[ch]) * p for ch in CH}
            frames.append([fr[ch] for ch in CH])
            adcs += [a] if ADC else []
            w.writerow([f"{time.time() - t0:.2f}", "up" if i < len(up) else "down", c, f"{v:.5f}"]
                       + sum(([f"{x[ch].mean():.6f}", f"{x[ch].std():.6f}", fine[ch][0]] for ch in CH), [])
                       + ([f"{a.mean():.4f}", f"{a.std():.4f}"] if ADC else []))
            f.flush()
            print(f"{i + 1}/{len(codes)}  CGR {v:+.4f} V  in {x[CH[0]].mean():+.5f} V  out {x[CH[1]].mean():+.4f} V"
                  + (f"  ADC {a.mean():.2f}" if ADC else ""), flush=True)
    finally:
        g.set(g.code(0.0))
        g.close()
        S.write("TRMD AUTO")
        A.close() if ADC else None
        np.savez_compressed(out / "frames.npz", codes=np.array([[k for k, *_ in fc] for fc in frames], dtype=np.int8),
                            vdiv=np.array([[vd for _, vd, _ in fc] for fc in frames]), ofst=np.array([[of for *_, of in fc] for fc in frames]),
                            channels=np.array(CH), probe=p, fs=2.5e6, **({"adc": np.array(adcs, np.uint8), "adc_fs": 25e6 / 2 ** ADC["d"]} if ADC else {}))
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=f"# {run['tag']}\n\n{run['desc']} ({run['day']}).\n\nWiring, left to right: "
                               + " -> ".join(s.replace("\n", " ") for s in run["wiring"]) + f"\n\nColumns: {', '.join(cols)}. "
                               "vin and vout are x10-probe volts (scope at ATTN 1, scaled by 10), both from the same 28 ms frame "
                               "(2 ms/div, 70k points, 2.5 MSa/s); sd is that frame's rms noise; scope_vdiv is the V/div at the scope input. "
                               "frames.npz holds every fine frame as int8 codes with its V/div and offset (volts = codes x vdiv / 25 - offset, "
                               "times the probe factor)"
                               + (f"; adc holds each point's {NA} Icepi Zero ADC codes (capture.sv, d = {ADC['d']}), recorded so that "
                                  "the record ends as the scope frame freezes" if ADC else "")
                               + ". Taken by sweep_opa2356_transfer.py; plotted by plot_opa2356_transfer.py.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out)
