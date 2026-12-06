"""Siglent SSA3021X spectrum analyzer over USB VISA: single sweeps, trace read, and the frequency of the strongest tone.

Shared driver since 5 Dec 2026 (Sorin, with Claude), from the Analyzer class in phase_detector_calibration/run_calibration.py
(10 Oct): one complete single sweep per reading, because continuous mode can hand back a half-updated trace.
The tone frequency is the trace maximum refined by a parabola through the three highest points in dB, which for a tone
narrower than the RBW finds the centre of the RBW filter's shape to a fraction of the point spacing (span / 750).
"""
import time

import numpy as np
import pyvisa

SSA = "USB0::0xF4EC::0x1300::SSA3XLBC3R0429::INSTR"   # the clinic unit


class SSA3021X:
    def __init__(self, rlev_dbm=15, resource=SSA):
        self.rlev, self.resource = rlev_dbm, resource
        self.reopen()

    def reopen(self):
        """(Re)open the VISA session and set single-sweep mode; after a USB error, call this and repeat the reading."""
        try:
            self.a.close()
        except Exception:
            pass
        self.a = pyvisa.ResourceManager().open_resource(self.resource)
        self.a.timeout = 20000
        for c in (f":DISP:WIND:TRAC:Y:RLEV {self.rlev}", ":CALC:MARK1:STAT ON", ":INIT:CONT OFF"):
            self.a.write(c)

    def sweep(self, centre_hz, span_hz):
        """One complete single sweep over centre +- span/2 -> (Hz, dBm) arrays."""
        self.a.write(f":FREQ:CENT {centre_hz:.0f}")
        self.a.write(f":FREQ:SPAN {span_hz:.0f}")
        time.sleep(0.2)
        t = float(self.a.query(":SWE:TIME?"))
        self.a.write(":INIT:IMM")
        time.sleep(1.5 * t + 0.3)
        self.a.query("*OPC?")
        y = np.array(self.a.query(":TRAC:DATA? 1").strip().strip(",").split(","), float)
        return centre_hz + span_hz * (np.arange(y.size) / (y.size - 1) - 0.5), y

    def tone(self, centre_hz, span_hz):
        """Strongest tone in one sweep -> (Hz, dBm, index of the trace maximum, number of points)."""
        f, y = self.sweep(centre_hz, span_hz)
        i = int(np.clip(y.argmax(), 1, y.size - 2))
        a, b, c = y[i - 1:i + 2]
        d = 0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c < 0 else 0.0
        return f[i] + d * (f[1] - f[0]), b - 0.25 * (a - c) * d, int(y.argmax()), y.size

    def rbw_hz(self):
        return float(self.a.query(":BWID?"))

    def close(self, centre_hz=1.05e9, span_hz=2.0e9):
        """Back to a wide, continuous view for the person at the bench."""
        self.a.write(f":FREQ:CENT {centre_hz:.0f}")
        self.a.write(f":FREQ:SPAN {span_hz:.0f}")
        self.a.write(":INIT:CONT ON")
        self.a.close()
