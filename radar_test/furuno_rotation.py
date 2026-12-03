"""One full turn of the Furuno antenna as raw SM200B I/Q (written by furuno_rotation_export.py).
load(folder) -> (x, meta): x is complex64, |x|^2 = mW at the SM200B input; checks the part sizes and the SHA-256 of the whole.
python furuno_rotation.py [folder] draws <folder>/furuno_one_rotation_power_mainbeam_pulse.png with the wiring."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np


def load(folder, check=True):
    folder = Path(folder)
    m = json.load(open(folder / "meta.json"))
    x = np.concatenate([np.fromfile(folder / f, np.complex64) for f in m["parts"]])
    assert len(x) == m["samples"], f"{len(x)} samples, meta says {m['samples']}: a part is missing"
    assert not check or hashlib.sha256(x.tobytes()).hexdigest() == m["sha256_all"], "data differ from the recording (SHA-256)"
    return x, m


if __name__ == "__main__":
    import matplotlib

    matplotlib.use("Agg")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "phase_detector_calibration"))
    import wiring

    folder = Path((sys.argv[1:] or [Path(__file__).resolve().parent / "furuno_raw_iq_one_rotation_9nov_15m"])[0])
    x, m = load(folder)
    fs, c = m["fs"], m["main_beam_sample"]
    dbm = lambda v: 10 * np.log10(np.abs(v) ** 2 + 1e-30)
    stages = ["Furuno 1722C/NT\nlong pulse, 24 nm\n%g m away" % m["d_radar_m"]] + [f"{n}\n{g:+g} dB" if g else n for n, g, _ in m["chain"]]
    fig, ax = wiring.figure(3, [stages], size=(15, 12), strip=0.32,
                            titles=[f"Wiring: {m['source']['recording']} (9 Nov), racon on {m['d_racon_m']:g} m away with no reply at this spot; antenna port = SM200B {-m['chain_gain_db']:+.1f} dB"])
    B = int(fs / 1e3)
    t = np.arange(len(x) // B) * 1e-3
    ax[0].plot(t, dbm(np.abs(x[:len(t) * B]).reshape(-1, B).max(1)), lw=0.6, color="#1f78b4")
    ax[0].set(xlim=(0, m["seconds"]), xlabel="time in the turn (s)", ylabel="dBm at the SM200B\n(highest sample per 1 ms)",
              title=f"Whole turn: {m['rotation_s']:.4f} s ({m['rpm']:.2f} rpm), {m['samples']:,} samples at {fs / 1e6:g} MS/s, none lost; main beam at {m['main_beam_s']:.3f} s")
    w = slice(c - int(0.04 * fs), c + int(0.04 * fs))
    ax[1].plot((np.arange(w.start, w.stop) - c) / fs * 1e3, dbm(x[w]), ",", color="#1f78b4", rasterized=True)   # one pixel per sample: no path simplification hides a spike
    ax[1].set(xlim=(-40, 40), ylim=(-100, m["peak_dbm_at_sm200b"] + 3), xlabel="time from the strongest sample (ms)", ylabel="dBm at the SM200B\n(every sample)",
              title=f"Main-beam pass, every raw sample: one spike per pulse, 1.6-1.7 ms apart. {np.mean(x == 0) * 100:.2f} % of all samples are exactly 0 (noise rounded to zero), below this axis")
    s = slice(c - int(1e-6 * fs), c + int(2e-6 * fs))
    us = (np.arange(s.start, s.stop) - c) / fs * 1e6
    for v, lab, col in ((x[s].real, "I", "#1f78b4"), (x[s].imag, "Q", "#e66101"), (np.abs(x[s]), "|I + jQ|", "0.2")):
        ax[2].plot(us, v, ".-" if lab != "|I + jQ|" else "-", ms=3, lw=0.8, color=col, label=lab)
    ax[2].set(xlabel="time from the strongest sample (µs), one point every 20 ns", ylabel="I and Q as stored (√mW)\n|I + jQ|² = mW at the SM200B",
              title=f"Strongest pulse, raw I and Q: peak {m['peak_dbm_at_sm200b']:.1f} dBm at the SM200B; noise median {m['median_dbm_per_sample']:.1f} dBm per sample")
    ax[2].legend(fontsize=8)
    for a_ in ax:
        a_.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(folder / "furuno_one_rotation_power_mainbeam_pulse.png", dpi=90)
    print("saved", folder / "furuno_one_rotation_power_mainbeam_pulse.png")
