"""Which 200 MHz IF window a phase detector run reads to +/-2 MHz (total width <= 4 MHz) and +/-1 MHz (<= 2 MHz), and the PLL LO
that puts the radar band there. Total width is Sorin's (plot_pd_x_uncertainty.measure); a reading with no unique frequency fails.
Radar 9.3-9.5 GHz, low-side LO, so a window starting at IF a needs LO = 9300 - a MHz. Usage: python pd_if_window_for_lo.py [tag]."""
import sys

import numpy as np

import pd_runs as R
from plot_pd_x_uncertainty import measure, runs

TAG, SPAN, RADAR_LOW = (sys.argv[1:] or ["pad10hfp2"])[0], 200.0, 9300.0
for name, rows, L, *_ in runs(R.rows()):
    if name.startswith(TAG + " "):
        for k in range(2, len(L) + 1):
            f, med, o, w, n, _ = measure(rows, L[:k])
            w, a = np.nan_to_num(w, nan=np.inf), f[f + SPAN <= f[-1]]
            worst = np.array([w[(f >= x) & (f <= x + SPAN)].max() for x in a])
            ok = {lim: a[worst <= lim] for lim in (4.0, 2.0)}
            print(f"{L[0]:g} to {L[k - 1]:g} dBm, {n} passes. Best window {a[worst.argmin()]:.0f}-{a[worst.argmin()] + SPAN:.0f} MHz (worst {worst.min():.2f} MHz). "
                  + "; ".join(f"<= {lim:g} MHz: IF start {s.min():.0f}-{s.max():.0f} ({len(s)} of {int(s.max() - s.min()) + 1} starts), LO {RADAR_LOW - s.max():.0f}-{RADAR_LOW - s.min():.0f} MHz"
                              if len(s) else f"<= {lim:g} MHz: none" for lim, s in ok.items()))
