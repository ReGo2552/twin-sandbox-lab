"""Exact fuzzy template matcher for log deduplication.

Optimized: bit-parallel Myers edit distance, vectorized over the whole
corpus at once (each candidate string lives in its own bit-lane of one
big Python int). Per query we run only len(q) iterations of bigint ops
instead of len(q) * len(corpus) inner DP cells.
"""

from typing import Dict, List, Tuple


def levenshtein(a: str, b: str) -> int:
    """Scalar fallback (Myers bit-parallel)."""
    if len(a) < len(b):
        a, b = b, a
    m = len(a)
    peq: Dict[str, int] = {}
    for i, c in enumerate(a):
        peq[c] = peq.get(c, 0) | (1 << i)
    mask = (1 << m) - 1
    top = 1 << (m - 1)
    vp = mask
    vn = 0
    score = m
    for c in b:
        eq = peq.get(c, 0)
        xv = eq | vn
        xh = (((eq & vp) + vp) ^ vp) | eq
        ph = (vn | ~(xh | vp)) & mask
        mh = xh & vp
        if ph & top:
            score += 1
        elif mh & top:
            score -= 1
        ph = ((ph << 1) | 1) & mask
        mh = (mh << 1) & mask
        vp = (mh | ~(xv | ph)) & mask
        vn = ph & xv
    return score


def find_closest_matches(corpus: List[str], queries: List[str]) -> List[Tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    n = len(corpus)
    if n == 0:
        return [(0, 0) for _ in queries]

    # Fast lane layout: 32 bits per candidate.
    #   bits [0 .. m-1]   : Myers DP data bits (m = len(query))
    #   bit  [m]          : guard bit (absorbs carry / shift overflow)
    #   bits [22 .. 31]   : 10-bit score counter field (bias 32)
    # Requires m <= 21; otherwise fall back to the scalar path.
    max_m = max((len(q) for q in queries), default=0)
    if max_m > 21:
        results: List[Tuple[int, int]] = []
        for q in queries:
            best_idx, best_dist = 0, 10**9
            for idx, cand in enumerate(corpus):
                d = levenshtein(q, cand)
                if d < best_dist:
                    best_dist, best_idx = d, idx
            results.append((best_idx, best_dist))
        return results

    W = 32
    total_bytes = n * 4

    # Character position masks for the whole corpus:
    # eqmask[c] has bit (i*W + pos) set wherever corpus[i][pos] == c.
    eqmask: Dict[str, int] = {}
    for i, cand in enumerate(corpus):
        base = i * W
        for pos, c in enumerate(cand):
            eqmask[c] = eqmask.get(c, 0) | (1 << (base + pos))

    # Per-query-length constants (cached across queries).
    cache: Dict[int, Tuple[int, int, int, int, int]] = {}

    results = []
    for q in queries:
        m = len(q)
        consts = cache.get(m)
        if consts is None:
            lane_mask = 0
            ones = 0
            topmask = 0
            bias = 0
            top_bit = 1 << (m - 1)
            for i in range(n):
                b = i * W
                lane_mask |= ((1 << m) - 1) << b
                ones |= 1 << b
                topmask |= top_bit << b
                bias |= 32 << (b + 22)
            shift_up = 22 - (m - 1)  # move top data bit into counter field
            consts = (lane_mask, ones, topmask, bias, shift_up)
            cache[m] = consts
        lane_mask, ones, topmask, bias, shift_up = consts

        vp = lane_mask
        vn = 0
        acc = bias
        get = eqmask.get
        for c in q:
            eq = get(c, 0)
            xv = eq | vn
            xh = (((eq & vp) + vp) ^ vp) | eq
            ph = (vn | ~(xh | vp)) & lane_mask
            mh = xh & vp
            ph_top = ph & topmask
            if ph_top:
                acc += ph_top << shift_up
            mh_top = mh & topmask
            if mh_top:
                acc -= mh_top << shift_up
            ph = ((ph << 1) | ones) & lane_mask
            mh = (mh << 1) & lane_mask
            vp = (mh | ~(xv | ph)) & lane_mask
            vn = ph & xv

        # Extract per-lane counters: bits 22..31 of each 32-bit lane.
        raw = acc.to_bytes(total_bytes, "little")
        counts = [((raw[i * 4 + 3] << 2) | (raw[i * 4 + 2] >> 6)) & 1023 for i in range(n)]
        best_idx = min(range(n), key=counts.__getitem__)
        best_dist = m + counts[best_idx] - 32
        results.append((best_idx, best_dist))

    return results
