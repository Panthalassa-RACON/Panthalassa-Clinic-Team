"""Comparator alone, CGR-only (comparator_cgr_only_wiring.svg): no scope.

(Named cmp_cgr.py until 3 Dec 2026; renamed because Emmy's comparator/cmp_cgr.py is a different program.)

C2BJ0VL drives IN+ (J2). C2BKNPC holds IN- (J4) and reads OUT+ (Input A) and OUT- (Input B)
through 1 kOhm each. Optional: C2BJ0VL Input A / B monitor IN+ / IN- through BNC tees.

    python3 cmp_cgr_only.py check [--monitor]           # read everything once; sends nothing
    python3 cmp_cgr_only.py sweep --dry-run             # print the staircase codes, touch nothing
    python3 cmp_cgr_only.py sweep [--monitor]           # staircase on IN+, up and back down
    python3 cmp_cgr_only.py pulse --dry-run --idles 1.10,1.18 --tops 1.22,1.26,1.30
    python3 cmp_cgr_only.py pulse --idles 1.10,1.18 --tops 1.22,1.26,1.30

The script never changes IN- (set it beforehand with cgr_dc.py) and never resets anything
by itself: if the output is not LOW at the start it stops and says so. IN+ levels are
CGR-201 settings by its calibration; every level goes through cgr_guard (DC only,
0.10-3.00 V, checked on every send). At the end IN+ goes back to the first level.

What the CGR-201 inputs can and cannot show: about 5 MHz bandwidth, so the 44-94 MHz
oscillation is NOT resolved. It shows up as both outputs near their middle (~1.30 V)
and OUT+ - OUT- near 0 ("mid"). Clean LOW is about -0.39 V, clean HIGH about +0.39 V.

Pulse test: IN+ is switched between an idle level and a top level by offset-only DC
commands (cgr_guard.send_offset) every --half-ms, while C2BKNPC takes 26 ms windows of
the outputs. Then IN+ stays at idle and more windows check that the output is quiet
LOW again (no latching). These are millisecond pulses with the CGR-201's own edge speed,
far slower than radar pulses: they test crossing the band in one jump instead of
dwelling in it, and whether the oscillation latches after a pulse.

Output: data/cmp_cgr_sweep_<time>.csv, data/cmp_cgr_pulse_<time>.csv (+ .npz windows).
"""

import argparse
import csv
import os
import sys
import threading
import time
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "instruments"))  # cgr_guard, cgr201_termios, wbsg1
DATA = os.path.join(HERE, "..", "data")  # comparator/data: all comparator data, Test B and Test C
import cgr_guard  # noqa: E402

SER_INP = "C2BJ0VL"  # generator -> IN+ (J2); inputs: optional IN+ / IN- monitors
SER_RD = "C2BKNPC"  # generator -> IN- (J4), never changed here; Input A = OUT+, Input B = OUT-
TB_WINDOW = 8  # 156.25 kS/s, 4096 samples = 26 ms per capture
LOW_V, HIGH_V = -0.2, 0.2  # OUT+ - OUT- thresholds for a sample to count as low / high


def open_unit(serial, timebase=TB_WINDOW):
    from cgr201_termios import CGR201
    port = f"/dev/cu.usbserial-{serial}"
    if not os.path.exists(port):
        sys.exit(f"{port} not found. Connected: {sorted(p for p in os.listdir('/dev') if p.startswith('cu.usbserial'))}")
    g = CGR201(port)
    ident = g.identify()
    if "CircuitGear" not in ident:
        g.close()
        sys.exit(f"{serial}: unexpected identity {ident!r}. Nothing sent.")
    g.load_calibration()
    g.setup()  # scope side only: DC coupling, low range, auto trigger; the generator is not touched
    if timebase != TB_WINDOW:
        g.set_timebase(timebase)
    return g


def grab(g, n=1):
    a_all, b_all, clip = [], [], False
    for _ in range(n):
        a, b, c = g.capture()
        a_all += a
        b_all += b
        clip |= c
    return np.array(a_all), np.array(b_all), clip


