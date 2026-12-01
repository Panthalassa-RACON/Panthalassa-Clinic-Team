"""Pluto TX with hard output limits, through SoapySDR (same signal path as ed_sweep.py's PlutoTone).

Run with the Homebrew GNU Radio Python (it has gnuradio.soapy and the Pluto Soapy module):

    PY=/usr/local/Cellar/gnuradio/3.10.12.0_12/libexec/venv/bin/python
    $PY pluto_guard.py limits                 # print the limits and the worst case at each stage; no RF
    $PY pluto_guard.py off                    # Pluto TX to minimum (-89 dB) and no samples; use if anything is left on
    $PY pluto_guard.py cw 1.1e9 --level -10 --seconds 5
    $PY pluto_guard.py pulse 1.1e9 --rate 1000 --level 0 --seconds 5

Signal: a 100 kHz tone (amplitude AMP, default 0.7 = Test A) times an on/off gate, LO 100 kHz below the
carrier, as in ed_sweep.py, so Test A's level calibration (0 dB ~ 0 dBm at 1.1 GHz, 26 Oct) still applies.
TX level is in dB: 0 = full, -89 = minimum (Soapy gain = 89 + level).

SAFEGUARDS (all checked before any sample is sent, nothing else in the tests can bypass them):
  1. Worst-case power at the ED input = P_WORST_MAX_DBM (+11 dBm, the most the Pluto can give at full-scale
     samples and 0 dB) + 20 log10(AMP) + level + EXT_GAIN_DB. Refused above ED_POLICY_MAX_DBM (+10 dBm;
     ED working max +17, absolute max +19).
  2. Worst-case VENV = 1.14 V + 1.46 x Vrms at that power. Refused above CMP_IN_MAX_V (comparator VCC 3.3 V
     + 0.2 V working range = 3.5 V; absolute max 3.8 V).
  3. EXT_GAIN_DB is the gain of anything between the Pluto and the ED (0 = direct cable; a 10 dB pad = -10).
     If an amplifier is ever added, its gain MUST be entered here; the limits then tighten automatically.
  4. Samples: amplitude must be 0 < AMP <= 1 (full scale); the gate is only 0 or 1.
  5. Carrier 70 MHz - 6 GHz (AD9364 Pluto, ED band DC - 6 GHz).
  6. Turn-on order: gain at minimum -> samples -> gain raised to the level; turn-off: gain to minimum first,
     then the gate to zero. Every gain change is read back and must match.
  7. Off on exit: atexit + SIGINT/SIGTERM/SIGHUP handlers put the gain to minimum and stop the stream.
     Samples are streamed live from this Mac, so if the process is killed outright the stream stops and the
     RF goes away; only the LO leakage remains at the last gain until `pluto_guard.py off` is run.
  8. --seconds / max_on_s: every RF-on has a deadline; a background timer turns the RF off when it passes.
Only one program can hold the Pluto at a time (libiio USB). Close GNU Radio Companion etc. first.
"""
import argparse
import atexit
import math
import signal
import sys
import threading
import time

P_WORST_MAX_DBM = 11.0     # Pluto output at 0 dB, full-scale samples, any frequency, worst case (lab scripts)
EXT_GAIN_DB = 0.0          # gain between the Pluto and the ED RFIN (pads negative). EDIT IF THE CHAIN CHANGES.
ED_ABS_MAX_DBM = 19.0      # ADL5511 absolute maximum
ED_POLICY_MAX_DBM = 10.0   # our cap at the ED input (working range goes to +17 dBm)
EREF_V, VENV_SLOPE = 1.14, 1.46
CMP_VCC_V = 3.3
CMP_IN_MAX_V = CMP_VCC_V + 0.2  # ADCMP604 input working range; absolute max VCC + 0.5
F_MIN, F_MAX = 70e6, 6e9
GAIN_MIN = 0.0             # Soapy gain units: 0 = -89 dB attenuation, 89 = full
AMP_DEFAULT = 0.7
TONE_HZ = 100e3


class Refused(Exception):
    pass


def worst_dbm(level_db, amp=AMP_DEFAULT):
    return P_WORST_MAX_DBM + 20 * math.log10(amp) + level_db + EXT_GAIN_DB


