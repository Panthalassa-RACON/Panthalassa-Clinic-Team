"""Fritzing breadboard of the OPA2356 stage, written from the tables below (holes in Sorin's breadboard lettering) and drawn by
Fritzing itself (batch SVG export). Before drawing, the connections are checked with Fritzing's own definition of which holes
are joined (the buses in Half_breadboard.fzp): they must give exactly opa2356_stage.NETS, one leg per hole, and no part body
may cover a hole that is in use. python make_fritzing_breadboard_opa2356_stage.py [window|full]"""
import html
import re
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pymupdf
import opa2356_stage as S

FZ = Path.home() / "tools" / "fritzing" / "app"
P = FZ / "fritzing-parts"
OUT = Path(__file__).resolve().parent / "fritzing"
NAME = f"opa2356_pd_to_icepi_adc_{S.MODE}"
BB_FZP, BB_SVG = P / "core" / "Half_breadboard.fzp", P / "svg" / "core" / "breadboard" / "Half_breadboard56a.svg"

# Sorin's board (3 Dec 2026), top to bottom: blue rail, red rail, rows a-e, rows f-j, blue rail, red rail. Fritzing's half+ board has
# the same rail colours but prints J..F on the top half, so his row a is Fritzing's J ... his j is Fritzing's A. Columns as Fritzing.
ROW, RAIL = dict(zip("abcdefghij", "JIHGFEDCBA")), {"TB": "Z", "TR": "Y", "BB": "X", "BR": "W"}
fid = lambda h: f"pin{h.split(':')[1]}{RAIL[h.split(':')[0]]}" if ":" in h else f"pin{h[1:]}{ROW[h[0]]}"

CHIP = {"f14": "U1.1", "f15": "U1.2", "f16": "U1.3", "f17": "U1.4", "e17": "U1.5", "e16": "U1.6", "e15": "U1.7", "e14": "U1.8"}
# ref, kind (R resistor, C ceramic, E electrolytic), hole of pin 1 (electrolytic: +), hole of pin 2, body centre (column, row or
# rail or 'gap' = between row j and the bottom blue rail, offset in hole pitches; column None = midway between its two holes),
# rotation clockwise, side for the label. Rail hole k sits a third of a pitch right of column k-2, so a lead from column c
# drops to rail hole c+2.
PARTS = [("Ro", "R", "g11", "g15", 13, "g", 0, 0, "left"), ("R1", "R", "g16", "g23", 19.5, "g", 0, 0, "above"),
         ("Rf", "R", "i15", "i10", 12.5, "i", 0, 0, "below"), ("Rs", "R", "j10", "j6", 8, "j", 0, 0, "above"),
         ("Rg", "R", "j15", "BB:10", 10, "gap", 0, 0, "left"), ("C1", "C", "j16", "BB:17", 14.7, "gap", 0.5, 270, "left"),
         ("C3", "C", "i17", "BB:21", 20.5, "gap", 0, 90, "right"), ("R2", "R", "j23", "BB:29", 25.5, "gap", 0, 0, "right"),
         ("C2", "C", "b14", "b17", 15.5, "b", -2.2, 0, "right"), ("C4", "E", "TR:7", "TB:6", None, "TB", -3.4, 0, "right"),
         ("C5", "E", "BB:5", "BR:6", None, "BR", 3.4, 180, "right")]
if not S.RO:
    PARTS = [p for p in PARTS if p[0] != "Ro"]
WIRES = [("J+", "TR:15", "a14", "#cc1414"), ("J5", "a17", "TB:19", "#404040"), ("JB", "d15", "d16", "#ef6100"),
         ("JO", "h14", "h10", "#47cc79"), ("J-", "BR:19", "j17", "#ab58a2"),
         ("JG", "TB:4", "BB:4", "#404040")] + ([("J+R", "TR:12", "f11", "#cc1414")] if S.RO else [])
# off-board leads: pin they stand for, hole, side they leave by, colour, where they go (printed beside them on the build sheet)
LEADS = [("J2.1", "h6", "left", "#cc1414", "Icepi ADC IN, centre\n(left SMA, USB ports\ntoward you)"),
         ("J2.2", "BB:3", "left", "#404040", "Icepi ADC IN, shell"),
         ("J1.1", "h23", "right", "#cc1414", "phase detector, centre\n(mixer IF port, via the\nBNC tee at scope CH1)"),
         ("J1.2", "BB:31", "right", "#404040", "phase detector, shield"),
         ("J3.1", "TR:5", "top", "#cc1414", "E3630A '+20V' output,\nset to +2.50 V"), ("J3.2", "TB:3", "top", "#404040", "E3630A 'COM'"),
         ("J3.3", "BR:29", "bottom", "#ab58a2", "E3630A '-20V' output, set to -2.50 V")]
