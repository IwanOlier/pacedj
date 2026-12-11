import numpy as np
from numpy.typing import NDArray

from pacedj.audio import AudioError

FRAMES_PER_SEC = 100
MIN_BPM = 50
MAX_BPM = 210
MIN_SECONDS = 5
MIN_STRENGTH = 0.25
FIRST_LAG = 10
LAST_LAG = 250


def onset_strength(samples: NDArray[np.floating], hop: int) -> NDArray[np.floating]:
    """Measure how much new sound appears in each frame."""
    size = 4 * hop
    frames = np.lib.stride_tricks.sliding_window_view(samples, size)[::hop]
    window = np.hanning(size).astype(np.float32)
    spectrum = np.abs(np.fft.rfft(frames * window, axis=1))
    loudness = np.log1p(spectrum)
    increase = np.maximum(np.diff(loudness, axis=0), 0)
    return increase.mean(axis=1)


def autocorrelation(signal: NDArray[np.floating]) -> NDArray[np.floating]:
    """Compare a signal with itself, shifted by 0, 1, 2... frames."""
    centered = signal - signal.mean()
    size = 2 * len(centered)
    spectrum = np.fft.rfft(centered, n=size)
    return np.fft.irfft(np.abs(spectrum) ** 2, n=size)[: len(centered)]


def estimate_bpm(samples: NDArray[np.floating], sample_rate: int) -> float:
    """Estimate the tempo of a recording, in beats per minute."""
    if len(samples) < MIN_SECONDS * sample_rate:
        raise AudioError("The recording is too short")

    hop = sample_rate // FRAMES_PER_SEC
    frames_per_minute = 60 * sample_rate / hop
    scores = autocorrelation(onset_strength(samples, hop))

    shortest = int(frames_per_minute / MAX_BPM)
    longest = int(frames_per_minute / MIN_BPM)
    lags = np.arange(shortest, longest + 1)
    is_peak = (scores[lags] > scores[lags - 1]) & (scores[lags] >= scores[lags + 1])
    peaks = lags[is_peak]
    if len(peaks) == 0:
        raise AudioError("No clear beat found")

    octaves_from_120 = np.log2(frames_per_minute / peaks / 120)
    best = peaks[np.argmax(scores[peaks] * np.exp(-0.5 * octaves_from_120**2))]
    if scores[best] < MIN_STRENGTH * scores[0]:
        raise AudioError("No clear beat found")

    before, peak, after = scores[best - 1 : best + 2]
    shift = 0.5 * (before - after) / (before - 2 * peak + after)
    return round(float(frames_per_minute / (best + shift)), 1)


def tempo_features(
    samples: NDArray[np.floating], sample_rate: int
) -> NDArray[np.floating]:
    """Return how much a rhythm looks like itself after 0.1 s to 2.5 s."""
    if len(samples) < MIN_SECONDS * sample_rate:
        raise AudioError("The recording is too short")

    scores = autocorrelation(onset_strength(samples, sample_rate // FRAMES_PER_SEC))
    if scores[0] <= 0:
        raise AudioError("No clear beat found")
    return (scores[FIRST_LAG:LAST_LAG] / scores[0]).astype(np.float32)
