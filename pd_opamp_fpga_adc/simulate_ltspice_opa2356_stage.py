"""DC sweep of the OPA2356 stage in LTspice, run on the netlist KiCad exported from the schematic (so it tests the drawing, not a
copy). J1 becomes the phase detector (50 ohm source), J2 the ADC's high-impedance input (1 Mohm), J3 the E3630A at +-2.50 V.
U1 is a smooth behavioural op-amp (gain 1e5, output limited to +-2.4 V): enough to check gain and offset, which the resistors set.
python simulate_ltspice_opa2356_stage.py [window|full]"""
import re
import subprocess
from pathlib import Path

import opa2356_stage as S
from make_kicad_schematic_opa2356_stage import NAME, OUT, sexp

LTSPICE = Path.home() / "AppData/Local/Programs/ADI/LTspice/LTspice.exe"
nets = next(x for x in sexp((OUT / f"{NAME}.net").read_text())[0] if x[0] == "nets")[1:]
name = lambda n: "0" if n == "GND" else re.sub(r"\W", lambda c: {"+": "p", "-": "m"}.get(c[0], "_"), n)
node = {f"{nd[1][1]}.{nd[2][1]}": name(n[2][1]) for n in nets for nd in n if nd[0] == "node"}
assert len(set(node.values())) == len(nets), "two KiCad nets got the same SPICE name"
spice = lambda v: v.replace("M", "Meg")
lines = [f"{r} {node[r + '.1']} {node[r + '.2']} {spice(S.VALUE[r])}" for r in S.VALUE if r[0] in "RC"]
lines += [f"XU1A {' '.join(node[f'U1.{p}'] for p in (3, 2, 8, 4, 1))} OPAMP", f"XU1B {' '.join(node[f'U1.{p}'] for p in (5, 6, 8, 4, 7))} OPAMP",
          f"VPD pd 0 0", f"RPD pd {node['J1.1']} 50", f"RADC {node['J2.1']} {node['J2.2']} 1Meg",
          f"VP {node['J3.1']} {node['J3.2']} 2.5", f"VN {node['J3.3']} {node['J3.2']} -2.5"]
out = node["J2.1"]
cir = OUT / f"{NAME}_ltspice.cir"
cir.write_text("\n".join([f"* {NAME}: KiCad netlist -> LTspice", *lines,
                          ".subckt OPAMP inp inn vp vn out", "B1 o 0 V=2.4*tanh(4.2e4*V(inp,inn))", "RO o out 1", ".ends",
                          ".dc VPD -0.3 0.3 0.0005", f".meas DC v0 FIND V({out}) AT 0", f".meas DC v1 FIND V({out}) AT 0.1",
                          ".meas DC gain PARAM (v1-v0)/0.1", f".meas DC lo WHEN V({out})=-2.25", f".meas DC hi WHEN V({out})=2.25", ".end", ""]))
subprocess.run([str(LTSPICE), "-b", cir.name], cwd=OUT, check=True, timeout=60)    # LTspice fails on paths with spaces
log = cir.with_suffix(".log").read_bytes()
log = log.decode("utf-16-le" if log[1:2] == b"\0" else "latin-1")
m = {k: float(at or v) for k, v, at in re.findall(r"^(\w+): .*?=([-\d.e+]+)(?: AT ([-\d.e+]+))?", log, re.M)}   # WHEN results: the AT value
print(log[log.find("v0:"):].strip())
print(f"LTspice: gain {m['gain']:.3f} (design {S.G:.3f}), offset {m['v0']:+.4f} V (design {S.OFF:+.4f} V); "
      f"output reaches -2.25 V at Vpd = {m['lo'] * 1e3:.1f} mV and +2.25 V at {m['hi'] * 1e3:+.1f} mV")
