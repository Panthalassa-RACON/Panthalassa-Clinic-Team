"""Phase detector driven by the Pluto, read by the Icepi Zero ADC through the OPA2356 stage (row in stage_runs.ICEPI_PD_RUNS).
fpga/dac_vt_capture.sv holds the DAC (VCO tuning) at code vt and records the ADC on request. Each pass: 10 records with the tone
off, then every Pluto level over f0..f1 MHz (direction alternating), one ADC record of 16384 codes per point; the scope's
mean of the stage input and output is read with it as a cross-check of the ADC (NaN if the scope does not answer).
Passes repeat until `passes` or a file named STOP in the run folder. Pluto limits: run_pd_cable.att_for (never above -36 dBm)
and pluto_cw (attenuation never below its floor); the tone is switched off on any exit.
-> raw_data/<tag>/points.csv (one line per point, flushed), adc_pass_NNN.npy (every record, uint8), README.md, SHA256SUMS.
One process keeps COM7 for the whole run (a second program's first write can hang the FTDI port).
python capture_pd_pluto_to_icepi_adc.py <tag> [--resume]"""
import csv
import hashlib
import sys
import time

import numpy as np
import serial
import serial.tools.list_ports

from stage_runs import HERE, ICEPI_PD_RUNS, RAW, SCOPE

sys.path[:0] = [str(HERE.parent / "phase_detector_calibration"), str(HERE.parent / "vco_rise_time")]
import run_pluto_full_range as full  # noqa: E402
from run_pd_cable import SCALE, att_for, tone_off, tone_on  # noqa: E402
import sds  # noqa: E402

full.RETRY_S, NA, SETTLE = 600.0, 16384, 0.05

run = next(r for r in ICEPI_PD_RUNS if r["tag"] == sys.argv[1])
out, resume = RAW / run["tag"], "--resume" in sys.argv
out.mkdir(parents=True, exist_ok=resume)
pts = out / "points.csv"
p0 = int(np.loadtxt(pts, delimiter=",", skiprows=1, usecols=1, ndmin=1).max()) + 1 if resume and pts.exists() else 0
fs = np.arange(run["f0"], run["f1"] + run["step"] / 2, run["step"])
plan = [("off", None, None)] * 10 + [(lv, f, att_for(f, lv)) for i, lv in enumerate(run["levels"]) for f in (fs if i % 2 == 0 else fs[::-1])]
cols = ["t_unix", "pass", "level_dbm", "freq_mhz", "att_db", "adc_mean", "adc_sd", "adc_min", "adc_max", "adc_p1", "adc_p99",
        "scope_in_v", "scope_out_v", "adc_tries"]
port = next(p.device for p in serial.tools.list_ports.comports() if (p.serial_number or "").startswith(run["serial"]))
A = serial.Serial(port, 1_000_000, timeout=3, write_timeout=3)
A.reset_input_buffer()
A.write(bytes([run["vt"]]))
if A.read(1) != bytes([run["vt"]]):
    raise RuntimeError("DAC code not echoed: is dac_vt_capture.bit loaded?")

S, s_fail, lost = None, 0, 0


def scope_means():
    """Mean of the stage input and output channels from the scope's own measurement; NaN while the scope does not answer."""
    global S, s_fail
    try:
        if S is None:
            if s_fail and s_fail % 50:
                raise RuntimeError("waiting before the next reconnect")
            S = sds.SDS(SCOPE)
            for c, vd in zip(run["scope"], (0.1, 1.0)):
                for cmd in (f"C{c}:TRA ON", f"C{c}:ATTN 10", f"C{c}:CPL D1M", f"C{c}:VDIV {vd}V", f"C{c}:OFST 0V"):   # x10 probes
                    S.write(cmd)
            S.write("TDIV 1E-3")
            S.write("TRMD AUTO")
        v = [float(S.query(f"C{c}:PAVA? MEAN").split(",")[-1].rstrip("V")) for c in run["scope"]]
        s_fail = 0
        return v
    except Exception:
        S, s_fail = None, s_fail + 1
        return [float("nan")] * 2