LEGEND = (f"OPA2356 stage, {S.MODE} version: gain {S.G:.2f}, offset {S.OFF:+.3f} V; same circuit as the KiCad schematic (checked against it).\n"
          "Rails: top blue = GND, top red = +2.5 V, bottom blue = GND, bottom red = -2.5 V. Leave the E3630A +6V output unconnected.\n"
          "U1 = OPA2356 on its SOIC-to-DIP adapter, drawn as a DIP-8: adapter pin 1 bottom left (hole f14); the dots are on the pin-8 end.\n"
          "Fritzing prints J..F on the top half; on your board those rows are a..e. The hole table uses your letters.\n"
          "Meter top red = +2.50 V and bottom red = -2.50 V before U1 goes in (over 5.5 V across U1 is out of spec).")

# Fritzing part data (90 dpi px, unrotated): leg start on the body for our pin 1 and pin 2, body size
KIND = {"R": ("ResistorModuleID", "resistor.fzp", [("connector0", (2.619, 4.5405)), ("connector1", (36.0063, 4.5405))], (38.6253, 8.739)),
        "C": ("100milCeramicCapacitorModuleID", "capacitor_ceramic_100mil.fzp", [("connector0", (3.969, 22.3443)), ("connector1", (12.9897, 22.3443))], (16.9524, 22.3443)),
        "E": ("SmallElectrolyticCapacitorModuleID", "capacitor_electrolytic_small.fzp", [("connector1", (13.401, 43.4394)), ("connector0", (4.401, 43.4394))], (17.7174, 43.4394))}
PROP = {"R": lambda v: {"resistance": v.replace("k", "kΩ") if v[-1] == "k" else v + "Ω", "pin spacing": "400 mil"},
        "C": lambda v: {"capacitance": v.replace("u", "µ") + "F"}, "E": lambda v: {"capacitance": v.replace("u", "µ") + "F", "voltage": "16V"}}
LAB = np.array([16, 11])                                        # label box (two lines at 5 pt), px
LABEL = {"right": lambda lo, hi, c: (hi[0] + 1.5, c[1] - 6), "left": lambda lo, hi, c: (lo[0] - 17, c[1] - 6),
         "above": lambda lo, hi, c: (c[0] - 8, lo[1] - 12), "below": lambda lo, hi, c: (c[0] - 8, hi[1] + 0.5),
         "below left": lambda lo, hi, c: (lo[0], hi[1] + 0.5), "below right": lambda lo, hi, c: (hi[0] - 16, hi[1] + 0.5),
         "above left": lambda lo, hi, c: (lo[0], lo[1] - 12), "above right": lambda lo, hi, c: (hi[0] - 16, lo[1] - 12)}
DIP = lambda k: (4.5 + 9 * ((k - 1) if k <= 4 else (8 - k)), 28.35 if k <= 4 else 1.35)   # generic DIP-8 pin k from the part origin


def holes():
    """Hole centres, board px. Each pin is a translated <g> whose first path is a half-circle arc 'm x,y a ... dx,dy': the
    centre is the arc's midpoint, plus the pin's and the board's translate. (Rail pins carry a -14.25 px translate.)"""
    svg, n = BB_SVG.read_text(encoding="utf8"), r"([-\d.e]+)"
    root = np.array(re.search(rf'translate\({n},{n}\)"\s+id="breadboardbreadboard"', svg).groups(), float)
    pins = re.finditer(rf'translate\({n},{n}\)"\s+id="(pin\d+[A-Z])">\s*<path\s+d="m {n},{n} a \S+ \S+ \S+ \S+ {n},{n}', svg)
    return {m[3]: root + np.array(m.group(1, 2), float) + np.array(m.group(4, 5), float) + np.array(m.group(6, 7), float) / 2 for m in pins}


