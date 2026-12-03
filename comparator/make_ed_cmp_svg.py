"""Draw comparator_ed_wiring.svg: Test C, envelope detector into the comparator, CGR read-out, no scope.

    python3 make_ed_cmp_svg.py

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


W, H = 1640, 1500
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family="Helvetica, Arial, sans-serif" fill="{INK}">')
o.append(f'<rect width="{W}" height="{H}" fill="#fcfcfb"/>')
T(30, 36, "Test C: envelope detector → comparator, CGR read-out, no scope", 21, INK, "start", True)
T(30, 60, "Same as the 30 Nov CGR-only setup, except VENV replaces C2BJ0VL on IN+ (J1). Threshold on J3 and output read-out unchanged.", 13)
T(30, 80, "Grey tube = coax shield (ground). Board drawn as seen from its label side (photo comp_top).", 13)

# ---------------- board
bx, by, bw, bh = 600, 330, 440, 400
o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{PLANE}" stroke="{BOX}" stroke-width="1.8"/>')
T(bx + 150, by + 190, "EVAL-ADCMP604BKSZ", 15, INK, "middle", True)
o.append(f'<rect x="{bx+128}" y="{by+204}" width="44" height="30" rx="3" fill="#333"/>')
T(bx + 150, by + 224, "chip", 11, "#fff", "middle", True)
J7, J8 = (bx, by + 90), (bx, by + 330)
J2, J4 = (bx + 250, by), (bx + 260, by + bh)
J1, J3 = (bx + 290, by + 130), (bx + 290, by + 290)
connector(*J7, "J7", "OUT+", -22)
connector(*J8, "J8", "OUT−", 34)
connector(*J2, "J2", "IN+FB", 36, open_=True)
connector(*J4, "J4", "IN−FB", -22, open_=True)
connector(*J1, "J1", "IN+ = VENV", 34)
connector(*J3, "J3", "IN−", -22)
T(J2[0] + 20, J2[1] - 20, "empty: DMM point for IN+ (VENV)", 11, INK2, "start", True)
T(J4[0] - 24, J4[1] + 34, "empty: DMM point for IN−;  J2–J4 direct = IN+ − IN−", 11, INK2, "end", True)
jx = bx + bw - 34
jack = {}
for y, lab in ((by + 70, "VCC"), (by + 140, "AGND"), (by + 220, "CGND/VEE"), (by + 300, "AGND")):
    col = PWR if lab == "VCC" else ("#7b4fc4" if lab.startswith("CGND") else "#444")
    o.append(f'<circle cx="{jx}" cy="{y}" r="11" fill="{col}" stroke="{INK}" stroke-width="1.4"/>')
    T(jx - 18, y + 4, lab, 11.5, INK, "end", True)
    jack.setdefault(lab, (jx, y))
L([(jx + 11, jack["AGND"][1]), (jx + 22, jack["AGND"][1]), (jx + 22, jack["CGND/VEE"][1])], GND, 2.4)
T(jx - 18, by + 186, "TP15–TP13 link (keep)", 10.5, INK2, "end")

# ---------------- envelope detector, top right, VENV straight onto J1
ex, ey, ew, eh = 1080, 110, 300, 150
o.append(f'<rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(ex + ew / 2, ey + 26, "ADL5511-EVALZ  (envelope detector)", 13.5, SIG, "middle", True)
T(ex + ew / 2, ey + 46, "SW1 = enable · VPOS 5.00 V · ~21 mA", 11.5, INK2, "middle")
T(ex + ew / 2, ey + 64, "VENV ≈ 1.14 V idle + 1.46 × RF Vrms", 11.5, INK2, "middle")
venv, rfin = (ex + 40, ey + eh), (ex + ew, ey + 60)
vpos, egnd = (ex + 230, ey + eh), (ex + 275, ey + eh)
connector(*venv, "", "", 0)
T(venv[0] + 22, venv[1] - 10, "VENV", 11.5, SIG, "start", True)
connector(*rfin, "", "", 0)
T(rfin[0] - 22, rfin[1] + 4, "RFIN", 11.5, INK, "end", True)
for p, lab, c in ((vpos, "VPOS", PWR), (egnd, "GND", GND)):
    D(*p, c, 6)
    T(p[0], p[1] - 12, lab, 10.5, c, "middle", True)
# barrel VENV -> J1 (drawn as a short thick coax)
coax([(venv[0], venv[1] + 14), (venv[0], by + 105), (J1[0] + 40, by + 105), (J1[0] + 40, J1[1]), (J1[0] + 14, J1[1])], SIG)
T(venv[0] + 14, ey + eh + 36, "SMA barrel (m–m) or ≤ 10 cm cable;", 11.5, WARN, "start", True)
T(venv[0] + 14, ey + eh + 52, "nothing else on it: no tee,", 11.5, WARN, "start")
T(venv[0] + 14, ey + eh + 68, "probe, DMM or 50 Ω", 11.5, WARN, "start")

# RF source
sx0, sy0 = 1440, 90
o.append(f'<rect x="{sx0}" y="{sy0}" width="180" height="120" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(sx0 + 90, sy0 + 24, "RF source", 13.5, INK, "middle", True)
T(sx0 + 90, sy0 + 44, "WB-SG1 CH2 (MOD on)", 11.5, INK2, "middle")
T(sx0 + 90, sy0 + 60, "or Pluto TX", 11.5, INK2, "middle")
T(sx0 + 90, sy0 + 78, "1.0–1.2 GHz, ≤ +7 dBm", 11.5, INK, "middle", True)
T(sx0 + 90, sy0 + 96, "own 12 V adapter / USB", 10.5, INK2, "middle")
coax([(sx0, rfin[1]), (rfin[0] + 14, rfin[1])], "#444")
T((sx0 + rfin[0]) / 2 + 7, rfin[1] + 30, "pads", 11, INK2, "middle", True)
o.append(f'<rect x="{(sx0 + rfin[0]) / 2 - 10}" y="{rfin[1]-9}" width="34" height="18" rx="3" fill="#bbb" stroke="{INK}"/>')

# ---------------- supplies
px, py = 1130, 420
o.append(f'<rect x="{px}" y="{py}" width="300" height="170" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(px + 150, py + 24, "E3630A (one COM for both)", 13, INK, "middle", True)
T(px + 150, py + 46, "+6 V output = 3.30 V → comparator VCC", 12, PWR, "middle", True)
T(px + 150, py + 64, "(as now; meter ≈ 0.01–0.02 A)", 11, INK2, "middle")
T(px + 150, py + 88, "+20 V output = 5.00 V → ED VPOS", 12, PWR, "middle", True)
T(px + 150, py + 106, "set + DMM-check BEFORE connecting;", 11, WARN, "middle", True)
T(px + 150, py + 122, "ED abs max 5.5 V: don't touch the knob after", 11, WARN, "middle")
T(px + 150, py + 150, "COM → CGND/VEE and → ED GND", 12, INK, "middle", True)
L([(jx + 11, jack["VCC"][1]), (px - 30, jack["VCC"][1]), (px - 30, py + 40), (px, py + 40)], PWR, 2.6)
L([(jx + 11, jack["CGND/VEE"][1]), (px - 30, jack["CGND/VEE"][1]), (px - 30, py + 146), (px, py + 146)], GND, 2.6)
L([(vpos[0], vpos[1] + 6), (vpos[0], py - 40), (px + 270, py - 40), (px + 270, py)], PWR, 2.6)
L([(egnd[0], egnd[1] + 6), (egnd[0], py - 24), (px + 290, py - 24), (px + 290, py)], GND, 2.6)
T(px + 300, py - 46, "twist each + / COM pair", 10.5, INK2, "start")

# ---------------- threshold: C2BKNPC coax to J3 (as now)
cx_, cy_ = 1290, 950
o.append(f'<rect x="{cx_}" y="{cy_}" width="290" height="150" rx="8" fill="{FILL}" stroke="{BOX}" stroke-width="1.6"/>')
T(cx_ + 160, cy_ + 50, "CGR-201  C2BKNPC", 14, THR, "middle", True)
T(cx_ + 160, cy_ + 70, "Output = IN− = baseline + margin", 11.5, INK2, "middle")
T(cx_ + 160, cy_ + 88, "Input A = OUT+,  Input B = OUT−", 11.5, OUT, "middle", True)
T(cx_ + 160, cy_ + 106, "USB to the Mac", 11, INK2, "middle")
gout_b = (cx_ + 140, cy_)
inA_b, inB_b = (cx_, cy_ + 100), (cx_, cy_ + 125)
bnc(*gout_b, "Output", "below")
for p, lab in ((inA_b, "A"), (inB_b, "B")):
    o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="8" fill="#c9c9c9" stroke="{INK}" stroke-width="1.4"/>')
    T(p[0] + 14, p[1] + 4, f"Input {lab}", 11, OUT, "start", True)
coax([(J3[0], J3[1] + 14), (J3[0], 850), (gout_b[0], 850), (gout_b[0], gout_b[1] - 9)], THR)
T(1100, 842, "J3 cable: BNC–SMA coax straight from C2BKNPC Output (as now)", 11.5, THR, "middle", True)
T(1430, 1125, "C2BJ0VL: not on the board (its cable off J1)", 11, INK2, "middle")

# ---------------- output group (left), as now
y7, y8 = J7[1], J8[1]
coax([(J7[0] - 14, y7), (440, y7)], OUT)
coax([(J8[0] - 14, y8), (440, y8)], OUT)
T(520, y7 - 14, "J7 cable", 11, INK2, "middle")
T(520, y8 + 28, "J8 cable", 11, INK2, "middle")
r7, k7 = grabbers(440, y7, OUT, dx=-1, sep=-26)
r8, k8 = grabbers(440, y8, OUT, dx=-1, sep=26)
nx = 300
L([r7, (nx, r7[1]), (nx, (r7[1] + r8[1]) / 2 - 22)], OUT)
L([r8, (nx, r8[1]), (nx, (r7[1] + r8[1]) / 2 + 22)], OUT)
R(nx, (r7[1] + r8[1]) / 2, "100 Ω", vert=True, sub="across OUT+/OUT−")
D(nx, r7[1], OUT)
D(nx, r8[1], OUT)
coax([inA_b, (40, inA_b[1]), (40, y7), (90, y7)], OUT)
coax([inB_b, (70, inB_b[1]), (70, y8), (90, y8)], OUT)
ra, ka = grabbers(90, y7, OUT, dx=1, sep=-26)
rb, kb = grabbers(90, y8, OUT, dx=1, sep=26)
R(220, ra[1], "1 kΩ", c=OUT)
R(220, rb[1], "1 kΩ", c=OUT)
L([ra, (198, ra[1])], OUT)
L([(242, ra[1]), (nx, ra[1])], OUT)
L([rb, (198, rb[1])], OUT)
L([(242, rb[1]), (nx, rb[1])], OUT)
L([ka, k7], GND, 3.2)
L([kb, k8], GND, 3.2)
o.append(f'<path d="M 395 {k7[1]} L 395 {k7[1]-34} L 470 {k7[1]-34} L 470 {k8[1]+34} L 395 {k8[1]+34} L 395 {k8[1]}" '
         f'fill="none" stroke="{GND}" stroke-width="2.6" stroke-linejoin="round"/>')
T(476, (k7[1] + k8[1]) / 2 + 4, "J7 + J8 blacks", 11, INK, "start", True)
T(476, (k7[1] + k8[1]) / 2 + 19, "linked (as now)", 11, INK2, "start")
o.append(f'<rect x="20" y="{y7-80}" width="560" height="{y8-y7+160}" rx="10" fill="none" stroke="{OUT}" stroke-width="1.6" stroke-dasharray="7 4"/>')
T(90, y8 + 100, "Output group exactly as on 30 Nov: short legs, leads away from the inputs.", 12, OUT, "start", True)

# ---------------- grounds + rules box
nx0, ny0 = 30, 1150
o.append(f'<rect x="{nx0}" y="{ny0}" width="1580" height="330" rx="10" fill="#fff" stroke="{BOX}" stroke-width="1.4"/>')
T(nx0 + 16, ny0 + 26, "Grounds", 14, INK, "start", True)
g = ["The comparator ground reaches: supply COM (CGND/VEE jack), the VENV barrel shell (ED ground), the J3 coax shell (C2BKNPC),",
     "and the J7/J8 black grabbers (C2BKNPC leads). All of these already exist; add NO ground wire or clip on any board pin.",
     "ED GND: only its supply COM lead + the barrel to J1. Run each supply + / COM pair twisted together, short, away from the outputs."]
for i, s in enumerate(g):
    T(nx0 + 18, ny0 + 50 + i * 20, s, 12, INK)
T(nx0 + 16, ny0 + 126, "Order (power on: comparator before ED; off: the reverse)", 14, INK, "start", True)
st = ["1. RF off. Comparator 3.30 V on → C2BKNPC threshold as now (IN− ≈ 1.20 V, IN+ open would float: connect the barrel first).",
      "2. ED 5.00 V on (DMM-checked). VENV now drives IN+. Wait ~10 min (ED baseline drifts ~10 mV while warming).",
      "3. DMM J2 → J4 shell = baseline VENV; then J2–J4 direct. Claude sets IN− = baseline + margin (start +20 mV); recheck J2–J4 ≈ −margin.",
      "4. Remove the DMM. Then RF pulses, strong first (well above the trip point), then lower. Off: RF off → ED off → comparator off."]
for i, s in enumerate(st):
    T(nx0 + 18, ny0 + 150 + i * 20, s, 12, INK)
T(nx0 + 16, ny0 + 246, "Limits (all met)", 14, INK, "start", True)
lm = ["VENV 1.11–1.83 V for −30 … +7 dBm (ED output max 3.5 V)  ≤  comparator IN+ working range −0.5 … 3.5 V at VCC 3.3 V (abs max 3.8 V).",
      "Comparator input draws ≤ 5 µA (≈ 750 kΩ) ≫ ED's minimum load 500 Ω. ED needs ≤ 10 pF load: hence the barrel, and no tee/probe/DMM on VENV while testing.",
      "RF at the ED ≤ +7 dBm (ED max +17, abs +19). Never 50 Ω on VENV (its 1.1 V would pull 22 mA)."]
for i, s in enumerate(lm):
    T(nx0 + 18, ny0 + 270 + i * 20, s, 12, INK)
T(W - 30, H - 6, "Draft, 30 Nov 2026", 11, INK2, "end")
o.append("</svg>")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "comparator_ed_wiring.svg")
open(out, "w").write("\n".join(o))
print("saved", out)
