import numpy as np
import pytest
from sounds import SAMPLE_RATE, drum_loop

from pacedj.audio import AudioError
from pacedj.beat import estimate_bpm
from pacedj.tempo import tempo_matches


@pytest.mark.parametrize("bpm", [70, 88, 120, 128.5, 145])
def test_finds_the_tempo(bpm: float) -> None:
    estimate = estimate_bpm(drum_loop(bpm), SAMPLE_RATE)

    assert estimate == pytest.approx(bpm, rel=0.01)


@pytest.mark.parametrize("bpm", range(60, 211, 10))
def test_estimate_is_good_enough_to_run(bpm: int) -> None:
    estimate = estimate_bpm(drum_loop(bpm), SAMPLE_RATE)

    assert tempo_matches(bpm, estimate)


def test_silence_has_no_beat() -> None:
    silence = np.zeros(10 * SAMPLE_RATE, dtype=np.float32)

    with pytest.raises(AudioError, match="No clear beat"):
        estimate_bpm(silence, SAMPLE_RATE)


def test_noise_has_no_beat() -> None:
    noise = np.random.default_rng(seed=0).standard_normal(10 * SAMPLE_RATE)

    with pytest.raises(AudioError, match="No clear beat"):
        estimate_bpm(noise, SAMPLE_RATE)


def test_short_recording_is_rejected() -> None:
    with pytest.raises(AudioError, match="too short"):
        estimate_bpm(drum_loop(120, seconds=3), SAMPLE_RATE)