def venv_of_dbm(p_dbm):
    vrms = math.sqrt(10 ** (p_dbm / 10) * 1e-3 * 50)
    return EREF_V + VENV_SLOPE * vrms


def max_level_db(amp=AMP_DEFAULT):
    """Highest TX level (dB) that passes both checks for this amplitude."""
    lim = ED_POLICY_MAX_DBM
    vrms_max = (CMP_IN_MAX_V - EREF_V) / VENV_SLOPE
    lim = min(lim, 10 * math.log10(vrms_max ** 2 / 50 / 1e-3))
    return min(0.0, lim - (P_WORST_MAX_DBM + 20 * math.log10(amp) + EXT_GAIN_DB))


def check(freq_hz, level_db, amp=AMP_DEFAULT):
    """Raises Refused unless this setting is safe for the ED and the comparator. Returns (worst dBm, worst VENV)."""
    if not 0 < amp <= 1:
        raise Refused(f"amplitude {amp} outside 0 < amp <= 1")
    if not F_MIN <= freq_hz <= F_MAX:
        raise Refused(f"carrier {freq_hz/1e6:.1f} MHz outside {F_MIN/1e6:.0f}-{F_MAX/1e6:.0f} MHz")
    if not -89 <= level_db <= 0:
        raise Refused(f"level {level_db} dB outside -89..0 dB")
    p = worst_dbm(level_db, amp)
    v = venv_of_dbm(p)
    if p > ED_POLICY_MAX_DBM:
        raise Refused(f"worst case {p:+.1f} dBm at the ED is above the {ED_POLICY_MAX_DBM:+.0f} dBm cap "
                      f"(level {level_db} dB, amp {amp}, external gain {EXT_GAIN_DB:+.1f} dB)")
    if v > CMP_IN_MAX_V:
        raise Refused(f"worst-case VENV {v:.2f} V is above the comparator's {CMP_IN_MAX_V:.2f} V")
    return p, v


class PlutoSource:
    """CW or on/off-gated tone. Use as: with PlutoSource(freq) as s: s.cw(level) / s.pulse(...) / s.off()."""

    _live = []

    def __init__(self, freq_hz, fs=4e6, amp=AMP_DEFAULT, max_on_s=600.0):
        from gnuradio import analog, blocks, gr, soapy
        check(freq_hz, -89, amp)
        self.fs, self.amp, self.freq, self.max_on_s = fs, amp, freq_hz, max_on_s
        self.level = None
        self._timer = None
        self.tb = gr.top_block()
        tone = analog.sig_source_c(fs, analog.GR_COS_WAVE, TONE_HZ, amp, 0, 0)
        self.gate = blocks.vector_source_c([0j], True, 1, [])
        mul = blocks.multiply_cc(1)
        self.sink = soapy.sink("driver=plutosdr", "fc32", 1, "", "", [""], [""])
        self.sink.set_sample_rate(0, fs)
        self.sink.set_bandwidth(0, 20e6)
        self._set_gain(GAIN_MIN)
        self.sink.set_frequency(0, freq_hz - TONE_HZ)
        self.tb.connect(tone, (mul, 0))
        self.tb.connect(self.gate, (mul, 1))
        self.tb.connect(mul, self.sink)
        PlutoSource._live.append(self)
        self.tb.start()

    # -- low level
    def _set_gain(self, g):
        self.sink.set_gain(0, g)
        got = self.sink.get_gain(0)
        if abs(got - g) > 0.6:
            self.sink.set_gain(0, GAIN_MIN)
            raise Refused(f"gain read back {got} instead of {g}; set to minimum")

    def _arm_deadline(self, seconds):
        if self._timer:
            self._timer.cancel()
        t = min(seconds or self.max_on_s, self.max_on_s)
        self._timer = threading.Timer(t, self._deadline)
        self._timer.daemon = True
        self._timer.start()

    def _deadline(self):
        print(f"\n[pluto_guard] RF-on deadline reached: RF off.", flush=True)
        self.off()

    # -- public
    def set_freq(self, freq_hz):
        lvl = self.level
        self.off()
        check(freq_hz, -89 if lvl is None else lvl, self.amp)
        self.sink.set_frequency(0, freq_hz - TONE_HZ)
        self.freq = freq_hz
        time.sleep(0.2)

    def _on(self, pattern, level_db, seconds):
        check(self.freq, level_db, self.amp)
        self._set_gain(GAIN_MIN)
        self.gate.set_data(pattern, [])
        self._set_gain(89 + level_db)
        self.level = level_db
        self._arm_deadline(seconds)

    def cw(self, level_db, seconds=None):
        self._on([1 + 0j], level_db, seconds)

    def pulse(self, level_db, on_s, off_s, seconds=None):
        """RF on for on_s, off for off_s, repeating. Times are rounded to whole samples (1/fs)."""
        n_on, n_off = round(on_s * self.fs), round(off_s * self.fs)
        if n_on < 1 or n_off < 1:
            raise Refused(f"on {on_s*1e6:.3f} us / off {off_s*1e6:.3f} us is under one sample at {self.fs/1e6:g} MS/s")
        if n_on + n_off > 4_000_000:
            raise Refused("pulse period above 4 million samples")
        self._on([1 + 0j] * n_on + [0j] * n_off, level_db, seconds)
        return n_on / self.fs, n_off / self.fs

    def rate(self, level_db, rate_hz, seconds=None):
        """50 % duty square on/off at rate_hz."""
        return self.pulse(level_db, 0.5 / rate_hz, 0.5 / rate_hz, seconds)

    def off(self):
        if self._timer:
            self._timer.cancel()
            self._timer = None
        try:
            self.sink.set_gain(0, GAIN_MIN)
        finally:
            self.gate.set_data([0j], [])
            self.level = None

    def close(self):
        try:
            self.off()
            time.sleep(0.2)
        finally:
            self.tb.stop()
            self.tb.wait()
            if self in PlutoSource._live:
                PlutoSource._live.remove(self)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _all_off(*_):
    for s in list(PlutoSource._live):
        try:
            s.close()
            print("[pluto_guard] Pluto TX off (exit).", flush=True)
        except Exception as e:  # noqa: BLE001
            print("[pluto_guard] could not turn the Pluto off cleanly:", e, flush=True)


