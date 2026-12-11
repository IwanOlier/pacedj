import numpy as np
import pytest
from sounds import SAMPLE_RATE, drum_loop

from pacedj.audio import AudioError
from pacedj.neural import estimate_bpm
from pacedj.tempo import tempo_matches


@pytest.mark.parametrize("bpm", range(70, 191, 10))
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
