def tempo_matches(cadence_spm: float, bpm: float, tolerance: float = 0.025) -> bool:
    """Return whether a song fits a running cadence, allowing half and double tempo."""
    if cadence_spm <= 0 or bpm <= 0:
        raise ValueError("cadence and bpm must be positive")

    candidates = (bpm, bpm / 2, bpm * 2)
    return any(abs(c - cadence_spm) / cadence_spm <= tolerance for c in candidates)
