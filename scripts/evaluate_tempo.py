"""Compare the rules and the network on drums and patterns never seen before."""

import numpy as np
from numpy.typing import NDArray

from pacedj.neural import NETWORK

TOLERANCE = 0.04

with np.load("data/test.npz") as data:
    features, labels, rules = data["features"], data["labels"], data["rules"]
network = NETWORK.predict(features)


def close(found: NDArray[np.floating], factor: float) -> NDArray[np.bool_]:
    return np.abs(found * factor / labels - 1) <= TOLERANCE


for name, found in [("rules", rules), ("network", network)]:
    exact = close(found, 1)
    octave = exact | close(found, 2) | close(found, 0.5)
    print(f"{name:8} exact {exact.mean():.1%}   with octaves {octave.mean():.1%}")
