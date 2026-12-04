"""Writes the KiCad 9 schematic of the OPA2356 stage from the tables below, using KiCad's own library symbols, then lets KiCad
check it: electrical rules (ERC) and KiCad's netlist against opa2356_stage.NETS. Exports PDF, SVG and a PNG.
python make_kicad_schematic_opa2356_stage.py [window|full]. Coordinates are in KiCad grid steps of 1.27 mm."""
import json
import re
import subprocess
import uuid
from pathlib import Path

import pymupdf as fitz
import opa2356_stage as S

KI = Path(r"C:\Program Files\KiCad\9.0")
CLI, SYM = str(KI / "bin" / "kicad-cli.exe"), KI / "share" / "kicad" / "symbols"
OUT = Path(__file__).resolve().parent / "kicad"
NAME = f"opa2356_pd_to_icepi_adc_{S.MODE}"
SCH, ROOT = OUT / f"{NAME}.kicad_sch", str(uuid.uuid4())
uid = lambda: str(uuid.uuid4())
mm = lambda v: f"{round(v * 1.27, 4):g}"
q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
SRC = {"Amplifier_Operational:OPA2356xxD": "LM2904"}            # KiCad's OPA2356xxD is the LM2904 symbol (same dual pinout)

# ref, library symbol, x, y, rotation, mirror, unit, (ref dx, dy), (value dx, dy), justify (l, r, c); value from S.VALUE or given
PARTS = [("J1", "Connector:Conn_Coaxial", 24, 44, 0, "y", 1, (0, -6), (0, -4), "c", "from phase detector"),
         ("R2", "Device:R", 36, 50, 0, "", 1, (2, -1), (2, 1), "l"), ("R1", "Device:R", 42, 44, 90, "", 1, (0, -2), (0, 2), "c"),
         ("C1", "Device:C", 50, 50, 0, "", 1, (-2, -1), (-2, 1), "r"),
         ("U1", "Amplifier_Operational:OPA2356xxD", 64, 46, 0, "", 1, (0, -5), (0, 5), "l"),
         ("Rg", "Device:R", 54, 64, 0, "", 1, (2, -1), (2, 1), "l"), ("Rf", "Device:R", 63, 58, 90, "", 1, (0, -2), (0, 2), "c"),
         ("Rs", "Device:R", 81, 46, 90, "", 1, (0, -2), (0, 2), "c"),
         ("J2", "Connector:Conn_Coaxial", 96, 46, 0, "", 1, (0, -6), (0, -4), "c", "to Icepi ADC IN"),
         ("U1", "Amplifier_Operational:OPA2356xxD", 64, 80, 0, "", 2, (0, -5), (0, 5), "l"),
         ("U1", "Amplifier_Operational:OPA2356xxD", 90, 80, 0, "", 3, (1, -2), (1, 2), "l"),
         ("J3", "Connector_Generic:Conn_01x03", 120, 83, 0, "y", 1, (0, -4), (0, 4), "c", "E3630A"),
         ("C4", "Device:C_Polarized", 144, 78, 0, "", 1, (2, -1), (2, 1), "l"), ("C2", "Device:C", 154, 78, 0, "", 1, (2, -1), (2, 1), "l"),
         ("C5", "Device:C_Polarized", 164, 88, 0, "", 1, (2, -1), (2, 1), "l"), ("C3", "Device:C", 174, 88, 0, "", 1, (2, -1), (2, 1), "l")]
if S.RO:
    PARTS.append(("Ro", "Device:R", 47, 58, 90, "", 1, (0, -2), (0, 2), "c"))
POWER = [("GND", 24, 48, 0), ("GND", 36, 53, 0), ("GND", 50, 53, 0), ("GND", 54, 67, 0), ("GND", 96, 50, 0), ("GND", 54, 78, 0),
         ("+2V5", 88, 74, 0), ("-2V5", 88, 86, 180), ("+2V5", 128, 73, 0), ("-2V5", 128, 93, 180), ("GND", 178, 83, 0),
         ("PWR_FLAG", 134, 73, 0), ("PWR_FLAG", 134, 83, 0), ("PWR_FLAG", 134, 93, 180)] + ([("+2V5", 42, 58, 90)] if S.RO else [])
