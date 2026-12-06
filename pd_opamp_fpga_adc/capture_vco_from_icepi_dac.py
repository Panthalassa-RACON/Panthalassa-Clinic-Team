"""VCO tuned straight from the Icepi Zero DAC (row in stage_runs.ICEPI_VCO_RUNS): fpga/dac_vt.sv holds each code (never below
144, +0.50 V), codes lo..hi up then down, `passes` times or until a file named STOP appears in the run folder; the SSA3021X
reads the VCO's tone at each code in one 8 MHz sweep aimed from the codes before.
-> raw_data/<tag>/points.csv (every reading, flushed), README.md, SHA256SUMS. Needs dac_vt.bit loaded (WSL: bash fpga/build.sh
dac_vt load) and the board back in Windows. Leaves the DAC at code lo.  python capture_vco_from_icepi_dac.py <tag> [--resume]"""
import csv
import hashlib
import sys
import time

import numpy as np
import pyvisa
import serial
import serial.tools.list_ports

from stage_runs import HERE, ICEPI_VCO_RUNS, RAW

sys.path.insert(0, str(HERE.parent / "instruments"))
from ssa3021x import SSA3021X  # noqa: E402

SPAN, WIDE, SETTLE, MIN_DBM = 8e6, (850e6, 500e6), 0.3, -20   # Hz per reading; search 600-1100 MHz; s after a code; weakest real tone
RETRY_S = 300                                                  # analyzer USB errors (5 Dec, point 41): reopen and repeat for this long


def tone(centre, span):
    t = time.time()
    while True:
        try:
            return sa.tone(centre, span)
        except pyvisa.errors.VisaIOError as e:
            if time.time() - t > RETRY_S:
                raise
            print(f"analyzer USB error ({e.error_code}), reopening", flush=True)
            time.sleep(5)
            try:
                sa.reopen()
            except pyvisa.errors.VisaIOError:
                pass


run = next(r for r in ICEPI_VCO_RUNS if r["tag"] == sys.argv[1])
out, resume = RAW / run["tag"], "--resume" in sys.argv
out.mkdir(parents=True, exist_ok=resume)                      # never overwrite a run; --resume appends passes
lo, hi = run["lo"], run["hi"]
codes = np.r_[np.arange(lo, hi + 1), np.arange(hi, lo - 1, -1)]
port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(run["serial"]))
cols = ["t_unix", "pass", "direction", "dac_code", "f_hz", "p_dbm", "centre_hz", "span_hz", "searched"]
pts = out / "points.csv"
p0 = int(np.loadtxt(pts, delimiter=",", skiprows=1, usecols=1, ndmin=1).max()) + 1 if resume and pts.exists() else 0
sa = SSA3021X()
hist = []                                                     # (code, Hz) of the last readings, to aim the next sweep
with serial.Serial(port, 1_000_000, timeout=1, write_timeout=2) as A, open(pts, "a", newline="") as f:
    w = csv.writer(f)
    if p0 == 0:
        w.writerow(cols)
    try:
        for p in range(p0, run["passes"]):
            for i, k in enumerate(codes):
                if (out / "STOP").exists():
                    raise KeyboardInterrupt
                A.reset_input_buffer()
                A.write(bytes([k]))
                if A.read(1) != bytes([k]):
                    raise RuntimeError(f"DAC code {k} not echoed as {k}: is {run.get('fpga', 'dac_vt.sv')} loaded?")
                time.sleep(SETTLE)
                if len(hist) >= 2 and hist[-1][0] != hist[-2][0]:
                    (k1, f1), (k2, f2) = hist[-2:]
                    c = f2 + (k - k2) * (f2 - f1) / (k2 - k1)
                else:
                    c = hist[-1][1] if hist else None
                searched = c is None
                if not searched:
                    fz, pz, im, n = tone(c, SPAN)
                    searched = pz < MIN_DBM or im in (0, n - 1)    # lost it: search wide, then aim on what that finds
                if searched:
                    c = tone(*WIDE)[0]
                    fz, pz, im, n = tone(c, SPAN)
                hist = (hist + [(k, fz)])[-2:]
                w.writerow([f"{time.time():.2f}", p, "up" if i <= hi - lo else "down", k, f"{fz:.1f}", f"{pz:.2f}", f"{c:.0f}", f"{SPAN:.0f}", int(searched)])
                f.flush()
                print(f"pass {p} {i + 1}/{len(codes)}  DAC {k:3d}  {fz / 1e6:9.4f} MHz  {pz:+6.2f} dBm" + ("  (searched)" if searched else ""), flush=True)
    except KeyboardInterrupt:
        print("stopped", flush=True)
    finally:
        A.write(bytes([lo]))
        try:
            rbw = sa.rbw_hz()
            sa.close()
        except pyvisa.errors.VisaIOError:
            rbw = float("nan")
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\nCrystek CVCO55BE-0800-1600 VCO on a CEVAL-055 board, {run['day']}. Vt IN driven straight from the Icepi Zero AD9708 "
    f"DAC OUT (right SMA) by an SMA cable; Vcc IN from the E3632A at {run['vcc']} V; RF OUT into the SSA3021X RF input. FPGA: "
    f"pd_opamp_fpga_adc/fpga/{run.get('fpga', 'dac_vt.sv')} (holds the code sent over the serial port, never below 144 = +0.50 V; uses Jason Gallicchio's "
    f"uart.sv and pin file). Codes {lo}..{hi} up, then {hi}..{lo} down, repeated (column pass). Each point: the code is set and echoed, "
    f"{SETTLE} s wait, then one complete single sweep of {SPAN / 1e6:.0f} MHz span (RBW {rbw / 1e3:.0f} kHz, reference level +15 dBm) centred "
    "where the last two codes point; the tone is the trace maximum refined by a parabola through the three highest points (instruments/ssa3021x.py). "
    f"If the tone was weaker than {MIN_DBM} dBm or at the sweep edge, a 600-1100 MHz search came first (column searched). "
    "Vt is not measured here: the 4 Dec DAC calibration gives -3.918 V + 30.71 mV per code (raw_data/20261204_icepi_dac_dc_codes_scope_ch3/).\n\n"
    f"Columns: {', '.join(cols)}. Taken by capture_vco_from_icepi_dac.py. Raw data on the clinic Windows computer; backup in D:\\Panthalassa Backup.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name not in ("SHA256SUMS", "STOP")))
print("saved", out)
