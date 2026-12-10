"""Measure the tempo of a song by tapping along. Run it while the song plays."""

import time
from itertools import pairwise
from statistics import median

TAPS = 17

print(f"Press Enter on each beat, {TAPS} times.")
times = []
for _ in range(TAPS):
    input()
    times.append(time.perf_counter())

gap = median(after - before for before, after in pairwise(times))
print(f"{60 / gap:.1f} BPM")
