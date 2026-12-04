"""One build sheet for the OPA2356 stage: the KiCad schematic (symbols, pins, values), the Fritzing breadboard with where each
off-board lead goes, the hole table in Sorin's breadboard letters, and the bench wiring. Everything comes from the two drawing
scripts' outputs and tables, so rerun them first. python make_build_sheet_opa2356_stage.py [window|full]"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pymupdf

import make_fritzing_breadboard_opa2356_stage as F
import make_kicad_schematic_opa2356_stage as K
import opa2356_stage as S

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase_detector_calibration"))
import wiring  # noqa: E402

RAILNAME = {"TB": "top blue", "TR": "top red", "BB": "bottom blue", "BR": "bottom red"}
NETNAME = {"PD_IN": "PD_IN (J1 centre)", "NINV": "U1 pin 3 (+IN A)", "INV": "U1 pin 2 (-IN A)", "OUT": "U1 pin 1 (OUT A)",
           "ADC_IN": "ADC_IN (J2 centre)", "OUTB": "U1 pins 6, 7 (unused half)", "+2V5": "+2.5 V", "GND": "GND", "-2V5": "-2.5 V"}
BENCH = ["phase detector\nmixer IF port (DC)", "BNC tee\nscope CH1 watches", f"OPA2356 stage\ngain {S.G:.2f}, offset {S.OFF:+.3f} V",
         "Icepi Zero AD9280\nADC IN, left SMA", "USB\n/dev/ttyUSB0, 1 Mbaud"]
hole = lambda h: f"{RAILNAME[h.split(':')[0]]} rail at column {F.COLUMN(h)}" if ":" in h else h   # rails have no printed numbers
img = lambda path, clip, dpi: (lambda px: np.frombuffer(px.samples, np.uint8).reshape(px.h, px.w, px.n))(
    pymupdf.open(path)[0].get_pixmap(dpi=dpi, clip=clip))

parts = F.placed()
net = F.check(parts, F.labels(parts))
rows = [[r, S.VALUE[r] + ("F" if k in "CE" else " ohm"), hole(a) + (" (+)" if k == "E" else ""), hole(b) + (" (-)" if k == "E" else ""),
         NETNAME[net[a]] + "  to  " + NETNAME[net[b]]] for r, k, a, b, *_ in F.PARTS]
rows += [["U1", "OPA2356", "f14 = pin 1 ... f17 = pin 4", "e17 = pin 5 ... e14 = pin 8", "pin 1 bottom left; dots on the pin-8 end"]]
rows += [["jumper", {"#cc1414": "red", "#404040": "black", "#ef6100": "orange", "#47cc79": "green", "#ab58a2": "purple"}[c],
          hole(a), hole(b), NETNAME[net[a]]] for _, a, b, c in F.WIRES]
rows += [[p.split(".")[0] + " lead", {"#cc1414": "red", "#404040": "black", "#ab58a2": "purple"}[c], hole(h), "off board",
          txt.replace("\n", " ")] for p, h, _, c, txt in F.LEADS]

fig = plt.figure(figsize=(17, 27))
gs = fig.add_gridspec(4, 1, height_ratios=[8.4, 10.2, 6.6, 1.3], hspace=0.04, left=0.02, right=0.98, top=0.985, bottom=0.005)
ax = fig.add_subplot(gs[0])
ax.imshow(img(K.OUT / f"{K.NAME}.pdf", pymupdf.Rect(44, 36, 662, 420), 300))
ax.axis("off")
ax.set_title("1. Schematic (KiCad, ERC clean; LTspice gain 19.21, offset -0.549 V)", loc="left", fontsize=13, fontweight="bold")

ax = fig.add_subplot(gs[1])
svg = F.OUT / f"{F.NAME}_breadboard_breadboard.svg"
pg = pymupdf.open(svg)[0]
w, h = pg.rect.width * 90 / 72, pg.rect.height * 90 / 72            # Fritzing px; the drawing spans leads -55..W+55, -45..H+45
x0, y0 = -55 - (w - F.W - 110) / 2, -45 - (h - F.H - 90) / 2
ax.imshow(np.array(plt.imread(F.OUT / f"{F.NAME}_fritzing_breadboard_3dec2026.png")), extent=[x0, x0 + w, y0 + h, y0])
for p, hl, side, c, txt in F.LEADS:
    xy = np.array(F.ENDS[side](F.XY(hl)))
    off, ha, va = {"left": ((-4, 0), "right", "center"), "right": ((4, 0), "left", "center"), "top": ((0, -5), "center", "bottom"),
                   "bottom": ((0, 5), "center", "top")}[side]
    ha = {"J3.1": "left", "J3.2": "right"}.get(p, ha)
    ax.text(*(xy + off), f"{p.split('.')[0]}: {txt}", ha=ha, va=va, fontsize=10.5, color="k")
ax.set_xlim(-160, F.W + 160)
ax.set_ylim(F.H + 128, -66)
ax.axis("off")
ax.set_title("2. Breadboard (Fritzing; connections checked against the schematic with Fritzing's own strip map)", loc="left",
             fontsize=13, fontweight="bold")
ax.text(-155, F.H + 64, F.LEGEND, fontsize=10.5, va="top", linespacing=1.5)

ax = fig.add_subplot(gs[2])
ax.axis("off")
ax.set_title("3. Hole table (your letters: rows a-e top half, f-j bottom half; columns as printed on the board)", loc="left",
             fontsize=13, fontweight="bold")
t = ax.table(cellText=rows, colLabels=["part", "value / colour", "leg 1 (hole)", "leg 2 (hole)", "connects"], loc="upper left",
             colWidths=[0.07, 0.1, 0.19, 0.19, 0.45], cellLoc="left")
t.auto_set_font_size(False)
t.set_fontsize(10)
t.scale(1, 1.32)
wiring.draw(fig.add_subplot(gs[3]), BENCH, "4. Bench wiring (the E3630A powers the stage at +-2.50 V)")
png = Path(__file__).resolve().parent / f"opa2356_pd_to_icepi_adc_{S.MODE}_build_sheet_kicad_fritzing_3dec2026.png"
fig.savefig(png, dpi=150)
print("saved", png)
