# 5. Use a neural network to find the tempo

**Status:** accepted

## Context

The rule-based detector from decision 4 often reports half or double the tempo. On 1,000 generated rhythms with drums and patterns it never saw, it finds the exact tempo 49.5% of the time.

## Decision

Pick the tempo with a small neural network. It receives the autocorrelation computed by the rule-based detector and returns one score for each tempo from 60 to 200 BPM. It is trained with PyTorch, and its weights are saved in a 260 KB file that runs with NumPy.

## Alternatives

- Keep the rules: simpler, but wrong twice as often.
- Run PyTorch in the API: same results, but a much larger Docker image.
- Use librosa: 24/29 on generated metronomes, against 27/29 for the network.

## Consequences

- The exact tempo is found about 85% of the time on the test set, across four training runs.
- PyTorch is only needed to train again, in the `train` dependency group.
- The training data is generated: no vocals, no melodies, no tempo changes, and only four beats per bar. Real songs will score lower.
- A network always returns an answer, so recordings without a clear beat are still rejected before it runs.
- If real labelled songs show poor results, the network should be trained on real music.