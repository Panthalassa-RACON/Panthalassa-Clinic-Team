"""Sofia's comparator sections on the Comparator tab.

Current result first: Test C (envelope detector -> comparator, 30 Nov 2026), read from
comparator/COMPARATOR-TEST-C-SOFIA.md. Below it, kept visible but marked as an earlier,
unsuccessful attempt: Test B (board alone with scope probes, 18-24 Nov), read from
comparator/COMPARATOR-TEST-B-SOFIA.md. Both rendered with Emmy's small Markdown renderer.
To update a section, edit its .md file, not this one. In the .md, an italic sentence starting
with "Unverified" is shown highlighted as unverified.
"""
import re
import shutil
from pathlib import Path

import content_comp_emmy as EMMY
from content import item, fig, p

HERE = Path(__file__).resolve().parent
ED = HERE.parent.parent / "comparator"

PLOTS_C = [
    ("comparator_ed_wiring.svg", "Test C wiring: envelope detector VENV straight into IN+ by a short SMA cable, threshold on IN&minus; "
     "from a CGR-201, outputs read by the second CGR-201 through 1 k&Omega;. No scope probes."),
    ("cmp_cgr_sweeps_recal_20261130.png", "30 Nov, comparator alone (CGR only): three DC staircases, identical. The output switches within "
     "&asymp; 9 mV (&minus;3 to +6 mV); in Test B this band was 40&ndash;160 mV."),
    ("cmp_cgr_pulse_20261130_162422.png", "30 Nov, comparator alone: slow pulses on IN+. One clean switch per step from +9 mV; quiet LOW "
     "after every case (no latching)."),
    ("cmp_ed_lag_R_rate_29_20261130.png", "Detector &rarr; comparator with the WB-SG1, 200 kHz on/off at 1.1 GHz: the output stays HIGH "
     "&asymp; 1.05 &micro;s after RF off. The sent trace is reconstructed, not measured."),
    ("cmp_ed_lag_R_rate_26_20261130.png", "Same at 100 kHz: again &asymp; 1.05 &micro;s late."),
    ("cmp_ed_pluto_lag_20261130_200154_raw.png", "Same chain with the Pluto as the source (RF on 5 or 2.5 &micro;s, off gap 5 &rarr; 0.5 "
     "&micro;s): HIGH lasts only &asymp; 0.45 &micro;s past RF off. New short spikes at every edge (cause unverified)."),
]

PLOTS_B = [
    ("cmp_testB_overlay_20261123.png", "All Test B sweeps on 23 Nov: average output and toggling strength against IN+ &minus; IN&minus; "
     "(blue: triad 1, orange: triad 2, green: evening). Each group repeats; the arrangement of the leads moves the whole curve."),
    ("cmp_states_20261123_2013.png", "23 Nov 20:11: all four channels quiet after a reset, inside the transition, and latched back at "
     "&minus;95 mV. In the latched state IN+ and IN&minus; swing in opposite phase and cross every cycle."),
    ("cmp_testB_repeats_20261123.png", "23 Nov 15:05&ndash;15:18: three repeats against sweep 6 (14:25), a time view of one sweep, and "
     "output snapshots at six input levels."),
    ("cmp_testB_20261119.png", "19 Nov: sweeps 2 and 3 (toggling between &minus;42 and +52 mV at 94 MHz) and mid-band waveforms."),
]

TOP = ('<div class="note"><b>Sofia, 30 Nov 2026 (Test C: envelope detector &rarr; comparator; details below):</b><ul>'
       "<li>Bench rebuilt without scope probes: inputs straight coax, no series parts, resistor leads cut short, outputs read by a "
       "CGR-201 through 1 k&Omega;. The comparator alone now switches within &asymp; 9 mV around &minus;2 mV (spec &plusmn;5 mV), "
       "repeatably, with no oscillation or latching seen (the CGR-201 cannot see above &asymp; 5 MHz).</li>"
       "<li>Detector &rarr; comparator at 1.1 GHz, &asymp; 0 dBm: 1 kHz pulses detected cleanly for every threshold from +6 to +258 mV "
       "and at every carrier from 0.9 to 2.0 GHz.</li>"
       "<li>At &ge; 100 kHz the output stays HIGH after the RF turns off: &asymp; 1.05 &micro;s with the WB-SG1 generator, "
       "&asymp; 0.45 &micro;s with the Pluto. "
       '<mark data-k="q">Unverified: that the extra 0.6 &micro;s is the WB-SG1&rsquo;s modulator turning off slowly.</mark></li>'
       "<li>Next: lag test at a mid-pulse threshold (edge spikes), shaped and noisy envelopes from the Pluto, scope on VENV.</li>"
       "</ul></div>")