def transitions(d):
    """Count LOW<->HIGH changes, ignoring samples in between (a dead zone)."""
    s = np.where(d < LOW_V, -1, np.where(d > HIGH_V, 1, 0))
    s = s[s != 0]
    return int(np.count_nonzero(np.diff(s))) if len(s) > 1 else 0


def summarize(a, b):
    d = a - b
    lo, hi = float(np.mean(d < LOW_V)), float(np.mean(d > HIGH_V))
    return dict(out_p=float(a.mean()), out_m=float(b.mean()), out_diff=float(d.mean()),
                out_cm=float((a + b).mean() / 2), out_rms_mv=1e3 * float(d.std()),
                frac_low=lo, frac_mid=1 - lo - hi, frac_high=hi, transitions=transitions(d))


def state(r):
    if r["frac_low"] > 0.99:
        return "LOW"
    if r["frac_high"] > 0.99:
        return "HIGH"
    if r["frac_mid"] > 0.9:
        return "MID"  # outputs sitting between the levels: oscillating beyond the CGR's bandwidth
    return "MIXED"


def fmt(r):
    return (f"OUT+ {r['out_p']:.3f} OUT- {r['out_m']:.3f} diff {1e3*r['out_diff']:+6.0f} mV cm {r['out_cm']:.3f}  "
            f"low {r['frac_low']:.2f} mid {r['frac_mid']:.2f} high {r['frac_high']:.2f}  "
            f"rms {r['out_rms_mv']:5.1f} mV  edges {r['transitions']:3d}  {state(r)}")


def monitors(gm):
    a, b, clip = grab(gm, 1)
    return float(a.mean()), float(b.mean()), clip


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as f:
        keys = list(dict.fromkeys(k for r in rows for k in r))  # union: rows may carry different info fields
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("saved", path)


def plan(start, stop, fine_lo, fine_hi, coarse):
    c0, c1 = cgr_guard.safe_code(SER_INP, start), cgr_guard.safe_code(SER_INP, stop)
    f0, f1 = cgr_guard.safe_code(SER_INP, fine_lo), cgr_guard.safe_code(SER_INP, fine_hi)
    up, c = [], c0
    while c <= c1:
        up.append(c)
        c += 1 if f0 <= c < f1 else coarse
    if up[-1] != c1:
        up.append(c1)
    return up + up[-2::-1]


def start_ok(r):
    """Output must be a quiet LOW inside the datasheet's DC output spec before anything is changed:
    VOD 245-445 mV, common mode 1.125-1.375 V (100 Ohm load). The CGR-201 reads the levels
    differently from the scope (30 Nov), so the check uses the spec, not the scope's levels."""
    return (state(r) == "LOW" and 0.245 <= -r["out_diff"] <= 0.445 and 1.125 <= r["out_cm"] <= 1.375
            and r["out_rms_mv"] < 10)


# ------------------------------------------------------------------ commands

def cmd_check(a):
    rd = open_unit(SER_RD)
    try:
        r = summarize(*grab(rd, 2)[:2])
        print(f"{SER_RD} outputs: {fmt(r)}")
        print("  start OK (quiet LOW, normal levels)" if start_ok(r) else
              "  NOT a quiet LOW at normal levels: tell Claude before changing anything")
    finally:
        rd.close()
    if a.monitor:
        gm = open_unit(SER_INP)
        try:
            ip, im, clip = monitors(gm)
            print(f"{SER_INP} monitors: IN+ {ip:.4f} V, IN- {im:.4f} V, IN+ - IN- {1e3*(ip-im):+.1f} mV"
                  f"{'  CLIPPED' if clip else ''}  (CGR-201 inputs: a few mV of offset each)")
        finally:
            gm.close()


