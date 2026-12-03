"""Test C (ED -> comparator), CGR read-out, no scope (comparator_ed_wiring.svg).

    python3 cmp_ed.py baseline [--start 2834 --floor 2740]   # RF off: step IN- down to find VENV
    python3 cmp_ed.py modcheck [--rate 1000]                  # brief 1 kHz pulses: does MOD switch?

C2BKNPC drives IN- (J3) AND reads OUT+ (A) / OUT- (B). IN- changes go through cgr_guard
(DC only, 0.10-3.00 V). WB-SG1 CH2 -> ED RFIN; CH1 output stays OFF (its frequency setting
is the modulation rate). Nothing here turns on CH1's output.

baseline: with RF off, VENV sits at its no-RF level. Stepping IN- down, the output leaves LOW
where IN- crosses VENV (minus the ~-2 mV input offset measured 30 Nov). That IN- code is the
baseline in C2BKNPC codes, so the threshold can be set as baseline + margin without a DMM.
"""
import argparse
import csv
import os
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "instruments"))  # cgr_guard, cgr201_termios, wbsg1
DATA = os.path.join(HERE, "..", "data")  # comparator/data: all comparator data, Test B and Test C
import cgr_guard  # noqa: E402
from cmp_cgr_only import SER_RD, open_unit, grab, summarize, state, fmt, write_csv  # noqa: E402,F401
from wbsg1 import WBSG1  # noqa: E402

MV_PER_CODE_RD = 1.9862  # C2BKNPC, 19 Nov calibration


def rf_off_check():
    g = WBSG1()
    try:
        s = g.state()
        if "CH2" not in s or "OUT OFF,MOD" not in s.split("CH2", 1)[1][:40]:
            print("WB-SG1 CH2 is not OFF:", s)
            print("turning CH2 off:", g.cmd("$E3737*"))
            s = g.state()
        return s
    finally:
        g.close()


def cmd_baseline(a):
    print("WB-SG1:", rf_off_check())
    rd = open_unit(SER_RD)
    rows = []
    out = os.path.join(DATA, f"cmp_ed_baseline_{datetime.now():%Y%m%d_%H%M%S}.csv")
    try:
        cgr_guard.send_dc(rd, SER_RD, a.start)
        time.sleep(0.5)
        r = summarize(*grab(rd, 1)[:2])
        print(f"start IN- code {a.start}: {fmt(r)}")
        if state(r) != "LOW":
            sys.exit("Output not LOW at the start level with RF off. Nothing stepped. Tell Claude.")
        seq, high_run, c = [], 0, a.start
        while c >= a.floor:  # down
            seq.append(("down", c))
            cgr_guard.send_dc(rd, SER_RD, c)
            time.sleep(a.settle)
            A, B, clip = grab(rd, 1)
            r = summarize(A, B)
            r.update(dir="down", code=c, set_v=cgr_guard.volts_of(SER_RD, c), state=state(r), clipped=clip,
                     time=datetime.now().isoformat(timespec="seconds"))
            rows.append(r)
            print(f"down IN- code {c} ({r['set_v']:.4f} V cal)  {fmt(r)}", flush=True)
            high_run = high_run + 1 if r["state"] == "HIGH" else 0
            if high_run >= 3:
                break
            c -= 1
        for c in range(c + 1, a.start + 1):  # back up
            cgr_guard.send_dc(rd, SER_RD, c)
            time.sleep(a.settle)
            A, B, clip = grab(rd, 1)
            r = summarize(A, B)
            r.update(dir="up", code=c, set_v=cgr_guard.volts_of(SER_RD, c), state=state(r), clipped=clip,
                     time=datetime.now().isoformat(timespec="seconds"))
            rows.append(r)
            print(f"up   IN- code {c} ({r['set_v']:.4f} V cal)  {fmt(r)}", flush=True)
            if r["state"] == "LOW" and all(x["state"] == "LOW" for x in rows[-3:]) and c > max(
                    (x["code"] for x in rows if x["state"] != "LOW"), default=0) + 5:
                break
    finally:
        cgr_guard.send_dc(rd, SER_RD, a.start)
        print(f"IN- back to code {a.start} ({cgr_guard.volts_of(SER_RD, a.start):.4f} V cal)")
        rd.close()
        write_csv(out, rows)
    dn = [x for x in rows if x["dir"] == "down"]
    up = [x for x in rows if x["dir"] == "up"]
    leave = next((x["code"] for x in dn if x["state"] != "LOW"), None)
    high = next((x["code"] for x in dn if x["state"] == "HIGH"), None)
    back = next((x["code"] for x in up if x["state"] == "LOW"
                 and all(y["state"] == "LOW" for y in up[up.index(x):])), None)
    print(f"\nRESULT: going down, leaves LOW at code {leave}, clean HIGH from code {high}; "
          f"going up, clean LOW from code {back}.")
    if leave and high:
        mid = (leave + high) / 2
        print(f"Baseline (VENV, no RF) ~ IN- code {mid:.1f}; threshold +20 mV ~ code {mid + 20 / MV_PER_CODE_RD:.0f}")


