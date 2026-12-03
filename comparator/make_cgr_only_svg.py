"""Draw comparator_cgr_only_wiring.svg: comparator alone, two CGR-201s + one supply, no scope.

    python3 make_cgr_only_svg.py

Board layout follows the label side of the board (parts/comp_top.HEIC): OUT+ top left,
IN+FB top middle, IN+ right, IN- right, OUT- bottom left, IN-FB bottom middle, jacks on the right.
"""
import os

SIG, THR, OUT, PWR, GND, SHIELD, MON, INK, INK2, BOX, FILL, PLANE, WARN = (
    "#2a78d6", "#eb6834", "#1f9d6b", "#d43c3c", "#111111", "#8e8e8e", "#7b4fc4",
    "#0b0b0b", "#52514e", "#8a8985", "#f4f3ef", "#dfe9df", "#b23a1e")
o = []


def T(x, y, s, size=12, c=INK2, a="start", b=False):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}"{" font-weight=\"bold\"" if b else ""}>{s}</text>')


def L(pts, c, w=2.4, dash=None, cap="round"):
    o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{w}" '
             f'stroke-linejoin="round" stroke-linecap="{cap}"{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>')


def D(x, y, c, r=4.5):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')


def R(x, y, lab, vert=False, c=INK, sub=None):
    if vert:
        o.append(f'<rect x="{x-8}" y="{y-22}" width="16" height="44" fill="#fff" stroke="{c}" stroke-width="1.8"/>')
        T(x + 14, y + 4, lab, 12.5, c, "start", True)
        if sub:
            T(x + 14, y + 20, sub, 11, c, "start")
    else:
        o.append(f'<rect x="{x-22}" y="{y-8}" width="44" height="16" fill="#fff" stroke="{c}" stroke-width="1.8"/>')
        T(x, y - 14, lab, 12.5, c, "middle", True)
        if sub:
            T(x, y + 26, sub, 11, c, "middle")


def coax(pts, core, dash=False):
    L(pts, SHIELD, 11, cap="butt", dash="10 5" if dash else None)
    L(pts, "#ffffff", 6, cap="butt")
    L(pts, core, 2.6, cap="butt")


def grabbers(x, y, core, dx=1, sep=26):
    """Coax end at (x, y) splits into red (core) and black (shield) grabbers; returns their clip points.
    sep > 0 puts red above black; sep < 0 puts red below."""
    r, b = (x + dx * 40, y - sep / 2), (x + dx * 40, y + sep / 2)
    L([(x, y), (x + dx * 14, y), (x + dx * 24, r[1]), r], core, 2.4)
    L([(x, y), (x + dx * 14, y), (x + dx * 24, b[1]), b], GND, 2.4)
    for (gx, gy), c in ((r, "#d43c3c"), (b, "#222")):
        o.append(f'<rect x="{gx-(0 if dx > 0 else 16)}" y="{gy-5}" width="16" height="10" rx="3" fill="{c}"/>')
    return (r[0] + dx * 16, r[1]), (b[0] + dx * 16, b[1])


def connector(x, y, name, label, lab_dy=-22, open_=False):
    o.append(f'<rect x="{x-14}" y="{y-14}" width="28" height="28" rx="4" fill="{"#eeeeee" if open_ else "#d9b24a"}" '
             f'stroke="{INK}" stroke-width="1.4"{" stroke-dasharray=\"3 2\"" if open_ else ""}/>')
    o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="{INK}"/>')
    T(x, y + lab_dy, f"{name} {label}", 12.5, INK2 if open_ else INK, "middle", True)


def bnc(x, y, lab, side="below"):
    o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="#c9c9c9" stroke="{INK}" stroke-width="1.4"/>')
    o.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#fff" stroke="{INK}"/>')
    dy = {"below": 26, "above": -16}[side]
    T(x, y + dy, lab, 11, INK, "middle", True)