def cmd_sweep(a):
    codes = plan(a.start, a.stop, a.fine_lo, a.fine_hi, a.coarse)
    v = lambda c: cgr_guard.volts_of(SER_INP, c)  # noqa: E731
    print(f"{len(codes)} steps, IN+ setting {v(codes[0]):.3f} -> {v(max(codes)):.3f} -> {v(codes[-1]):.3f} V "
          f"(codes {codes[0]}..{max(codes)}..{codes[-1]}), {a.captures} x 26 ms windows per step")
    if a.dry_run:
        print("codes:", codes)
        return
    rd = open_unit(SER_RD)
    gi = open_unit(SER_INP)
    rows = []
    out = os.path.join(DATA, f"cmp_cgr_sweep_{datetime.now():%Y%m%d_%H%M%S}.csv")
    try:
        r0 = summarize(*grab(rd, 1)[:2])
        print(f"start: {fmt(r0)}")
        if not start_ok(r0) and not a.force:
            sys.exit("Output is not a quiet LOW at normal levels. Nothing sent. Check the wiring / tell Claude.")
        for i, code in enumerate(codes):
            cgr_guard.send_dc(gi, SER_INP, code)
            time.sleep(a.settle)
            ip = im = float("nan")
            if a.monitor:
                ip, im, _ = monitors(gi)
            A, B, clip = grab(rd, a.captures)
            r = summarize(A, B)
            r.update(step=i, dir="up" if i < len(codes) // 2 + 1 else "down", code=code, set_v=v(code),
                     in_p_mon=ip, in_m_mon=im, diff_in_mon_mv=1e3 * (ip - im), clipped=clip, state=state(r),
                     time=datetime.now().isoformat(timespec="seconds"))
            rows.append(r)
            mon = f"IN+-IN- {r['diff_in_mon_mv']:+6.1f} mV (mon)  " if a.monitor else ""
            print(f"{i:3d} {r['dir']:4s} set {r['set_v']:.4f}  {mon}{fmt(r)}{'  CLIP' if clip else ''}", flush=True)
    finally:
        cgr_guard.send_dc(gi, SER_INP, codes[0])
        print(f"IN+ back to {v(codes[0]):.3f} V (start level)")
        gi.close()
        rd.close()
        write_csv(out, rows)


class Toggler(threading.Thread):
    """Switch IN+ between two guarded DC codes every half_s seconds until stopped; ends at `lo`."""

    def __init__(self, g, lo, hi, half_s):
        super().__init__(daemon=True)
        self.g, self.lo, self.hi, self.half = g, lo, hi, half_s
        self.stop_evt = threading.Event()
        self.count, self.error = 0, None

    def run(self):
        try:
            level, t = self.hi, time.monotonic()
            while not self.stop_evt.is_set():
                cgr_guard.send_offset(self.g, SER_INP, level)
                self.count += 1
                level = self.lo if level == self.hi else self.hi
                t += self.half
                time.sleep(max(0.0, t - time.monotonic()))
        except Exception as e:  # noqa: BLE001  (reported by the main thread)
            self.error = e
        finally:
            try:
                cgr_guard.send_offset(self.g, SER_INP, self.lo)
            except Exception as e:  # noqa: BLE001
                self.error = self.error or e


