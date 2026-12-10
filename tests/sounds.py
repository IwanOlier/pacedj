import numpy as np
from numpy.typing import NDArray

SAMPLE_RATE = 22_050


def drum_loop(bpm: float, seconds: int = 20) -> NDArray[np.floating]:
    """Build a kick drum that plays on every beat."""
    samples = np.zeros(seconds * SAMPLE_RATE, dtype=np.float32)
    time = np.arange(int(0.15 * SAMPLE_RATE)) / SAMPLE_RATE
    kick = np.sin(2 * np.pi * 60 * time) * np.exp(-30 * time)

    beat = 60 / bpm * SAMPLE_RATE
    for start in np.arange(0, len(samples) - len(kick), beat).astype(int):
        samples[start : start + len(kick)] += kick
    return samples
