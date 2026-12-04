"""Icepi Zero DAC, DC: fpga/dac_dc.sv holds each code (one byte sets it, the board echoes it), codes 0..255 up then down, and
the SDS1104X-E reads each code in one frame aimed at the level expected from the previous code, at the finest V/div that holds it. Replaces reading
the loopback.sv staircase in zoomed windows: overdriven by up to 30 divisions, the scope's input took about 80 us to recover.
-> raw_data/<tag>/points.csv, README.md, SHA256SUMS. Needs dac_dc.bit loaded (WSL: bash fpga/build.sh dac_dc load) and the
board back in Windows. Leaves the DAC at mid-scale (128). python capture_icepi_dac_dc.py <tag>"""
import csv
import hashlib
import sys
import time

import numpy as np
import serial
import serial.tools.list_ports

from stage_runs import HERE, ICEPI_DAC_RUNS, RAW, SCOPE

sys.path[:0] = [str(HERE.parent / "vco_rise_time"), str(HERE.parent / "phase_detector_calibration")]
from scope_zoom import VDIVS, grab  # noqa: E402
import sds  # noqa: E402

LSB, REACH, AIM = 0.0307, 2.0, 0.06    # V per code (nominal, from the loopback); offset reach below 0.2 V/div; aiming margin, V


def read(guess):
    """One frame at the finest V/div whose +-4 div holds `guess` +- AIM with the offset in reach, widened if it clips.
    -> (mean V, sd V, V/div, retries). Aiming from the last code avoids a coarse frame per point (scope_zoom.Tracker took ~8 s)."""
    j = next(i for i, d in enumerate(VDIVS) if 4 * d >= AIM and (abs(guess) <= REACH or d >= 0.2))
    for n in range(len(VDIVS)):
        v, clip = grab(S, c, VDIVS[j], -guess)
        if not clip or j == len(VDIVS) - 1:
            return v.mean(), v.std(), VDIVS[j], n
        j += 1

run = next(r for r in ICEPI_DAC_RUNS if r["tag"] == sys.argv[1])
out = RAW / run["tag"]
out.mkdir(parents=True, exist_ok=False)                        # never overwrite a run
c = run["ch"]
port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(run["serial"]))
S = sds.SDS(SCOPE)
for cmd in (f"C{c}:TRA ON", f"C{c}:ATTN 1", f"C{c}:CPL D1M", "TDIV 2E-3", "MSIZ 70K", "TRMD AUTO"):   # 28 ms: over a mains cycle
    S.write(cmd)
codes, t0 = np.r_[np.arange(256), np.arange(255, -1, -1)], time.time()
v, k0 = None, None
cols = ["t_s", "direction", "dac_code", "volts", "sd_v", "scope_vdiv", "clip_retries"]
with serial.Serial(port, 1_000_000, timeout=1, write_timeout=2) as A, open(out / "points.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    try:
        for i, k in enumerate(codes):
            A.reset_input_buffer()
            A.write(bytes([k]))
            if A.read(1) != bytes([k]):
                raise RuntimeError(f"DAC code {k} not echoed: is dac_dc.bit loaded?")
            if v is None:
                v = grab(S, c, 1.0, 0.0)[0].mean()             # first code: one coarse frame, +-5 V
            v, sd, vd, tries = read(v + (k - (k0 if k0 is not None else k)) * LSB)
            k0 = k
            w.writerow([f"{time.time() - t0:.2f}", "up" if i < 256 else "down", k, f"{v:.6f}", f"{sd:.6f}", vd, tries])
            f.flush()
            print(f"{i + 1}/{len(codes)}  DAC {k:3d}  {v:+.5f} V  sd {sd * 1e3:.2f} mV  {vd} V/div", flush=True)
    finally:
        A.write(bytes([128]))
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\nIcepi Zero AD9708 DAC OUT (right SMA) into SDS1104X-E CH{c} through an SMA-BNC cable, 1 Mohm, DC, ATTN 1, "
    f"{run['day']}. FPGA: pd_opamp_fpga_adc/fpga/dac_dc.sv (holds the code sent over the serial port; uses Jason Gallicchio's "
    "uart.sv and pin file). Codes 0..255 up, then 255..0 down. Each point: 2 ms/div (28 ms frame), 70k points, "
    "one frame aimed at the level expected from the previous code (30.7 mV per code), at the finest V/div whose +-4 div hold it +-60 mV with the "
    "offset in reach (+-2 V below 0.2 V/div), widened if it clips (V/div per point in scope_vdiv, widenings in clip_retries).\n\n"
    f"Columns: {', '.join(cols)}. Taken by capture_icepi_dac_dc.py; plotted by plot_icepi_dac_dc.py.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out)