HXY = holes()
assert len(HXY) == 400, "breadboard SVG changed: not 300 row holes + 100 rail holes"
XY = lambda h: HXY[fid(h)]
COLUMN = lambda h: round((XY(h)[0] - 13.65) / 9 + 1)                # nearest printed column (rail holes sit between columns)
YROW = {**{r: HXY[f"pin1{ROW[r]}"][1] for r in ROW}, **{k: HXY[f"pin3{v}"][1] for k, v in RAIL.items()}}
YROW["gap"] = (YROW["j"] + YROW["BB"]) / 2
W, H = 292.40775, 188.99904                                     # board size, px
ENDS = {"left": lambda p: (-55, p[1]), "right": lambda p: (W + 55, p[1]), "top": lambda p: (p[0], -45), "bottom": lambda p: (p[0], H + 45)}
USED = [h for p in PARTS for h in p[2:4]] + [w[1] for w in WIRES] + [w[2] for w in WIRES] + list(CHIP) + [l[1] for l in LEADS]
CHIP_BOX = (XY("e14") - [4, 2], XY("f17") + [4, 2])


def rot(t):
    c, s = np.cos(np.radians(t)).round(9), np.sin(np.radians(t)).round(9)
    return np.array([[c, -s], [s, c]])                          # clockwise on screen (y down), as Qt's rotate()


def placed():
    """Every legged part: Fritzing position, transform, and per pin (connector id, leg start, leg end offset), all in its own frame."""
    out = []
    for ref, kind, h1, h2, col, row, dy, t, side in PARTS:
        mid, fzp, cons, size = KIND[kind]
        c = np.array(size) / 2
        centre = np.array([(XY(h1)[0] + XY(h2)[0]) / 2 if col is None else 13.65 + 9 * (col - 1), YROW[row] + 9 * dy])
        pos, R = centre - c, rot(t)
        leg = lambda hs: [(cid, q, R.T @ (XY(h) - pos - c) + c - q, h) for (cid, q), h in zip(cons, hs)]
        legs = min([leg((h1, h2))] + ([leg((h2, h1))] if kind != "E" else []),   # unpolarised: the nearer leg takes each hole
                   key=lambda ls: sum(np.hypot(*d) for _, _, d, _ in ls))
        half = np.abs(R @ np.array(size)) / 2
        out.append((ref, kind, pos, R, c, legs, centre, side, centre - half, centre + half))
    return out


def labels(parts):
    """Top-left corner of each part's label: its preferred side unless another side is clearer of (in order of weight) bodies
    and labels already placed, used holes, legs and wires, then empty holes."""
    t = np.linspace(0, 1, 40)[:, None]
    seg = [(XY(a), XY(b)) for _, a, b, _ in WIRES] + [(XY(h), np.array(ENDS[s](XY(h)))) for _, h, s, *_ in LEADS] + \
          [(pos + c + R @ (q - c), XY(h)) for _, _, pos, R, c, legs, *_ in parts for _, q, _, h in legs]
    hard = np.vstack([a + t * (b - a) for a, b in seg] + [np.array([XY(h) for h in USED])])
    soft = np.array(list(HXY.values()))
    boxes, out = [p[-2:] for p in parts] + [CHIP_BOX], {}
    inside = lambda pts, lo, hi: np.all((pts > lo) & (pts < hi), 1).sum()
    cost = lambda lo, hi: (inside(hard, lo, hi) + 1000 * sum(np.all(lo < h2) and np.all(l2 < hi) for l2, h2 in boxes), inside(soft, lo, hi))
    for ref, *_, centre, side, lo, hi in parts:
        out[ref] = xy = min((np.array(LABEL[s](lo, hi, centre)) for s in [side] + [s for s in LABEL if s != side]), key=lambda xy: cost(xy, xy + LAB))
        if cost(xy, xy + LAB)[0]:
            print(f"note: {ref} label touches a body, leg, wire or used hole on every side")
        boxes.append((xy, xy + LAB))
    return out


