"""Syscomp CGR-201 driver over the built-in termios module (no pyserial): identify, read the EEPROM
calibration, set up both scope inputs, capture, and send raw commands (the generator is driven
through cgr_guard.py, never directly).

Moved here unchanged from envelope_detector/ed_sweep.py on 3 Dec 2026 so the envelope detector and
comparator scripts share one copy. Used by envelope_detector/ed_sweep.py, ed_capture.py and the
comparator scripts.

CGR-201 protocol from Syscomp's command list and the Yelloscope source
(github.com/johnpeck/yelloscope): 115200 baud, RTS/CTS, ASCII commands ending
in newline. 'c' returns 'D' + 4096 x (A, B) 16-bit big-endian samples, and
volts = (511 - sample) * step.
"""

import glob
import os
import select
import sys
import termios
import time

# CGR-201 front-end resistor values (Yelloscope CGRMK2.tcl), used when the unit
# has no stored vertical calibration.
_K8_HIGH = (90.9e3 / (909e3 + 90.9e3)) * (1.87e3 / 7.5e3)
_K8_LOW = _K8_HIGH * (1 + 4.64e3 / 510)
STEP_LOW_DEFAULT = 1 / 1023.0 * 1.24 / _K8_LOW  # V per count, low range (about +/-2.6 V)

# EEPROM layout (Yelloscope main.tcl, CGRMK2.tcl, calibration.tcl)
EEPROM_OFFSET_LOW = {"A": 0, "B": 4}  # low-range offsets, 2 bytes each, stored as 2047 - offset
EEPROM_VERTICAL = 128  # "1" if a custom vertical calibration is stored
EEPROM_STEP_LOW = {"A": 160, "B": 192}  # low-range step sizes, 16 ASCII chars each

# timebase command code -> sampling rate (CGR-201 command list, "Select timebase")
SAMPLE_RATE = {0: 40e6, 1: 20e6, 2: 10e6, 3: 5e6, 4: 2.5e6, 5: 1.25e6, 6: 625e3, 7: 312.5e3, 8: 156.25e3}
CW_TIMEBASE = 8  # 26 ms per capture: long averages for steady levels


class CGR201:
    """Minimal CGR-201 scope driver: identify, configure both inputs, capture."""

    def __init__(self, port):
        self.fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        attrs = termios.tcgetattr(self.fd)
        attrs[0] = 0  # iflag: raw
        attrs[1] = 0  # oflag: raw
        attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL | termios.CRTSCTS
        attrs[3] = 0  # lflag: raw
        attrs[4] = attrs[5] = termios.B115200
        attrs[6][termios.VMIN] = 0
        attrs[6][termios.VTIME] = 0
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        self.cal = {}

    def close(self):
        os.close(self.fd)

    def send(self, cmd):
        os.write(self.fd, (cmd + "\n").encode("ascii"))

    def read(self, n, timeout=3.0):
        buf = bytearray()
        deadline = time.monotonic() + timeout
        while len(buf) < n:
            left = deadline - time.monotonic()
            if left <= 0:
                break
            ready, _, _ = select.select([self.fd], [], [], left)
            if ready:
                buf += os.read(self.fd, n - len(buf))
        return bytes(buf)

    def drain(self, wait=0.3):
        time.sleep(wait)
        while self.read(4096, timeout=0.05):
            pass

    def identify(self):
        self.send("")
        self.send("k")  # stop any capture in progress
        self.send("X")  # stop strip-chart mode
        self.send("d 0")  # no automatic digital-input reports
        self.drain()
        self.send("i")
        return self.read(64, timeout=1.5).decode("ascii", "replace").strip()

    def eeprom(self, address):
        self.send(f"e {address}")  # read only; 'E' would write
        resp = self.read(2, timeout=1.0)
        if len(resp) != 2 or resp[0:1] != b"e":
            raise IOError(f"bad EEPROM response at {address}: {resp!r}")
        return resp[1]

    def eeprom_string(self, address):
        chars = [self.eeprom(address + i) for i in range(16)]
        return "".join(chr(c) for c in chars if c != 0)

    def load_calibration(self):
        """Store {channel: (step V/count, offset counts)} for the low range of A and B."""
        custom = self.eeprom_string(EEPROM_VERTICAL) == "1"
        for ch in ("A", "B"):
            step = STEP_LOW_DEFAULT
            if custom:
                try:
                    step = float(self.eeprom_string(EEPROM_STEP_LOW[ch]))
                except ValueError:
                    pass
            hi, lo = self.eeprom(EEPROM_OFFSET_LOW[ch]), self.eeprom(EEPROM_OFFSET_LOW[ch] + 1)
            self.cal[ch] = (step, 0 if hi == 255 else 2047 - (hi * 256 + lo))
        return self.cal

    def setup(self):
        for ch in ("A", "B"):
            # DC coupling, low range, 0 V centered
            for cmd in (f"D {ch}", f"P {ch.lower()}", f"o {ch} {2047 + self.cal[ch][1]}"):
                self.send(cmd)
        for cmd in ("S", "R", "a 100"):  # trigger source A, auto-trigger every 3.2 ms
            self.send(cmd)
        self.set_timebase(CW_TIMEBASE)

    def set_timebase(self, code):
        self.send(f"B{code}")
        self.drain()

    def volts(self, ch, counts):
        step = self.cal[ch][0]
        return [(511 - c) * step for c in counts]

    def capture(self):
        """One 4096-sample capture; returns (A volts, B volts)."""
        termios.tcflush(self.fd, termios.TCIFLUSH)
        self.send("c")
        self.send("M")
        # Skip anything before the 'D' that starts the data block.
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            b = self.read(1, timeout=0.5)
            if b == b"D":
                break
        else:
            raise IOError("no capture data from the CGR-201")
        data = self.read(16384, timeout=5.0)
        if len(data) != 16384:
            raise IOError(f"short capture: {len(data)} of 16384 bytes")
        a = [data[i] * 256 + data[i + 1] for i in range(0, 16384, 4)]
        b = [data[i + 2] * 256 + data[i + 3] for i in range(0, 16384, 4)]
        clipped = min(a) <= 2 or max(a) >= 1021 or min(b) <= 2 or max(b) >= 1021
        return self.volts("A", a), self.volts("B", b), clipped



def find_port():
    ports = sorted(glob.glob("/dev/cu.usbserial-*"))
    if not ports:
        sys.exit("CGR-201 not found (no /dev/cu.usbserial-*). Is it plugged in?")
    return ports[0]
