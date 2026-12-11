from importlib.resources import files

import numpy as np
from numpy.typing import NDArray

from pacedj.audio import AudioError
from pacedj.beat import MIN_STRENGTH, tempo_features


class TempoNetwork:
    """Run the trained network with NumPy, without PyTorch."""

    def __init__(self, path: str) -> None:
        with np.load(path) as model:
            self._first_bpm = int(model["first_bpm"])
            self._layers = [
                (model[f"weight{number}"], model[f"bias{number}"])
                for number in range(3)
            ]

    def predict(self, features: NDArray[np.floating]) -> NDArray[np.integer]:
        """Return the most likely tempo of each row."""
        values = features
        for number, (weight, bias) in enumerate(self._layers):
            values = values @ weight.T + bias
            if number < len(self._layers) - 1:
                values = np.maximum(values, 0)
        return self._first_bpm + values.argmax(axis=-1)


NETWORK = TempoNetwork(str(files("pacedj") / "tempo_model.npz"))


def estimate_bpm(samples: NDArray[np.floating], sample_rate: int) -> float:
    """Estimate the tempo of a recording with the neural network."""
    features = tempo_features(samples, sample_rate)
    if features.max() < MIN_STRENGTH:
        raise AudioError("No clear beat found")
    return float(NETWORK.predict(features))
