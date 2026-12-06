"""Blocks of extra tests on the Pluto -> amplifiers -> splitter -> cables -> mixer -> OPA2356 stage -> Icepi Zero ADC chain (row in
stage_runs.ICEPI_PD_BLOCK_RUNS). In each block every point (Pluto level in dBm or "off", MHz) gets `reps` ADC records of 16384 codes at
25 MS/s / 2^d. "off" at f: the tone is set at f at full attenuation and then switched off, so the Pluto LO stays at f - 1 MHz.
Pluto limits as in run_pd_cable.att_for (never above -36 dBm) and pluto_cw; the tone is switched off on any exit.
-> raw_data/<tag>/points.csv (one line per record), <block>.npy (records in points.csv order, uint8), README.md, SHA256SUMS.
python capture_pd_blocks_pluto_to_icepi_adc.py <tag>"""
import csv
import hashlib
import sys
import time

import numpy as np

from icepi_adc import NA, open_icepi, record
from stage_runs import HERE, ICEPI_PD_BLOCK_RUNS, RAW

sys.path[:0] = [str(HERE.parent / "phase_detector_calibration")]
import run_pluto_full_range as full  # noqa: E402
from run_pd_cable import SCALE, att_for, tone_off, tone_on  # noqa: E402

full.RETRY_S, SETTLE = 600.0, 0.05
run = next(r for r in ICEPI_PD_BLOCK_RUNS if r["tag"] == sys.argv[1])
out = RAW / run["tag"]
out.mkdir(parents=True)                                       # never overwrite a run
cols = ["t_unix", "block", "d", "level_dbm", "freq_mhz", "att_db", "rep", "adc_mean", "adc_sd", "adc_tries"]
A = open_icepi(run["serial"], run["vt"])
try:
    with open(out / "points.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for b in run["blocks"]:
            recs = []
            for lv, fm in b["points"]:
                att = 89.75 if lv == "off" else att_for(fm, lv)
                full.retry(lambda: tone_on(fm * 1e6, att, SCALE), f"tone {fm} MHz")
                if lv == "off":
                    full.retry(tone_off, "tone off")
                time.sleep(SETTLE)
                for r in range(b["reps"]):
                    a, k = record(A, b["d"])
                    recs.append(np.zeros(NA, np.uint8) if a is None else a)
                    st = ["nan", "nan"] if a is None else [f"{a.mean():.4f}", f"{a.std():.4f}"]
                    w.writerow([f"{time.time():.2f}", b["name"], b["d"], lv, fm, att, r, *st, k])
                    f.flush()
            np.save(out / f"{b['name']}.npy", np.array(recs, np.uint8))
            print(f"{b['name']}: {len(recs)} records at d = {b['d']}", flush=True)
finally:
    tone_off()
    print("tone off", flush=True)
    A.close()
blocks = "; ".join(f"{b['name']}: d = {b['d']} ({25e3 / 2 ** b['d']:.1f} kS/s), {b['reps']} records at each of {len(b['points'])} points "
                   f"{b['points'][0]} .. {b['points'][-1]}" for b in run["blocks"])
(out / "README.md").write_text(encoding="utf-8", newline="\n", data=
    f"# {run['tag']}\n\n{run['day']}, clinic Windows computer (Sorin's bench, Claude's script). Same chain as "
    "raw_data/20261205_pd_pluto_levels_opa2356_icepi_adc: Pluto TX -> 2 x ZX60-P103LN+ (5.00 V) -> 4 x ZX60-P162LN+ (4.00 V) -> ZFRSC-42-S+ "
    "splitter -> cables B + F on one side and H on the other, each through a 10 dB pad -> ZX05-30W-S+ mixer IF -> OPA2356 stage (+-2.49 V) -> "
    f"Icepi Zero ADC IN; FPGA pd_opamp_fpga_adc/fpga/dac_vt_capture.sv, DAC (VCO Vt) held at code {run['vt']}. Taken after the overnight sweep "
    "was stopped at the end of its pass 19. Scope readings not taken.\n\n"
    f"Blocks (Pluto level in dBm from the Pluto table, never above -36 dBm; \"off\" = tone set at that frequency at full attenuation, then switched "
    f"off, so the Pluto LO stays 1 MHz below it): {blocks}. Each point: tone set, {SETTLE} s, then the records.\n\n"
    f"points.csv columns: {', '.join(cols)} (one line per record; adc_tries 10 with NaN = no complete record). <block>.npy: the records "
    f"in points.csv order (uint8, records x {NA}). Taken by capture_pd_blocks_pluto_to_icepi_adc.py. Raw data on the clinic Windows computer; "
    "backup in D:\\Panthalassa Backup.\n")
(out / "SHA256SUMS").write_text(encoding="utf-8", newline="\n", data="".join(f"{hashlib.sha256(q.read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(out.glob("*")) if q.name != "SHA256SUMS"))
print("saved", out, flush=True)
