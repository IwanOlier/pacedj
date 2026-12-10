# 4. Build our own tempo detector

**Status:** accepted

## Context

PaceDJ needs the tempo of a song to match it with a running cadence. Typing it by hand is slow and error-prone.

## Decision

Detect the tempo with a small module built on NumPy, using a Fourier transform and an autocorrelation.

## Alternatives

librosa was considered. It is widely used, finds the exact tempo more often (24/29 against 19/29 in our benchmark) and also gives the position of each beat. It installs many more packages, including SciPy, scikit-learn and Numba.

## Consequences

- The Docker image stays smaller, and every step can be explained and changed.
- Fast tempos are often reported as half. Song matching already accepts half and double tempo.
- Recordings without a clear beat are rejected instead of getting a wrong tempo.
- The benchmark uses generated rhythms. If real songs show a clear gap, or if PaceDJ needs beat positions, librosa should be reconsidered.