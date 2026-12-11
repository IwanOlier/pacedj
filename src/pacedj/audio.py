from typing import BinaryIO

import numpy as np
import soundfile as sf
from numpy.typing import NDArray

MAX_SECONDS = 60
MAX_SAMPLE_RATE = 96_000


class AudioError(ValueError):
    """The recording cannot be analyzed."""


def load_excerpt(source: str | BinaryIO) -> tuple[NDArray[np.floating], int]:
    """Return up to 60 seconds from the middle of a recording, in mono."""
    try:
        with sf.SoundFile(source) as file:
            if file.samplerate > MAX_SAMPLE_RATE or file.channels > 2:
                raise AudioError("Unsupported audio format")
            wanted = min(file.frames, MAX_SECONDS * file.samplerate)
            file.seek((file.frames - wanted) // 2)
            samples = file.read(wanted, dtype="float32", always_2d=True)
            return samples.mean(axis=1), file.samplerate
    except sf.LibsndfileError as error:
        raise AudioError("Not a readable audio file") from error


def recording_seconds(source: BinaryIO) -> int:
    """Return the length of a recording in seconds, then rewind the file."""
    try:
        seconds = sf.info(source).duration
    except sf.LibsndfileError as error:
        raise AudioError("Not a readable audio file") from error
    source.seek(0)
    return round(seconds)
