"""Test A automated: step the Pluto level, read VENV (Input A) and VRMS (Input B) on the CGR-201, save a CSV.

Run with the Homebrew GNU Radio Python (it has the Soapy Pluto driver):

    PY=/usr/local/Cellar/gnuradio/3.10.12.0_12/libexec/venv/bin/python
    $PY ed_sweep.py                          # Step 4: CW sweep at 1.1 GHz
    $PY ed_sweep.py --freq 1.0e9 --levels=-20,-10,0   # Step 5: band edge
    $PY ed_sweep.py --pulse-us 100           # Step 6: CW then pulsed at each level
    $PY ed_sweep.py --scope-only             # read both inputs once, no RF

Close the CircuitGear software and any running GNU Radio flowgraph first:
both need exclusive access to the CGR-201 and the Pluto.

CGR-201 protocol from Syscomp's command list and the Yelloscope source
(github.com/johnpeck/yelloscope): 115200 baud, RTS/CTS, ASCII commands ending
in newline. 'c' returns 'D' + 4096 x (A, B) 16-bit big-endian samples, and
volts = (511 - sample) * step.
"""

import argparse
import csv
import os
import statistics
import sys
import time
from datetime import datetime

LEVELS_DB = [-89, -80, -70, -60, -50, -40, -35, -30, -25, -20, -15, -10, -5, 0]
PULSE_LEVELS_DB = [-20, -10, -5, 0]

# The CGR-201 driver lives in instruments/cgr201_termios.py (shared with the comparator scripts).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "instruments"))
from cgr201_termios import CGR201, CW_TIMEBASE, SAMPLE_RATE, find_port  # noqa: E402,F401


def measure_cw(scope, n_captures):
    """Average n captures. Returns (VENV V, VENV scatter mV, VRMS V, clipped?)."""
    a_all, b_all, clipped = [], [], False
    for _ in range(n_captures):
        a, b, c = scope.capture()
        a_all += a
        b_all += b
        clipped |= c
    return statistics.fmean(a_all), statistics.pstdev(a_all) * 1e3, statistics.fmean(b_all), clipped


def unsteady(std_mv, rise_v):
    """True if a CW step's scatter is far above normal.

    Normal: 2-3 mV with no RF, about 5 % of the rise at the top (Pluto ripple).
    On 1 Nov an intermittent RF connection gave 40-90 % of the rise."""
    return std_mv > 5.0 + 0.08 * abs(rise_v) * 1e3