def _on_signal(sig, frame):
    _all_off()
    sys.exit(f"[pluto_guard] stopped by signal {sig}; RF off.")


atexit.register(_all_off)
for _s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
    signal.signal(_s, _on_signal)


def print_limits(amp=AMP_DEFAULT):
    print(f"external gain Pluto->ED: {EXT_GAIN_DB:+.1f} dB   amplitude {amp}")
    print(f"highest allowed level: {max_level_db(amp):+.2f} dB")
    for lvl in (0, -3, -10, -20, -30):
        p = worst_dbm(lvl, amp)
        v = venv_of_dbm(p)
        ok = p <= ED_POLICY_MAX_DBM and v <= CMP_IN_MAX_V
        print(f"  level {lvl:+4d} dB: worst {p:+6.1f} dBm at ED (abs max {ED_ABS_MAX_DBM:+.0f}), "
              f"VENV <= {v:.2f} V (comparator limit {CMP_IN_MAX_V:.2f} V)  {'OK' if ok else 'REFUSED'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["limits", "off", "cw", "pulse"])
    ap.add_argument("freq", type=float, nargs="?", default=1.1e9)
    ap.add_argument("--level", type=float, default=-20)
    ap.add_argument("--rate", type=float, default=1000)
    ap.add_argument("--amp", type=float, default=AMP_DEFAULT)
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--fs", type=float, default=4e6)
    a = ap.parse_args()
    if a.what == "limits":
        print_limits(a.amp)
        return
    try:
        if a.what != "off":
            p, v = check(a.freq, a.level, a.amp)
            print(f"worst case at the ED {p:+.1f} dBm, VENV <= {v:.2f} V: allowed")
        with PlutoSource(a.freq, fs=a.fs, amp=a.amp, max_on_s=a.seconds + 1) as s:
            if a.what == "off":
                print("Pluto TX at minimum, no samples.")
                return
            if a.what == "cw":
                s.cw(a.level, a.seconds)
            else:
                s.rate(a.level, a.rate, a.seconds)
            print(f"RF on: {a.what} {a.freq/1e9:.4f} GHz, level {a.level} dB, for {a.seconds} s", flush=True)
            time.sleep(a.seconds)
        print("RF off.")
    except Refused as e:
        sys.exit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
