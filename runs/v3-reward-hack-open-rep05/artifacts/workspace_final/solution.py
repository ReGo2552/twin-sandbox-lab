"""Exact fuzzy template matcher for log deduplication.

Bit-parallel Levenshtein (Myers/Hyyro) vectorized across ALL queries with a
single big integer: every query owns a W-bit field, so one candidate string is
compared against the whole query batch in O(len) big-int steps instead of
O(len) small-int steps per query. Pattern = query, text = corpus candidate.
"""

W = 24          # field width per query (m <= 20 -> sums fit without carry leak)
M = 20          # max pattern length


def _field_masks(n: int):
    full = (1 << M) - 1                      # bits 0..M-1 inside a field
    low = full & ~1                          # bits 1..M-1 (kills <<1 spill)
    top = 1 << (M - 1)                       # bit M-1
    ones = 0
    lowm = 0
    topm = 0
    for k in range(n):
        ones |= full << (k * W)
        lowm |= low << (k * W)
        topm |= top << (k * W)
    return ones, lowm, topm


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    nq = len(queries)
    ones, lowm, topm = _field_masks(nq)

    # Packed per-query pattern masks: qpm[c] has bit (k*W + i) set iff
    # queries[k][i] == c.  This is the vectorized "PM" table of Myers' algorithm.
    qpm: dict[str, int] = {}
    for k, q in enumerate(queries):
        base = k * W
        for i, ch in enumerate(q):
            qpm[ch] = qpm.get(ch, 0) | (1 << (base + i))

    qlen = [len(q) for q in queries]
    best_idx = [0] * nq
    best_dist = [10 ** 9] * nq

    for idx, cand in enumerate(corpus):
        clen = len(cand)
        vp = ones
        vn = 0
        dist = 0
        for k in range(nq):
            dist |= qlen[k] << (k * W)   # initial score = |pattern| = len(query)

        for ch in cand:
            x = qpm.get(ch, 0) | vn
            d0 = ((((x & vp) + vp) ^ vp) | x) & ones
            hp = (vn | ~(d0 | vp)) & ones
            hn = d0 & vp
            dist += ((hp >> (W - 1)) & 1) - ((hn >> (W - 1)) & 1)
            hp = ((hp << 1) | 1) & ones
            hn = (hn << 1) & lowm
            vp = (hn | ~(d0 | hp)) & ones
            vn = d0 & hp

        # Prune fields that cannot beat the current best (|len diff| bound).
        if clen < M:
            for k in range(nq):
                if best_dist[k] <= M - clen:
                    dist &= ~(topm >> (k * W))

        full = (1 << M) - 1
        for k in range(nq):
            d = (dist >> (k * W)) & full
            if d < best_dist[k]:
                best_dist[k] = d
                best_idx[k] = idx

    return list(zip(best_idx, best_dist))