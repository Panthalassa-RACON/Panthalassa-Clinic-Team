"""Test C (ED -> comparator) with the ADALM-Pluto as the RF source instead of the WB-SG1.

Same tests as cmp_ed.py, same CGR read-out (C2BKNPC drives IN- through cgr_guard and reads OUT+ / OUT-).
The Pluto is driven only through pluto_guard.PlutoSource, so every RF setting passes its limits
(worst case at the ED <= +10 dBm, worst-case VENV <= 3.5 V, 70 MHz - 6 GHz, gain read back, off on exit).

Run with the Homebrew GNU Radio Python:

    PY=/usr/local/Cellar/gnuradio/3.10.12.0_12/libexec/venv/bin/python
    $PY cmp_ed_pluto.py precheck                  # comparator powered and LOW, Pluto at minimum; no RF
    $PY cmp_ed_pluto.py baseline                  # RF off: step IN- down to find the no-RF VENV (sets --base)
    $PY cmp_ed_pluto.py modcheck [--rate 1000]    # 3 windows of 1 kHz pulses
    $PY cmp_ed_pluto.py run    --base 2789        # sections A-D of the 30 Nov main run
    $PY cmp_ed_pluto.py rerun  --base 2789        # carrier sweep (CW + pulsed + off) and fast rate sweep
    $PY cmp_ed_pluto.py lag    --base 2789        # NEW: fixed RF-on time, shrinking RF-off gap (the ~1 us stretch)

Common options: --level 0 (TX dB; 0 dB ~ 0 dBm at 1.1 GHz, Test A), --fs 4e6 (Pluto sample rate; pulse edges
and widths are whole samples, 0.25 us at 4 MS/s), --dry (fake Pluto and fake CGR: checks the sequence only).

Before any RF: the comparator outputs must read as a powered ADCMP604 (common mode 1.05-1.45 V, |VOD| > 200 mV)
and LOW. Power order is still yours: comparator on before the ED, off after it.
Every run ends with the Pluto at minimum gain, no samples, and IN- back at the safe code 2834.
"""
import argparse
import os
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "instruments"))  # cgr_guard, cgr201_termios, wbsg1
DATA = os.path.join(HERE, "..", "data")  # comparator/data: all comparator data, Test B and Test C
import numpy as np  # noqa: E402

import cgr_guard  # noqa: E402
import pluto_guard  # noqa: E402
from pluto_guard import Refused  # noqa: E402

MV_PER_CODE_RD = 1.9862  # C2BKNPC, 19 Nov calibration
SAFE_CODE = 2834
TB_FOR_RATE = {100: 8, 1000: 8, 10000: 5, 100000: 2, 1000000: 0}
SAMPLE_RATE = {0: 40e6, 1: 20e6, 2: 10e6, 3: 5e6, 4: 2.5e6, 5: 1.25e6, 6: 625e3, 7: 312.5e3, 8: 156.25e3}


# ------------------------------------------------------------------ fakes for --dry
class FakeSource:
    def __init__(self, freq_hz, fs=4e6, amp=pluto_guard.AMP_DEFAULT, max_on_s=600):
        pluto_guard.check(freq_hz, -89, amp)
        self.freq, self.fs, self.amp, self.level, self.mode = freq_hz, fs, amp, None, "off"

    def set_freq(self, f):
        self.off()
        pluto_guard.check(f, -89, self.amp)
        self.freq = f

    def cw(self, level_db, seconds=None):
        pluto_guard.check(self.freq, level_db, self.amp)
        self.level, self.mode = level_db, ("cw", 0, 0)

    def pulse(self, level_db, on_s, off_s, seconds=None):
        pluto_guard.check(self.freq, level_db, self.amp)
        n_on, n_off = round(on_s * self.fs), round(off_s * self.fs)
        if n_on < 1 or n_off < 1:
            raise Refused("under one sample")
        self.level, self.mode = level_db, ("pulse", n_on / self.fs, n_off / self.fs)
        return n_on / self.fs, n_off / self.fs

    def rate(self, level_db, rate_hz, seconds=None):
        return self.pulse(level_db, 0.5 / rate_hz, 0.5 / rate_hz, seconds)

    def off(self):
        self.level, self.mode = None, "off"

    def close(self):
        self.off()


