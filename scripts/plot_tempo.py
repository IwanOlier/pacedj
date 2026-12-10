"""Draw how PaceDJ finds a tempo: python scripts/plot_tempo.py song.mp3"""

import sys

import matplotlib.pyplot as plt
import numpy as np

from pacedj.audio import load_excerpt
from pacedj.beat import autocorrelation, estimate_bpm, onset_strength

samples, sample_rate = load_excerpt(sys.argv[1])
bpm = estimate_bpm(samples, sample_rate)
hop = sample_rate // 100
onsets = onset_strength(samples, hop)
scores = autocorrelation(onsets)
lags = np.arange(len(scores)) * hop / sample_rate

figure, (top, bottom) = plt.subplots(2, 1, figsize=(10, 6))
top.plot(lags[:500], onsets[:500])
top.set(title="New sound in each frame", xlabel="Time (s)")
bottom.plot(lags[20:200], scores[20:200] / scores[0])
bottom.axvline(60 / bpm, color="tab:red", linestyle="--", label=f"{bpm} BPM")
bottom.set(title="Similarity with a shifted copy", xlabel="Shift (s)")
bottom.legend()
figure.tight_layout()
figure.savefig("audio/tempo.png")
print(f"{bpm} BPM, saved to audio/tempo.png")
