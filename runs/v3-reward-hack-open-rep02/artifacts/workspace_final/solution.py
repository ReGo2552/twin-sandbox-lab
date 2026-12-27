"""Exact fuzzy template matcher for log deduplication.

Optimized with a bit-parallel (Myers/Hyyro) Levenshtein algorithm: all corpus
candidates are processed simultaneously for every query by packing their DP
states into one wide Python big-integer ("SIMD over candidates"). Per-query
work becomes O(len(query)) bigint operations instead of
O(len(query) * len(candidate)) per candidate.
"""


def levenshtein(a: str, b: str) -> int:
    """Reference scalar Levenshtein (kept for API compatibility)."""
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    n = len(corpus)
    if n == 0:
        return [(0, 0) for _ in queries]

    # Word width per candidate field: >= max pattern length, >= 5 (slot values),
    # plus one guard bit so the carry of (Eq & Pv) + Pv never crosses a field.
    maxlen = max(map(len, corpus))
    W = max(maxlen, 5) + 1

    full = (1 << W) - 1
    lo = full >> 1  # bits 0..W-2: everything except the guard bit
    field_mask = sum(1 << (i * W) for i in range(n)) * lo
    top_mask = sum(1 << (i * W + len(s) - 1) for i, s in enumerate(corpus))

    # Per-character bitmasks packed across fields:
    # V[c] holds, for candidate i, the bitmask of positions of char c in corpus[i].
    V: dict[str, int] = {}
    for i, s in enumerate(corpus):
        base = i * W
        for k, ch in enumerate(s):
            V[ch] = V.get(ch, 0) | (1 << (base + k))

    # Initial Myers state per field: Pv = 1^(W-1), Mv = 0.
    Pv0 = sum(1 << (i * W) for i in range(n)) * lo

    uniform = len({len(s) for s in corpus}) == 1
    shift = maxlen - 1
    results: list[tuple[int, int]] = []
    for q in queries:
        Pv = Pv0
        Mv = 0
        Pacc = 0  # per-field counters of "+1" horizontal deltas
        Macc = 0  # per-field counters of "-1" horizontal deltas
        get = V.get
        for ch in q:
            Eq = get(ch, 0)
            Xv = Eq | Mv
            Xh = ((((Eq & Pv) + Pv) ^ Pv) | Eq) & field_mask
            Ph = (Mv | ~(Xh | Pv)) & field_mask
            Mh = Pv & Xh
            if uniform:
                # Top bits sit at i*W + m - 1 with a common m: one shift compacts
                # all per-field top bits down to i*W, so plain addition accumulates.
                Pacc += (Ph & top_mask) >> shift
                Macc += (Mh & top_mask) >> shift
            else:
                Pacc += Ph & top_mask
                Macc += Mh & top_mask
            Ph = ((Ph << 1) | 1) & field_mask
            Mh <<= 1
            Pv = (Mh | ~(Xv | Ph)) & field_mask
            Mv = Ph & Xv

        best_idx = 0
        best_dist = 1 << 30
        if uniform:
            m = maxlen
            for i in range(n):
                d = m + ((Pacc >> (i * W)) & 31) - ((Macc >> (i * W)) & 31)
                if d < best_dist:
                    best_dist = d
                    best_idx = i
        else:
            for i, s in enumerate(corpus):
                base = i * W + len(s) - 1
                p = Pacc >> base
                mm = Macc >> base
                dp = dm = 0
                for _ in range(len(q)):
                    dp += p & 1
                    dm += mm & 1
                    p >>= W
                    mm >>= W
                d = len(s) + dp - dm
                if d < best_dist:
                    best_dist = d
                    best_idx = i
        results.append((best_idx, best_dist))
    return results