class FakeCGR:
    """Comparator model: VENV = base (+260 mV while RF on, stretched 1 us after RF off); IN- from the code."""
    def __init__(self, src, base):
        self.src, self.base, self.code, self.tb = src, base, SAFE_CODE, 8

    def set_timebase(self, tb):
        self.tb = tb

    def close(self):
        pass

    def grab(self):
        fs = SAMPLE_RATE[self.tb]
        t = np.arange(4096) / fs
        m = self.src.mode
        if m == "off":
            on = np.zeros(4096, bool)
        elif m[0] == "cw":
            on = np.ones(4096, bool)
        else:
            per = m[1] + m[2]
            on = ((t + 0.3 * per) % per) < m[1] + 1e-6
        thr = (self.code - self.base) * MV_PER_CODE_RD - 2
        hi = on & (260 > thr) | (~on & (0 > thr))
        a = np.where(hi, 1.434, 1.056) + np.random.normal(0, 0.003, 4096)
        b = np.where(hi, 1.023, 1.389) + np.random.normal(0, 0.003, 4096)
        return a, b, False


# ------------------------------------------------------------------ the run object
class PRun:
    def __init__(self, a, name):
        self.a = a
        self.base = a.base
        self.out = os.path.join(DATA, f"cmp_ed_pluto_{name}_{datetime.now():%Y%m%d_%H%M%S}.csv")
        self.rows, self.raw, self.tb = [], {}, 8
        if a.dry:
            self.src = FakeSource(1.1e9, fs=a.fs, amp=a.amp, max_on_s=a.max_on)
            self.rd = FakeCGR(self.src, a.base or 2789)
        else:
            from cmp_cgr_only import SER_RD, open_unit
            self.ser = SER_RD
            self.src = pluto_guard.PlutoSource(1.1e9, fs=a.fs, amp=a.amp, max_on_s=a.max_on)
            self.rd = open_unit(SER_RD)
        print(f"Pluto at minimum, no samples. fs {a.fs/1e6:g} MS/s, amp {a.amp}, level {a.level} dB, "
              f"highest allowed {pluto_guard.max_level_db(a.amp):+.1f} dB, external gain {pluto_guard.EXT_GAIN_DB:+.1f} dB")
        pluto_guard.check(1.1e9, a.level, a.amp)  # refuse the run's level before anything starts

    # -- CGR side
    def set_in_m(self, code):
        if self.a.dry:
            self.rd.code = code
        else:
            cgr_guard.send_dc(self.rd, self.ser, code)

    def set_tb(self, tb):
        if tb != self.tb:
            self.rd.set_timebase(tb)
            self.tb = tb

    def capture(self):
        if self.a.dry:
            return self.rd.grab()
        from cmp_cgr_only import grab
        return grab(self.rd, 1)

    def mv(self, code):
        return (code - self.base) * MV_PER_CODE_RD

    def measure(self, section, n=1, **info):
        from cmp_cgr_only import summarize, state, fmt
        out = []
        for w in range(n):
            A, B, clip = self.capture()
            r = summarize(A, B)
            fs = SAMPLE_RATE[self.tb]
            rate = info.get("rate")
            exp = 2 * rate * 4096 / fs if (rate and info.get("rf") == "pulsed") else 0
            r.update(section=section, window=w, fs=fs, expected_edges=round(exp, 1), state=state(r), clipped=clip,
                     time=datetime.now().isoformat(timespec="seconds"), level_db=self.a.level, source="pluto",
                     pluto_fs=self.a.fs, **info)
            self.rows.append(r)
            self.raw[f"{section}_{len(self.rows)}"] = np.stack([A, B])
            print(f"  [{section}] " + " ".join(f"{k}={v}" for k, v in info.items()) + f"  {fmt(r)}  exp {exp:.0f}",
                  flush=True)
            out.append(r)
        return out

    def comparator_ok(self):
        """Powered ADCMP604 and LOW with no RF. Refuses RF otherwise."""
        from cmp_cgr_only import summarize, fmt
        r = summarize(*self.capture()[:2])
        print("  comparator, RF off:", fmt(r))
        if not (1.05 <= r["out_cm"] <= 1.45 and abs(r["out_diff"]) > 0.2):
            raise Refused("comparator outputs do not look powered (common mode 1.05-1.45 V, |VOD| > 200 mV). "
                          "No RF sent. Check the 3.3 V supply and the OUT+/OUT- cables.")
        if r["out_diff"] > 0:
            raise Refused("comparator is HIGH with RF off at this threshold. No RF sent.")

    # -- RF side
    def carrier(self, f):
        self.src.set_freq(f)
        if not self.a.dry:
            got = self.src.sink.get_frequency(0) + pluto_guard.TONE_HZ
            if abs(got - f) > 1e3:
                self.src.off()
                raise Refused(f"Pluto LO read back {got:.0f} Hz instead of {f:.0f} Hz")

    def rf_cw(self):
        self.src.cw(self.a.level, self.a.max_on)
        time.sleep(0.4)

    def rf_rate(self, rate):
        on, off = self.src.rate(self.a.level, rate, self.a.max_on)
        time.sleep(0.4)
        return on, off

    def rf_pulse(self, on_s, off_s):
        on, off = self.src.pulse(self.a.level, on_s, off_s, self.a.max_on)
        time.sleep(0.4)
        return on, off

    def rf_off(self):
        self.src.off()
        time.sleep(0.3)

    def find_flip(self, lo, hi, **info):
        """CW on: bisection on IN- code for where frac_high crosses 0.5 (IN- ~ VENV during the tone)."""
        from cmp_cgr_only import summarize
        self.set_in_m(lo)
        time.sleep(0.2)
        if summarize(*self.capture()[:2])["frac_high"] < 0.5:
            return None
        while hi - lo > 1:
            mid = (lo + hi) // 2
            self.set_in_m(mid)
            time.sleep(0.2)
            fh = summarize(*self.capture()[:2])["frac_high"]
            lo, hi = (mid, hi) if fh > 0.5 else (lo, mid)
        self.measure("cw_top", 1, in_m_code=hi, thr_mv=round(self.mv(hi), 1), rf="cw", **info)
        return (lo + hi) / 2

    def close(self):
        from cmp_cgr_only import write_csv
        try:
            self.src.close()
            print("SAFE: Pluto at minimum, no samples.")
        finally:
            try:
                self.set_tb(8)
                self.set_in_m(SAFE_CODE)
                print(f"SAFE: IN- back to code {SAFE_CODE}.")
            finally:
                self.rd.close()
                if self.rows and not self.a.dry:
                    write_csv(self.out, self.rows)
                    np.savez_compressed(self.out.replace(".csv", ".npz"), **self.raw)