def measure_pulsed(scope, n_captures, sample_rate, pulse_us):
    """Pulse top and baseline of VENV, skipping samples near the edges.

    Edges are found on a smoothed copy with hysteresis, so noise on weak pulses
    is not counted as extra edges; the levels are averaged from the raw samples.
    Returns (top V or None, baseline V, rising edges seen, mean VRMS V, clipped?)."""
    win = max(1, int(0.1 * pulse_us * 1e-6 * sample_rate))  # smoothing over a tenth of a pulse
    # skip the Pluto edge (~0.5 us) and the CGR-201's 70 ns, plus the shift the smoothing puts on the found edges
    guard = int(1.5e-6 * sample_rate) + 3 + win
    tops, bases, edges, b_all, clipped = [], [], 0, [], False
    for _ in range(n_captures):
        a, b, c = scope.capture()
        b_all += b
        clipped |= c
        csum = [0.0]
        for v in a:
            csum.append(csum[-1] + v)
        smooth = [(csum[min(len(a), i + win)] - csum[max(0, i - win)]) / (min(len(a), i + win) - max(0, i - win))
                  for i in range(len(a))]
        srt = sorted(smooth)
        lo, hi = srt[len(a) // 20], srt[-len(a) // 20]
        if hi - lo < 0.003:  # no pulses visible above the smoothed noise
            bases += a
            continue
        mid, hyst = (lo + hi) / 2, (hi - lo) / 4
        high, state = [], smooth[0] > mid
        for v in smooth:
            state = v > mid - hyst if state else v > mid + hyst
            high.append(state)
        flips = [i for i in range(1, len(a)) if high[i] != high[i - 1]]
        edges += sum(1 for i in flips if high[i])
        near = set()
        for i in flips:
            near.update(range(max(0, i - guard), min(len(a), i + guard)))
        for i, v in enumerate(a):
            if i not in near:
                (tops if high[i] else bases).append(v)
    top = statistics.fmean(tops) if tops else None
    return top, statistics.fmean(bases), edges, statistics.fmean(b_all), clipped


def pulse_timebase(pulse_us):
    """Fastest sampling that still fits 8 on/off periods (period = 2 x pulse) in one 4096-sample capture."""
    for code in sorted(SAMPLE_RATE):
        if 4096 / SAMPLE_RATE[code] >= 8 * 2 * pulse_us * 1e-6:
            return code
    return max(SAMPLE_RATE)


def ask_volts(prompt):
    """Ask for a DMM reading in volts; Enter skips. Returns the text typed ('' if skipped)."""
    while True:
        answer = input(prompt).strip()
        if not answer:
            return ""
        try:
            float(answer)
            return answer
        except ValueError:
            print("    please type a number in volts, e.g. 1.139, or just Enter to skip")


def pluto_serial():
    """Serial number of the Pluto on USB (macOS), so each CSV says which unit was used."""
    import subprocess
    try:
        out = subprocess.run(["system_profiler", "SPUSBDataType"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    lines = out.splitlines()
    for i, line in enumerate(lines):
        if "PlutoSDR (ADALM-PLUTO)" in line:
            for nxt in lines[i + 1:i + 8]:
                if "Serial Number:" in nxt:
                    return nxt.split("Serial Number:")[1].strip()
    return "not found"


class PlutoTone:
    """The signal of ed_test_pluto_tx_soapy.grc: 100 kHz tone x on/off gate -> Soapy Pluto sink."""

    def __init__(self, freq_hz, samp_rate=2e6):
        from gnuradio import analog, blocks, gr, soapy
        self.samp_rate = samp_rate
        self.tb = gr.top_block()
        tone = analog.sig_source_c(samp_rate, analog.GR_COS_WAVE, 100e3, 0.7, 0, 0)
        self.gate = blocks.vector_source_c([1 + 0j], True, 1, [])
        mul = blocks.multiply_cc(1)
        self.sink = soapy.sink("driver=plutosdr", "fc32", 1, "", "", [""], [""])
        self.sink.set_sample_rate(0, samp_rate)
        self.sink.set_bandwidth(0, 20e6)
        self.sink.set_frequency(0, freq_hz - 100e3)
        self.set_level(-89)
        self.tb.connect(tone, (mul, 0))
        self.tb.connect(self.gate, (mul, 1))
        self.tb.connect(mul, self.sink)

    def set_level(self, level_db):
        self.sink.set_gain(0, min(max(89 + level_db, 0.0), 89.0))

    def set_pulsed(self, pulse_us):
        """pulse_us = None for a steady tone; otherwise on for pulse_us, off for the same time."""
        if pulse_us is None:
            self.gate.set_data([1 + 0j], [])
        else:
            n = max(1, round(pulse_us * 1e-6 * self.samp_rate))
            self.gate.set_data([1 + 0j] * n + [0j] * n, [])

    def start(self):
        self.tb.start()

    def stop(self):
        self.set_level(-89)
        self.tb.stop()
        self.tb.wait()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--freq", type=float, default=1.1e9, help="RF frequency in Hz (default 1.1e9)")
    p.add_argument("--levels", default=None,
                   help="comma-separated TX levels in dB (-89 = minimum, 0 = full); "
                        f"default {LEVELS_DB} for CW, {PULSE_LEVELS_DB} with --pulse-us")
    p.add_argument("--pulse-us", type=float, default=None,
                   help="Step 6: at each level measure CW, then pulses this long (same gap)")
    p.add_argument("--settle", type=float, default=1.0, help="seconds to wait after each change")
    p.add_argument("--captures", type=int, default=3, help="CGR-201 captures averaged per measurement")
    p.add_argument("--port", default=None, help="CGR-201 serial port (default: auto)")
    p.add_argument("--scope-only", action="store_true", help="read both inputs once, no Pluto, no RF")
    p.add_argument("--yes", action="store_true", help="don't ask before turning RF on")
    p.add_argument("--ask-vrms", action="store_true",
                   help="also hold each level and ask for a DMM reading of VRMS (q = stop)")
    p.add_argument("--no-eref", action="store_true",
                   help="don't ask for the DMM's EREF reading before and after the run")
    args = p.parse_args()
    levels = [float(x) for x in args.levels.split(",")] if args.levels else (
        PULSE_LEVELS_DB if args.pulse_us else LEVELS_DB)

    scope = CGR201(args.port or find_port())
    try:
        ident = scope.identify()
        if "CircuitGear" not in ident:
            sys.exit(f"Unexpected identity from the CGR-201: {ident!r}")
        cal = scope.load_calibration()
        scope.setup()
        print(f"{ident} | A: {cal['A'][0] * 1e3:.4f} mV/count, offset {cal['A'][1]}"
              f" | B: {cal['B'][0] * 1e3:.4f} mV/count, offset {cal['B'][1]}")
        serial = pluto_serial()
        print(f"Pluto serial: {serial}")

        venv0, std, vrms0, clipped = measure_cw(scope, args.captures)
        print(f"No RF (Pluto idle): VENV (A) = {venv0:.4f} V, noise {std:.1f} mV"
              f" | VRMS (B) = {vrms0:.4f} V{'  CLIPPED' if clipped else ''}")
        if args.scope_only:
            return

        eref_start = eref_end = ""
        if not args.no_eref:
            eref_start = ask_volts("EREF on the DMM now, before RF (V), Enter to skip: ")
            if eref_start:
                print(f"    no-RF VENV - EREF = {1e3 * (venv0 - float(eref_start)):+.1f} mV"
                      f" (CGR-201 vs DMM; expect within about 10 mV)")

        mode = f"{args.pulse_us:g} us pulses (and CW)" if args.pulse_us else "CW"
        if not args.yes:
            input(f"RF will go from the Pluto into the ED at {args.freq / 1e9:.3f} GHz, {mode}, "
                  f"levels {levels[0]:g} to {levels[-1]:g} dB. Enter to start, Ctrl-C to abort: ")

        pulse_code = pulse_timebase(args.pulse_us) if args.pulse_us else None
        pluto = PlutoTone(args.freq)
        rows = []
        pluto.start()
        try:
            for i, level in enumerate(levels, 1):
                pluto.set_pulsed(None)
                pluto.set_level(level)
                scope.set_timebase(CW_TIMEBASE)
                print(f"\n>>> Step {i}/{len(levels)}: NOW AT TX {level:g} dB, CW  [{datetime.now():%H:%M:%S}]")
                time.sleep(args.settle)
                venv, std, vrms, clipped = measure_cw(scope, args.captures)
                tries = 1
                while unsteady(std, venv - venv0) and tries < 3:
                    print(f"    UNSTEADY (noise {std:.1f} mV on a {1e3 * (venv - venv0):.1f} mV rise):"
                          f" RF dropping in and out? Check the RF cable. Re-measuring...")
                    time.sleep(args.settle)
                    venv, std, vrms, clipped = measure_cw(scope, args.captures)
                    tries += 1
                bad = unsteady(std, venv - venv0)
                print(f"    VENV {venv:.4f} V (rise {1e3 * (venv - venv0):7.1f} mV, noise {std:4.1f} mV)"
                      f" | VRMS {vrms:.4f} V (rise {1e3 * (vrms - vrms0):7.1f} mV){'  CLIPPED' if clipped else ''}"
                      f"{'  STILL UNSTEADY: marked in the CSV' if bad else ''}")
                vrms_dmm = ""
                if args.ask_vrms:
                    answer = input("    VRMS on the DMM (V), Enter to skip, q to stop: ").strip()
                    if answer.lower() == "q":
                        break
                    vrms_dmm = answer
                row = {"time": f"{datetime.now():%H:%M:%S}", "tx_level_db": level, "freq_hz": args.freq,
                       "venv_v": round(venv, 5), "venv_rise_v": round(venv - venv0, 5), "venv_noise_mv": round(std, 2),
                       "vrms_v": round(vrms, 5), "vrms_rise_v": round(vrms - vrms0, 5), "vrms_dmm_v": vrms_dmm,
                       "clipped": int(clipped), "unsteady": int(bad), "tries": tries}

                if args.pulse_us:
                    pluto.set_pulsed(args.pulse_us)
                    scope.set_timebase(pulse_code)
                    print(f"    now {args.pulse_us:g} us pulses (CGR-201 at {SAMPLE_RATE[pulse_code] / 1e6:g} MS/s)")
                    time.sleep(args.settle)
                    top, base, edges, vrms_p, clipped_p = measure_pulsed(scope, args.captures, SAMPLE_RATE[pulse_code],
                                                                         args.pulse_us)
                    rise_cw = venv - venv0
                    if top is None:
                        print(f"    no pulses visible | between pulses {base:.4f} V")
                    else:
                        print(f"    pulse top {top:.4f} V, between {base:.4f} V, height {1e3 * (top - base):6.1f} mV"
                              f" = {(top - base) / rise_cw:.3f} x CW rise | {edges} pulses | VRMS {vrms_p:.4f} V")
                    row.update({"pulse_us": args.pulse_us, "pulse_top_v": "" if top is None else round(top, 5),
                                "pulse_base_v": round(base, 5),
                                "pulse_height_v": "" if top is None else round(top - base, 5),
                                "pulse_vs_cw": "" if top is None or rise_cw <= 0 else round((top - base) / rise_cw, 4),
                                "pulses_seen": edges, "vrms_pulsed_v": round(vrms_p, 5), "clipped": int(clipped or clipped_p)})
                rows.append(row)
        finally:
            pluto.stop()
            print("RF off (Pluto stopped).")

        if not args.no_eref:
            eref_end = ask_volts("EREF on the DMM now, after RF (V), Enter to skip: ")
            if eref_start and eref_end:
                print(f"    EREF drift over the run: {1e3 * (float(eref_end) - float(eref_start)):+.1f} mV")

        if not rows:
            print("No steps recorded, nothing saved.")
            return
        os.makedirs(os.path.join(here, "data"), exist_ok=True)
        kind = f"pulse{args.pulse_us:g}us" if args.pulse_us else "sweep"
        out = os.path.join(here, "data", f"ed_{kind}_{args.freq / 1e9:.2f}GHz_{datetime.now():%Y%m%d_%H%M%S}.csv")
        with open(out, "w", newline="") as f:
            f.write(f"# baseline_no_rf_venv_v,{venv0:.5f}\n# baseline_no_rf_vrms_v,{vrms0:.5f}\n"
                    f"# eref_start_dmm_v,{eref_start}\n# eref_end_dmm_v,{eref_end}\n# pluto_serial,{serial}\n"
                    f"# cgr_step_mv_a,{cal['A'][0] * 1e3:.5f}\n# cgr_step_mv_b,{cal['B'][0] * 1e3:.5f}\n")
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Saved {out}")
    finally:
        scope.close()


if __name__ == "__main__":
    main()