def cmd_modcheck(a):
    g = WBSG1()
    rd = open_unit(SER_RD)
    try:
        print("set rate:", g.set_ch1(a.rate))
        print(g.state())
        r = summarize(*grab(rd, 1)[:2])
        print(f"RF off:            {fmt(r)}")
        print("MOD on:", g.cmd("$E3838*"), "| RF on:", g.cmd("$E3636*"))
        time.sleep(0.5)
        exp = 2 * a.rate * 4096 / 156.25e3
        for w in range(3):
            r = summarize(*grab(rd, 1)[:2])
            print(f"pulsing w{w}:        {fmt(r)}   (expected ~{exp:.0f} edges, high ~0.50)")
    finally:
        print("RF off:", g.cmd("$E3737*"), "| MOD off:", g.cmd("$E3939*"))
        time.sleep(0.5)
        r = summarize(*grab(rd, 1)[:2])
        print(f"after (RF off):    {fmt(r)}")
        print(g.state())
        g.close()
        rd.close()


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("baseline")
    b.add_argument("--start", type=int, default=2834)
    b.add_argument("--floor", type=int, default=2740)
    b.add_argument("--settle", type=float, default=0.2)
    m = sub.add_parser("modcheck")
    m.add_argument("--rate", type=float, default=1000)
    a = ap.parse_args()
    try:
        {"baseline": cmd_baseline, "modcheck": cmd_modcheck}[a.cmd](a)
    except cgr_guard.Refused as e:
        sys.exit(f"REFUSED: {e}")




# ------------------------------------------------------------------ main Test C run
from cgr201_termios import SAMPLE_RATE  # noqa: E402
import numpy as np  # noqa: E402

BASE = 2789  # IN- code at the no-RF VENV baseline (30 Nov 17:36)
TB_FOR_RATE = {100: 8, 1000: 8, 10000: 5, 100000: 2, 1000000: 0}


def mv(code):
    return (code - BASE) * MV_PER_CODE_RD


class Run:
    def __init__(self, out):
        self.g = WBSG1()
        self.rd = open_unit(SER_RD)
        self.tb = 8
        self.rows, self.raw, self.out = [], {}, out

    def set_in_m(self, code):
        cgr_guard.send_dc(self.rd, SER_RD, code)

    def set_tb(self, tb):
        if tb != self.tb:
            self.rd.set_timebase(tb)
            self.tb = tb

    def rf(self, on, mod=None, carrier=None, rate=None):
        if carrier is not None:
            self.g.set_ch2(carrier)
        if rate is not None:
            self.g.set_ch1(rate)
        if carrier is not None or rate is not None:
            time.sleep(1.5)  # PLL settles after a frequency change
        if mod is not None:
            self.g.cmd("$E3838*" if mod else "$E3939*")
        self.g.cmd("$E3636*" if on else "$E3737*")
        time.sleep(0.4)

    def measure(self, section, n=1, **info):
        out = []
        for w in range(n):
            A, B, clip = grab(self.rd, 1)
            r = summarize(A, B)
            fs = SAMPLE_RATE[self.tb]
            rate = info.get("rate")
            exp = 2 * rate * 4096 / fs if (rate and info.get("rf") == "pulsed") else 0
            r.update(section=section, window=w, fs=fs, expected_edges=round(exp, 1), state=state(r), clipped=clip,
                     time=datetime.now().isoformat(timespec="seconds"), **info)
            self.rows.append(r)
            self.raw[f"{section}_{len(self.rows)}"] = np.stack([A, B])
            print(f"  [{section}] " + " ".join(f"{k}={v}" for k, v in info.items()) +
                  f"  {fmt(r)}  exp {exp:.0f}", flush=True)
            out.append(r)
        return out

    def find_flip(self, lo, hi, **info):
        """CW on: bisection on IN- code for where frac_high crosses 0.5 (IN- ~ VENV during the tone)."""
        self.set_in_m(lo)
        time.sleep(0.2)
        if summarize(*grab(self.rd, 1)[:2])["frac_high"] < 0.5:
            return None
        while hi - lo > 1:
            mid = (lo + hi) // 2
            self.set_in_m(mid)
            time.sleep(0.2)
            fh = summarize(*grab(self.rd, 1)[:2])["frac_high"]
            lo, hi = (mid, hi) if fh > 0.5 else (lo, mid)
        r = self.measure("cw_top", 1, in_m_code=hi, thr_mv=round(mv(hi), 1), rf="cw", **info)
        return (lo + hi) / 2

    def close(self):
        try:
            self.g.cmd("$E3737*")
            self.g.cmd("$E3939*")
            self.set_tb(8)
            self.set_in_m(2834)
            print("SAFE: RF off, MOD off, IN- back to code 2834.", self.g.state())
        finally:
            self.g.close()
            self.rd.close()
            write_csv(self.out, self.rows)
            np.savez_compressed(self.out.replace(".csv", ".npz"), **self.raw)