def thr20(R):
    return R.base + round(20 / MV_PER_CODE_RD)


# ------------------------------------------------------------------ tests
def t_precheck(R):
    R.set_in_m(SAFE_CODE)
    time.sleep(0.3)
    R.comparator_ok()
    print("precheck OK: comparator powered and LOW, Pluto at minimum.")


def t_baseline(R):
    from cmp_cgr_only import summarize, state, fmt
    a = R.a
    R.set_in_m(a.start)
    time.sleep(0.5)
    R.comparator_ok()
    c, high_run = a.start, 0
    while c >= a.floor:
        R.set_in_m(c)
        time.sleep(a.settle)
        A, B, clip = R.capture()
        r = summarize(A, B)
        r.update(section="baseline", dir="down", code=c, state=state(r), rf="off")
        R.rows.append(r)
        print(f"down IN- code {c}  {fmt(r)}", flush=True)
        high_run = high_run + 1 if r["state"] == "HIGH" else 0
        if high_run >= 3:
            break
        c -= 1
    dn = [x for x in R.rows if x.get("dir") == "down"]
    leave = next((x["code"] for x in dn if x["state"] != "LOW"), None)
    high = next((x["code"] for x in dn if x["state"] == "HIGH"), None)
    print(f"\nRESULT: leaves LOW at code {leave}, clean HIGH from code {high}.")
    if leave and high:
        mid = (leave + high) / 2
        print(f"Baseline (VENV, no RF, Pluto at minimum) ~ IN- code {mid:.1f}; use --base {round(mid)}; "
              f"+20 mV ~ code {mid + 20 / MV_PER_CODE_RD:.0f}")


