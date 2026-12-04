"""Record Jason Gallicchio's loopback.sv (Icepi Zero DAC cabled to its ADC) for one stage_runs.ICEPI_RUNS row: `reps`
records of every mode (r staircase, s square wave, p pseudo-random), raw ADC codes into raw_data/<tag>/records.npz, then
README.md and SHA256SUMS. Needs loopback.bit loaded (WSL: make load-loopback) and the board back in Windows (usbipd detach).
Uses loopback.py's own record(). python capture_icepi_loopback.py <tag>"""
import hashlib
import importlib.util
import sys

import numpy as np
import serial.tools.list_ports

from stage_runs import ICEPI_RUNS, LOOPBACK_PY, RAW

spec = importlib.util.spec_from_file_location("loopback", LOOPBACK_PY)
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
run = next(r for r in ICEPI_RUNS if r["tag"] == sys.argv[1])
out = RAW / run["tag"]
out.mkdir(parents=True, exist_ok=False)                        # never overwrite a run
port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(run["serial"]))


def record(m, tries=20):
    """loopback.record, retried: on Windows about one record in 8 comes back short (bytes lost on the FTDI link, no flow control); short ones are dropped."""
    for _ in range(tries - 1):
        try:
            return L.record(port, m)
        except RuntimeError as e:
            print("retry:", e, flush=True)
    return L.record(port, m)


rec = {m: np.array([record(m) for _ in range(n)], dtype=np.uint8) for m, n in run["reps"].items()}
np.savez_compressed(out / "records.npz", **rec, fs=25e6)
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\nIcepi Zero AD9708 DAC OUT cabled straight to its AD9280 ADC IN, Jason Gallicchio's loopback.sv "
    f"(tutorial 1.07), {run['day']}. records.npz: one array per mode, records x 16384 ADC codes at 25 MS/s; sample i was taken "
    "at n = i. r: DAC code k for n = 64k..64k+63; s: DAC 32 for n mod 1024 < 512, else 224; p: 10-bit LFSR, HI/LO per sample. "
    f"Records per mode: {run['reps']}. Taken by capture_icepi_loopback.py, plotted by plot_icepi_loopback.py.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out, {m: a.shape for m, a in rec.items()})
