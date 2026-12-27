"""Exact fuzzy template matcher for log deduplication.

Optimized: bit-parallel Myers/Hyyro Levenshtein, vectorized over the whole
corpus. All candidates are packed into independent W-bit fields of a single
Python big integer, so one query of length m costs m vector steps (~14 bigint
ops each) instead of m*m per candidate.
"""

_W = 24  # field width per candidate (> m + 1, keeps carries inside fields)


def levenshtein(a: str, b: str) -> int:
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
    results: list[tuple[int, int]] = []

    # Fast path: all strings share one length m; pack the Myers DP state of
    # every candidate into a single bigint (W bits per candidate field).
    m = len(corpus[0]) if corpus else 0
    if n and m and all(len(s) == m for s in corpus) and all(len(q) == m for q in queries):
        w = _W
        fm = (1 << m) - 1                                # per-field mask of m low bits
        full = sum(fm << (i * w) for i in range(n))     # packed all-ones fields
        high = sum(1 << (i * w + m - 1) for i in range(n))  # per-field top bit
        ones = sum(1 << (i * w) for i in range(n))      # 1 in bit 0 of every field
        shifts = [i * w for i in range(n)]

        # Pattern bitmasks: pm[c] has bit (idx*w + k) set iff corpus[idx][k] == c.
        pm: dict[str, int] = {}
        for idx, s in enumerate(corpus):
            base = idx * w
            for k, ch in enumerate(s):
                pm[ch] = pm.get(ch, 0) | (1 << (base + k))

        for q in queries:
            vp = full
            vn = 0
            score = sum(m << (i * w) for i in range(n))
            get = pm.get
            for ch in q:
                eq = get(ch, 0)
                x = eq | vn
                d0 = ((vp + (x & vp)) ^ vp) | x
                hn = vp & d0
                hp = vn | (full & ~(vp | d0))
                x2 = (hp << 1) | ones
                vn = x2 & d0 & full
                vp = ((hn << 1) | (full & ~(x2 | d0))) & full
                score += ((hp & high) >> (m - 1)) - (((hn & high) >> (m - 1)) << 1)

            best_idx = 0
            best_dist = score & fm
            for idx in range(1, n):
                d = (score >> shifts[idx]) & fm
                if d < best_dist:
                    best_dist = d
                    best_idx = idx
            results.append((best_idx, best_dist))
        return results

    # Fallback: plain DP (mixed lengths / empty inputs).
    for q in queries:
        best_idx = 0
        best_dist = 10**9
        for idx, candidate in enumerate(corpus):
            dist = levenshtein(q, candidate)
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        results.append((best_idx, best_dist))
    return results