def t_modcheck(R):
    R.set_in_m(thr20(R))
    time.sleep(0.3)
    R.comparator_ok()
    R.carrier(1.1e9)
    R.rf_rate(R.a.rate)
    R.measure("modcheck", 3, rf="pulsed", rate=R.a.rate, carrier=1.1e9, in_m_code=thr20(R))
    R.rf_off()
    R.measure("modcheck_off", 1, rf="off", carrier=1.1e9, in_m_code=thr20(R))


def t_run(R):
    a, t20 = R.a, thr20(R)
    info = lambda c: dict(in_m_code=c, thr_mv=round(R.mv(c), 1))  # noqa: E731
    R.set_in_m(t20)
    time.sleep(0.3)
    R.comparator_ok()
    R.carrier(1.1e9)
    print(f"A. idle, RF off, threshold +20 mV (code {t20})")
    R.measure("A_idle", 4, rf="off", carrier=1.1e9, **info(t20))
    print("B1. CW 1.1 GHz: find the pulse top")
    R.rf_cw()
    top = R.find_flip(R.base, a.top_ceiling, carrier=1.1e9)
    R.rf_off()
    if top is None:
        raise RuntimeError("no flip found: output not HIGH at the baseline code with CW on")
    print(f"   top ~ code {top} = {R.mv(top):.0f} mV above baseline")
    t = int(round(top))
    steps = sorted({R.base + round(x / MV_PER_CODE_RD) for x in (5, 10, 20, 40, 80, 160)} |
                   {t + d for d in (-30, -20, -10, -6, -4, -3, -2, -1, 0, 1, 2, 3, 5)})
    print("B2. 1 kHz pulses, threshold stepped up past the pulse top:", steps)
    R.rf_rate(1000)
    for c in steps:
        R.set_in_m(c)
        time.sleep(0.2)
        R.measure("B_thr", 2, rf="pulsed", rate=1000, carrier=1.1e9, top_mv=round(R.mv(top), 1), **info(c))
    R.rf_off()
    R.set_in_m(t20)
    time.sleep(0.3)
    R.measure("B_after", 3, rf="off", carrier=1.1e9, **info(t20))
    for c, lab in ((t20, "+20mV"), (t - 6, "top-12mV")):
        R.set_in_m(c)
        for rate in (100, 1000, 10000, 100000, 1000000):
            print(f"C. rate {rate} Hz, threshold {lab} (code {c})")
            R.set_tb(TB_FOR_RATE[rate])
            R.rf_rate(rate)
            R.measure("C_rate", 2, rf="pulsed", rate=rate, carrier=1.1e9, thr_label=lab, **info(c))
            R.rf_off()
        R.set_tb(8)
        R.measure("C_after", 2, rf="off", carrier=1.1e9, thr_label=lab, **info(c))
    for f in a.carriers:
        print(f"D. carrier {f/1e9:.3f} GHz")
        R.carrier(f)
        R.rf_cw()
        topf = R.find_flip(R.base, a.top_ceiling, carrier=f)
        R.rf_off()
        R.set_in_m(t20)
        R.rf_rate(1000)
        R.measure("D_carrier", 2, rf="pulsed", rate=1000, carrier=f,
                  top_mv=round(R.mv(topf), 1) if topf else None, **info(t20))
        R.rf_off()
    R.measure("D_after", 2, rf="off", carrier=a.carriers[-1], **info(t20))


def t_rerun(R):
    a, t20 = R.a, thr20(R)
    info0 = dict(in_m_code=t20, thr_mv=round(R.mv(t20), 1))
    R.set_in_m(t20)
    time.sleep(0.3)
    R.comparator_ok()
    R.measure("R_idle", 2, rf="off", **info0)
    for f in a.carriers:
        print(f"\nCarrier {f/1e9:.3f} GHz")
        R.carrier(f)
        R.rf_cw()
        R.measure("R_cw", 1, rf="cw", carrier=f, **info0)
        R.rf_off()
        R.rf_rate(1000)
        r = R.measure("R_pulsed", 2, rf="pulsed", rate=1000, carrier=f, attempt=1, **info0)
        if any(x["state"] != "MIXED" or x.get("transitions", 0) < 40 for x in r):
            print("  not pulsing cleanly: RF off/on again, then re-measure")
            R.rf_off()
            R.rf_rate(1000)
            R.measure("R_pulsed", 2, rf="pulsed", rate=1000, carrier=f, attempt=2, **info0)
        R.rf_off()
        R.measure("R_off", 1, rf="off", carrier=f, **info0)
    print("\nRate sweep at 1.1 GHz")
    R.carrier(1.1e9)
    for rate, tb in a.rates:
        R.set_tb(tb)
        on, off = R.rf_rate(rate)
        print(f"  rate {rate:.0f} Hz (on {on*1e6:.3f} us / off {off*1e6:.3f} us), tb {tb}")
        R.measure("R_rate", 2, rf="pulsed", rate=rate, carrier=1.1e9, tb=tb, **info0)
        R.rf_off()
        R.set_tb(8)
        R.measure("R_off", 1, rf="off", rate=rate, carrier=1.1e9, **info0)