WIRES = [[(28, 44), (39, 44)], [(36, 44), (36, 47)], [(45, 44), (58, 44)], [(50, 44), (50, 47)],          # input
         [(58, 48), (56, 48), (56, 58), (60, 58)], [(54, 58), (56, 58)], [(54, 58), (54, 61)],              # inverting input
         [(66, 58), (74, 58), (74, 46)], [(70, 46), (78, 46)], [(84, 46), (92, 46)],                         # output
         [(58, 78), (54, 78)], [(58, 82), (56, 82), (56, 86), (74, 86), (74, 80), (70, 80)],                # unused half
         [(124, 81), (128, 81), (128, 73), (154, 73)], [(124, 83), (178, 83)], [(124, 85), (128, 85), (128, 93), (174, 93)],
         [(144, 73), (144, 75)], [(144, 81), (144, 83)], [(154, 73), (154, 75)], [(154, 81), (154, 83)],
         [(164, 83), (164, 85)], [(164, 91), (164, 93)], [(174, 83), (174, 85)], [(174, 91), (174, 93)]]
if S.RO:
    WIRES += [[(50, 58), (54, 58)], [(44, 58), (42, 58)]]
LABELS = [("PD_IN", 30, 44), ("ADC_IN", 86, 46)]
TEXTS = [(14, 13, 1.8, f"OPA2356 stage: phase detector output -> Icepi Zero AD9280 ADC input ({S.MODE} version)"),
         (14, 17, 1.5, f"Vout = {S.G:.2f} x Vpd {S.OFF:+.3f} V,  ADC code = 126.7 + 25.35 x Vout = {S.CODE(S.OFF):.1f} + {25.35 * S.G:.0f} x Vpd"
          f"\nGain = 1 + Rf/Rg{' + Rf/Ro' if S.RO else ''} = {S.G:.2f}, offset = {'-2.5 V x Rf/Ro = ' if S.RO else ''}{S.OFF:+.3f} V. "
          f"Linear for Vpd = {S.VIN(-2.25) * 1e3:.0f} to {S.VIN(2.25) * 1e3:+.0f} mV (output +-2.25 V, ADC codes {S.CODE(-2.25):.0f} to {S.CODE(2.25):.0f})."
          "\nU1 = OPA2356 (SOIC-8 on a SOIC-8-to-DIP-8 adapter). U1B is unused: a follower with +IN at GND."
          "\nJ1 = phase detector output: mixer IF port, through the BNC tee at scope CH1."
          "\nJ2 = Icepi stack ADC IN: the left SMA with the USB ports toward you. High-impedance input (Gallicchio tutorial 4.06)."
          "\nC2 and C3 sit right at U1 pins 8 and 4. Diamonds = PWR_FLAG: they tell KiCad's rule check that J3 drives the supply nets; not parts."),
         (112, 100, 1.5, "J3 = E3630A front terminals:\n1: '+20V' output, set to +2.50 V\n2: 'COM'\n3: '-20V' output, set to -2.50 V"
          "\nLeave the +6V output unconnected.\nMeter both rails BEFORE U1 goes in:\nmore than 5.5 V across U1 is out of spec,\n7.5 V destroys it.")]


def sexp(s):
    st = [[]]
    for t in re.findall(r'[()]|"(?:[^"\\]|\\.)*"|[^\s()"]+', s):
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t.strip('"'))
    return st[0]


