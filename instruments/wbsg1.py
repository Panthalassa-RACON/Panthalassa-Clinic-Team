"""BG7TBL WB-SG1 signal generator over USB serial (FTDI, found as /dev/cu.usbserial-AB0LI7R9).

    python3 wbsg1.py state                 # read only: frequencies, outputs, MOD, PLL lock
    python3 wbsg1.py rf off|on             # CH2 (RF) output off / on
    python3 wbsg1.py mod off|on            # CH2 ON/OFF modulation (rate = CH1 frequency, 50 % duty)
    python3 wbsg1.py ch2 1.1e9             # CH2 frequency in Hz (10 Hz steps)
    python3 wbsg1.py ch1 1000              # CH1 frequency in Hz (= modulation rate)
    python3 wbsg1.py ch1out off|on         # CH1 square-wave output (3.3 Vpp) off / on

Protocol (WB-SG1 manual, sec. 4.4; confirmed 30 Nov 2026: '$A*' answers at 9600 baud):
9600 8N1, ASCII, each command '$...*'. '$A*' returns
'SYS STATE:CH1 0000001000Hz,OUT ON,CH2 00915100000Hz,OUT ON,MOD OFF,PLL LOCK,...,AOK'.
$F1<9 digits, 1 Hz>* sets CH1; $F2<9 digits, 10 Hz>* sets CH2.
$E3434*/$E3535* CH1 out on/off; $E3636*/$E3737* CH2 out on/off; $E3838*/$E3939* MOD on/off.
Every command is followed by a state read so the result is printed, not assumed.
"""
import os
import select
import sys
import termios
import time

PORT = "/dev/cu.usbserial-AB0LI7R9"
CH2_MIN, CH2_MAX = 35e6, 8e9  # 8 GHz version


class WBSG1:
    def __init__(self, port=PORT):
        self.fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        a = termios.tcgetattr(self.fd)
        a[0] = a[1] = a[3] = 0
        a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
        a[4] = a[5] = termios.B9600
        a[6][termios.VMIN] = 0
        a[6][termios.VTIME] = 0
        termios.tcsetattr(self.fd, termios.TCSANOW, a)
        time.sleep(0.2)
        termios.tcflush(self.fd, termios.TCIOFLUSH)

    def close(self):
        os.close(self.fd)

    def cmd(self, s, wait=1.0):
        termios.tcflush(self.fd, termios.TCIFLUSH)
        os.write(self.fd, s.encode("ascii"))
        termios.tcdrain(self.fd)
        buf, end = b"", time.time() + wait
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.1)
            if r:
                buf += os.read(self.fd, 4096)
                if buf.endswith(b"\n"):
                    break
        return buf.decode("ascii", "replace").strip()

    def state(self):
        s = self.cmd("$A*", 2.0)
        if not s.startswith("SYS STATE"):
            raise IOError(f"no state from the WB-SG1: {s!r}")
        return s

    def set_ch2(self, hz):
        if not CH2_MIN <= hz <= CH2_MAX:
            raise ValueError(f"CH2 {hz:.0f} Hz outside {CH2_MIN:.0f}-{CH2_MAX:.0f} Hz")
        return self.cmd(f"$F2{round(hz / 10):09d}*")

    def set_ch1(self, hz):
        if not 1 <= hz <= 200e6:
            raise ValueError("CH1 must be 1 Hz - 200 MHz")
        return self.cmd(f"$F1{round(hz):09d}*")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    what, arg = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    g = WBSG1()
    try:
        if what == "state":
            pass
        elif what in ("rf", "mod", "ch1out") and arg in ("on", "off"):
            code = {("rf", "on"): "3636", ("rf", "off"): "3737", ("mod", "on"): "3838", ("mod", "off"): "3939",
                    ("ch1out", "on"): "3434", ("ch1out", "off"): "3535"}[(what, arg)]
            print("reply:", g.cmd(f"$E{code}*"))
        elif what == "ch2" and arg:
            print("reply:", g.set_ch2(float(arg)))
        elif what == "ch1" and arg:
            print("reply:", g.set_ch1(float(arg)))
        else:
            sys.exit(__doc__)
        time.sleep(0.3)
        print(g.state())
    finally:
        g.close()


if __name__ == "__main__":
    main()