WHY_B = ('<div class="note"><b>Earlier attempt, not successful.</b> Test B never gave a stable trip point: near the threshold the '
         "output oscillated at 44&ndash;94 MHz, the band moved by up to 120 mV with the position of the leads, and the oscillation "
         "could latch. Our reading: with no hysteresis the comparator&rsquo;s gain near the threshold is huge, and its own output "
         "edges coupled back into IN+ and IN&minus; through the scope probes, ground leads and clip leads, so it fed itself. "
         '<mark data-k="q">Unverified: the exact coupling path was never isolated; we stopped chasing it.</mark> '
         "What we changed because of it (Test C above): no probes on the board, coax-only inputs, short resistor leads, "
         "CGR-201 read-out. The original Test B write-up follows unchanged.</div>")


def _copy(plots, prefix):
    names = []
    for name, cap in plots:
        src = ED / "data" / name
        if not src.exists():
            continue
        dst_name = prefix + name
        shutil.copy2(src, HERE / "img" / dst_name)
        names.append((dst_name, cap))
    return names


def _md(f):
    body = EMMY.md(f.read_text(encoding="utf-8"), skip_title=True)
    return re.sub(r"<i>(Unverified.*?)</i>", r'<mark data-k="q">\1</mark>', body, flags=re.S)


def section_c():
    f = ED / "COMPARATOR-TEST-C-SOFIA.md"
    if not f.exists():
        return p("COMPARATOR-TEST-C-SOFIA.md not found.")
    banner = ('<div class="note"><b>Comparator Test C by Sofia, 30 Nov 2026</b> (envelope detector &rarr; comparator; '
              "bench work by Sofia, scripts and write-up with Claude). Source: <code>comparator/COMPARATOR-TEST-C-SOFIA.md</code>; "
              "time-stamped log <code>COMPARATOR-BENCH-NOTES-SOFIA.md</code>; scripts <code>comparator/test_c_30nov/</code>.</div>")
    plots = "".join(fig(n, c) for n, c in _copy(PLOTS_C, "cmp_sofia_"))
    body = banner + "<h3>Plots</h3>" + plots + _md(f)
    return item("cmp-sofia-c", "Sofia&rsquo;s Test C, 30 Nov 2026: envelope detector &rarr; comparator (current result)", body)


def section_b():
    f = ED / "COMPARATOR-TEST-B-SOFIA.md"
    if not f.exists():
        return p("COMPARATOR-TEST-B-SOFIA.md not found.")
    banner = ('<div class="note"><b>Comparator Test B by Sofia, 18&ndash;23 Nov 2026</b> (board alone, DC staircase on IN+, '
              "threshold on IN&minus;; bench work by Sofia, scripts and write-up with Claude). Source: "
              "<code>comparator/COMPARATOR-TEST-B-SOFIA.md</code>; time-stamped log "
              "<code>COMPARATOR-BENCH-NOTES-SOFIA.md</code>; data <code>comparator/data/cmp_*</code>; "
              "photos <code>comparator/photos_cmp_sofia/</code>.</div>")
    plots = "".join(fig(n, c) for n, c in _copy(PLOTS_B, "cmp_sofia_"))
    body = WHY_B + banner + "<h3>Plots</h3>" + plots + _md(f)
    return item("cmp-sofia", "Earlier attempt (unsuccessful): Sofia&rsquo;s Test B with scope probes, 18&ndash;24 Nov 2026", body)


def section():
    """Called by content_env.py: current result first, the earlier attempt after it."""
    return section_c() + section_b()
