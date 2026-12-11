# 6. Fill each segment with dynamic programming

**Status:** accepted

## Context

Each workout segment has a duration. PaceDJ must pick songs at the right tempo whose total length is as close as possible to that duration, without playing a song twice. This is a subset sum problem, which is NP-hard in general.

## Decision

Use dynamic programming over the reachable total lengths, in whole seconds. For each total, keep one set of songs, preferring the set with fewer songs. Accept up to 60 seconds over the target.

## Alternatives

- Try every combination: exact, but 2^n combinations, too slow beyond about 20 songs.
- Greedy, longest songs first: very fast, but it misses perfect fits. With 400, 300 and 300 seconds for a 600 second segment, it stops at 400.

## Consequences

- Each segment gets the best length in about n × T steps, under 0.1 s for 200 songs and one hour.
- Segments are filled in order, so the whole workout is not always optimal. Preferring fewer songs reduces this problem but does not remove it.
- Songs saved before durations existed have an estimated length of 210 seconds.