def cmd_run(a):
    out = os.path.join(DATA, f"cmp_ed_run_{datetime.now():%Y%m%d_%H%M%S}.csv")
    R = Run(out)
    thr20 = BASE + round(20 / MV_PER_CODE_RD)
    try:
        R.rf(False, mod=False, carrier=1.1e9, rate=1000)
        # A. idle at +20 mV
        print("A. idle, RF off, threshold +20 mV (code %d)" % thr20)
        R.set_in_m(thr20)
        time.sleep(0.3)
        R.measure("A_idle", 4, in_m_code=thr20, thr_mv=round(mv(thr20), 1), rf="off", carrier=1.1e9)
        # B. pulse top (CW) and threshold steps while pulsing at 1 kHz
        print("B1. CW 1.1 GHz: find the pulse top (IN- code where the output flips)")
        R.rf(True, mod=False)
        top = R.find_flip(BASE, a.top_ceiling, carrier=1.1e9)
        R.rf(False)
        print(f"   top ~ code {top} = {mv(top) if top else float('nan'):.0f} mV above baseline")
        if top is None:
            raise RuntimeError("no flip found: output not HIGH at the baseline code with CW on")
        t = int(round(top))
        steps = sorted({BASE + round(x / MV_PER_CODE_RD) for x in (5, 10, 20, 40, 80, 160)} |
                       {t + d for d in (-30, -20, -10, -6, -4, -3, -2, -1, 0, 1, 2, 3, 5)})
        print("B2. 1 kHz pulses, threshold stepped up to past the pulse top:", steps)
        R.rf(True, mod=True, rate=1000)
        for c in steps:
            R.set_in_m(c)
            time.sleep(0.2)
            R.measure("B_thr", 2, in_m_code=c, thr_mv=round(mv(c), 1), top_mv=round(mv(top), 1), rf="pulsed",
                      rate=1000, carrier=1.1e9)
        R.rf(False)
        R.set_in_m(thr20)
        time.sleep(0.3)
        R.measure("B_after", 3, in_m_code=thr20, thr_mv=round(mv(thr20), 1), rf="off", carrier=1.1e9)
        # C. pulse-rate sweep at +20 mV and near the top
        near = t - 6
        for c, lab in ((thr20, "+20mV"), (near, "top-12mV")):
            R.set_in_m(c)
            for rate in (100, 1000, 10000, 100000, 1000000):
                print(f"C. rate {rate} Hz, threshold {lab} (code {c})")
                R.set_tb(TB_FOR_RATE[rate])
                R.rf(True, mod=True, rate=rate)
                R.measure("C_rate", 2, in_m_code=c, thr_mv=round(mv(c), 1), thr_label=lab, rf="pulsed",
                          rate=rate, carrier=1.1e9)
                R.rf(False)
            R.set_tb(8)
            R.measure("C_after", 2, in_m_code=c, thr_mv=round(mv(c), 1), thr_label=lab, rf="off", carrier=1.1e9)
        # D. carrier sweep: pulse top (CW) + 1 kHz pulses at +20 mV
        for f in a.carriers:
            print(f"D. carrier {f/1e9:.3f} GHz")
            R.rf(True, mod=False, carrier=f)
            topf = R.find_flip(BASE, a.top_ceiling, carrier=f)
            R.rf(False)
            R.set_in_m(thr20)
            R.rf(True, mod=True, rate=1000)
            R.measure("D_carrier", 2, in_m_code=thr20, thr_mv=round(mv(thr20), 1),
                      top_mv=round(mv(topf), 1) if topf else None, rf="pulsed", rate=1000, carrier=f)
            R.rf(False, mod=False)
        R.set_in_m(thr20)
        R.measure("D_after", 2, in_m_code=thr20, thr_mv=round(mv(thr20), 1), rf="off", carrier=a.carriers[-1])
    finally:
        R.close()