def tee(x, y):
    o.append(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" rx="3" fill="#c9c9c9" stroke="{INK}" stroke-width="1.4"/>')
    T(x + 13, y + 4, "T", 11, MON, "start", True)


W, H = 1620, 1420
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family="Helvetica, Arial, sans-serif" fill="{INK}">')
o.append(f'<rect width="{W}" height="{H}" fill="#fcfcfb"/>')
T(30, 36, "Comparator alone, CGR-only: two CGR-201s and one supply, no scope", 21, INK, "start", True)
T(30, 60, "Signal into J2 (IN+FB), threshold into J4 (IN−FB) as the professor did; J1 and J3 stay empty. "
          "C2BKNPC sets the threshold AND reads both outputs.", 13)
T(30, 80, "Grey tube = coax shield (ground). Each BNC-to-grabber lead ends in a red (centre) and a black (shield) grabber. "
          "Board drawn as seen from its label side (photo comp_top).", 13)

# ---------------- board
bx, by, bw, bh = 600, 300, 440, 400
o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{PLANE}" stroke="{BOX}" stroke-width="1.8"/>')
T(bx + 150, by + 190, "EVAL-ADCMP604BKSZ", 15, INK, "middle", True)
o.append(f'<rect x="{bx+128}" y="{by+204}" width="44" height="30" rx="3" fill="#333"/>')
T(bx + 150, by + 224, "chip", 11, "#fff", "middle", True)
J7, J8 = (bx, by + 90), (bx, by + 330)
J2, J4 = (bx + 250, by), (bx + 260, by + bh)
J1, J3 = (bx + 290, by + 130), (bx + 290, by + 290)
connector(*J7, "J7", "OUT+", -22)
connector(*J8, "J8", "OUT−", 34)
connector(*J2, "J2", "IN+FB", 36)
connector(*J4, "J4", "IN−FB", -22)
connector(*J1, "J1", "IN+", -22, open_=True)
connector(*J3, "J3", "IN−", 34, open_=True)
T(J1[0], J1[1] + 32, "empty", 11, INK2, "middle")
T(J3[0], J3[1] - 22 - 16, "empty", 11, INK2, "middle")
# jacks on the right edge
jx = bx + bw - 34
jack = {}
for y, lab in ((by + 70, "VCC"), (by + 140, "AGND"), (by + 220, "CGND/VEE"), (by + 300, "AGND")):
    col = PWR if lab == "VCC" else ("#7b4fc4" if lab.startswith("CGND") else "#444")
    o.append(f'<circle cx="{jx}" cy="{y}" r="11" fill="{col}" stroke="{INK}" stroke-width="1.4"/>')
    T(jx - 18, y + 4, lab, 11.5, INK, "end", True)
    jack.setdefault(lab, (jx, y))
L([(jx + 11, jack["AGND"][1]), (jx + 22, jack["AGND"][1]), (jx + 22, jack["CGND/VEE"][1])], GND, 2.4)
T(jx - 18, by + 186, "TP15–TP13 link (keep)", 10.5, INK2, "end")

# ---------------- supply
sx, sy = 1130, 380
o.append(f'<rect x="{sx}" y="{sy}" width="250" height="120" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(sx + 125, sy + 26, "E3630A, +6 V output", 13, INK, "middle", True)
T(sx + 125, sy + 46, "set to 3.30 V at TP11", 12, INK2, "middle")
T(sx + 125, sy + 66, "meter ≈ 0.01–0.02 A (12 mA)", 12, INK2, "middle")
T(sx + 125, sy + 90, "+ → VCC,  COM → CGND/VEE", 12, INK, "middle", True)
T(sx + 125, sy + 108, "nothing else on board pins", 11, INK2, "middle")
L([(jx + 11, jack["VCC"][1]), (sx - 30, jack["VCC"][1]), (sx - 30, sy + 30), (sx, sy + 30)], PWR, 2.6)
T(sx - 24, sy + 24, "+", 14, PWR, "start", True)
L([(jx + 11, jack["CGND/VEE"][1]), (sx - 30, jack["CGND/VEE"][1]), (sx - 30, sy + 95), (sx, sy + 95)], GND, 2.6)
T(sx - 26, sy + 113, "COM", 11, GND, "start", True)

# ---------------- CGR-201 C2BJ0VL (IN+ source), top right
ax, ay = 1290, 110
o.append(f'<rect x="{ax}" y="{ay}" width="290" height="110" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(ax + 145, ay + 26, "CGR-201  C2BJ0VL", 14, SIG, "middle", True)
T(ax + 145, ay + 46, "Output = IN+ (staircase / pulses)", 11.5, INK2, "middle")
T(ax + 145, ay + 64, "USB to the Mac", 11, INK2, "middle")
gout_a, inA_a, inB_a = (ax + 50, ay + 110), (ax + 160, ay + 110), (ax + 240, ay + 110)
bnc(*gout_a, "Output", "above")
bnc(*inA_a, "Input A", "above")
bnc(*inB_a, "Input B", "above")

# IN+ group
gy2 = 240
coax([(J2[0], J2[1] - 14), (J2[0], gy2), (990, gy2)], SIG)
T(J2[0] + 70, gy2 - 12, "J2 cable", 11, INK2, "middle")
r2, k2 = grabbers(990, gy2, SIG, dx=1)
tee(gout_a[0], gy2 - 0)
coax([gout_a, (gout_a[0], gy2 - 9)], SIG)
coax([(gout_a[0] - 9, gy2), (1250, gy2)], SIG)
r2c, k2c = grabbers(1250, gy2, SIG, dx=-1)
R((r2[0] + r2c[0]) / 2, r2[1], "100 Ω", sub=None)
L([r2, ((r2[0] + r2c[0]) / 2 - 22, r2[1])], SIG)
L([((r2[0] + r2c[0]) / 2 + 22, r2[1]), r2c], SIG)
L([k2, k2c], GND, 3.2)
D(r2[0] + 6, r2[1], SIG)
T(r2[0] + 4, r2[1] - 26, "DMM point IN+", 10.5, SIG, "start", True)
o.append(f'<rect x="975" y="{gy2-62}" width="300" height="112" rx="10" fill="none" stroke="{SIG}" stroke-width="1.6" stroke-dasharray="7 4"/>')
T(985, gy2 + 68, "IN+ group: blacks joined, nothing else", 12, SIG, "start", True)
# optional monitor: tee -> Input A of the same unit
coax([(gout_a[0] + 9, gy2), (inA_a[0], gy2), inA_a], MON, dash=True)
T(gout_a[0] + 14, gy2 + 26, "optional: IN+ monitor (tee)", 10.5, MON, "start", True)

# ---------------- CGR-201 C2BKNPC (threshold + output reader), bottom right
cx_, cy_ = 1290, 920
o.append(f'<rect x="{cx_}" y="{cy_}" width="290" height="150" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(cx_ + 160, cy_ + 50, "CGR-201  C2BKNPC", 14, THR, "middle", True)
T(cx_ + 160, cy_ + 70, "Output = IN− threshold 1.20 V", 11.5, INK2, "middle")
T(cx_ + 160, cy_ + 88, "Input A = OUT+,  Input B = OUT−", 11.5, OUT, "middle", True)
T(cx_ + 160, cy_ + 106, "USB to the Mac", 11, INK2, "middle")
gout_b = (cx_ + 140, cy_)
inA_b, inB_b = (cx_, cy_ + 100), (cx_, cy_ + 125)
bnc(*gout_b, "Output", "below")
for p, lab in ((inA_b, "A"), (inB_b, "B")):
    o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="8" fill="#c9c9c9" stroke="{INK}" stroke-width="1.4"/>')
    T(p[0] + 14, p[1] + 4, f"Input {lab}", 11, OUT, "start", True)

# IN- group
gy1 = 850
coax([(J4[0], J4[1] + 14), (J4[0], gy1), (990, gy1)], THR)
T(J4[0] + 70, gy1 + 26, "J4 cable", 11, INK2, "middle")
r1, k1 = grabbers(990, gy1, THR, dx=1)
tee(gout_b[0], gy1)
coax([gout_b, (gout_b[0], gy1 + 9)], THR)
coax([(gout_b[0] - 9, gy1), (1250, gy1)], THR)
r1c, k1c = grabbers(1250, gy1, THR, dx=-1)
m1 = (r1[0] + r1c[0]) / 2
R(m1, r1[1], "100 Ω", c=WARN)
L([r1, (m1 - 22, r1[1])], THR)
L([(m1 + 22, r1[1]), r1c], THR)
L([k1, k1c], GND, 3.2)
D(r1[0] + 6, r1[1], THR)
T(r1[0] + 4, r1[1] - 26, "DMM point IN−", 10.5, THR, "start", True)
T(m1, gy1 + 52, "was 1 kΩ + 100 nF: replace with 100 Ω (see notes)", 11, WARN, "middle", True)
o.append(f'<rect x="975" y="{gy1-62}" width="300" height="130" rx="10" fill="none" stroke="{THR}" stroke-width="1.6" stroke-dasharray="7 4"/>')
T(985, gy1 + 86, "IN− group: blacks joined, nothing else", 12, THR, "start", True)
# optional monitor: tee -> C2BJ0VL Input B
coax([(gout_b[0] + 9, gy1), (1600, gy1), (1600, 290), (inB_a[0], 290), inB_a], MON, dash=True)
T(1592, 600, "optional: IN− monitor", 10.5, MON, "end", True)
T(1592, 616, "(to C2BJ0VL Input B)", 10.5, MON, "end")

# ---------------- output group (left)
y7, y8 = J7[1], J8[1]
coax([(J7[0] - 14, y7), (440, y7)], OUT)
coax([(J8[0] - 14, y8), (440, y8)], OUT)
T(520, y7 - 14, "J7 cable", 11, INK2, "middle")
T(520, y8 + 28, "J8 cable", 11, INK2, "middle")
r7, k7 = grabbers(440, y7, OUT, dx=-1, sep=-26)  # red below, black above
r8, k8 = grabbers(440, y8, OUT, dx=-1, sep=26)  # red above, black below
nx = 300
L([r7, (nx, r7[1]), (nx, (r7[1] + r8[1]) / 2 - 22)], OUT)
L([r8, (nx, r8[1]), (nx, (r7[1] + r8[1]) / 2 + 22)], OUT)
R(nx, (r7[1] + r8[1]) / 2, "100 Ω", vert=True, sub="across OUT+/OUT− (keep)")
D(nx, r7[1], OUT)
D(nx, r8[1], OUT)
# CGR input leads from C2BKNPC Input A / B
coax([inA_b, (40, inA_b[1]), (40, y7), (90, y7)], OUT)
coax([inB_b, (70, inB_b[1]), (70, y8), (90, y8)], OUT)
ra, ka = grabbers(90, y7, OUT, dx=1, sep=-26)
rb, kb = grabbers(90, y8, OUT, dx=1, sep=26)
R(220, ra[1], "1 kΩ NEW", c=WARN)
R(220, rb[1], "1 kΩ NEW", c=WARN)
L([ra, (198, ra[1])], OUT)
L([(242, ra[1]), (nx, ra[1])], OUT)
L([rb, (198, rb[1])], OUT)
L([(242, rb[1]), (nx, rb[1])], OUT)
# blacks: one link for the four output-group blacks
L([ka, k7], GND, 3.2)
L([kb, k8], GND, 3.2)
o.append(f'<path d="M 395 {k7[1]} L 395 {k7[1]-34} L 470 {k7[1]-34} L 470 {k8[1]+34} L 395 {k8[1]+34} L 395 {k8[1]}" '
         f'fill="none" stroke="{GND}" stroke-width="2.6" stroke-linejoin="round"/>')
T(476, (k7[1] + k8[1]) / 2 + 4, "short link:", 11, INK, "start", True)
T(476, (k7[1] + k8[1]) / 2 + 19, "J7 + J8 blacks", 11, INK, "start")
T(476, (k7[1] + k8[1]) / 2 + 34, "(as now)", 11, INK2, "start")
o.append(f'<rect x="20" y="{y7-80}" width="560" height="{y8-y7+160}" rx="10" fill="none" stroke="{OUT}" stroke-width="1.6" stroke-dasharray="7 4"/>')
T(90, y8 + 100, "Output group: J7/J8 blacks linked; CGR lead blacks on the J7/J8 blacks.", 12, OUT, "start", True)
T(90, y8 + 116, "1 kΩ legs as short as possible on the J7/J8 red grabbers; the CGR end may be long.", 11.5, OUT)
T(110, y7 - 52, "DMM: OUT+ here", 10.5, OUT, "start", True)
T(110, y8 + 62, "DMM: OUT− here", 10.5, OUT, "start", True)

# ---------------- notes
nx0, ny0 = 30, 1070
o.append(f'<rect x="{nx0}" y="{ny0}" width="1560" height="320" rx="10" fill="#fff" stroke="{BOX}" stroke-width="1.4"/>')
T(nx0 + 16, ny0 + 26, "Changes from Test B, in order", 14, INK, "start", True)
notes = [
    ("1.", "Scope off the board: all four probes and their ground clips removed. Nothing replaces them.", INK),
    ("2.", "IN+: the C2BJ0VL lead and its 100 Ω stay; only the board cable moves from J1 to J2 (IN+FB).", INK),
    ("3.", "IN−: the board cable moves from J3 to J4 (IN−FB). Swap the 1 kΩ + 100 nF for one 100 Ω, like IN+.", INK),
    ("4.", "Outputs: the 100 Ω across stays. Add a 1 kΩ from each red grabber to a BNC lead into C2BKNPC Input A / B.", INK),
    ("5.", "Optional (2 BNC tees): IN+ and IN− monitors into C2BJ0VL Inputs A / B. Without them the script trusts", INK2),
    ("", "the calibration and the DMM readings at start and end.", INK2),
    ("6.", "Routing: J2 and J4 cables leave to the RIGHT, away from J7/J8. Don't bundle input and output cables.", WARN),
    ("7.", "Order: CGR USB first (warm up 15–20 min) → supply on → IN− 1.20 V, IN+ 1.10 V checked on the DMM", INK),
    ("", "at the Output BNCs → connect J4, then J2 → reset once (IN+ 0.90 V, then 1.10 V) → DMM at the dots.", INK),
    ("8.", "Expected before starting: IN+ ≈ 1.10, IN− ≈ 1.20 V; OUT+ ≈ 1.11, OUT− ≈ 1.50 V (output LOW). DMM off after.", INK),
    ("", "Never a ground clip on a board pin, never a wire between groups (they meet through the board).", PWR),
]
for i, (n, s, c) in enumerate(notes):
    T(nx0 + 18, ny0 + 54 + i * 24, n, 12.5, c, "start", True)
    T(nx0 + 42, ny0 + 54 + i * 24, s, 12.5, c, "start", c in (WARN, PWR))
T(W - 30, H - 14, "Draft, 30 Nov 2026", 11, INK2, "end")
o.append("</svg>")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "comparator_cgr_only_wiring.svg")
open(out, "w").write("\n".join(o))
print("saved", out)
