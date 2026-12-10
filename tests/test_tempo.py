import pytest

from pacedj.tempo import tempo_matches


@pytest.mark.parametrize(
    ("cadence", "bpm", "expected"),
    [
        (170, 170, True),
        (170, 85, True),
        (170, 172, True),
        (170, 120, False),
        (160, 82, True),
        (164, 82, True),
        (184, 164, False),
    ],
)
def test_tempo_matches(cadence: float, bpm: float, expected: bool) -> None:
    assert tempo_matches(cadence, bpm) is expected


@pytest.mark.parametrize(("cadence", "bpm"), [(0, 170), (170, 0)])
def test_non_positive_values_are_rejected(cadence: float, bpm: float) -> None:
    with pytest.raises(ValueError):
        tempo_matches(cadence, bpm)