def cmd_pulse(a):
    idles = [float(x) for x in a.idles.split(",")]
    tops = [float(x) for x in a.tops.split(",")]
    cases = [(cgr_guard.safe_code(SER_INP, i), cgr_guard.safe_code(SER_INP, t)) for i in idles for t in tops if t > i]
    v = lambda c: cgr_guard.volts_of(SER_INP, c)  # noqa: E731
    print(f"{len(cases)} cases (idle -> top, IN+ settings), half period {a.half_ms} ms, "
          f"{a.windows} windows while pulsing + {a.after} after; start level {v(cases[0][0]):.3f} V")
    for lo, hi in cases:
        print(f"  idle {v(lo):.3f} V (code {lo})  top {v(hi):.3f} V (code {hi})")
    if a.dry_run:
        return
    rd = open_unit(SER_RD)
    gi = open_unit(SER_INP)
    stamp = f"{datetime.now():%Y%m%d_%H%M%S}"
    out = os.path.join(DATA, f"cmp_cgr_pulse_{stamp}.csv")
    rows, raw = [], {}
    try:
        cgr_guard.send_dc(gi, SER_INP, cases[0][0])  # DC mode, at the first idle level
        time.sleep(0.5)
        r0 = summarize(*grab(rd, 1)[:2])
        print(f"start: {fmt(r0)}")
        if not start_ok(r0) and not a.force:
            sys.exit("Output is not a quiet LOW at normal levels. Nothing toggled. Tell Claude.")
        for k, (lo, hi) in enumerate(cases):
            # 1. static levels first: top, then idle (slow reference for this case)
            for phase, code in (("static_top", hi), ("static_idle", lo)):
                cgr_guard.send_offset(gi, SER_INP, code)
                time.sleep(a.settle)
                A, B, clip = grab(rd, 1)
                r = summarize(A, B)
                rows.append(dict(case=k, phase=phase, window=0, idle_v=v(lo), top_v=v(hi), half_ms=a.half_ms,
                                 toggles=0, clipped=clip, state=state(r), **r, time=datetime.now().isoformat(timespec="seconds")))
                raw[f"c{k}_{phase}"] = np.stack([A, B])
                print(f"case {k} {phase:12s} IN+ {v(code):.3f}  {fmt(r)}", flush=True)
            # 2. pulsing
            tg = Toggler(gi, lo, hi, a.half_ms / 1000)
            tg.start()
            try:
                for w in range(a.windows):
                    A, B, clip = grab(rd, 1)
                    r = summarize(A, B)
                    rows.append(dict(case=k, phase="pulsing", window=w, idle_v=v(lo), top_v=v(hi), half_ms=a.half_ms,
                                     toggles=tg.count, clipped=clip, state=state(r), **r,
                                     time=datetime.now().isoformat(timespec="seconds")))
                    raw[f"c{k}_pulsing_{w}"] = np.stack([A, B])
                    print(f"case {k} pulsing w{w}    {v(lo):.3f}<->{v(hi):.3f}  {fmt(r)}", flush=True)
            finally:
                tg.stop_evt.set()
                tg.join(2)
            if tg.error:
                raise tg.error
            # 3. after: IN+ held at idle; a quiet LOW means no latching
            time.sleep(a.settle)
            for w in range(a.after):
                A, B, clip = grab(rd, 1)
                r = summarize(A, B)
                rows.append(dict(case=k, phase="after", window=w, idle_v=v(lo), top_v=v(hi), half_ms=a.half_ms,
                                 toggles=tg.count, clipped=clip, state=state(r), **r,
                                 time=datetime.now().isoformat(timespec="seconds")))
                raw[f"c{k}_after_{w}"] = np.stack([A, B])
                print(f"case {k} after   w{w}    IN+ {v(lo):.3f}  {fmt(r)}", flush=True)
            if state(rows[-1]) != "LOW":
                print(f"case {k}: output NOT a quiet LOW after the pulses (latched?). Stopping here; no reset done.")
                break
    finally:
        cgr_guard.send_dc(gi, SER_INP, cases[0][0])
        print(f"IN+ back to {v(cases[0][0]):.3f} V (first idle level)")
        gi.close()
        rd.close()
        write_csv(out, rows)
        if raw:
            np.savez_compressed(out.replace(".csv", ".npz"), fs=156.25e3, **raw)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--monitor", action="store_true")
    s = sub.add_parser("sweep")
    s.add_argument("--start", type=float, default=1.10)
    s.add_argument("--stop", type=float, default=1.32)
    s.add_argument("--fine-lo", type=float, default=1.15)
    s.add_argument("--fine-hi", type=float, default=1.26)
    s.add_argument("--coarse", type=int, default=4)
    s.add_argument("--captures", type=int, default=1, help="26 ms windows per step (each takes ~1.5 s over USB)")
    s.add_argument("--settle", type=float, default=0.2)
    s.add_argument("--monitor", action="store_true")
    s.add_argument("--force", action="store_true", help="start even if the output is not a quiet LOW")
    s.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("pulse")
    p.add_argument("--idles", default="1.10,1.18")
    p.add_argument("--tops", default="1.22,1.24,1.26,1.30,1.35")
    p.add_argument("--half-ms", type=float, default=10.0, help="time at each level while pulsing")
    p.add_argument("--windows", type=int, default=4)
    p.add_argument("--after", type=int, default=3)
    p.add_argument("--settle", type=float, default=0.2)
    p.add_argument("--force", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    try:
        {"check": cmd_check, "sweep": cmd_sweep, "pulse": cmd_pulse}[a.cmd](a)
    except cgr_guard.Refused as e:
        sys.exit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
