"""Draw the wiring diagrams for the keying-switch minimum tests M0-M3 (KEYING-SWITCH-TEST-PLAN.md).

Writes wiring_m0_power_up.svg, wiring_m1_on_loss.svg, wiring_m2_off_isolation.svg and wiring_m3_keying.svg next to
this file. Plain SVG with fixed colours, so they show the same on GitHub and in a browser.
Run: python3 keying_switch/make_wiring_diagrams.py
Sofia (with Claude), 6 Dec 2026. Edit the text here, not in the SVG files.
"""
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
W = 960
FONT = "Helvetica, Arial, sans-serif"
INK, MUTED = "#222222", "#5F5E5A"
RF, CTL, SUP, GND, USB = "#0F6E56", "#534AB7", "#A32D2D", "#222222", "#8A8880"
FILL = {"inst": "#F1EFE8", "dut": "#EEEDFE", "part": "#FFFFFF", "note": "#FAEEDA", "steps": "#F7F6F2"}
STROKE = {"inst": "#8A8880", "dut": "#534AB7", "part": "#5F5E5A", "note": "#BA7517", "steps": "#C9C7BE"}


class Svg:
    def __init__(self, h):
        self.h, self.out = h, []

    def text(self, x, y, s, size=13, anchor="start", weight="normal", color=INK):
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
                        f'fill="{color}">{escape(s)}</text>')

    def box(self, x, y, w, h, kind, title, lines=(), size=12, pad=22):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{FILL[kind]}" '
                        f'stroke="{STROKE[kind]}" stroke-width="{2 if kind == "dut" else 1}"/>')
        ty = y + pad
        if title:
            self.text(x + w / 2, ty, title, 14, "middle", "bold")
            ty += 19
        for s in lines:
            self.text(x + w / 2, ty, s, size, "middle", color=MUTED if s.startswith("(") else INK)
            ty += size + 5

    def wire(self, pts, color, dash=False, width=2.2, arrow=False):
        d = " ".join(f"{x},{y}" for x, y in pts)
        extra = ' stroke-dasharray="6 4"' if dash else ""
        extra += ' marker-end="url(#arr)"' if arrow else ""
        self.out.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                        f'stroke-linejoin="round"{extra}/>')

    def pin(self, x, y, label, side):
        """A connector on a box edge: dot plus label inside the box."""
        self.out.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
        dx, anchor, dy = {"l": (9, "start", 4), "r": (-9, "end", 4), "t": (0, "middle", 18), "b": (0, "middle", -10)}[side]
        self.text(x + dx, y + dy, label, 12, anchor, "bold")

    def resistor(self, x, y, label, vertical=True):
        if vertical:
            self.out.append(f'<rect x="{x - 7}" y="{y}" width="14" height="34" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
            self.text(x + 12, y + 22, label, 12)
        else:
            self.out.append(f'<rect x="{x}" y="{y - 7}" width="34" height="14" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
            self.text(x + 17, y - 12, label, 12, "middle")

    def ground(self, x, y):
        for i, w in enumerate((18, 12, 6)):
            self.out.append(f'<line x1="{x - w / 2}" y1="{y + i * 4}" x2="{x + w / 2}" y2="{y + i * 4}" stroke="{GND}" stroke-width="1.6"/>')

    def label(self, x, y, s, color, anchor="middle"):
        self.text(x, y, s, 12, anchor, color=color)

    def steps(self, y, title, lines):
        h = 34 + 18 * len(lines)
        self.box(30, y, W - 60, h, "steps", "")
        self.text(46, y + 22, title, 14, weight="bold")
        for i, s in enumerate(lines):
            self.text(46, y + 44 + 18 * i, s, 12.5)
        return y + h

    def legend(self, y):
        items = [(RF, False, "RF (SMA coax)"), (CTL, False, "CTRL / logic"), (SUP, False, "DC supply +"),
                 (GND, False, "ground / supply COM"), (USB, True, "USB to the laptop")]
        x = 40
        for color, dash, s in items:
            self.wire([(x, y), (x + 34, y)], color, dash)
            self.text(x + 42, y + 4, s, 12, color=MUTED)
            x += 182

    def save(self, name, title, subtitle):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}" '
                f'font-family="{FONT}">\n<title>{escape(title)}</title>\n'
                '<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                'orient="auto-start-reverse"><path d="M1 1L9 5L1 9z" fill="context-stroke"/></marker></defs>\n'
                f'<rect width="{W}" height="{self.h}" fill="#FFFFFF"/>\n')
        top = (f'<text x="30" y="34" font-size="19" font-weight="bold" fill="{INK}">{escape(title)}</text>\n'
               f'<text x="30" y="56" font-size="12.5" fill="{MUTED}">{escape(subtitle)}</text>\n')
        (HERE / name).write_text(head + top + "\n".join(self.out) + "\n</svg>\n", encoding="utf-8")
        print("wrote", name)