# ------------------------------------------------------------------ rerun with generator lock checks
def wait_lock(R, want_mod=None, timeout=10.0):
    """Poll '$A*' until PLL LOCK (and MOD ON/OFF if asked). Returns (ok, state string, seconds)."""
    t0 = time.time()
    s = ""
    while time.time() - t0 < timeout:
        s = R.g.state()
        ok = "PLL LOCK" in s and (want_mod is None or ("MOD ON" in s) == want_mod)
        if ok:
            return True, s, time.time() - t0
        time.sleep(0.5)
    return False, s, time.time() - t0


def cmd_rerun(a):
    out = os.path.join(DATA, f"cmp_ed_rerun_{datetime.now():%Y%m%d_%H%M%S}.csv")
    R = Run(out)
    thr20 = BASE + round(20 / MV_PER_CODE_RD)
    info0 = dict(in_m_code=thr20, thr_mv=round(mv(thr20), 1))
    try:
        R.g.cmd("$E3737*")
        R.g.cmd("$E3939*")
        R.set_in_m(thr20)
        time.sleep(0.3)
        R.measure("R_idle", 2, rf="off", **info0)
        R.g.set_ch1(1000)
        for f in a.carriers:
            print(f"\nCarrier {f/1e9:.3f} GHz")
            R.g.set_ch2(f)
            ok, s, dt = wait_lock(R, want_mod=False)
            print(f"  lock after set: {ok} ({dt:.1f} s)  {s}")
            time.sleep(a.extra_wait)
            R.g.cmd("$E3636*")
            time.sleep(0.5)
            R.measure("R_cw", 1, rf="cw", carrier=f, lock=ok, **info0)
            R.g.cmd("$E3737*")
            R.g.cmd("$E3838*")
            ok, s, dt = wait_lock(R, want_mod=True)
            print(f"  MOD on: {ok} ({dt:.1f} s)  {s}")
            time.sleep(a.extra_wait)
            R.g.cmd("$E3636*")
            time.sleep(1.0)
            r = R.measure("R_pulsed", 2, rf="pulsed", rate=1000, carrier=f, lock=ok, attempt=1, **info0)
            if any(x["state"] != "MIXED" or x.get("transitions", 0) < 40 for x in r):
                print("  not pulsing cleanly: MOD off/on again, then re-measure")
                R.g.cmd("$E3939*")
                time.sleep(1.0)
                R.g.cmd("$E3838*")
                ok, s, dt = wait_lock(R, want_mod=True)
                print(f"  MOD on again: {ok}  {s}")
                time.sleep(2.0)
                R.measure("R_pulsed", 2, rf="pulsed", rate=1000, carrier=f, lock=ok, attempt=2, **info0)
            R.g.cmd("$E3737*")
            R.g.cmd("$E3939*")
            time.sleep(0.5)
            R.measure("R_off", 1, rf="off", carrier=f, **info0)
        # pulse rate at 1.1 GHz, fast sampling
        print("\nRate sweep at 1.1 GHz")
        R.g.set_ch2(1.1e9)
        wait_lock(R, want_mod=False)
        for rate, tb in a.rates:
            R.g.set_ch1(rate)
            R.g.cmd("$E3838*")
            ok, s, dt = wait_lock(R, want_mod=True)
            print(f"  rate {rate:.0f} Hz, tb {tb}: lock {ok}  {s}")
            R.set_tb(tb)
            time.sleep(a.extra_wait)
            R.g.cmd("$E3636*")
            time.sleep(1.0)
            R.measure("R_rate", 2, rf="pulsed", rate=rate, carrier=1.1e9, lock=ok, tb=tb, **info0)
            R.g.cmd("$E3737*")
            R.g.cmd("$E3939*")
            R.set_tb(8)
            time.sleep(0.5)
            R.measure("R_off", 1, rf="off", rate=rate, carrier=1.1e9, **info0)
        R.g.set_ch1(1000)
    finally:
        R.close()


def _main2():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "rerun"])
    ap.add_argument("--extra-wait", type=float, default=2.0)
    ap.add_argument("--rates", default="100000:2,100000:0,200000:0,500000:0,1000000:0")
    ap.add_argument("--top-ceiling", type=int, default=3000)
    ap.add_argument("--carriers", default="0.9e9,1.0e9,1.05e9,1.1e9,1.15e9,1.2e9,1.5e9,2.0e9")
    a = ap.parse_args()
    a.carriers = [float(x) for x in a.carriers.split(",")]
    a.rates = [(float(x.split(":")[0]), int(x.split(":")[1])) for x in a.rates.split(",")]
    try:
        (cmd_rerun if a.cmd == "rerun" else cmd_run)(a)
    except cgr_guard.Refused as e:
        sys.exit(f"REFUSED: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("run", "rerun"):
        _main2()
    else:
        main()