def check(parts, labs):
    used = USED
    assert len(used) == len(set(used)), f"two legs in one hole: {sorted({h for h in used if used.count(h) > 1})}"
    parent = {}
    find = lambda x: x if parent.setdefault(x, x) == x else find(parent[x])
    for bus in re.findall(r"<bus id=.*?</bus>", BB_FZP.read_text(encoding="utf8"), re.S):    # Fritzing's own strips and rails
        ids = re.findall(r'connectorId="([^"]+)"', bus)
        for i in ids[1:]:
            parent[find(i)] = find(ids[0])
    for _, a, b, _ in WIRES:
        parent[find(fid(a))] = find(fid(b))
    pin = {**{v: k for k, v in CHIP.items()}, **{f"{p[0]}.{n}": p[1 + n] for p in PARTS for n in (1, 2)}}
    nets = {}
    for name, h in list(pin.items()) + [(l[0], l[1]) for l in LEADS]:
        nets.setdefault(find(fid(h)), []).append(name)
    diff = S.differences({k: v for k, v in nets.items()})
    assert not diff, "breadboard differs from the schematic:\n  " + "\n  ".join(diff)
    # no part body may sit on a hole in use (other than its own legs) or on another body
    boxes = [(p[0], *p[-2:]) for p in parts] + [(r + " label", xy, xy + LAB) for r, xy in labs.items()]
    for ref, lo, hi in boxes:
        own = {fid(h) for p in PARTS if p[0] == ref.split()[0] for h in p[2:4]}
        hit = [h for h in map(fid, used) if h not in own and np.all(HXY[h] > lo - 1) and np.all(HXY[h] < hi + 1)]
        assert not hit, f"{ref} body covers holes in use: {hit}"
    for i, (r1, lo1, hi1) in enumerate(boxes):
        for r2, lo2, hi2 in boxes[i + 1:]:
            assert not (np.all(lo1 < hi2) and np.all(lo2 < hi1)), f"bodies of {r1} and {r2} overlap"
    name = {p: k for k, v in S.NETS.items() for p in v}
    fixed = lambda x: x[0] not in "RC" or x.split(".")[0] in S.POLAR     # pins that cannot swap name the net
    return {h: next(name[x] for x in sorted(nets[find(fid(h))], key=fixed, reverse=True)) for h in used}   # net of every hole in use


def connects(pairs):
    return "<connects>" + "".join(f'<connect connectorId="{c}" modelIndex="{m}" layer="{l}"/>' for c, m, l in pairs) + "</connects>"