def lib_symbol(lib_id):
    """KiCad's own symbol, renamed for embedding, and its pin ends {unit: {number: (x, y)}} in grid steps, y up."""
    lib, name = lib_id.split(":")
    src = SRC.get(lib_id, name)
    s = (SYM / f"{lib}.kicad_sym").read_text(encoding="utf8")
    i, d = s.index(f'\t(symbol "{src}"\n') + 1, 0
    for j in range(i, len(s)):
        d += (s[j] == "(") - (s[j] == ")")
        if d == 0:
            break
    b = s[i:j + 1].replace(f'(symbol "{src}_', f'(symbol "{name}_').replace(f'(symbol "{src}"', f'(symbol "{lib_id}"', 1)
    if src != name:                                             # take the derived symbol's own fields (value, datasheet, ...)
        own = s[s.index(f'\t(symbol "{name}"\n'):]
        for txt, key in re.findall(r'(\t\t\(property "([^"]+)".*?\n\t\t\))', own[:own.index('\n\t)')], re.S):
            b = re.sub(rf'\t\t\(property "{re.escape(key)}".*?\n\t\t\)', lambda m: txt, b, count=1, flags=re.S)
    pins = {}
    for sub in (x for x in sexp(b)[0] if isinstance(x, list) and x[0] == "symbol"):
        for p in (x for x in sub if isinstance(x, list) and x[0] == "pin"):
            at, num = next(x for x in p if x[0] == "at"), next(x for x in p if x[0] == "number")[1]
            pins.setdefault(int(sub[1].rsplit("_", 2)[1]), {})[num] = (round(float(at[1]) / 1.27), round(float(at[2]) / 1.27))
    return b, pins


def place(x, y, rot, mir, p):
    px, py = p[0], -p[1]                                        # library y is up, schematic y is down
    px = -px if mir == "y" else px
    for _ in range(rot // 90 % 4):
        px, py = py, -px                                        # 90 degrees counter-clockwise on screen
    return x + px, y + py


def prop(name, val, x, y, rot, just="c", hide=False):
    j = {"l": " (justify left)", "r": " (justify right)", "c": ""}[just]
    return (f'(property "{name}" {q(val)} (at {mm(x)} {mm(y)} {90 if rot % 180 else 0}) '
            f'(effects (font (size 1.27 1.27)){j}{" (hide yes)" if hide else ""}))')


def symbol(ref, lib_id, x, y, rot, mir, unit, value, rp, vp, just, pwr=False, hide_val=False):
    return (f'(symbol (lib_id "{lib_id}") (at {mm(x)} {mm(y)} {rot}){f" (mirror {mir})" if mir else ""} (unit {unit}) '
            f'(exclude_from_sim no) (in_bom {"no" if pwr else "yes"}) (on_board yes) (dnp no) (uuid "{uid()}")\n  '
            + "\n  ".join([prop("Reference", ref, x + rp[0], y + rp[1], rot, just, pwr), prop("Value", value, x + vp[0], y + vp[1], rot, just, hide_val),
                           prop("Footprint", "", x, y, 0, hide=True), prop("Datasheet", "", x, y, 0, hide=True)])
            + f'\n  (instances (project "{NAME}" (path "/{ROOT}" (reference "{ref}") (unit {unit})))))')


def build():
    libs = {lid: lib_symbol(lid) for lid in {p[1] for p in PARTS} | {f"power:{p[0]}" for p in POWER}}
    syms, pinpts = [], []
    for ref, lid, x, y, rot, mir, unit, rp, vp, just, *val in PARTS:
        syms.append(symbol(ref, lid, x, y, rot, mir, unit, val[0] if val else S.VALUE[ref], rp, vp, just))
        pins = {**libs[lid][1].get(0, {}), **libs[lid][1][unit]}
        pinpts += [(place(x, y, rot, mir, p), f"{ref}.{n}") for n, p in pins.items()]
    for k, (name, x, y, rot) in enumerate(POWER, 1):
        flag = name == "PWR_FLAG"
        syms.append(symbol(f"#{'FLG' if flag else 'PWR'}{k:02d}", f"power:{name}", x, y, rot, "", 1, name, (0, 0),
                           {0: (0, -3), 180: (0, 3), 90: (-5, 0)}[rot], "c", pwr=True, hide_val=name in ("GND", "PWR_FLAG")))
        pinpts.append(((x, y), name))
    # split every wire wherever another wire end or a pin lies on it, then put a junction where three or more ends meet
    segs = [s for w in WIRES for s in zip(w, w[1:])]
    ends = {p for s in segs for p in s} | {p for p, _ in pinpts}
    inside = lambda a, b, p: p not in (a, b) and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]) \
        and (a[0] == b[0] == p[0] or a[1] == b[1] == p[1])
    split = []
    for a, b in segs:
        cut = sorted([p for p in ends if inside(a, b, p)] + [a, b], key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1]))
        split += list(zip(cut, cut[1:]))
    count = {p: sum(p in s for s in split) + sum(p == pp for pp, _ in pinpts) for p in ends}
    body = syms + [f'(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{uid()}"))'
                   for a, b in split]
    body += [f'(junction (at {mm(x)} {mm(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))' for (x, y), c in count.items() if c >= 3]
    body += [f'(label "{t}" (at {mm(x)} {mm(y)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))' for t, x, y in LABELS]
    body += [f'(text {q(t)} (exclude_from_sim no) (at {mm(x)} {mm(y)} 0) (effects (font (size {sz} {sz})) (justify left top)) (uuid "{uid()}"))'
             for x, y, sz, t in TEXTS]
    tb = (f'(title_block (title "OPA2356 stage: phase detector -> Icepi ADC ({S.MODE})") (date "2026-12-03") (rev "{S.MODE}") '
          f'(company "Panthalassa Clinic") (comment 1 "Generated by make_kicad_schematic_opa2356_stage.py; checked by KiCad ERC and netlist"))')
    OUT.mkdir(exist_ok=True)
    SCH.write_text(f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "A4")\n{tb}\n'
                   f'(lib_symbols\n' + "\n".join(b for b, _ in libs.values()) + ")\n" + "\n".join(body)
                   + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n', encoding="utf8")
    (OUT / f"{NAME}.kicad_pro").write_text(json.dumps({"meta": {"filename": f"{NAME}.kicad_pro", "version": 1}}), encoding="utf8")


