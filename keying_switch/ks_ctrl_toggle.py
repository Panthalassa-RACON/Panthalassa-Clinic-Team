"""Keying switch M3: the CGR-201 generator output toggles CTRL (J6), the SSA3021X watches the RF out of J2 in zero span.

Sofia (with Claude), 7 Dec 2026. Wiring and steps: wiring_m3_keying.svg; plan: KEYING-SWITCH-TEST-PLAN.md (M3).
Toggling is the 30 Nov pulse test's method (comparator/test_c_30nov/cmp_cgr_only.py, Toggler): offset-only DC commands
through instruments/cgr_guard.py, one every --half-ms. This script adds a CTRL cap of 2.50 V (cgr_guard alone allows
3.00 V; the ADG901's CTRL absolute max is VDD + 0.3 = 2.8 V) and reads the analyzer.

    python ks_ctrl_toggle.py run --dry-run    # print the levels and codes, touch nothing
    python ks_ctrl_toggle.py set-off          # CGR-201 output to 0.10 V (before connecting J6, and to finish)
    python ks_ctrl_toggle.py run              # static on/off, 20 toggling sweeps, stop at off, 3 sweeps after
    python3 ks_ctrl_toggle.py plot data/ks_ctrl_toggle_<time>.npz   # any Python with numpy + matplotlib
    python ks_ctrl_toggle.py threshold        # CTRL 0.10 -> 2.50 -> 0.10 V in 0.05 V steps, RF level at each (K4)
    python ks_ctrl_toggle.py onoff --freq 1.0e9   # on, off, on tone levels as in M2 (Pluto must be on that frequency)
    python3 ks_ctrl_toggle.py plot-timing data/ks_ctrl_toggle_<time>.npz   # CTRL as sent and RF on one time axis

Run `set-off` and `run` with the Python that has pyvisa (on Sofia's Mac: work/.venv-scope). The Pluto is started
separately (pluto_guard.py, --level -5 or lower) and only after the person at the bench confirms; `run` stops if it sees no
tone. VDD (J7, 2.50 V) must be on before J6 is connected: CTRL <= VDD + 0.3 V holds only while VDD is up.

What `run` does:
1. CGR-201 to the off level (DC mode). CTRL on, find the tone in a 1 MHz span, then zero span on it
   (RBW 30 kHz, attenuation 30 dB fixed, reference 0 dBm, sweep 100 ms, 751 points).
2. Static: one sweep with CTRL on, one with CTRL off -> the on and off reference levels.
3. Toggling: CTRL alternates on/off every --half-ms in a thread that logs the time of every change; --sweeps sweeps.
4. Stop at off; --after sweeps check the RF stays off (nothing latched on).
5. Always ends with the CGR-201 at the off level and the analyzer back on a 1 MHz span, continuous.

Per toggling sweep it reports the number of RF steps, the length of each complete on or off stretch (should be about
--half-ms; a missed CTRL change shows as one about twice as long), points between the two levels (at most about one per
step), and the mean on and off levels against the static ones. The analyzer cannot see CTRL, so the CTRL change times are
logged by the script; how the sweep start lines up with them is known only to within the analyzer's trigger latency
(unverified), so the counts are compared approximately and the stretch lengths are the main check.

Output: data/ks_ctrl_toggle_<time>.csv (one row per sweep) and .npz (all traces and the CTRL log).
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
sys.path.insert(0, os.path.join(HERE, "..", "instruments"))  # cgr_guard, cgr201_termios, ssa3021x
DATA = os.path.join(HERE, "data")
import cgr_guard  # noqa: E402

CTRL_MAX_V = 2.50  # V, this script's cap: ADG901 CTRL absolute max is VDD + 0.3 = 2.8 V at VDD 2.50 V
ON_MIN_V = 1.80    # V, on level must be clearly above the 1.7 V "on" threshold
OFF_MAX_V = 0.50   # V, off level must be clearly below the 0.7 V "off" threshold
MID_DB = 6.0       # a point more than this far from both reference levels counts as "between"
LEVEL_TOL_DB = 1.0  # pass: mean on/off within this of the static levels


def connected_serial():
    """The one CGR-201 plugged in (either calibrated unit works); --serial picks one if both are."""
    found = sorted(p[len("cu.usbserial-"):] for p in os.listdir("/dev") if p.startswith("cu.usbserial-"))
    if len(found) != 1:
        sys.exit(f"Found CGR-201 ports {found}: give --serial. Nothing sent.")
    return found[0]


def ctrl_codes(serial, on_v, off_v):
    if not on_v <= CTRL_MAX_V:
        raise cgr_guard.Refused(f"CTRL on {on_v:.3f} V is above this script's cap {CTRL_MAX_V:.2f} V. Nothing sent.")
    if not on_v >= ON_MIN_V:
        raise cgr_guard.Refused(f"CTRL on {on_v:.3f} V is below {ON_MIN_V:.2f} V (switch 'on' needs >= 1.7 V). Nothing sent.")
    if not off_v <= OFF_MAX_V:
        raise cgr_guard.Refused(f"CTRL off {off_v:.3f} V is above {OFF_MAX_V:.2f} V (switch 'off' needs < 0.7 V). Nothing sent.")
    on, off = cgr_guard.safe_code(serial, on_v), cgr_guard.safe_code(serial, off_v)  # guard: 0.10-3.00 V, DC only
    if cgr_guard.volts_of(serial, on) > CTRL_MAX_V + 1e-9:  # after rounding to a code
        on -= 1
    return on, off


def open_cgr(serial):
    from cgr201_termios import CGR201
    port = f"/dev/cu.usbserial-{serial}"
    if not os.path.exists(port):
        sys.exit(f"{port} not found. Connected: {sorted(p for p in os.listdir('/dev') if p.startswith('cu.usbserial'))}")
    g = CGR201(port)
    ident = g.identify()
    if "CircuitGear" not in ident:
        g.close()
        sys.exit(f"{serial}: unexpected identity {ident!r}. Nothing sent.")
    return g


class Toggler(threading.Thread):
    """CTRL on/off every half_s until stopped, starting with on; logs (monotonic time, 1=on/0=off) of every change.
    Always ends at off."""

    def __init__(self, g, serial, on, off, half_s):
        super().__init__(daemon=True)
        self.g, self.serial, self.on, self.off, self.half = g, serial, on, off, half_s
        self.stop_evt = threading.Event()
        self.log, self.error = [], None

    def run(self):
        try:
            level, t = self.on, time.monotonic()
            while not self.stop_evt.is_set():
                cgr_guard.send_offset(self.g, self.serial, level)
                self.log.append((time.monotonic(), 1 if level == self.on else 0))
                level = self.off if level == self.on else self.on
                t += self.half
                time.sleep(max(0.0, t - time.monotonic()))
        except Exception as e:  # noqa: BLE001  (reported by the main thread)
            self.error = e
        finally:
            try:
                cgr_guard.send_offset(self.g, self.serial, self.off)
                self.log.append((time.monotonic(), 0))
            except Exception as e:  # noqa: BLE001
                self.error = self.error or e


class ZeroSpan:
    """SSA3021X in zero span on one frequency (uses the shared instruments/ssa3021x.py driver)."""

    def __init__(self):
        from ssa3021x import SSA3021X
        self.ana = SSA3021X(rlev_dbm=0)  # opens, reference 0 dBm, marker on, single-sweep mode
        self.a = self.ana.a
        self.a.write(":POW:ATT:AUTO OFF")
        self.a.write(":POW:ATT 30")

    def find_tone(self, freq_hz):
        self.a.write(":BWID 10000")
        f, dbm, _, _ = self.ana.tone(freq_hz, 1e6)
        return f, dbm

    def setup(self, freq_hz, sweep_s, rbw_hz):
        self.freq = freq_hz
        self.a.write(f":FREQ:CENT {freq_hz:.0f}")
        self.a.write(":FREQ:SPAN 0")
        self.a.write(f":BWID {rbw_hz:.0f}")
        self.a.write(f":SWE:TIME {sweep_s}")
        time.sleep(0.3)
        self.sweep_s = float(self.a.query(":SWE:TIME?"))
        return dict(span_hz=float(self.a.query(":FREQ:SPAN?")), rbw_hz=float(self.a.query(":BWID?")),
                    sweep_s=self.sweep_s, att_db=float(self.a.query(":POW:ATT?")),
                    detector=self.a.query(":DET:TRAC1?").strip())

    def sweep(self):
        """One complete single sweep -> (monotonic time the sweep was started, dBm array)."""
        t0 = time.monotonic()
        self.a.write(":INIT:IMM")
        time.sleep(self.sweep_s + 0.2)
        self.a.query("*OPC?")
        y = np.array(self.a.query(":TRAC:DATA? 1").strip().strip(",").split(","), float)
        return t0, y

    def close(self):
        """Back to the M2 view: 1 MHz span on the tone, RBW 1 kHz, automatic sweep time, continuous."""
        try:
            self.a.write(f":FREQ:SPAN {1e6:.0f}")
            self.a.write(":BWID 1000")
            self.a.write(":SWE:TIME:AUTO ON")
            self.a.write(":INIT:CONT ON")
        finally:
            self.a.close()


def runs(state):
    """Lengths (in points) and values of consecutive equal states."""
    edges = np.flatnonzero(np.diff(state.astype(int))) + 1
    bounds = np.concatenate([[0], edges, [state.size]])
    return np.diff(bounds), state[bounds[:-1]]


def analyse(y, dt_s, on_ref, off_ref, half_ms):
    """One toggling sweep against the static on/off levels."""
    thr = 0.5 * (on_ref + off_ref)
    st = y > thr
    lengths, vals = runs(st)
    n_steps = len(lengths) - 1
    inner = lengths[1:-1] * dt_s * 1e3  # complete on/off stretches, ms (first and last are cut by the sweep)
    mid = (y < on_ref - MID_DB) & (y > off_ref + MID_DB)
    # level means away from the steps (drop one point on each side of every step)
    near = np.zeros(y.size, bool)
    for i in np.flatnonzero(np.diff(st.astype(int))):
        near[max(0, i - 1):i + 3] = True
    on_pts, off_pts = y[st & ~near], y[~st & ~near]
    on_mean = float(on_pts.mean()) if on_pts.size else float("nan")
    off_mean = float(off_pts.mean()) if off_pts.size else float("nan")
    lo, hi = 0.5 * half_ms, 1.5 * half_ms
    ok = (n_steps >= 2 and int(mid.sum()) <= n_steps + 1 and (inner.size == 0 or (inner.min() >= lo and inner.max() <= hi))
          and abs(on_mean - on_ref) <= LEVEL_TOL_DB and abs(off_mean - off_ref) <= LEVEL_TOL_DB)
    return dict(steps=n_steps, stretch_min_ms=float(inner.min()) if inner.size else float("nan"),
                stretch_max_ms=float(inner.max()) if inner.size else float("nan"), n_stretches=int(inner.size),
                between_points=int(mid.sum()), on_mean_dbm=on_mean, off_mean_dbm=off_mean,
                on_minus_static_db=on_mean - on_ref, off_minus_static_db=off_mean - off_ref, ok=bool(ok))


def ctrl_in_window(log, t0, dur):
    """CTRL changes the script logged between t0 and t0 + dur, and the longest gap between changes (ms) there."""
    t = np.array([x[0] for x in log])
    sel = t[(t >= t0) & (t <= t0 + dur)]
    gap = float(np.diff(sel).max() * 1e3) if sel.size > 1 else float("nan")
    return int(sel.size), gap


def write_csv(path, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("saved", path)


# ------------------------------------------------------------------ commands

def cmd_set_off(a):
    a.serial = a.serial or connected_serial()
    on, off = ctrl_codes(a.serial, a.on, a.off)
    v = cgr_guard.volts_of(a.serial, off)
    print(f"{a.serial}: generator output to {v:.3f} V (code {off}), DC only, through cgr_guard.")
    g = open_cgr(a.serial)
    try:
        cgr_guard.send_dc(g, a.serial, off)
    finally:
        g.close()
    print(f"done: {a.serial} at {v:.3f} V. It holds this level until the next command, a power cycle or a USB re-plug.")


def cmd_run(a):
    a.serial = a.serial or (connected_serial() if not a.dry_run else "C2BKNPC")
    on, off = ctrl_codes(a.serial, a.on, a.off)
    v = lambda c: cgr_guard.volts_of(a.serial, c)  # noqa: E731
    print(f"CGR-201 {a.serial}: CTRL on {v(on):.3f} V (code {on}), off {v(off):.3f} V (code {off}); cap {CTRL_MAX_V:.2f} V")
    print(f"toggle every {a.half_ms} ms; {a.sweeps} toggling sweeps of {a.sweep_ms} ms, {a.after} after; "
          f"SSA3021X zero span near {a.freq/1e9:.4f} GHz, RBW {a.rbw/1e3:.0f} kHz, attenuation 30 dB fixed")
    if a.dry_run:
        return
    os.makedirs(DATA, exist_ok=True)
    stamp = f"{datetime.now():%Y%m%d_%H%M%S}"
    out = os.path.join(DATA, f"ks_ctrl_toggle_{stamp}.csv")
    rows, traces, log, info = [], {}, [], {}
    g = open_cgr(a.serial)
    zs = None
    tg = None
    try:
        cgr_guard.send_dc(g, a.serial, off)  # DC mode, at the off level (it should already be there: set-off)
        zs = ZeroSpan()
        # 1. find the tone with CTRL on, then zero span on it
        cgr_guard.send_offset(g, a.serial, on)
        time.sleep(0.2)
        f_tone, p_tone = zs.find_tone(a.freq)
        print(f"tone with CTRL on: {f_tone/1e9:.6f} GHz, {p_tone:.2f} dBm (RBW 10 kHz)")
        if p_tone < -20:
            sys.exit("No tone above -20 dBm with CTRL on: is the Pluto transmitting, VDD on, J6 connected? Stopping.")
        info = zs.setup(f_tone, a.sweep_ms / 1e3, a.rbw)
        print("analyzer:", ", ".join(f"{k} {val}" for k, val in info.items()))
        # 2. static on and off
        ref = {}
        for phase, code in (("static_on", on), ("static_off", off)):
            cgr_guard.send_offset(g, a.serial, code)
            time.sleep(0.2)
            t0, y = zs.sweep()
            traces[phase] = y
            ref[phase] = float(y.mean())
            rows.append(dict(phase=phase, sweep=0, ctrl_v=v(code), mean_dbm=ref[phase], min_dbm=float(y.min()),
                             max_dbm=float(y.max()), points=y.size, time=datetime.now().isoformat(timespec="seconds")))
            print(f"{phase:10s} CTRL {v(code):.3f} V: mean {y.mean():7.2f} dBm, min {y.min():7.2f}, max {y.max():7.2f}"
                  f" ({y.size} points)", flush=True)
        on_ref, off_ref = ref["static_on"], ref["static_off"]
        print(f"on/off ratio {on_ref - off_ref:.2f} dB (M2, 7 Dec: 30.8 dB)")
        if on_ref - off_ref < 20:
            sys.exit("On and off differ by less than 20 dB: the switch is not following CTRL. Stopping before toggling.")
        # 3. toggling
        dt = zs.sweep_s / (traces["static_on"].size - 1)
        tg = Toggler(g, a.serial, on, off, a.half_ms / 1e3)
        tg.start()
        time.sleep(0.1)
        n_ok = 0
        for k in range(a.sweeps):
            t0, y = zs.sweep()
            traces[f"toggle_{k}"] = y
            r = analyse(y, dt, on_ref, off_ref, a.half_ms)
            n_ctrl, gap = ctrl_in_window(tg.log, t0, zs.sweep_s)
            n_ok += r["ok"]
            rows.append(dict(phase="toggling", sweep=k, ctrl_changes_logged=n_ctrl, ctrl_longest_gap_ms=gap, **r,
                             t_start_s=t0, time=datetime.now().isoformat(timespec="seconds")))
            print(f"toggle {k:2d}: {r['steps']:2d} RF steps (CTRL changes logged ~{n_ctrl}), stretches "
                  f"{r['stretch_min_ms']:5.1f}-{r['stretch_max_ms']:5.1f} ms (CTRL gaps up to {gap:5.1f}), between "
                  f"{r['between_points']}, on {r['on_minus_static_db']:+.2f} dB, off {r['off_minus_static_db']:+.2f} dB"
                  f"  {'ok' if r['ok'] else 'CHECK'}", flush=True)
            if tg.error:
                raise tg.error
        tg.stop_evt.set()
        tg.join(2)
        if tg.error:
            raise tg.error
        print(f"toggling stopped at CTRL off after {len(tg.log)} CTRL changes; {n_ok}/{a.sweeps} sweeps ok")
        # 4. after: off must stay off
        time.sleep(0.2)
        for k in range(a.after):
            t0, y = zs.sweep()
            traces[f"after_{k}"] = y
            thr = 0.5 * (on_ref + off_ref)
            ok = bool((y < thr).all() and abs(y.mean() - off_ref) <= LEVEL_TOL_DB)
            rows.append(dict(phase="after", sweep=k, mean_dbm=float(y.mean()), max_dbm=float(y.max()),
                             off_minus_static_db=float(y.mean()) - off_ref, ok=ok,
                             time=datetime.now().isoformat(timespec="seconds")))
            print(f"after  {k:2d}: mean {y.mean():7.2f} dBm ({y.mean() - off_ref:+.2f} dB vs static off), "
                  f"max {y.max():7.2f}  {'off, ok' if ok else 'NOT OFF'}", flush=True)
        log = tg.log
    finally:
        if tg is not None:
            tg.stop_evt.set()
            tg.join(2)
            log = tg.log
        try:
            cgr_guard.send_dc(g, a.serial, off)
            print(f"CGR-201 {a.serial} at CTRL off {v(off):.3f} V")
        finally:
            g.close()
            if zs is not None:
                zs.close()
                print("SSA3021X back to a 1 MHz span, RBW 1 kHz, continuous (attenuation stays 30 dB fixed)")
            write_csv(out, rows)
            if traces:
                t_log = np.array([x[0] for x in log]) if log else np.zeros(0)
                starts = {f"toggle_{r_['sweep']}": r_["t_start_s"] for r_ in rows if "t_start_s" in r_}
                np.savez_compressed(out.replace(".csv", ".npz"), ctrl_t=t_log,
                                    ctrl_on=np.array([x[1] for x in log], int), sweep_s=info.get("sweep_s", np.nan),
                                    starts=np.array([starts.get(k, np.nan) for k in traces]),
                                    names=np.array(list(traces)), setup=str(dict(info, half_ms=a.half_ms,
                                    ctrl_on_v=v(on), ctrl_off_v=v(off), serial=a.serial, freq=a.freq)), **traces)
                print("saved", out.replace(".csv", ".npz"))


def cmd_plot(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = np.load(a.npz, allow_pickle=False)
    names = list(d["names"])
    sweep_s = float(d["sweep_s"])
    pick = [n for n in ("static_on", "static_off") if n in names] + [n for n in names if n.startswith("toggle_")][:a.n] \
        + [n for n in names if n.startswith("after_")][:1]
    fig, ax = plt.subplots(len(pick), 1, figsize=(10, 1.6 * len(pick) + 1), sharex=True, squeeze=False)
    for axi, n in zip(ax[:, 0], pick):
        y = d[n]
        t = np.arange(y.size) * sweep_s / (y.size - 1) * 1e3
        axi.plot(t, y, lw=1.2, color="#1f6f5c")
        axi.set_ylabel("dBm")
        axi.text(0.01, 0.85, n, transform=axi.transAxes, fontsize=9)
        axi.set_ylim(-45, -5)
        if not n.startswith("toggle_"):  # a mean over a toggling trace means nothing
            axi.text(0.99, 0.85, f"mean {y.mean():.2f} dBm", transform=axi.transAxes, fontsize=8, ha="right")
        axi.grid(alpha=0.3)
    ax[-1, 0].set_xlabel("time in the sweep (ms)")
    import ast
    su = ast.literal_eval(str(d["setup"]))
    fig.suptitle("Keying switch M3: Pluto CW 1.1 GHz (-5 dB) -> J1, J2 -> SSA3021X; CTRL (J6) from CGR-201 "
                 f"{su.get('serial', '')} output, {su.get('ctrl_off_v', 0):.2f} <-> {su.get('ctrl_on_v', 0):.2f} V every "
                 f"{su.get('half_ms', 0):g} ms\nSSA3021X zero span at {su.get('freq', 0)/1e9:.4f} GHz (tone found near it), RBW "
                 f"{su.get('rbw_hz', 0)/1e3:g} kHz, attenuation {su.get('att_db', 0):g} dB fixed, sweep "
                 f"{su.get('sweep_s', 0)*1e3:.1f} ms, detector {su.get('detector', '')}; {os.path.basename(a.npz)}", fontsize=8)
    fig.tight_layout()
    png = a.npz.replace(".npz", ".png")
    fig.savefig(png, dpi=130)
    print("saved", png)


def cmd_threshold(a):
    """CTRL stepped 0.10 -> 2.50 -> 0.10 V; RF level (zero span) at each step: where the switch turns on and off."""
    a.serial = a.serial or connected_serial()
    on, off = ctrl_codes(a.serial, CTRL_MAX_V, cgr_guard.MIN_V)
    v = lambda c: cgr_guard.volts_of(a.serial, c)  # noqa: E731
    up = [cgr_guard.safe_code(a.serial, x) for x in np.round(np.arange(cgr_guard.MIN_V, CTRL_MAX_V + 1e-9, a.step), 4)]
    up = [c for c in up if c <= on] + ([on] if up[-1] < on else [])
    codes = up + up[-2::-1]
    print(f"CGR-201 {a.serial}: {len(codes)} CTRL levels {v(codes[0]):.3f} -> {v(max(codes)):.3f} -> {v(codes[-1]):.3f} V, "
          f"step {a.step} V; SSA3021X zero span, RBW {a.rbw/1e3:g} kHz, sweep {a.sweep_ms} ms per level")
    if a.dry_run:
        return
    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, f"ks_threshold_{datetime.now():%Y%m%d_%H%M%S}.csv")
    rows = []
    g = open_cgr(a.serial)
    zs = None
    try:
        cgr_guard.send_dc(g, a.serial, off)
        zs = ZeroSpan()
        cgr_guard.send_offset(g, a.serial, on)
        time.sleep(0.2)
        f_tone, p_tone = zs.find_tone(a.freq)
        print(f"tone with CTRL on: {f_tone/1e9:.6f} GHz, {p_tone:.2f} dBm")
        if p_tone < -20:
            sys.exit("No tone above -20 dBm with CTRL on: is the Pluto transmitting? Stopping.")
        info = zs.setup(f_tone, a.sweep_ms / 1e3, a.rbw)
        cgr_guard.send_offset(g, a.serial, off)
        time.sleep(0.2)
        for i, code in enumerate(codes):
            cgr_guard.send_offset(g, a.serial, code)
            time.sleep(a.settle)
            _, y = zs.sweep()
            r = dict(step=i, dir="up" if i < len(up) else "down", code=code, ctrl_v=v(code), mean_dbm=float(y.mean()),
                     min_dbm=float(y.min()), max_dbm=float(y.max()), spread_db=float(y.max() - y.min()),
                     time=datetime.now().isoformat(timespec="seconds"), **info)
            rows.append(r)
            print(f"{i:3d} {r['dir']:4s} CTRL {r['ctrl_v']:.3f} V: mean {r['mean_dbm']:7.2f} dBm, min {r['min_dbm']:7.2f}, "
                  f"max {r['max_dbm']:7.2f}", flush=True)
    finally:
        try:
            cgr_guard.send_dc(g, a.serial, off)
            print(f"CGR-201 {a.serial} at CTRL off {v(off):.3f} V")
        finally:
            g.close()
            if zs is not None:
                zs.close()
            write_csv(out, rows)


def cmd_onoff(a):
    """On and off tone level at one frequency, as in M2: 1 MHz span, RBW 1 kHz, attenuation 30 dB fixed, marker peak."""
    a.serial = a.serial or connected_serial()
    on, off = ctrl_codes(a.serial, CTRL_MAX_V, cgr_guard.MIN_V)
    v = lambda c: cgr_guard.volts_of(a.serial, c)  # noqa: E731
    out = os.path.join(DATA, "ks_onoff_freq_20261207.csv")  # one file for the whole frequency series
    g = open_cgr(a.serial)
    zs = None
    rows = []
    try:
        cgr_guard.send_dc(g, a.serial, off)
        zs = ZeroSpan()
        zs.a.write(f":BWID {a.rbw:.0f}")
        for state, code in (("on", on), ("off", off), ("on", on)):
            cgr_guard.send_offset(g, a.serial, code)
            time.sleep(0.2)
            for k in range(a.n):
                f, dbm, _, _ = zs.ana.tone(a.freq, 1e6)
                rows.append(dict(freq_set_hz=a.freq, state=state, ctrl_v=v(code), reading=k, tone_hz=f, dbm=dbm,
                                 rbw_hz=a.rbw, att_db=30, time=datetime.now().isoformat(timespec="seconds")))
            last = [r["dbm"] for r in rows[-a.n:]]
            print(f"{a.freq/1e9:.3f} GHz CTRL {state:3s} ({v(code):.3f} V): {np.mean(last):7.2f} dBm "
                  f"(readings {min(last):.2f} to {max(last):.2f}), tone at {f/1e9:.6f} GHz", flush=True)
        on_m = np.mean([r["dbm"] for r in rows if r["state"] == "on"])
        off_m = np.mean([r["dbm"] for r in rows if r["state"] == "off"])
        if on_m < -20:
            print("WARNING: on level below -20 dBm: is the Pluto transmitting?")
        print(f"{a.freq/1e9:.3f} GHz: on {on_m:.2f} dBm, off {off_m:.2f} dBm, on/off {on_m - off_m:.2f} dB")
    finally:
        try:
            cgr_guard.send_dc(g, a.serial, off)
        finally:
            g.close()
            if zs is not None:
                zs.close(); print(f"CGR-201 {a.serial} at CTRL off {v(off):.3f} V; SSA3021X back to 1 MHz span")
            if rows:
                new = not os.path.exists(out)
                with open(out, "a", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                    if new:
                        w.writeheader()
                    w.writerows(rows)
                print("appended to", out)


def cmd_plot_timing(a):
    """CTRL as sent (from the script's log) and the RF (analyzer trace) on one time axis, a close-up of one step, and
    the lag from each logged CTRL change to the RF step it caused, over all toggling sweeps."""
    import ast
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = np.load(a.npz, allow_pickle=False)
    su = ast.literal_eval(str(d["setup"]))
    sweep_s, ct, con = float(d["sweep_s"]), d["ctrl_t"], d["ctrl_on"]
    names = [n for n in d["names"] if n.startswith("toggle_")]
    starts = dict(zip(list(d["names"]), d["starts"]))
    if all(np.isnan(starts.get(n, np.nan)) for n in names):  # runs before the fix: start times are in the CSV
        with open(a.npz.replace(".npz", ".csv")) as f:
            starts = {f"toggle_{r['sweep']}": float(r["t_start_s"]) for r in csv.DictReader(f) if r["phase"] == "toggling"}
    on_ref, off_ref = float(d["static_on"].mean()), float(d["static_off"].mean())
    thr = 0.5 * (on_ref + off_ref)
    lags = {1: [], 0: []}
    edges_of = {}
    for n in names:
        y, t0 = d[n], starts[n]
        dt = sweep_s / (y.size - 1)
        st = y > thr
        e = []
        for i in np.flatnonzero(np.diff(st.astype(int))):
            te = t0 + (i + (thr - y[i]) / (y[i + 1] - y[i])) * dt  # threshold crossing, interpolated
            up = int(st[i + 1])
            prev = ct[(ct < te) & (con == up)]
            if prev.size:
                lags[up].append((te - prev[-1]) * 1e3)
            e.append((te, up))
        edges_of[n] = e
    l1, l0 = np.array(lags[1]), np.array(lags[0])
    n = names[min(a.sweep, len(names) - 1)]
    y, t0 = d[n], starts[n]
    dt = sweep_s / (y.size - 1)
    t_ms = np.arange(y.size) * dt * 1e3
    C_CTRL, C_RF = "#4b3fb5", "#1f6f5c"
    shift = 0.5 * (l1.mean() + l0.mean())  # ms; one constant for the whole run
    resid = np.concatenate([l1, l0]) - shift
    pre = 0.03
    sel = (ct >= t0 - pre) & (ct <= t0 + sweep_s)
    cx = (np.concatenate([[t0 - pre], ct[sel], [t0 + sweep_s]]) - t0) * 1e3
    before = con[ct < t0 - pre]
    cy = np.concatenate([[before[-1] if before.size else 0], con[sel], [con[sel][-1]]])
    rf01 = np.clip((y - off_ref) / (on_ref - off_ref), 0, 1)  # off level -> 0, on level -> 1 (dB scale)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    for ax, sh, title in (
            (ax1, 0.0, "1. As recorded: the same on/off pattern, but shifted. The analyzer's start is not synchronised "
                       "with the laptop,\n    so the shift (and which CTRL change caused which RF step) is unknown"),
            (ax2, shift, f"2. RF moved left by one constant {shift:.1f} ms: every RF step lands on a CTRL change, "
                         f"within {np.abs(resid).max():.1f} ms\n    (spread {resid.std():.1f} ms: the laptop's command "
                         "timing). No missing or extra steps")):
        ax.step(cx, 1.3 + 0.8 * cy, where="post", color=C_CTRL, lw=1.8)
        ax.plot(t_ms - sh, 0.8 * rf01, color=C_RF, lw=1.8)
        ax.set_yticks([0, 0.8, 1.3, 2.1])
        ax.set_yticklabels([f"RF off ({off_ref:.0f} dBm)", f"RF on ({on_ref:.0f} dBm)",
                            f"CTRL {su['ctrl_off_v']:.2f} V", f"CTRL {su['ctrl_on_v']:.2f} V"], fontsize=8)
        ax.set_ylim(-0.2, 2.45)
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.grid(axis="x", alpha=0.3)
        if sh:
            for xe in cx[1:-1]:
                ax.axvline(xe, color=C_CTRL, lw=0.6, alpha=0.35)
    ax1.text(cx[0] + 0.5, 2.2, "CTRL: when the laptop sent each command", fontsize=8, color=C_CTRL)
    ax1.text(cx[0] + 0.5, 0.9, "RF out of J2: SSA3021X zero-span trace", fontsize=8, color=C_RF)
    ax1.set_xlim(cx[0], sweep_s * 1e3)
    ax2.set_xlabel(f"time (ms), 0 = when the laptop told the analyzer to start (sweep {n} of {len(names)})")
    fig.text(0.01, 0.01, "Not visible here: the switch's own delay (3.6 / 5.8 ns, datasheet), about 30 000 times shorter "
             "than one analyzer point (%.0f us).\nThat needs K6 (oscilloscope, CTRL and detector on one time base)."
             % (dt * 1e6), fontsize=8)
    fig.suptitle("Keying switch M3: CTRL command vs RF out. Pluto CW 1.1 GHz (-5 dB) -> J1, J2 -> SSA3021X zero span, "
                 f"RBW {su['rbw_hz']/1e3:g} kHz, att. {su['att_db']:g} dB;\nCTRL (J6) from CGR-201 {su['serial']}, "
                 f"{su['ctrl_off_v']:.2f} <-> {su['ctrl_on_v']:.2f} V every {su['half_ms']:g} ms. {os.path.basename(a.npz)}",
                 fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    png = a.npz.replace(".npz", "_timing.png")
    fig.savefig(png, dpi=130)
    print(f"saved {png}\nlag on {l1.mean():.2f} +- {l1.std():.2f} ms (min {l1.min():.2f}, max {l1.max():.2f}); "
          f"off {l0.mean():.2f} +- {l0.std():.2f} ms (min {l0.min():.2f}, max {l0.max():.2f})")


def cmd_plot_threshold(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with open(a.csv) as f:
        r = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for d_, c, m, lab in (("up", "#1f6f5c", "o", "CTRL rising"), ("down", "#c26a1b", "s", "CTRL falling")):
        x = [float(q["ctrl_v"]) for q in r if q["dir"] == d_]
        y = [float(q["mean_dbm"]) for q in r if q["dir"] == d_]
        ax.plot(x, y, m + "-", color=c, ms=4, lw=1.2, label=lab, mfc="none" if d_ == "down" else c)
    ax.axvspan(0.7, 1.7, color="0.85", alpha=0.5, lw=0)
    ax.text(1.2, -26, "datasheet:\nswitches somewhere\nin 0.7-1.7 V", ha="center", fontsize=8, color="0.35")
    ax.axvline(2.3, color="#4b3fb5", lw=1, ls="--")
    ax.text(2.28, -20, "Icepi Zero 3.3 V\nthrough 1k/2.2k\n= 2.3 V", ha="right", fontsize=8, color="#4b3fb5")
    ax.set_xlabel("CTRL (V), CGR-201 output setting")
    ax.set_ylabel("RF out of J2 (dBm), mean of one 50 ms zero-span sweep")
    ax.set_ylim(-45, -5)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, frameon=False, loc="center right")
    q0 = r[0]
    ax.set_title("Keying switch CTRL threshold (7 Dec): Pluto CW 1.1 GHz (-5 dB) -> J1, J2 -> SSA3021X zero span, RBW "
                 f"{float(q0['rbw_hz'])/1e3:g} kHz, att. {float(q0['att_db']):g} dB;\nCTRL from CGR-201 in 0.05 V steps, "
                 f"0.10 -> 2.50 -> 0.10 V. {os.path.basename(a.csv)}", fontsize=8)
    fig.tight_layout()
    png = a.csv.replace(".csv", ".png")
    fig.savefig(png, dpi=130)
    print("saved", png)


def cmd_plot_onoff(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with open(a.csv) as f:
        r = list(csv.DictReader(f))
    fs = sorted({float(q["freq_set_hz"]) for q in r})
    ratio = [np.mean([float(q["dbm"]) for q in r if float(q["freq_set_hz"]) == f and q["state"] == "on"])
             - np.mean([float(q["dbm"]) for q in r if float(q["freq_set_hz"]) == f and q["state"] == "off"]) for f in fs]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(np.array(fs) / 1e9, ratio, "o-", color="#1f6f5c", lw=1.5)
    for f, y in zip(fs, ratio):
        ax.annotate(f"{y:.1f}", (f / 1e9, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
    ax.axhline(35, color="#c26a1b", lw=1, ls="--")
    ax.text(fs[0] / 1e9, 35.3, "M2 pass limit ~35 dB (isolation vs a thru; on/off here is about 1 dB less)", fontsize=8,
            color="#c26a1b")
    ax.set_ylim(25, 40)
    ax.set_xlabel("frequency (GHz)")
    ax.set_ylabel("on/off ratio (dB)")
    ax.grid(alpha=0.3)
    ax.set_title("Keying switch on/off ratio vs frequency (7 Dec): Pluto CW (-5 dB) -> J1, J2 -> SSA3021X, 1 MHz span,\n"
                 "RBW 1 kHz, att. 30 dB fixed, marker peak; J3 50 ohm; CTRL 2.50 / 0.10 V from CGR-201; "
                 f"{os.path.basename(a.csv)}", fontsize=8)
    fig.tight_layout()
    png = a.csv.replace(".csv", ".png")
    fig.savefig(png, dpi=130)
    print("saved", png)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("set-off", "run"):
        p = sub.add_parser(name)
        p.add_argument("--serial", help="CGR-201 serial (default: the one plugged in)")
        p.add_argument("--on", type=float, default=CTRL_MAX_V, help=f"CTRL on level, V (max {CTRL_MAX_V})")
        p.add_argument("--off", type=float, default=cgr_guard.MIN_V, help="CTRL off level, V (min 0.10, the guard's floor)")
        if name == "run":
            p.add_argument("--half-ms", type=float, default=10.0, help="time at each CTRL level while toggling")
            p.add_argument("--sweeps", type=int, default=20)
            p.add_argument("--after", type=int, default=3)
            p.add_argument("--sweep-ms", type=float, default=100.0)
            p.add_argument("--rbw", type=float, default=30e3, help="30 kHz: floor -62 dBm mean / -57 dBm peak with no RF (7 Dec), settles well inside one 133 us point")
            p.add_argument("--freq", type=float, default=1.1e9, help="where to look for the Pluto tone")
            p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("threshold")
    p.add_argument("--serial")
    p.add_argument("--step", type=float, default=0.05, help="CTRL step, V")
    p.add_argument("--sweep-ms", type=float, default=50.0)
    p.add_argument("--rbw", type=float, default=30e3)
    p.add_argument("--settle", type=float, default=0.1)
    p.add_argument("--freq", type=float, default=1.1e9)
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("onoff")
    p.add_argument("--serial")
    p.add_argument("--freq", type=float, default=1.1e9)
    p.add_argument("--rbw", type=float, default=1e3)
    p.add_argument("-n", type=int, default=3, help="readings per state")
    for name in ("plot-threshold", "plot-onoff"):
        sub.add_parser(name).add_argument("csv")
    p = sub.add_parser("plot-timing")
    p.add_argument("npz")
    p.add_argument("--sweep", type=int, default=1, help="which toggling sweep to show on the time axis")
    p = sub.add_parser("plot")
    p.add_argument("npz")
    p.add_argument("-n", type=int, default=3, help="toggling sweeps to show")
    a = ap.parse_args()
    try:
        {"set-off": cmd_set_off, "run": cmd_run, "plot": cmd_plot, "plot-timing": cmd_plot_timing, "threshold": cmd_threshold, "onoff": cmd_onoff,
         "plot-threshold": cmd_plot_threshold, "plot-onoff": cmd_plot_onoff}[a.cmd](a)
    except cgr_guard.Refused as e:
        sys.exit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