def sketch(parts, labs):
    inst, back, n = [], {}, iter(range(2000, 9999))
    bbm = 1000
    label = lambda x, y, keys: (f'<titleGeometry visible="true" x="{x:.3f}" y="{y:.3f}" z="9.5" xOffset="0" yOffset="0" textColor="#000000" '
                                f'fontSize="5">' + "".join(f'<displayKey key="{k}"/>' for k in keys) + "</titleGeometry>")
    for ref, kind, pos, R, c, legs, *_ in parts:
        m = next(n)
        mid, fzp, _, _ = KIND[kind]
        mt = f'<transform m11="{R[0, 0]}" m12="{R[1, 0]}" m13="0" m21="{R[0, 1]}" m22="{R[1, 1]}" m23="0" ' \
             f'm31="{(c - R @ c)[0]:.4f}" m32="{(c - R @ c)[1]:.4f}" m33="1"/>'
        cons = ""
        for cid, q, d, h in legs:
            back.setdefault(fid(h), []).append((cid, m, "breadboard"))
            cons += (f'<connector connectorId="{cid}" layer="breadboard"><geometry x="{q[0]}" y="{q[1]}"/><leg><point x="0" y="0"/><bezier/>'
                     f'<point x="{d[0]:.4f}" y="{d[1]:.4f}"/><bezier/></leg>' + connects([(fid(h), bbm, "breadboardbreadboard")]) + "</connector>")
        props = "".join(f'<property name="{k}" value="{html.escape(v)}"/>' for k, v in PROP[kind](S.VALUE[ref]).items())
        key = "resistance" if kind == "R" else "capacitance"
        inst.append(f'<instance moduleIdRef="{mid}" modelIndex="{m}" path="{(P / "core" / fzp).as_posix()}">{props}<title>{ref}</title><views>'
                    f'<breadboardView layer="breadboard"><geometry z="2.5" x="{pos[0]:.4f}" y="{pos[1]:.4f}">{mt}</geometry>'
                    f'{label(*labs[ref], ["", key])}<connectors>{cons}</connectors></breadboardView></views></instance>')
    m = next(n)
    names = ["OUT A", "-IN A", "+IN A", "V-", "+IN B", "-IN B", "OUT B", "V+"]
    pos = XY("f14") - DIP(1)
    cons = ""
    for h, p in CHIP.items():
        k = int(p[3:])
        back.setdefault(fid(h), []).append((f"connector{k - 1}", m, "breadboard"))
        cons += f'<connector connectorId="connector{k - 1}" layer="breadboard"><geometry x="0" y="0"/>' + connects([(fid(h), bbm, "breadboardbreadboard")]) + "</connector>"
    inst.append(f'<instance moduleIdRef="generic_ic_dip_8_300mil" modelIndex="{m}" path=""><localConnectors>'
                + "".join(f'<localConnector id="connector{i}" name="{html.escape(t)}"/>' for i, t in enumerate(names))
                + f'</localConnectors><property name="chip label" value="OPA2356"/><title>U1</title><views><breadboardView layer="breadboard">'
                f'<geometry z="2.6" x="{pos[0]:.4f}" y="{pos[1]:.4f}"/><connectors>{cons}</connectors></breadboardView></views></instance>')
    for k, (a, b, col) in enumerate([(w[1], w[2], w[3]) for w in WIRES] + [(l[1], ENDS[l[2]](XY(l[1])), l[3]) for l in LEADS]):
        m = next(n)
        p0, p1 = XY(a), (XY(b) if isinstance(b, str) else np.array(b, float))
        c0 = connects([(fid(a), bbm, "breadboardbreadboard")])
        c1 = connects([(fid(b), bbm, "breadboardbreadboard")]) if isinstance(b, str) else ""
        back.setdefault(fid(a), []).append(("connector0", m, "breadboardWire"))
        if isinstance(b, str):
            back.setdefault(fid(b), []).append(("connector1", m, "breadboardWire"))
        inst.append(f'<instance moduleIdRef="WireModuleID" modelIndex="{m}" path=":/resources/parts/core/wire.fzp"><title>Wire{k + 1}</title><views>'
                    f'<breadboardView layer="breadboardWire"><geometry z="3.5" x="{p0[0]:.4f}" y="{p0[1]:.4f}" x1="0" y1="0" '
                    f'x2="{(p1 - p0)[0]:.4f}" y2="{(p1 - p0)[1]:.4f}" wireFlags="64"/><wireExtras mils="22.2222" color="{col}" opacity="1" banded="0"/>'
                    f'<connectors><connector connectorId="connector0" layer="breadboardWire"><geometry x="0" y="0"/>{c0}</connector>'
                    f'<connector connectorId="connector1" layer="breadboardWire"><geometry x="0" y="0"/>{c1}</connector></connectors>'
                    f'</breadboardView></views></instance>')
    bbcons = "".join(f'<connector connectorId="{h}" layer="breadboardbreadboard"><geometry x="0" y="0"/>{connects(v)}</connector>' for h, v in back.items())
    inst.insert(0, f'<instance moduleIdRef="13f88e58b86d08d73d112f0fb05e6968" modelIndex="{bbm}" path="{BB_FZP.as_posix()}"><title>Breadboard1</title>'
                   f'<views><breadboardView layer="breadboardbreadboard"><geometry z="1.5" x="0" y="0"/><connectors>{bbcons}</connectors>'
                   f'</breadboardView></views></instance>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<module fritzingVersion="0.9.4b">\n<views><view name="breadboardView" backgroundColor="#ffffff" '
            'gridSize="0.1in" showGrid="0" alignToGrid="0" viewFromBelow="0"/></views>\n<instances>\n' + "\n".join(inst) + "\n</instances>\n</module>\n")


if __name__ == "__main__":
    parts = placed()
    labs = labels(parts)
    nets = check(parts, labs)
    print("breadboard (Fritzing's own strips) matches opa2356_stage.NETS; one leg per hole; no body on a used hole")
    OUT.mkdir(exist_ok=True)
    fzz = OUT / f"{NAME}_breadboard.fzz"
    with zipfile.ZipFile(fzz, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{NAME}_breadboard.fz", sketch(parts, labs))
    subprocess.run([str(FZ / "Fritzing.exe"), "-svg", str(OUT)], check=True, timeout=300, capture_output=True)
    svg = OUT / f"{NAME}_breadboard_breadboard.svg"
    png = OUT / f"{NAME}_fritzing_breadboard_3dec2026.png"
    halo = re.sub(r"(<g font-size[^>]*id='breadboardLabel'[^>]*>)(.*?</g>)",     # white outline under each label, for the PNG only
                  lambda m: m[1].replace("stroke='none'", "stroke='#ffffff' stroke-width='28' stroke-linejoin='round'") + m[2] + m[0],
                  svg.read_text(encoding="utf8"))
    pymupdf.open(stream=halo.encode(), filetype="svg")[0].get_pixmap(dpi=200).save(png)
    print("saved", fzz, "\nsaved", png)