SUB = "Keying switch minimum test (KEYING-SWITCH-TEST-PLAN.md). Sofia, 6 Dec 2026. Not run yet."
BOARD_NOTE = "(connector names: confirm on the board)"


def switch_board(s, x, y, w=230, h=170, title_lines=("ADG901 keying switch",)):
    """The EVAL-ADG901EBZ with RF1 left, RF2 right, VDD and GND on top, CTRL at the bottom. Returns pin positions."""
    s.box(x, y, w, h, "dut", "EVAL-ADG901EBZ", list(title_lines) + [BOARD_NOTE], 12, pad=46)
    p = {"RF1": (x, y + h - 50), "RF2": (x + w, y + h - 50), "VDD": (x + 70, y), "GND": (x + w - 70, y),
         "CTRL": (x + w / 2, y + h)}
    s.pin(*p["RF1"], "RF1", "l")
    s.pin(*p["RF2"], "RF2", "r")
    s.pin(*p["VDD"], "VDD", "t")
    s.pin(*p["GND"], "GND", "t")
    s.pin(*p["CTRL"], "CTRL", "b")
    return p


def supply_to_board(s, p, x, y, w=300, label=("Bench supply, 2.5 V", "current limit 5 mA")):
    s.box(x, y, w, 62, "inst", label[0], [label[1]])
    s.wire([(x + 60, y + 62), (x + 60, y + 80), (p["VDD"][0], y + 80), p["VDD"]], SUP)
    s.label(x + 48, y + 78, "+", SUP)
    s.wire([(x + w - 60, y + 62), (x + w - 60, y + 80), (p["GND"][0], y + 80), p["GND"]], GND)
    s.label(x + w - 44, y + 78, "COM", GND)


def jumper(s, p, y):
    """CTRL to a two-position jumper box below the board."""
    cx, cy = p["CTRL"]
    s.wire([(cx, cy + 22), (cx + 90, cy + 22), (cx + 90, y)], CTL)
    s.box(cx + 10, y, 250, 58, "part", "CTRL jumper", ["to GND = off   |   to VDD (2.5 V) = on"])


def m0():
    s = Svg(690)
    p = switch_board(s, 365, 190)
    supply_to_board(s, p, 330, 80)
    cx, cy = p["CTRL"]
    s.wire([(cx, cy), (cx, cy + 22)], CTL)
    jumper(s, p, 430)
    for (x, y), side in ((p["RF1"], -1), (p["RF2"], 1)):
        s.wire([(x, y), (x + side * 70, y)], RF)
        s.box(x + side * 70 - (110 if side < 0 else 0), y - 22, 110, 44, "part", "", ["50 Ω terminator", "(optional)"], 11)
    s.box(40, 80, 240, 120, "note", "Before power: CTRL check", ["Board unpowered, jumper off.", "Ohmmeter CTRL to GND.",
                                                                 "≫ 1 kΩ: fine, go on.", "≈ 50 Ω: board terminates CTRL;", "stop, the dividers need changing."], 11.5)
    s.steps(520, "M0: power-up. Pass: supply reads ≈ 0 mA in both CTRL positions, nothing warm.", [
        "1. Board unpowered: ohmmeter CTRL to GND (box at top left). Then jumper to GND (never open while VDD is on).",
        "2. Set the supply to 2.50 V and 5 mA limit with its output OFF; check on a meter. Wrist strap on. Then connect + to VDD, COM to GND.",
        "3. Output on. Read the current (expect < 1 µA, i.e. the display reads 0). Touch-check the board: nothing warm.",
        "4. Move the jumper to VDD (open only during the move: harmless, no RF). Current again: still ≈ 0.",
        "5. Off in reverse: jumper to GND, supply output off. No RF anywhere in this test.",
    ])
    s.legend(672)
    s.save("wiring_m0_power_up.svg", "M0: power-up (no RF)", SUB)


def rf_chain(s, y, middle, pluto_x=40, ssa_x=700):
    """Laptop above, Pluto left, SSA3021X right, cables A and B to the middle part. Returns the middle span."""
    s.box(pluto_x, y - 45, 200, 90, "inst", "ADALM-Pluto (TX)", ["1.1 GHz CW, setting −5 dB or lower", "(≈ +3 dBm worst case)"], 11.5)
    s.box(ssa_x, y - 45, 220, 90, "inst", "Siglent SSA3021X", ["RF input (max +30 dBm)", "(marker on the tone)"], 11.5)
    x1, x2 = middle
    s.wire([(pluto_x + 200, y), (x1, y)], RF, arrow=True)
    s.label((pluto_x + 200 + x1) / 2, y - 8, "cable A", RF)
    s.wire([(x2, y), (ssa_x, y)], RF, arrow=True)
    s.label((x2 + ssa_x) / 2, y - 8, "cable B", RF)


