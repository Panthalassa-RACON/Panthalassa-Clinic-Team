"""Cut one full turn of the Furuno antenna, every raw sample unchanged, out of a continuous SM200B I/Q recording, as parts
under GitHub's 100 MB file limit. Rotation period = peak of the autocorrelation of the 1 ms peak-power envelope over the
recording's unbroken start; the turn is centred on the strongest main-beam pass that fits. Writes iq_partNN.c64 + meta.json.
Usage: python furuno_rotation_export.py RAW_FOLDER OUT_FOLDER [parts]"""
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

src, out, parts = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), int((sys.argv[3:] or [12])[0])
m = json.load(open(src / "meta.json"))
fs, log = m["fs"], np.array(m["block_log"], float)
clean = int(np.flatnonzero(log[:, 1] != 0)[0]) * m["block_samples"]                 # samples before the first sample loss
x = np.memmap(src / "iq.c64", np.complex64, "r")
B = int(fs / 1e3)
env = np.concatenate([(np.abs(x[i * B:(i + 1000) * B]) ** 2).reshape(-1, B).max(1) for i in range(0, clean // B - 999, 1000)])
e = env - env.mean()
ac = np.correlate(e, e, "full")[len(e) - 1:]
k = 2000 + ac[2000:3200].argmax()                                                     # search 2.0-3.2 s
P = (k + (ac[k - 1] - ac[k + 1]) / (2 * (ac[k - 1] - 2 * ac[k] + ac[k + 1]))) / 1e3  # parabolic peak, s
n, h = int(round(P * fs)), int(round(P * fs / 2))
fits = np.arange(len(env)) * B + B // 2
fits = (fits >= h) & (fits + h <= clean)
c = int(np.flatnonzero(fits)[env[fits].argmax()]) * B + B // 2                       # strongest pass with a whole turn around it
c = c - B // 2 + int(np.abs(x[c - B // 2:c + B // 2]).argmax())                       # to the sample
s0 = c - h
y = np.asarray(x[s0:s0 + n])
out.mkdir(parents=True, exist_ok=True)
edges = np.linspace(0, n, parts + 1).astype(int)
sha = []
for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
    y[a:b].tofile(out / f"iq_part{i:02d}.c64")
    sha.append(hashlib.sha256(y[a:b].tobytes()).hexdigest())
blk = s0 // m["block_samples"]
t0 = dt.datetime.fromtimestamp((log[blk, 0] + (s0 - blk * m["block_samples"]) / fs * 1e9) / 1e9, dt.timezone.utc)
p = np.abs(y) ** 2
json.dump(dict(
    what="One full turn of the Furuno 1722C/NT antenna, every raw sample unchanged, radar only",
    format=m["format"], dtype="complex64 (little-endian float32 I, float32 Q)", fs=fs, center_hz=m["center"], bandwidth_hz=m["bandwidth"],
    ref_dbm=m["ref_dbm"], samples=n, seconds=n / fs, parts=[f"iq_part{i:02d}.c64" for i in range(parts)], part_samples=np.diff(edges).tolist(),
    sha256_parts=sha, sha256_all=hashlib.sha256(y.tobytes()).hexdigest(),
    rotation_s=P, rpm=60 / P, main_beam_sample=int(c - s0), main_beam_s=(c - s0) / fs,
    peak_dbm_at_sm200b=float(10 * np.log10(p.max())), median_dbm_per_sample=float(10 * np.log10(np.median(p))),
    start_utc=t0.isoformat(), source=dict(recording=src.name, file=str(src / "iq.c64"), first_sample=int(s0), samples_lost_in_turn=0,
                                          unbroken_from_start_s=clean / fs, wall_start_local=m["wall_start"]),
    chain=m["chain"], chain_gain_db=m["chain_gain_db"], d_radar_m=m["d_radar_m"], d_racon_m=m["d_racon_m"]), open(out / "meta.json", "w"), indent=1)
print(f"rotation {P:.5f} s, turn = samples {s0}..{s0 + n} of {src.name} ({s0 / fs:.4f}-{(s0 + n) / fs:.4f} s), main beam at {(c - s0) / fs:.4f} s, {parts} parts")
