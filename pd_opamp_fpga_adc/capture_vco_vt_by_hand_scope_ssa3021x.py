"""VCO frequency against Vt while Sorin turns a bench supply by hand (row in stage_runs.VCO_VT_SUPPLY_RUNS). Only reads: the
SDS1104X-E channel `ch` gives Vt (scope mean, before and after each frequency reading), the SSA3021X the tone (a 600-1500 MHz
sweep, then a 4 MHz sweep on it). Nothing is sent to the supply or the VCO. Runs until a file STOP appears in the run folder or
`minutes` pass; warns above vmax. -> raw_data/<tag>/points.csv (flushed), README.md, SHA256SUMS.
python capture_vco_vt_by_hand_scope_ssa3021x.py <tag>"""
import csv
import hashlib
import sys
import time

import pyvisa

from stage_runs import HERE, RAW, SCOPE, VCO_VT_SUPPLY_RUNS

sys.path[:0] = [str(HERE.parent / "instruments"), str(HERE.parent / "vco_rise_time")]
from ssa3021x import SSA3021X  # noqa: E402
import sds  # noqa: E402

WIDE, FINE, MIN_DBM = (1.05e9, 0.9e9), 4e6, -20            # Hz: search sweep (centre, span), fine span; weakest real tone

run = next(r for r in VCO_VT_SUPPLY_RUNS if r["tag"] == sys.argv[1])
out = RAW / run["tag"]
out.mkdir(parents=True, exist_ok=False)                     # never overwrite a run
S, sa, c = sds.SDS(SCOPE), SSA3021X(), run["ch"]
for cmd in (f"C{c}:TRA ON", f"C{c}:ATTN 10", f"C{c}:CPL D1M", f"C{c}:BWL ON", f"C{c}:VDIV {run['vdiv']}V", f"C{c}:OFST {run['ofst']}V",
            "TDIV 1E-3", "TRMD AUTO"):                      # only channel ch and the timebase are touched
    S.write(cmd)
time.sleep(1)
vt = lambda: float(S.query(f"C{c}:PAVA? MEAN").split(",")[-1].rstrip("V"))
cols = ["t_unix", "vt_before_v", "vt_after_v", "f_wide_hz", "f_hz", "p_dbm"]
t0, n = time.time(), 0
with open(out / "points.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    try:
        while not (out / "STOP").exists() and time.time() - t0 < 60 * run["minutes"]:
            try:
                v0 = vt()
                fw, pw, im, m = sa.tone(*WIDE)
                fz, pz, im, m = sa.tone(fw, FINE) if pw > MIN_DBM else (float("nan"),) * 4
                v1 = vt()
            except (pyvisa.errors.VisaIOError, ValueError) as e:
                print("read error, reopening:", e, flush=True)
                time.sleep(2)
                S, _ = sds.SDS(SCOPE), sa.reopen()
                continue
            w.writerow([f"{time.time():.2f}", f"{v0:.4f}", f"{v1:.4f}", f"{fw:.0f}", f"{fz:.0f}", f"{pz:.2f}"])
            f.flush()
            n += 1
            print(f"{n:4d}  Vt {v0:7.3f} -> {v1:7.3f} V  {fz / 1e6:9.3f} MHz  {pz:+6.2f} dBm" + ("   ABOVE VMAX" if max(v0, v1) > run["vmax"] else ""), flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        rbw = sa.rbw_hz()
        sa.close()
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\nCrystek CVCO55BE-0800-1600 VCO on a CEVAL-055 board, {run['day']}. Vt IN from a NICE-POWER bench supply turned by hand "
    f"by Sorin (current limit 10 mA, kept at or below {run['vmax']} V); Vcc IN {run['vcc']} V, 0.02 A; RF OUT into the SSA3021X RF input. "
    f"SDS1104X-E CH{c} on Vt (Pomona clips at the supply-to-Vt joint, x10 probe, ATTN 10, 1 Mohm DC, 20 MHz limit, {run['vdiv']} V/div, offset {run['ofst']} V, "
    "1 ms/div); Vt is the scope's own mean (PAVA MEAN) read before and after each frequency reading. Frequency: one 600-1500 MHz single sweep, "
    f"then one {FINE / 1e6:.0f} MHz sweep on its peak (RBW {rbw / 1e3:.0f} kHz); the trace maximum refined by a parabola (instruments/ssa3021x.py). "
    "Rows where vt_before and vt_after differ were read while the knob moved.\n\n"
    f"Columns: {', '.join(cols)}. {n} rows. Taken by capture_vco_vt_by_hand_scope_ssa3021x.py. Raw data on the clinic Windows computer; "
    "backup in D:\\Panthalassa Backup.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n"
                                                                            for q in sorted(out.glob("*")) if q.name not in ("SHA256SUMS", "STOP")))
print("saved", out, n, "rows", flush=True)
