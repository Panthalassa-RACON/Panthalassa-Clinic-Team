"""OPA2356 stage between the phase detector (mixer IF, DC) and the Icepi Zero's AD9280 ADC input: schematic, breadboard
layout and pin map in one image, with the whole bench chain as the wiring strip.

One table (BOARD, LEADS) says where every leg and wire goes on the breadboard. Before drawing, the script builds the
breadboard's nets from it (strips, rails, wires) and checks them against the schematic's netlist (NETS); it stops if a part
lands on the wrong net, two legs share a hole, or two nets are shorted.
Chip orientation is Sorin's adapter (3 Dec 2026): with the chip's dot on the silkscreen dot, the dots are on the pin-8 side
and pin 1 is bottom left. python draw_opa2356_pd_to_adc_schematic_breadboard.py [window|full]"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase_detector_calibration"))
import wiring

MODE = (sys.argv[1:] or ["window"])[0]
VS = 2.5                                                        # E3630A +-20 V outputs, set to +-2.50 V
RF = {"window": 18e3, "full": 8.2e3}[MODE]
RO = {"window": 82e3, "full": None}[MODE]                       # offset resistor to +2.5 V; left out for the full band
G = 1 + RF / 1e3 + (RF / RO if RO else 0)
OFF = -VS * RF / RO if RO else 0.0
CODE = lambda v: 126.7 + 25.35 * v                              # Jason Gallicchio's measured AD9280 module: code = 126.7 + 25.35 V
VIN = lambda vout: (vout - OFF) / G
fmt = lambda r: f"{r / 1e6:g} MΩ" if r >= 1e6 else f"{r / 1e3:g} kΩ" if r >= 1e3 else f"{r:g} Ω"

# ---- schematic netlist ---------------------------------------------------------------------------------------------------
NETS = {"U1 pin 1 OUT A": ("OUT",), "U1 pin 2 -IN A": ("INV",), "U1 pin 3 +IN A": ("NINV",), "U1 pin 4 V-": ("-2.5V",),
        "U1 pin 5 +IN B": ("GND",), "U1 pin 6 -IN B": ("OUTB",), "U1 pin 7 OUT B": ("OUTB",), "U1 pin 8 V+": ("+2.5V",),
        "R1": ("PD_IN", "NINV"), "R2": ("PD_IN", "GND"), "C1": ("NINV", "GND"), "Rg": ("INV", "GND"), "Rf": ("INV", "OUT"),
        "Rs": ("OUT", "ADC_IN"), "C2": ("+2.5V", "GND"), "C3": ("-2.5V", "GND"), "C4": ("+2.5V", "GND"), "C5": ("GND", "-2.5V")}
if RO:
    NETS["Ro"] = ("INV", "+2.5V")

# ---- breadboard: rows a-e top strips, f-j bottom strips, rails T1 T2 (top) B1 B2 (bottom); holes "g15", "T1:9" -----------
RAIL = {"T1": "+2.5V", "T2": "GND", "B1": "GND", "B2": "-2.5V"}
CHIP = {"f14": "U1 pin 1 OUT A", "f15": "U1 pin 2 -IN A", "f16": "U1 pin 3 +IN A", "f17": "U1 pin 4 V-",
        "e17": "U1 pin 5 +IN B", "e16": "U1 pin 6 -IN B", "e15": "U1 pin 7 OUT B", "e14": "U1 pin 8 V+"}
BOARD = [  # part, kind (R, C ceramic, E electrolytic, W wire), leg 1, leg 2, value, how it is drawn
    ("R1", "R", "g16", "g21", "100 Ω", "down"), ("R2", "R", "j21", "B1:21", "1 MΩ", "v"), ("C1", "C", "j16", "B1:16", "100 pF", "v"),
    ("Rg", "R", "j15", "B1:15", "1 kΩ", "v"), ("C3", "C", "j17", "B1:17", "100 nF", "v"), ("Rf", "R", "g14", "g15", fmt(RF), "stand"),
    ("Rs", "R", "j14", "j10", "47 Ω", "up"), ("C2", "C", "a14", "T2:14", "100 nF", "v"),
    ("C4", "E", "T1:3", "T2:3", "10 µF", "e"), ("C5", "E", "B1:3", "B2:3", "10 µF", "e"),
    ("J+", "W", "b14", "T1:13", "+2.5 V to pin 8", "#d62728"), ("J-", "W", "i17", "B2:19", "−2.5 V to pin 4", "#7d3c98"),
    ("JB", "W", "c15", "c16", "pin 7 to pin 6", "#e67e22"), ("J5", "W", "a17", "T2:17", "pin 5 to GND", "#111111"),
    ("JG", "W", "T2:1", "B1:1", "GND rail to GND rail", "#111111")]
if RO:
    BOARD += [("Ro", "R", "i15", "i8", fmt(RO), "up"), ("J+R", "W", "T1:8", "f8", "+2.5 V for Ro", "#d62728")]
LEADS = [  # off-board lead, hole, net, colour, side it leaves the board, label
    ("PD", "h21", "PD_IN", "#d62728", "right", "FROM PHASE DETECTOR\n(mixer IF port, BNC tee at scope CH1)\nred clip = signal"),
    ("PDg", "B1:24", "GND", "#111111", "right", "black clip = shield"),
    ("ADC", "g10", "ADC_IN", "#d62728", "left", "TO FPGA: ADC IN\n(left SMA of the stack, USB toward you)\nred clip = signal"),
    ("ADCg", "B1:2", "GND", "#111111", "left", "black clip = shield"),
    ("P+", "T1:11", "+2.5V", "#d62728", "top", "E3630A '+20V' (set +2.50 V)"),
    ("PC", "T2:12", "GND", "#111111", "top", "E3630A 'COM'"),
    ("P-", "B2:12", "-2.5V", "#7d3c98", "bottom", "E3630A '−20V' (set −2.50 V)")]


def node(h):
    return "rail " + h.split(":")[0] if ":" in h else f"strip {'top' if h[0] in 'abcde' else 'bottom'} {h[1:]}"


def board_nets():
    used = [h for row in BOARD for h in row[2:4]] + list(CHIP) + [l[1] for l in LEADS]
    assert len(used) == len(set(used)), f"two legs in one hole: {sorted({h for h in used if used.count(h) > 1})}"
    parent = {}
    find = lambda x: x if parent.setdefault(x, x) == x else find(parent[x])
    for p, kind, a, b, *_ in BOARD:
        if kind == "W":
            parent[find(node(a))] = find(node(b))
    name = {}
    for r, net in RAIL.items():
        name.setdefault(find("rail " + r), set()).add(net)
    for h, pin in CHIP.items():
        name.setdefault(find(node(h)), set()).add(NETS[pin][0])
    for _, h, net, *_ in LEADS:
        name.setdefault(find(node(h)), set()).add(net)
    bad = {k: v for k, v in name.items() if len(v) > 1}
    assert not bad, f"breadboard shorts nets together: {bad}"
    net_of = lambda h: next(iter(name.get(find(node(h)), {f"?{h}"})))
    for p, kind, a, b, *_ in BOARD:
        if kind != "W":
            assert {net_of(a), net_of(b)} == set(NETS[p]), f"{p}: breadboard {net_of(a), net_of(b)} vs schematic {NETS[p]}"
    missing = {p for p in NETS if not p.startswith("U1")} - {r[0] for r in BOARD}
    assert not missing, f"in the schematic, not on the breadboard: {missing}"
    return len({n for v in name.values() for n in v})


NNETS = board_nets()

# ---- drawing helpers -----------------------------------------------------------------------------------------------------
BLUE = "#1a4d8f"


def wire(ax, *pts, c="k", lw=1.4, z=2):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=z)


def dot(ax, p, r=0.07, c="k", z=4):
    ax.add_patch(Circle(p, r, color=c, zorder=z))


def zigzag(ax, p0, p1, name, val, side=1):
    (x0, y0), (x1, y1) = p0, p1
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a, b = L / 2 - 0.45, L / 2 + 0.45
    pts = [(0, 0), (a, 0)] + [(a + 0.9 * (k + 0.5) / 6, 0.17 * (-1) ** k) for k in range(6)] + [(b, 0), (L, 0)]
    wire(ax, *[(x0 + s * ux - t * uy, y0 + s * uy + t * ux) for s, t in pts])
    ax.text((x0 + x1) / 2 - side * 0.45 * uy, (y0 + y1) / 2 + side * 0.45 * ux, f"{name}\n{val}", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=BLUE)


def cap(ax, x, ytop, ybot, name, val, polar_top=False, lab_right=True):
    m = (ytop + ybot) / 2
    wire(ax, (x, ytop), (x, m + 0.08))
    wire(ax, (x, m - 0.08), (x, ybot))
    for yy in (m + 0.08, m - 0.08):
        wire(ax, (x - 0.25, yy), (x + 0.25, yy), lw=2.2)
    if polar_top:
        ax.text(x - 0.3, m + 0.25, "+", fontsize=10, ha="center", va="center", fontweight="bold")
    ax.text(x + (0.35 if lab_right else -0.35), m, f"{name}\n{val}", ha="left" if lab_right else "right", va="center",
            fontsize=8, fontweight="bold", color=BLUE)


def ground(ax, p):
    x, y = p
    wire(ax, (x, y), (x, y - 0.2))
    for k, w in enumerate((0.3, 0.19, 0.08)):
        wire(ax, (x - w, y - 0.2 - 0.09 * k), (x + w, y - 0.2 - 0.09 * k), lw=1.6)


def flag(ax, p, txt, c):
    ax.text(*p, txt, ha="center", va="center", fontsize=9, fontweight="bold", color="white", zorder=6,
            bbox=dict(boxstyle="round,pad=0.25", fc=c, ec=c))


def port(ax, p, txt, left=True):
    ax.add_patch(Circle(p, 0.13, fc="white", ec="k", lw=1.5, zorder=5))
    ax.text(p[0] + (-0.25 if left else 0.25), p[1], txt, ha="right" if left else "left", va="center", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", fc="#fff6d5", ec="0.5"))


def opamp(ax, x, y, h):
    w = 0.87 * h
    ax.add_patch(Polygon([(x, y - h / 2), (x, y + h / 2), (x + w, y)], closed=True, fc="#f3f3f3", ec="k", lw=1.6, zorder=3))
    return (x, y + h / 4), (x, y - h / 4), (x + w, y), w


# ---- figure --------------------------------------------------------------------------------------------------------------
fig = plt.figure(figsize=(17, 22.5))
gs = fig.add_gridspec(4, 2, height_ratios=[1.0, 1.5, 0.78, 0.2], width_ratios=[1.55, 1], hspace=0.1, wspace=0.04,
                      left=0.02, right=0.98, top=0.96, bottom=0.01)
fig.suptitle(f"OPA2356 stage: phase detector output -> Icepi Zero AD9280 ADC input ({MODE} version, gain {G:.2f})",
             fontsize=15, fontweight="bold")

# 1. schematic ------------------------------------------------------------------------------------------------------------
ax = fig.add_subplot(gs[0, :])
ax.set_xlim(-2.7, 27)
ax.set_ylim(-0.5, 10.3)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("1. Schematic: symbols, pin numbers (red), values (blue). Every part on the breadboard is here.", loc="left", fontsize=12, fontweight="bold")
ax.text(-2.5, 9.95, f"Vout = {G:.2f} × Vpd {OFF:+.3f} V        ADC code = 126.7 + 25.35 × Vout  ≈  {CODE(OFF):.1f} + {25.35 * G:.0f} × Vpd",
        fontsize=10.5, fontweight="bold", va="top")
ax.text(-2.5, 9.35, f"Gain = 1 + Rf/Rg{' + Rf/Ro' if RO else ''} = {G:.2f};  offset = {'−2.5 V × Rf/Ro = ' if RO else ''}{OFF:+.3f} V.  "
        f"Linear for Vpd = {VIN(-2.25) * 1e3:.0f} to {VIN(2.25) * 1e3:+.0f} mV (output ±2.25 V, ADC codes {CODE(-2.25):.0f}-{CODE(2.25):.0f}).",
        fontsize=9.5, va="top")
ip, im, op, w = opamp(ax, 8.0, 5.6, 3.2)
ax.text(ip[0] + 0.25, ip[1], "+", fontsize=15, va="center", fontweight="bold", zorder=4)
ax.text(im[0] + 0.25, im[1], "−", fontsize=17, va="center", fontweight="bold", zorder=4)
ax.text(8.0 + w * 0.36, 5.6, "U1 A\nOPA2356\n(½)", fontsize=8.5, ha="center", va="center", zorder=4)
for (px_, py_), t, dx in ((ip, "3", -0.12), (im, "2", -0.12), (op, "1", 0.1)):
    ax.text(px_ + dx, py_ + 0.18, t, fontsize=9.5, color="#b00", ha="right" if dx < 0 else "left", fontweight="bold")
xs = 8.0 + w * 0.42
ytop, ybot = 5.6 + 1.6 * 0.58, 5.6 - 1.6 * 0.58
wire(ax, (xs, ytop), (xs, 8.0))
flag(ax, (xs, 8.0), "+2.5 V", "#c0392b")
ax.text(xs + 0.12, ytop + 0.22, "8", fontsize=9.5, color="#b00", fontweight="bold")
wire(ax, (xs, ybot), (xs, 3.2))
flag(ax, (xs, 3.2), "−2.5 V", "#6c3483")
ax.text(xs + 0.12, ybot - 0.4, "4", fontsize=9.5, color="#b00", fontweight="bold")
port(ax, (0.2, ip[1]), "FROM PHASE DETECTOR\n(mixer IF port,\nBNC tee at scope CH1)")
wire(ax, (0.33, ip[1]), (1.5, ip[1]))
dot(ax, (1.5, ip[1]))
zigzag(ax, (1.5, ip[1]), (1.5, ip[1] - 1.5), "R2", fmt(1e6), side=-1)
ground(ax, (1.5, ip[1] - 1.5))
zigzag(ax, (1.5, ip[1]), (4.6, ip[1]), "R1", fmt(100))
wire(ax, (4.6, ip[1]), ip)
dot(ax, (5.6, ip[1]))
cap(ax, 5.6, ip[1], ip[1] - 1.5, "C1", "100 pF")
ground(ax, (5.6, ip[1] - 1.5))
n2 = (7.2, 1.6)
wire(ax, im, (n2[0], im[1]), n2)
dot(ax, n2)
zigzag(ax, n2, (n2[0], 0.3), "Rg", "1 kΩ", side=-1)
ground(ax, (n2[0], 0.3))
outn = (13.0, op[1])
zigzag(ax, n2, (12.4, n2[1]), "Rf", fmt(RF), side=-1)
wire(ax, (12.4, n2[1]), (outn[0], n2[1]), outn)
wire(ax, op, outn)
dot(ax, outn)
if RO:
    zigzag(ax, n2, (3.4, n2[1]), "Ro", fmt(RO))
    wire(ax, (3.4, n2[1]), (2.6, n2[1]))
    flag(ax, (2.6, n2[1]), "+2.5 V", "#c0392b")
zigzag(ax, outn, (15.9, outn[1]), "Rs", "47 Ω")
port(ax, (16.05, outn[1]), "TO FPGA: ADC IN\n(left SMA,\nUSB toward you)", left=False)
ipb, imb, opb, wb = opamp(ax, 14.6, 1.6, 1.7)
ax.text(ipb[0] + 0.15, ipb[1], "+", fontsize=11, va="center", fontweight="bold", zorder=4)
ax.text(imb[0] + 0.15, imb[1], "−", fontsize=12, va="center", fontweight="bold", zorder=4)
ax.text(14.6 + wb * 0.42, 1.6, "U1 B\n(unused)", fontsize=7, ha="center", va="center", zorder=4)
wire(ax, ipb, (14.1, ipb[1]))
ground(ax, (14.1, ipb[1]))
wire(ax, imb, (14.35, imb[1]), (14.35, 0.35), (opb[0] + 0.4, 0.35), (opb[0] + 0.4, opb[1]), opb)
dot(ax, (opb[0] + 0.4, opb[1]))
for (px_, py_), t, dx in ((ipb, "5", -0.08), (imb, "6", -0.08), (opb, "7", 0.05)):
    ax.text(px_ + dx, py_ + 0.15, t, fontsize=8.5, color="#b00", fontweight="bold", ha="right" if dx < 0 else "left")
# power and decoupling
yp, yg, ym = 8.3, 6.9, 5.5
for y, c, t in ((yp, "#c0392b", "+2.5 V"), (yg, "k", "GND"), (ym, "#6c3483", "−2.5 V")):
    wire(ax, (20.3, y), (26.6, y), c=c, lw=1.8)
    ax.text(26.7, y, t, va="center", fontsize=9, fontweight="bold", color=c)
for y, t in ((yp, "E3630A '+20V' (set +2.50 V)"), (yg, "E3630A 'COM'"), (ym, "E3630A '−20V' (set −2.50 V)")):
    port(ax, (20.3, y), t)
for x, top, bot, nm, val, pol in ((21.6, yp, yg, "C4", "10 µF", True), (23.1, yp, yg, "C2", "100 nF\nat pin 8", False),
                                  (24.6, yg, ym, "C5", "10 µF", True), (26.0, yg, ym, "C3", "100 nF\nat pin 4", False)):
    dot(ax, (x, top))
    dot(ax, (x, bot))
    cap(ax, x, top, bot, nm, val, polar_top=pol)
ax.text(20.0, 9.0, "Power and decoupling", fontsize=10, fontweight="bold")

# 2. breadboard -----------------------------------------------------------------------------------------------------------
bx = fig.add_subplot(gs[1, :])
bx.set_aspect("equal")
bx.axis("off")
bx.set_title("2. Breadboard from above. Every wire and leg ends on a dot at its hole and touches nothing else; holes are listed in table 4.",
             loc="left", fontsize=12, fontweight="bold")
NC = 24
Y = {"T1": 13.0, "T2": 12.2, "a": 10.6, "b": 9.8, "c": 9.0, "d": 8.2, "e": 7.4, "f": 5.6, "g": 4.8, "h": 4.0, "i": 3.2, "j": 2.4,
     "B1": 0.8, "B2": 0.0}
XY = lambda h: (float(h.split(":")[1]), Y[h.split(":")[0]]) if ":" in h else (float(h[1:]), Y[h[0]])
bx.add_patch(FancyBboxPatch((0.3, -0.75), NC + 0.4, 14.5, boxstyle="round,pad=0.1", fc="#f7f4ec", ec="0.6", zorder=0))
bx.add_patch(Rectangle((0.4, 6.15), NC + 0.2, 0.7, fc="#e4dfd2", ec="none", zorder=0))
for r, c in (("T1", "#c0392b"), ("T2", "#1f4e9a"), ("B1", "#1f4e9a"), ("B2", "#6c3483")):
    bx.plot([0.6, NC + 0.4], [Y[r] + (0.3 if r in ("T1", "B1") else -0.3)] * 2, color=c, lw=1.5, zorder=1)
    bx.text(0.05, Y[r], f"{r}  {RAIL[r].replace('-', '−')}", ha="right", va="center", fontsize=10, fontweight="bold", color=c)
for r in "abcdefghij":
    bx.text(0.5, Y[r], r, ha="center", va="center", fontsize=9, color="0.35")
for c in range(1, NC + 1):
    for r in Y:
        bx.add_patch(Rectangle((c - 0.12, Y[r] - 0.12), 0.24, 0.24, fc="#c9c3b5", ec="none", zorder=1))
    bx.text(c, 13.5, str(c), ha="center", fontsize=7.5, color="0.35")
    bx.text(c, -0.55, str(c), ha="center", fontsize=7.5, color="0.35")
# adapter board exactly over its 8 pins, SOIC in the middle, both dots on the pin-8 side
bx.add_patch(FancyBboxPatch((13.6, Y["f"] - 0.32), 3.8, Y["e"] - Y["f"] + 0.64, boxstyle="round,pad=0.02", fc="#1e6b3a", ec="k", lw=1.2, zorder=5))
bx.add_patch(Rectangle((14.45, 6.05), 2.1, 0.9, fc="#222", ec="0.7", zorder=6))
dot(bx, (14.65, 6.78), 0.09, "white", 7)                       # chip dot
dot(bx, (13.82, Y["e"] + 0.05), 0.1, "white", 7)               # silkscreen dot
bx.text(15.6, 6.45, "OPA2356", color="white", fontsize=7.5, ha="center", va="center", zorder=7)
bx.annotate("chip dot on silkscreen dot:\nboth on the pin-8 side.\nPin 1 = bottom left.", (13.82, Y["e"] + 0.05), (11.0, 6.5), fontsize=8,
            ha="center", va="center", fontweight="bold", color="#7a0000", zorder=12, arrowprops=dict(arrowstyle="->", lw=1, color="#7a0000"),
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#7a0000"))
for h, pin in CHIP.items():
    x, y = XY(h)
    bx.add_patch(Circle((x, y), 0.17, fc="gold", ec="k", zorder=8))
    bx.text(x, y, pin.split()[2], ha="center", va="center", fontsize=7, fontweight="bold", zorder=9)
    nm = " ".join(pin.split()[3:]).replace("-", "−")
    bx.text(x, y + (0.4 if h[0] == "e" else -0.4), nm, ha="center", va="bottom" if h[0] == "e" else "top", fontsize=7,
            fontweight="bold", color="#7a0000", zorder=9, bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.9))
FC = {"R": "#d9b77e", "C": "#7fc1ea", "E": "#2c3e50"}


def land(p, c="0.25"):
    bx.add_patch(Circle(p, 0.11, color=c, zorder=11))


def body(cx, cy, wdt, hgt, kind, txt, rot=0):
    bx.add_patch(FancyBboxPatch((cx - wdt / 2, cy - hgt / 2), wdt, hgt, boxstyle="round,pad=0.03", fc=FC[kind], ec="k", zorder=10))
    bx.text(cx, cy, txt, ha="center", va="center", fontsize=6.8, fontweight="bold", rotation=rot, zorder=11,
            color="white" if kind == "E" else "k")


def arc(p0, p1, bend, c, lw=3):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1
    cx, cy = mx - bend * (y1 - y0) / L, my + bend * (x1 - x0) / L
    t = [k / 30 for k in range(31)]
    bx.plot([(1 - s) ** 2 * x0 + 2 * (1 - s) * s * cx + s * s * x1 for s in t], [(1 - s) ** 2 * y0 + 2 * (1 - s) * s * cy + s * s * y1 for s in t],
            color=c, lw=lw, zorder=12, solid_capstyle="round")
    land(p0, c)
    land(p1, c)


BEND = {"J+": -0.6, "J-": -0.8, "JB": 0.45, "J5": 0.0, "JG": 0.9, "J+R": 0.6}
lead = dict(color="0.35", lw=1.6, zorder=9, solid_joinstyle="round")
for part, kind, a, b, val, how in BOARD:
    (x0, y0), (x1, y1) = XY(a), XY(b)
    if kind == "W":
        arc((x0, y0), (x1, y1), BEND[part], how)
        continue
    if how in ("up", "down"):                                   # flat part: body in the gap above or below its row, legs drop into the holes
        yb = y0 + (0.4 if how == "up" else -0.4)
        bx.plot([x0, x0, x1, x1], [y0, yb, yb, y1], **lead)
        body((x0 + x1) / 2, yb, min(abs(x1 - x0) - 0.4, 2.2), 0.3, kind, f"{part} {val}")
    elif how == "stand":                                        # standing resistor between neighbouring holes
        yb = y0 - 0.42
        bx.plot([x0, x0, x1, x1], [y0, yb, yb, y1], **lead)
        body((x0 + x1) / 2, yb, 0.62, 0.3, kind, part)
        bx.annotate(f"{part} {val}, standing up:\nlegs in {a} and {b}", ((x0 + x1) / 2, yb - 0.15), (11.2, 4.05), fontsize=7.8, fontweight="bold",
                    ha="center", va="center", zorder=13, arrowprops=dict(arrowstyle="->", lw=1), bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="0.5"))
    elif how == "v":                                            # vertical part in its own column
        bx.plot([x0, x1], [y0, y1], **lead)
        body(x0, (y0 + y1) / 2, 0.36, min(abs(y1 - y0) - 0.35, 1.25), kind, f"{part} {val}", rot=90)
    else:                                                       # electrolytic between two rails, body beside the legs
        bx.plot([x0, x0 + 0.5, x1 + 0.5, x1], [y0, y0 - 0.1, y1 + 0.1, y1], **lead)
        body(x0 + 0.95, (y0 + y1) / 2, 0.75, 0.5, kind, "+  " if False else "", 0)
        bx.text(x0 + 0.95, (y0 + y1) / 2, f"{part}\n{val}", ha="center", va="center", fontsize=6.2, color="white", fontweight="bold", zorder=12)
        bx.text(x0 + 0.35, max(y0, y1) - 0.05, "+", fontsize=10, fontweight="bold", ha="center", va="bottom", zorder=12)
    land((x0, y0))
    land((x1, y1))
# off-board leads: phase detector from the right, FPGA to the left, supply from above and below
EDGE = {"right": NC + 1.6, "left": -0.6}
for nm, h, net, c, side, txt in LEADS:
    x, y = XY(h)
    if side in ("left", "right"):
        ex = EDGE[side]
        yl = y - 0.4 if ":" not in h else y + 0.42             # run in the gap under the row, or just above the rail
        bx.plot([x, x, ex], [y, yl, yl], color=c, lw=3, zorder=12, solid_joinstyle="round")
        land((x, y), c)
        tx_ = ex + (0.2 if side == "right" else -0.2)
        bx.text(tx_, yl, txt, ha="left" if side == "right" else "right", va="center", fontsize=8.3, fontweight="bold", zorder=13,
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff6d5" if c != "#111111" else "#eeeeee", ec=c, lw=1.5))
    else:
        ey = 14.3 if side == "top" else -1.6
        bx.plot([x + 0.4, x + 0.4, x], [ey, y + (0.38 if side == "top" else -0.38), y], color=c, lw=3, zorder=12, solid_joinstyle="round")
        land((x, y), c)
        bx.text(x + 0.4, ey + (0.15 if side == "top" else -0.15), txt, ha="center", va="bottom" if side == "top" else "top", fontsize=8.5,
                fontweight="bold", zorder=13, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=c, lw=1.5))
bx.set_xlim(-9.5, NC + 10.5)
bx.set_ylim(-3.6, 15.4)
bx.text(-9.3, -2.5, "Leave the E3630A +6 V output unconnected. Check T1 = +2.50 V and B2 = −2.50 V with a meter BEFORE the chip goes in "
        "(more than 5.5 V in total is out of spec, 7.5 V destroys it).\n"
        f"Then, chip in, meter on pin 1 with the detector at 0 V: about {OFF:+.2f} V. The output can't leave ±2.5 V, so it can never exceed "
        "the ADC's ±5 V.\nIf your rails break in the middle of the board, keep everything in columns 1-24 or bridge the gap.", fontsize=9, va="top")

# 3. pin map, as it sits on the breadboard ---------------------------------------------------------------------------------
px = fig.add_subplot(gs[2, 1])
px.axis("off")
px.set_xlim(0, 10)
px.set_ylim(0, 10)
px.set_aspect("equal")
px.set_title("3. OPA2356 on its adapter, top view, as on the breadboard", loc="left", fontsize=12, fontweight="bold")
px.add_patch(FancyBboxPatch((1.6, 3.2), 6.8, 3.6, boxstyle="round,pad=0.05", fc="#1e6b3a", ec="k"))
px.add_patch(Rectangle((3.4, 4.3), 3.2, 1.4, fc="#222", ec="0.7"))
dot(px, (3.65, 5.45), 0.12, "white", 5)
dot(px, (1.95, 6.45), 0.14, "white", 5)
px.text(5.0, 5.0, "OPA2356", color="white", fontsize=9, ha="center", va="center")
TOP = [("8", "V+", "+2.5 V, C2"), ("7", "OUT B", "to pin 6"), ("6", "−IN B", "to pin 7"), ("5", "+IN B", "GND")]
BOT = [("1", "OUT A", "Rf, Rs"), ("2", "−IN A", "Rf, Rg" + (", Ro" if RO else "")), ("3", "+IN A", "R1, C1"), ("4", "V−", "−2.5 V, C3")]
for k, ((nt, mt, tt), (nb, mb, tb)) in enumerate(zip(TOP, BOT)):
    x = 2.5 + 1.67 * k
    for y, n, m, t, up in ((6.8, nt, mt, tt, True), (3.2, nb, mb, tb, False)):
        px.plot([x, x], [y, y + (0.45 if up else -0.45)], color="0.3", lw=5)
        px.text(x, y + (-0.32 if up else 0.32), n, color="white", fontsize=11, fontweight="bold", ha="center", va="center")
        px.text(x, y + (0.6 if up else -0.6), f"{m}\n{t}" if up else f"{m}\n{t}", ha="center", va="bottom" if up else "top", fontsize=8.3)
px.text(5.0, 0.95, "Your adapter (3 Dec): with the chip's dot on the silkscreen dot, both dots are on the pin-8 side\n"
        "and pin 1 is bottom left. Pins 1-4 run left to right along the bottom, 8-5 along the top.\n"
        "Before power: beep each chip leg to its adapter pin with the meter, pin 1 first.", ha="center", va="top", fontsize=8.3)

# 4. parts table ----------------------------------------------------------------------------------------------------------
tx = fig.add_subplot(gs[2, 0])
tx.axis("off")
tx.set_title("4. Every part and wire, and the holes its legs go in", loc="left", fontsize=12, fontweight="bold")
ROLE = {"R1": "input series; with C1 a ~16 MHz low-pass that keeps GHz off the input", "R2": "1 MΩ load on the detector, like the scope; 0 V if unplugged",
        "C1": "ceramic; GHz leakage from the mixer to GND", "Rg": "sets the gain with Rf", "Rf": "feedback; keep it short (standing resistor)",
        "Ro": "offset: moves the output down 0.55 V", "Rs": "keeps the coax capacitance off the op-amp output",
        "C2": "ceramic, right at pin 8", "C3": "ceramic, right at pin 4", "C4": "electrolytic: + leg on T1 (+2.5 V)", "C5": "electrolytic: + leg on B1 (GND)"}
rows = [(p, v, f"{a}  &  {b}", ROLE.get(p, "")) for p, k, a, b, v, n in BOARD if k != "W"]
rows += [(p, "wire", f"{a}  &  {b}", v) for p, k, a, b, v, n in BOARD if k == "W"]
rows += [("lead", "clip", h, t.split("\n")[0].lower() if "\n" in t else t) for _, h, _, _, _, t in LEADS]
t = tx.table(cellText=rows, colLabels=["part", "value", "legs in holes", "job"], loc="upper left", cellLoc="left", colLoc="left",
             colWidths=[0.07, 0.1, 0.17, 0.66])
t.auto_set_font_size(False)
t.set_fontsize(8.3)
t.scale(1, 1.08)
tx.text(0, 0.0, f"Checked by the script that drew this: the breadboard makes exactly the schematic's {NNETS} nets, one leg per hole, no shorts.",
        transform=tx.transAxes, fontsize=8.8, va="top", fontweight="bold")

# 5. whole bench chain ----------------------------------------------------------------------------------------------------
wiring.draw(fig.add_subplot(gs[3, :]), ["Pluto TX\n−36 to −63 dBm", "2 x ZX60-P103LN+\n+ 4 x ZX60-P162LN+", "ZFRSC-42-S+\nsplitter",
            ["port 2: cable H 7 cm\n+ 10 dB -> LO", "port 1: B 15.2 + F 16.5 cm\n+ 10 dB -> RF"], "ZX05-30W-S+\nIF port = PD out (DC)",
            ["SDS1104X-E CH1\n1 MΩ (BNC tee)", f"this OPA2356 stage\ngain {G:.2f}"], "AD9280 ADC IN\n(left SMA), ±5 V, 8 bit",
            "Icepi Zero ECP5\n(via adapter)", "USB-C 'Flash' port\nFTDI -> laptop (WSL)"],
            "Wiring of the whole bench (phase detector pad10hfp2 setup, 3 Dec 2026)")
out = HERE / f"opa2356_pd_to_icepi_adc_{MODE}_gain{G:.1f}_schematic_breadboard_3dec2026.png"
fig.savefig(out, dpi=110)
print("saved", out, "| gain", round(G, 3), "offset", round(OFF, 4), "| nets", NNETS)