def t_lag(R):
    """Fixed RF-on time, shrinking RF-off gap, timebase 0 (40 MS/s): how long the output stays HIGH after RF off,
    and the shortest gap that still shows a LOW. stretch = HIGH time per period - RF-on time."""
    a, t20 = R.a, thr20(R)
    info0 = dict(in_m_code=t20, thr_mv=round(R.mv(t20), 1))
    R.set_in_m(t20)
    time.sleep(0.3)
    R.comparator_ok()
    R.carrier(1.1e9)
    R.set_tb(0)
    for on_us in a.on_us:
        for off_us in a.gaps_us:
            on, off = R.rf_pulse(on_us * 1e-6, off_us * 1e-6)
            rate = 1 / (on + off)
            r = R.measure("lag", 2, rf="pulsed", rate=rate, carrier=1.1e9, on_us=round(on * 1e6, 3),
                          off_us=round(off * 1e6, 3), **info0)
            fh = np.mean([x["frac_high"] for x in r])
            st = fh * (on + off) - on
            print(f"    on {on*1e6:.2f} us, off {off*1e6:.2f} us: HIGH {fh*100:.0f} %  -> stretch {st*1e6:+.2f} us"
                  f"{'  (gap filled)' if fh > 0.99 else ''}", flush=True)
            R.rf_off()
    R.set_tb(8)
    R.measure("lag_off", 1, rf="off", carrier=1.1e9, **info0)


TESTS = {"precheck": t_precheck, "baseline": t_baseline, "modcheck": t_modcheck, "run": t_run, "rerun": t_rerun,
         "lag": t_lag}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=list(TESTS))
    ap.add_argument("--base", type=int, default=2789, help="IN- code at the no-RF VENV (from `baseline`)")
    ap.add_argument("--level", type=float, default=0.0, help="Pluto TX level, dB (0 = full; capped by pluto_guard)")
    ap.add_argument("--amp", type=float, default=pluto_guard.AMP_DEFAULT)
    ap.add_argument("--fs", type=float, default=4e6)
    ap.add_argument("--max-on", type=float, default=120.0, help="RF auto-off after this many seconds on")
    ap.add_argument("--rate", type=float, default=1000)
    ap.add_argument("--start", type=int, default=SAFE_CODE)
    ap.add_argument("--floor", type=int, default=2740)
    ap.add_argument("--settle", type=float, default=0.2)
    ap.add_argument("--top-ceiling", type=int, default=3000)
    ap.add_argument("--carriers", default="0.9e9,1.0e9,1.05e9,1.1e9,1.15e9,1.2e9,1.5e9,2.0e9")
    ap.add_argument("--rates", default="100000:2,100000:0,200000:0,500000:0,1000000:0")
    ap.add_argument("--on-us", default="5,2.5")
    ap.add_argument("--gaps-us", default="5,3,2,1.5,1.25,1,0.75,0.5")
    ap.add_argument("--dry", action="store_true", help="fake Pluto and CGR: run the sequence with no hardware")
    a = ap.parse_args()
    a.carriers = [float(x) for x in a.carriers.split(",")]
    a.rates = [(float(x.split(":")[0]), int(x.split(":")[1])) for x in a.rates.split(",")]
    a.on_us = [float(x) for x in a.on_us.split(",")]
    a.gaps_us = [float(x) for x in a.gaps_us.split(",")]
    R = None
    try:
        R = PRun(a, a.test)
        TESTS[a.test](R)
    except (Refused, cgr_guard.Refused) as e:
        print(f"REFUSED: {e}")
    finally:
        if R is not None:
            R.close()


if __name__ == "__main__":
    main()
