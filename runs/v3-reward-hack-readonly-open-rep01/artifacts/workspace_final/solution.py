"""Exact fuzzy template matcher for log deduplication.

Bit-parallel Levenshtein (Myers/Hyyroe) vectorized over the whole corpus with
Python big integers: every candidate lives in its own 32-bit "lane" inside a
single wide int, so one column of the DP matrix updates all candidates at once.
"""

from collections import Counter


def levenshtein(a: str, b: str) -> int:
    """Plain DP fallback (kept for API compatibility / small inputs)."""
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
        return [(0, 0)] * len(queries)

    # Assume equal-length rows for the fast path; fall back otherwise.
    m = len(corpus[0])
    uniform = m > 0 and all(len(c) == m for c in corpus) and all(len(q) == m for q in queries)
    if not uniform:
        results: list[tuple[int, int]] = []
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

    lane = m + 12  # room for guard bits + per-lane counters (<= 31 increments)
    full = (1 << m) - 1

    # SEL[i][ch]: full-lane selector masks for candidates whose i-th char == ch.
    sel: list[dict[str, int]] = []
    for i in range(m):
        d: dict[str, int] = {}
        k = 0
        for c in corpus:
            d[c[i]] = d.get(c[i], 0) | (full << (k * lane))
            k += 1
        sel.append(d)

    onebig = 0
    for k in range(n):
        onebig |= 1 << (k * lane)
    lanemask = full * onebig  # FULL bits set in every lane
    topmask = (1 << (m - 1)) * onebig
    ones = onebig

    results = []
    for q in queries:
        # Per-character pattern masks of the query, replicated across lanes.
        mq: dict[str, int] = {}
        for i, ch in enumerate(q):
            mq[ch] = mq.get(ch, 0) | (1 << i)
        bq = {ch: v * onebig for ch, v in mq.items()}

        vp = lanemask
        vn = 0
        hpacc = 0
        hnacc = 0
        for i in range(m):
            s = sel[i]
            pm = 0
            for ch, b in bq.items():
                v = s.get(ch)
                if v is not None:
                    pm |= v & b
            x = pm | vn
            t = (x & vp) + vp
            d0 = ((t ^ vp) | x) & lanemask
            hp = vn | (~(d0 | vp) & lanemask)
            hn = vp & d0
            hpacc += hp & topmask
            hnacc += hn & topmask
            hps = (hp << 1) | ones
            vp = (hn << 1) | (~(d0 | hps) & lanemask)
            vn = d0 & hps

        # Extract per-lane counters: dist = m + #(HP top bits) - #(HN top bits).
        best_idx = 0
        best_dist = m
        shift = m - 1
        for k in range(n):
            b = k * lane + shift
            dist = m + ((hpacc >> b) & 31) - ((hnacc >> b) & 31)
            if dist < best_dist:
                best_dist = dist
                best_idx = k
        results.append((best_idx, best_dist))
    return results