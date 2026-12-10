from io import BytesIO

import numpy as np
import pytest
import soundfile as sf
from fastapi.testclient import TestClient
from numpy.typing import NDArray
from sounds import SAMPLE_RATE, drum_loop

from pacedj import main


def encode(samples: NDArray[np.floating], audio_format: str = "WAV") -> bytes:
    buffer = BytesIO()
    sf.write(buffer, samples, SAMPLE_RATE, format=audio_format)
    return buffer.getvalue()


@pytest.mark.parametrize("audio_format", ["WAV", "FLAC", "MP3", "OGG"])
def test_tempo_of_an_uploaded_file(client: TestClient, audio_format: str) -> None:
    content = encode(drum_loop(128), audio_format)

    response = client.post("/tempo", files={"file": content})

    assert response.status_code == 200
    assert response.json()["bpm"] == pytest.approx(128, rel=0.01)


def test_text_file_is_rejected(client: TestClient) -> None:
    response = client.post("/tempo", files={"file": b"this is not music"})

    assert response.status_code == 422
    assert response.json()["detail"] == "Not a readable audio file"


def test_silence_is_rejected(client: TestClient) -> None:
    silence = np.zeros(10 * SAMPLE_RATE, dtype=np.float32)

    response = client.post("/tempo", files={"file": encode(silence)})

    assert response.status_code == 422
    assert response.json()["detail"] == "No clear beat found"


def test_large_file_is_rejected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main, "MAX_UPLOAD_BYTES", 10)

    response = client.post("/tempo", files={"file": b"x" * 11})

    assert response.status_code == 413
