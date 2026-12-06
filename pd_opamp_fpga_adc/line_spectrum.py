"""Amplitude spectrum of records (Hann window), so a pure tone of amplitude A reads A whatever the record length, and the frequency of
the strongest line in a band."""
import numpy as np


def line_spectrum(R, fs):
    """(frequencies in Hz, amplitude of each line in the records' units, rms over the records R: records x samples)."""
    R = np.atleast_2d(np.asarray(R, float))
    win = np.hanning(R.shape[1])
    X = np.fft.rfft((R - R.mean(1, keepdims=True)) * win, axis=1)
    return np.fft.rfftfreq(R.shape[1], 1 / fs), np.sqrt(np.mean(np.abs(2 * X / win.sum()) ** 2, axis=0))


def peak_frequency(R, fs, lo, hi):
    """Frequency (Hz) of the strongest line between lo and hi Hz in the records R, refined by a parabola through the log power."""
    f, s = line_spectrum(R, fs)
    j = np.flatnonzero((f > lo) & (f < hi))[np.argmax(s[(f > lo) & (f < hi)])]
    a, b, c = 2 * np.log(s[j - 1:j + 2])
    return f[j] + 0.5 * (a - c) / (a - 2 * b + c) * (f[1] - f[0])
