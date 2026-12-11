"""Build labelled rhythms from real drum sounds and save them in data/."""

from pathlib import Path

import numpy as np
import soundfile as sf
from numpy.typing import NDArray

from pacedj.audio import AudioError
from pacedj.beat import estimate_bpm, tempo_features

SAMPLE_RATE = 44_100
SECONDS = 10
SOUND_FILES = {"kick": "bd_*", "snare": "*snare*", "hat": "hat_*"}
VOLUMES = {"kick": 1.0, "snare": 0.8, "hat": 0.4}

# One bar of 4 beats is cut into 16 steps. An "x" plays the drum.
PATTERNS = {
    "seen": {
        "kick": [
            "x...x...x...x...",
            "x.......x.......",
            "x.....x.x.......",
            "x..x..x.x.......",
        ],
        "snare": ["....x.......x...", "....x.......x..x"],
        "hat": [
            "x.x.x.x.x.x.x.x.",
            "xxxxxxxxxxxxxxxx",
            "..x...x...x...x.",
            "x...x...x...x...",
        ],
    },
    "unseen": {
        "kick": ["x..x......x.....", "x.x.....x.x.....", "x...x...x...x.x."],
        "snare": ["....x..x.x..x...", "....x.......x.x."],
        "hat": ["x.xxx.xxx.xxx.xx", "..x...x...x..xx."],
    },
}


def load_sounds(drum: str, group: str) -> list[NDArray[np.floating]]:
    """Load two thirds of the sounds for training, the others for the test."""
    sounds = []
    for number, path in enumerate(sorted(Path("data/drums").glob(SOUND_FILES[drum]))):
        if (number % 3 == 2) != (group == "unseen"):
            continue
        samples, rate = sf.read(path, always_2d=True)
        mono = samples.mean(axis=1)
        times = np.arange(0, min(0.5, len(mono) / rate), 1 / SAMPLE_RATE)
        sound = np.interp(times, np.arange(len(mono)) / rate, mono)
        sounds.append(sound / np.abs(sound).max())
    return sounds


SOUNDS = {
    group: {drum: load_sounds(drum, group) for drum in SOUND_FILES}
    for group in PATTERNS
}


def make_rhythm(
    rng: np.random.Generator, bpm: float, group: str
) -> NDArray[np.floating]:
    """Play random drums at a known tempo, with small human mistakes."""
    track = np.zeros(SECONDS * SAMPLE_RATE, dtype=np.float32)
    step = 60 / bpm / 4
    first = rng.uniform(0, 4 * step)

    for drum, volume in VOLUMES.items():
        if drum == "hat" and rng.random() < 0.2:
            continue
        sound = rng.choice(len(SOUNDS[group][drum]))
        sound = SOUNDS[group][drum][sound] * volume * rng.uniform(0.5, 1)
        pattern = rng.choice(PATTERNS[group][drum])
        for number in range(int(SECONDS / step) + 1):
            if pattern[number % 16] != "x" or rng.random() < 0.05:
                continue
            start = int((first + number * step + rng.normal(0, 0.005)) * SAMPLE_RATE)
            if 0 <= start < len(track):
                part = sound[: len(track) - start]
                track[start : start + len(part)] += part * rng.uniform(0.7, 1)

    return track + rng.normal(0, rng.uniform(0, 0.02), len(track))


def rule_bpm(samples: NDArray[np.floating]) -> float:
    try:
        return estimate_bpm(samples, SAMPLE_RATE)
    except AudioError:
        return 0


def make_dataset(name: str, size: int, group: str, seed: int) -> None:
    rng = np.random.default_rng(seed)
    features, labels, rules = [], [], []
    for number in range(size):
        bpm = rng.uniform(60, 200)
        samples = make_rhythm(rng, bpm, group)
        features.append(tempo_features(samples, SAMPLE_RATE))
        labels.append(bpm)
        rules.append(rule_bpm(samples) if name == "test" else 0)
        if (number + 1) % 1_000 == 0:
            print(f"{name}: {number + 1}/{size}")
    np.savez(f"data/{name}.npz", features=features, labels=labels, rules=rules)


make_dataset("train", 6_000, "seen", seed=0)
make_dataset("validation", 1_000, "seen", seed=1)
make_dataset("test", 1_000, "unseen", seed=2)