def laptop(s, y, xs, y_to):
    s.box(360, y, 240, 50, "inst", "Laptop", ["pluto_guard.py, instruments/ssa3021x.py"], 11)
    for x in xs:
        s.wire([(480, y + 50), (480, y + 66), (x, y + 66), (x, y_to)], USB, dash=True, width=1.6)


def m12(name, title, state, steps_title, steps):
    s = Svg(900)
    laptop(s, 70, (215, 810), 215)
    # reference row
    s.text(30, 200, "Step 1: reference", 14, weight="bold")
    rf_chain(s, 260, (400, 520))
    s.box(400, 238, 120, 44, "part", "", ["SMA thru", "(F–F barrel)"], 11)
    # switch row
    s.text(30, 360, f"Step 2: switch in place of the thru, CTRL {state}", 14, weight="bold")
    p = switch_board(s, 345, 480, w=270, h=150)
    rf_chain(s, p["RF1"][1], (p["RF1"][0], p["RF2"][0]), ssa_x=700)
    supply_to_board(s, p, 330, 380, w=300, label=("Bench supply 2.5 V, 5 mA limit", "(on before RF, off after)"))
    cx, cy = p["CTRL"]
    if state.startswith("to VDD"):
        s.wire([(cx, cy), (cx, cy + 24), (cx + 120, cy + 24)], CTL)
        s.label(cx + 124, cy + 28, "jumper to VDD (2.5 V): ON", CTL, "start")
    else:
        s.wire([(cx, cy), (cx, cy + 30)], CTL)
        s.ground(cx, cy + 30)
        s.label(cx + 16, cy + 30, "jumper to GND: OFF", CTL, "start")
    s.steps(700, steps_title, steps)
    s.legend(882)
    s.save(name, title, SUB)


def board_j(s, x, y, w=300, h=200):
    """The eval board as it really is (photos 7 Dec): every connection is an SMA. Returns connector positions."""
    s.box(x, y, w, h, "dut", "Eval-ADG901/02/18/19EBZ", ["ADG901 fitted (marking S 1T)", "(SMA shells = board ground)"], 12, pad=70)
    p = {"J6": (x + 70, y), "J7": (x + w - 70, y), "J1": (x, y + 90), "J2": (x + w, y + 60), "J3": (x + w, y + 140),
         "J4": (x + 70, y + h), "J5": (x + w - 70, y + h)}
    s.pin(*p["J6"], "J6 IN (CTRL)", "t")
    s.pin(*p["J7"], "J7 VDD", "t")
    s.pin(*p["J1"], "J1 RFC", "l")
    s.pin(*p["J2"], "J2 RF1", "r")
    s.pin(*p["J3"], "J3 RF2", "r")
    s.pin(*p["J4"], "J4 CAL", "b")
    s.pin(*p["J5"], "J5 CAL", "b")
    return p


