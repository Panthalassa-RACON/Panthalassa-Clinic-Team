"""Hold DAC codes (fpga/dac_dc.sv) and read each held level at every SDS1104X-E V/div that can show it, offset at minus the
level, twice: how far the scope's own range and offset errors move one DC reading. Bounds what the scope can say about DAC
linearity. -> raw_data/<tag>/points.csv, README.md, SHA256SUMS. Leaves the DAC at 128.
python check_scope_vdiv_dac_held.py <tag> <code> [<code> ...]"""
import csv
import hashlib
import sys
import time

import serial
import serial.tools.list_ports

from stage_runs import HERE, ICEPI_DAC_RUNS, RAW, SCOPE

sys.path[:0] = [str(HERE.parent / "vco_rise_time"), str(HERE.parent / "phase_detector_calibration")]
from scope_zoom import grab  # noqa: E402
import sds  # noqa: E402

run, tag, codes = ICEPI_DAC_RUNS[0], sys.argv[1], [int(x) for x in sys.argv[2:]]
out = RAW / tag
out.mkdir(parents=True, exist_ok=False)
c = run["ch"]
port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(run["serial"]))
S = sds.SDS(SCOPE)
cols = ["dac_code", "repeat", "scope_vdiv", "scope_offset_v", "volts", "sd_v", "clipped"]
with serial.Serial(port, 1_000_000, timeout=1, write_timeout=2) as A, open(out / "points.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    try:
        for k in codes:
            A.reset_input_buffer()
            A.write(bytes([k]))
            if A.read(1) != bytes([k]):
                raise RuntimeError(f"DAC code {k} not echoed: is dac_dc.bit loaded?")
            v0 = grab(S, c, 1.0, 0.0)[0].mean()
            for r in range(2):
                for vd in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0):
                    if abs(v0) <= 2.0 or vd >= 0.2:                    # offset reach: +-2 V below 0.2 V/div
                        v, clip = grab(S, c, vd, -round(v0, 3))
                        w.writerow([k, r, vd, f"{-round(v0, 3):.3f}", f"{v.mean():.6f}", f"{v.std():.6f}", int(clip)])
                        print(f"DAC {k:3d}  {vd:5.2f} V/div  {v.mean():+.5f} V  sd {v.std() * 1e3:.2f} mV" + ("  CLIPPED" if clip else ""), flush=True)
                f.flush()
    finally:
        A.write(bytes([128]))
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {tag}\n\nScope consistency check, {run['day']}: Icepi Zero AD9708 DAC OUT (right SMA) -> SMA-BNC -> SDS1104X-E CH{c}, 1 Mohm, DC, "
    f"ATTN 1, 2 ms/div, 70k points (wiring as {run['tag']}). fpga/dac_dc.sv holds DAC codes {', '.join(map(str, codes))}; each held level "
    "is read twice at every V/div from 0.02 to 1 V/div whose offset can reach it (offset = minus the level from a 1 V/div frame). "
    "The spread across V/div at one held code is the scope's own range and offset error.\n\n"
    f"Columns: {', '.join(cols)}. Taken by check_scope_vdiv_dac_held.py.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out)