def check():
    run = lambda *a: subprocess.run([CLI, "sch", *a, str(SCH)], capture_output=True, text=True, check=True)
    run("erc", "--format", "json", "--severity-all", "-o", str(OUT / f"{NAME}_erc.json"))
    erc = [v for s in json.loads((OUT / f"{NAME}_erc.json").read_text())["sheets"] for v in s["violations"]]
    for v in erc:
        print(f"ERC {v['severity']}: {v['description']} | " + "; ".join(i["description"] for i in v["items"]))
    run("export", "netlist", "--format", "kicadsexpr", "-o", str(OUT / f"{NAME}.net"))
    nets = {n[2][1]: [f"{nd[1][1]}.{nd[2][1]}" for nd in n if nd[0] == "node"]
            for n in next(x for x in sexp((OUT / f"{NAME}.net").read_text())[0] if x[0] == "nets")[1:]}
    diff = S.differences(nets)
    print("KiCad netlist:", {k: " ".join(v) for k, v in nets.items()})
    print("netlist matches opa2356_stage.NETS" if not diff else "NETLIST DIFFERS:\n  " + "\n  ".join(diff))
    run("export", "pdf", "-o", str(OUT / f"{NAME}.pdf"))
    run("export", "svg", "-o", str(OUT))
    png = OUT / f"{NAME}_kicad_schematic_3dec2026.png"
    fitz.open(OUT / f"{NAME}.pdf")[0].get_pixmap(dpi=220).save(png)
    print("saved", png)
    return not diff and not [v for v in erc if v["severity"] == "error"]


if __name__ == "__main__":
    build()
    raise SystemExit(0 if check() else 1)
