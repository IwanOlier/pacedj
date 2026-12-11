from pacedj.models import PlaylistPart, Segment, Song
from pacedj.tempo import tempo_matches

MAX_EXTRA_SEC = 60


def greedy_fit(durations: list[int], target: int) -> list[int]:
    """Take the longest songs first, as long as they fit."""
    chosen = []
    total = 0
    for index in sorted(range(len(durations)), key=lambda i: -durations[i]):
        if total + durations[index] <= target:
            chosen.append(index)
            total += durations[index]
    return chosen


def best_fit(durations: list[int], target: int) -> list[int]:
    """Return the songs whose total length is closest to the target."""
    best: dict[int, list[int]] = {0: []}
    for index, duration in enumerate(durations):
        for total, chosen in list(best.items()):
            new_total = total + duration
            if new_total > target + MAX_EXTRA_SEC:
                continue
            if new_total not in best or len(chosen) + 1 < len(best[new_total]):
                best[new_total] = [*chosen, index]
    closest = min(best, key=lambda total: abs(total - target))
    return best[closest]


def plan_playlist(segments: list[Segment], songs: list[Song]) -> list[PlaylistPart]:
    """Fill each segment with matching songs, without playing a song twice."""
    used: set[int] = set()
    parts = []
    for segment in segments:
        candidates = [
            song
            for song in songs
            if song.id not in used
            and tempo_matches(segment.target_cadence_spm, song.bpm)
        ]
        indexes = best_fit(
            [song.duration_sec for song in candidates], segment.duration_sec
        )
        chosen = [candidates[index] for index in indexes]
        used.update(song.id for song in chosen)
        parts.append(
            PlaylistPart(
                segment=segment,
                songs=chosen,
                total_sec=sum(song.duration_sec for song in chosen),
            )
        )
    return parts
