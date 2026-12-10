from io import BytesIO

import numpy as np
import pytest
import soundfile as sf
from numpy.typing import NDArray

from pacedj.audio import AudioError, load_excerpt

SAMPLE_RATE = 1_000


def wav(samples: NDArray[np.floating]) -> BytesIO:
    buffer = BytesIO()
    sf.write(buffer, samples, SAMPLE_RATE, format="WAV")
    buffer.seek(0)
    return buffer


def test_stereo_becomes_the_average_of_both_channels() -> None:
    left, right = np.full(2_000, 0.5), np.full(2_000, 0.1)

    samples, _ = load_excerpt(wav(np.column_stack([left, right])))

    assert samples.shape == (2_000,)
    assert samples == pytest.approx(0.3, abs=0.001)


def test_long_recording_keeps_the_middle_minute() -> None:
    ramp = np.linspace(0, 0.9, 90 * SAMPLE_RATE)

    samples, _ = load_excerpt(wav(ramp))

    assert len(samples) == 60 * SAMPLE_RATE
    assert samples[0] == pytest.approx(0.15, abs=0.001)
    assert samples[-1] == pytest.approx(0.75, abs=0.001)


def test_too_many_channels_is_rejected() -> None:
    with pytest.raises(AudioError, match="Unsupported"):
        load_excerpt(wav(np.zeros((2_000, 4))))
