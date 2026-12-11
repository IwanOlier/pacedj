"""Compare PaceDJ with librosa on generated rhythms and on real songs."""

import time
from collections.abc import Callable
from pathlib import Path
from statistics import median

import librosa
import numpy as np
from numpy.typing import NDArray

from pacedj.audio import AudioError, load_excerpt
from pacedj.beat import estimate_bpm
from pacedj.neural import estimate_bpm as network_bpm
from pacedj.tempo import tempo_matches

SAMPLE_RATE = 22_050
SECONDS = 30
TOLERANCE = 0.04

Detector = Callable[[NDArray[np.floating], int], float]


def librosa_bpm(samples: NDArray[np.floating], sample_rate: int) -> float:
    tempo, _ = librosa.beat.beat_track(y=samples, sr=sample_rate)
    return float(np.atleast_1d(tempo)[0])


def noisy_clicks(bpm: int) -> NDArray[np.floating]:
    """Build a metronome with background noise, so the true tempo is known."""
    beats = np.arange(0, SECONDS, 60 / bpm)
    clicks = librosa.clicks(times=beats, sr=SAMPLE_RATE, length=SECONDS * SAMPLE_RATE)
    noise = np.random.default_rng(seed=bpm).normal(0, 0.02, len(clicks))
    return clicks + noise


def score(name: str, detector: Detector) -> None:
    tempos = range(60, 201, 5)
    exact = octave = 0
    durations = []
    for bpm in tempos:
        samples = noisy_clicks(bpm)
        start = time.perf_counter()
        found = detector(samples, SAMPLE_RATE)
        durations.append(time.perf_counter() - start)
        exact += abs(found - bpm) / bpm <= TOLERANCE
        octave += tempo_matches(bpm, found, TOLERANCE)

    total = len(tempos)
    print(
        f"{name:8} exact {exact}/{total}   with octaves {octave}/{total}   "
        f"{median(durations) * 1000:.0f} ms per recording"
    )


def compare_songs() -> None:
    for path in sorted(Path("audio").glob("*.ogg")):
        samples, sample_rate = load_excerpt(str(path))
        reference = librosa_bpm(samples, sample_rate)
        try:
            found = network_bpm(samples, sample_rate)
        except AudioError as error:
            print(f"{path.stem:10} PaceDJ: {error}   librosa {reference:.1f}")
            continue
        agree = "agree" if tempo_matches(reference, found, TOLERANCE) else "DISAGREE"
        print(
            f"{path.stem:10} PaceDJ {found:5.1f}   librosa {reference:5.1f}   {agree}"
        )


print("Generated rhythms, true tempo known")
score("rules", estimate_bpm)
score("network", network_bpm)
score("librosa", librosa_bpm)

print("\nReal songs, librosa as reference")
compare_songs()