def record():
    """One complete ADC record, or None after 10 tries: bytes are sometimes lost on the USB link (5 Dec, through the hub)."""
    for k in range(1, 11):
        A.reset_input_buffer()
        A.write(b"%x" % run["d"])
        a = np.frombuffer(A.read(NA), np.uint8)
        if a.size == NA:
            return a, k
        time.sleep(0.2)
    return None, 10


try:
    with open(pts, "a", newline="") as f:
        w = csv.writer(f)
        if p0 == 0:
            w.writerow(cols)
        for p in range(p0, run["passes"]):
            recs = []
            for i, (lv, fm, att) in enumerate(plan):
                if (out / "STOP").exists():
                    raise KeyboardInterrupt
                if lv == "off":
                    full.retry(tone_off, "tone off")
                else:
                    full.retry(lambda: tone_on(fm * 1e6, att, SCALE), f"tone {fm} MHz")
                time.sleep(SETTLE)
                a, k = record()
                lost = lost + 1 if a is None else 0
                if lost >= 30:
                    raise RuntimeError("30 points in a row without a complete ADC record: check the Icepi USB link")
                a = np.full(NA, 0, np.uint8) if a is None else a      # placeholder record; its row says adc_tries 10 and NaN
                sv = scope_means()
                recs.append(a)
                q = np.percentile(a, (1, 99))
                st = [f"{a.mean():.4f}", f"{a.std():.4f}", a.min(), a.max(), f"{q[0]:.0f}", f"{q[1]:.0f}"] if not lost else ["nan"] * 6
                w.writerow([f"{time.time():.2f}", p, lv, "" if fm is None else fm, "" if att is None else att, *st, f"{sv[0]:.5f}", f"{sv[1]:.5f}", k])
                f.flush()
                if i % 25 == 0:
                    print(f"pass {p} {i + 1}/{len(plan)}  {lv} dBm  {fm} MHz  ADC {a.mean():7.2f} sd {a.std():5.2f}  scope in {sv[0]:+.4f} out {sv[1]:+.4f} V", flush=True)
            np.save(out / f"adc_pass_{p:03d}.npy", np.array(recs, np.uint8))
            print(f"pass {p} done", flush=True)
except KeyboardInterrupt:
    print("stopped", flush=True)
finally:
    tone_off()
    print("tone off", flush=True)
    A.close()
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\n{run['day']}, clinic Windows computer (Sorin's bench, Claude's script). Pluto TX -> 2 x ZX60-P103LN+ (5.00 V) -> "
    "4 x ZX60-P162LN+ (4.00 V) -> ZFRSC-42-S+ splitter -> cables B + F on one side and H on the other, each through a 10 dB pad -> "
    f"ZX05-30W-S+ mixer (phase detector) IF -> OPA2356 stage (Rf 18k, Rg 1k, Ro 82k, +-{run['rail']} V) -> Icepi Zero AD9280 ADC IN. "
    f"Scope SDS1104X-E CH{run['scope'][0]} on the stage input, CH{run['scope'][1]} on the stage output (x10 probes, scope ATTN 10, 1 Mohm, DC; mean from PAVA? MEAN). "
    f"FPGA: pd_opamp_fpga_adc/fpga/dac_vt_capture.sv, DAC (VCO Vt) held at code {run['vt']}; each point one record of {NA} ADC codes at "
    f"25 MS/s / 2^{run['d']} = {25e6 / 2 ** run['d'] / 1e3:.1f} kS/s ({NA * 2 ** run['d'] / 25e3:.1f} ms), {SETTLE} s after the Pluto tone was set. "
    f"Each pass: 10 records with the tone off (Pluto at -89.75 dB, LO still running), then Pluto levels {', '.join(map(str, run['levels']))} dBm "
    f"(attenuation from pluto_characterization/pluto_map_table.csv, run_pd_cable.att_for, never above -36 dBm) over {run['f0']}-{run['f1']} MHz "
    f"in {run['step']} MHz steps, up for the 1st, 3rd, ... level and down for the others.\n\n"
    f"points.csv columns: {', '.join(cols)}. adc_pass_NNN.npy: every record of pass NNN in points.csv order (uint8, points x {NA}). "
    "Taken by capture_pd_pluto_to_icepi_adc.py. Raw data on the clinic Windows computer; backup in D:\\Panthalassa Backup.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name not in ("SHA256SUMS", "STOP")))
print("saved", out)