def m3():
    s = Svg(820)
    p = board_j(s, 330, 300)
    s.box(360, 70, 240, 50, "inst", "Laptop", ["pluto_guard.py, cgr_guard.py, SSA3021X"], 11)
    # CGR-201 generator output -> J6 (coax, no divider)
    s.box(40, 150, 250, 96, "inst", "CGR-201 generator Output (BNC)", ["DC levels only, through cgr_guard.py", "0.10 V (off) ↔ 2.50 V (on)", "(10 ms at each level, ≈ 50 Hz)"], 11.5)
    j6x, j6y = p["J6"]
    s.wire([(165, 246), (165, 272), (j6x, 272), (j6x, j6y)], CTL, arrow=True)
    s.label(285, 266, "BNC→SMA coax, connected last", CTL)
    # supply -> J7
    s.box(670, 150, 250, 96, "inst", "E3630A, 0–6 V output", ["2.50 V, set and checked before", "connecting; knob not touched after", "(no current limit)"], 11.5)
    j7x, j7y = p["J7"]
    s.wire([(795, 246), (795, 272), (j7x, 272), (j7x, j7y)], SUP, arrow=True)
    s.label(678, 266, "red + / black COM → BNC→SMA", SUP)
    # Pluto -> J1, J2 -> SSA, J3 terminated
    y1 = p["J1"][1]
    s.box(40, y1 - 45, 200, 90, "inst", "ADALM-Pluto (TX)", ["1.1 GHz CW, −5 dB", "(worst case +2.9 dBm)"], 11.5)
    s.wire([(240, y1), p["J1"]], RF, arrow=True)
    s.label(285, y1 - 8, "cable A", RF)
    y2 = p["J2"][1]
    s.box(720, y2 - 42, 200, 84, "inst", "Siglent SSA3021X", ["zero span at 1.1 GHz, RBW 30 kHz", "atten. 30 dB fixed, sweep 100 ms", "(input max +30 dBm)"], 11.5)
    s.wire([p["J2"], (720, y2)], RF, arrow=True)
    s.label(680, y2 - 8, "cable B", RF)
    y3 = p["J3"][1]
    s.wire([p["J3"], (690, y3)], RF)
    s.box(690, y3 - 18, 120, 36, "part", "", ["50 Ω terminator"], 11, pad=23)
    s.label(475, 535, "J4 / J5 (CAL line): not used", "#5F5E5A")
    # USB
    s.wire([(480, 120), (480, 136), (165, 136), (165, 150)], USB, dash=True, width=1.6)
    s.wire([(165, 136), (26, 136), (26, y1 - 62), (140, y1 - 62), (140, y1 - 45)], USB, dash=True, width=1.6)
    s.wire([(480, 136), (942, 136), (942, y2 - 58), (820, y2 - 58), (820, y2 - 42)], USB, dash=True, width=1.6)
    s.steps(570, "M3: does the RF follow CTRL? Pass: one RF step per CTRL change, levels as in M1/M2, RF off after stopping.", [
        "1. On: J6 open → supply on (VDD 2.50 V) → script sets the CGR-201 to 0.10 V → connect J6 → Pluto tone last.",
        "2. Static: CTRL 0.10 V → RF ≈ −41 dBm (M2 level); CTRL 2.50 V → RF ≈ −10 dBm (M1 level). The CGR-201's levels read as off / on.",
        "3. Toggle 0.10 ↔ 2.50 V, 10 ms each (as the 30 Nov pulse test). 20 sweeps of 100 ms: each shows ≈ 10 on/off levels, ≈ 31 dB apart.",
        "4. Stop at 0.10 V: the RF goes back to ≈ −41 dBm and stays there (nothing latched on).",
        "5. Off: Pluto off → CGR-201 to 0.10 V → disconnect J6 → supply off.",
        "6. Never re-plug the CGR-201's USB while it is on J6: its output sits at −0.2 to −0.3 V until the first command.",
        "7. Limits: the script refuses CTRL above 2.50 V (cgr_guard alone allows 3.00 V; CTRL max = VDD + 0.3 = 2.8 V).",
        "   Speed (ns) is not tested here: that is K6. The CGR-201's own edges are slow and its timing is set over USB.",
    ])
    s.legend(796)
    s.save("wiring_m3_keying.svg", "M3: keying, CGR-201 output toggles CTRL, SSA3021X watches the RF",
           "Keying switch minimum test (KEYING-SWITCH-TEST-PLAN.md). Sofia, revised 7 Dec 2026 (replaces the ED version). Run 7 Dec: pass, 20/20 sweeps.")


if __name__ == "__main__":
    m0()
    m12("wiring_m1_on_loss.svg", "M1: on-state loss, Pluto → switch → SSA3021X", "to VDD (on)",
        "M1: loss = reference level − switch level. Pass: ≤ ~1.5 dB at 1.1 GHz (chip 0.8 dB + board).", [
            "1. SSA3021X: centre on the Pluto tone, span 1 MHz, RBW 10 kHz, reference level +10 dBm, marker to peak.",
            "2. Step 1: Pluto → cable A → SMA thru → cable B → analyzer. Pluto on (−5 dB, via pluto_guard.py). Read the level 3 times. Pluto off.",
            "3. Step 2: thru out, switch in. Supply on (2.5 V), CTRL jumper to VDD. Pluto on. Read 3 times. Pluto off, then supply off.",
            "4. Same cables, same Pluto setting in both steps: only the switch differs. Optional: repeat at 1.0 and 1.2 GHz.",
            "5. Never DC or logic into the Pluto; the analyzer input takes up to +30 dBm, far above anything here.",
        ])
    m12("wiring_m2_off_isolation.svg", "M2: off-state isolation, Pluto → switch → SSA3021X", "to GND (off)",
        "M2: isolation = reference level (M1 step 1) − off level. Pass: ≥ ~35 dB at 1.1 GHz (datasheet 38–40 dB).", [
            "1. Same cables and Pluto setting as M1. Step 1 (thru) can reuse the M1 reference reading if nothing was moved.",
            "2. Step 2: supply on, CTRL jumper to GND. Pluto on.",
            "3. SSA3021X: reference level −20 dBm, RBW 1 kHz so the noise floor sits well below the expected −35 to −40 dBm leak.",
            "4. Read the tone 3 times. Then Pluto off and read the floor at the same frequency: the leak must stand clearly above it.",
            "5. If the leak is at the floor, the isolation is at least (reference − floor): record that number instead.",
        ])
    m3()
