"""DC-only control of a Syscomp CGR-201 from Windows (pyserial), for the OPA2356 stage bench tests (Sorin, 4 Dec 2026).

Separate from instruments/cgr_guard.py, which stays untouched: that one is Unix-only (termios) and holds the comparator's
limits (+0.10..+3.0 V). This file keeps its rules with this setup's own window:
- the per-unit DMM calibration in instruments/cgr_dc_cal.json (read only) turns codes into volts; no calibration, no output;
- DC only: amplitude 0 and waveform off before any level, never a waveform;
- every code is checked against V_LO..V_HI right before it is sent; no override.
Window -0.35..+0.40 V at the Output BNC: the stage (OPA2356 on +-2.55 V, gain 19.2) is linear for about -0.10..+0.16 V
in and stays safe from -2.6 to +1.0 V (its input common-mode range), so the window shows both clip points with margin."""
import json
import sys
from pathlib import Path

import serial.tools.list_ports

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vco_rise_time"))
from cgr201 import CGR201  # noqa: E402  (serial protocol: Syscomp command list)

V_LO, V_HI = -0.35, 0.40
CAL = json.loads((ROOT / "instruments" / "cgr_dc_cal.json").read_text())


class Refused(ValueError):
    pass


class DC:
    def __init__(self):
        # Windows' FTDI driver appends the channel letter A to the serial number the calibration file uses
        units = {p.device: p.serial_number[:-1] for p in serial.tools.list_ports.comports() if (p.serial_number or "")[:-1] in CAL}
        if len(units) != 1:
            raise Refused(f"Need exactly one calibrated CGR-201 plugged in, found {units}. Nothing sent.")
        (self.port, self.unit), = units.items()
        self.zero, self.slope = CAL[self.unit]["zero_code"], CAL[self.unit]["mv_per_code"] * 1e-3
        self.g = CGR201(self.port)
        self.g.ser.write_timeout = 2                 # a stuck port raises instead of hanging (4 Dec: a blocked write locked COM8)
        for c in ("WA0", "WWD"):                     # amplitude 0, waveform off: DC from here on
            self.g.cmd(c)

    def volts(self, code):
        return (code - self.zero) * self.slope

    def code(self, volts):
        return round(self.zero + volts / self.slope)

    def set(self, code):
        """Send one DC code; refused outside V_LO..V_HI. Returns its calibrated volts."""
        v = self.volts(code)
        if not V_LO <= v <= V_HI:
            raise Refused(f"{self.unit}: code {code} = {v:+.3f} V is outside {V_LO}..{V_HI} V. Nothing sent.")
        self.g.cmd(f"WO{int(code)}")
        return v

    def close(self):
        self.g.close()
