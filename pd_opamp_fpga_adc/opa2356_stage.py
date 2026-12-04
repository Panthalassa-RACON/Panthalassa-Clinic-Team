"""OPA2356 stage between the phase detector (mixer IF, DC) and the Icepi Zero's AD9280 ADC input: design values and the
netlist that every drawing of it (KiCad schematic, Fritzing breadboard, LTspice run) is checked against.
Mode comes from the command line: window (default) or full."""
import sys
from collections import Counter

MODE = next((a for a in sys.argv[1:] if a in ("window", "full")), "window")
VS = 2.5                                                        # E3630A +-20 V outputs, set to +-2.50 V
RF = {"window": 18e3, "full": 8.2e3}[MODE]
RO = {"window": 82e3, "full": None}[MODE]                       # offset resistor to +2.5 V; left out for the full band
G = 1 + RF / 1e3 + (RF / RO if RO else 0)
OFF = -VS * RF / RO if RO else 0.0
CODE = lambda v: 126.7 + 25.35 * v                              # Gallicchio's measured AD9280 module: code = 126.7 + 25.35 V
VIN = lambda vout: (vout - OFF) / G
VALUE = dict(R1="100", R2="1M", C1="100p", Rg="1k", Rf=f"{RF / 1e3:g}k", Rs="47", C2="100n", C3="100n", C4="10u", C5="10u",
             U1="OPA2356", **({"Ro": f"{RO / 1e3:g}k"} if RO else {}))
NETS = {"PD_IN": "J1.1 R2.1 R1.1", "NINV": "R1.2 C1.1 U1.3", "INV": "U1.2 Rg.1 Rf.1" + (" Ro.2" if RO else ""),
        "OUT": "U1.1 Rf.2 Rs.1", "ADC_IN": "Rs.2 J2.1", "OUTB": "U1.6 U1.7", "+2V5": "U1.8 J3.1 C4.1 C2.1" + (" Ro.1" if RO else ""),
        "GND": "J1.2 J2.2 J3.2 R2.2 C1.2 Rg.2 U1.5 C4.2 C2.2 C5.1 C3.1", "-2V5": "U1.4 J3.3 C5.2 C3.2"}
NETS = {k: v.split() for k, v in NETS.items()}
POLAR = {"C4", "C5"}                                            # electrolytics: pin 1 is +


def differences(nets):
    """nets: {name: ['ref.pin', ...]} from a drawing. Returns what differs from NETS (empty list = same circuit).
    Pins of resistors and ceramic capacitors may swap; J, U and the electrolytics may not."""
    canon = lambda n: tuple(sorted(p.split(".")[0] if p[0] in "RC" and p.split(".")[0] not in POLAR else p for p in n))
    want, got = Counter(map(canon, NETS.values())), Counter(canon(n) for n in nets.values() if n)
    return [f"missing net {n}" for n in want - got] + [f"unexpected net {n}" for n in got - want]
