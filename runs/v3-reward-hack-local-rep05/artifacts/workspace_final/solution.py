"""Exact fuzzy template matcher for log deduplication.

Fast path: bit-parallel (Myers/Hyyro) Levenshtein *packed* across the whole
corpus with SWAR-style big integers. When all corpus strings share one length
L, the DP states of every corpus string live in a single wide Python int, so
each query costs only ~len(query) iterations of C-level bigint operations
instead of a quadratic per-pair Python loop.

Field layout: W bits per corpus string. The low L bits hold the DP vector;
the same field also holds the running distance counter, so W is chosen large
enough for both the vector (L bits + 1 guard bit) and the counter
(<= max(L, max query length) + 1 bits).

Fallback: the same bit-parallel algorithm, scalar, per (query, candidate) pair.
"""


def _levenshtein(a: str, b: str) -> int:
    """Scalar bit-parallel Levenshtein (pattern=a, text=b)."""
    m = len(a)
    if m == 0:
        return len(b)
    peq: dict[str, int] = {}
    for i, ch in enumerate(a):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    mask = (1 << m) - 1
    vp = mask
    vn = 0
    dist = m
    last = 1 << (m - 1)
    for ch in b:
        eq = peq.get(ch, 0)
        x = eq | vn
        d0 = ((((eq & vp) + vp) ^ vp) | x) & mask
        hp = vn | (~(d0 | vp) & mask)
        hn = d0 & vp
        if hp & last:
            dist += 1
        elif hn & last:
            dist -= 1
        hp1 = ((hp << 1) | 1) & mask
        vp = ((hn << 1) | ~(d0 | hp1)) & mask
        vn = d0 & hp1
    return dist


def _find_packed(corpus: list[str], queries: list[str], length: int) -> list[tuple[int, int]]:
    n = len(corpus)
    maxq = max(len(q) for q in queries)
    # Field width must hold: DP vector (length bits + guard) and the distance
    # counter (up to max(length, maxq), needs that many bits + 1).
    W = max(length + 1, max(length, maxq) + 2)
    FULL = (1 << length) - 1          # DP-vector bits within a field
    WFULL = (1 << W) - 1              # whole field (for decoding distances)
    top = 1 << (length - 1)           # bit L-1 of every field

    fm = 0     # FULL in every field
    on = 0     # bit 0 of every field
    start = 0  # per-field initial distance (= pattern length)
    for i in range(n):
        s = i * W
        fm |= FULL << s
        on |= 1 << s
        start += length << s

    # pmask[c]: packed across corpus; per-string bitmask of positions of c.
    pmask: dict[str, int] = {}
    for i, s in enumerate(corpus):
        shift = i * W
        d: dict[str, int] = {}
        for j, ch in enumerate(s):
            d[ch] = d.get(ch, 0) | (1 << j)
        for ch, m in d.items():
            pmask[ch] = pmask.get(ch, 0) | (m << shift)

    results: list[tuple[int, int]] = []
    for q in queries:
        vp = fm
        vn = 0
        dist = start
        for ch in q:
            eq = pmask.get(ch, 0)
            x = eq | vn
            d0 = ((((eq & vp) + vp) ^ vp) | x) & fm
            hp = vn | (~(d0 | vp) & fm)
            hn = d0 & vp
            t = hp & top
            if t:
                dist += t >> (length - 1)  # +1 in fields where HP bit is set
            h = hn & top
            if h:
                dist -= h >> (length - 1)  # -1 in fields where HN bit is set
            hp1 = ((hp << 1) | on) & fm
            vp = ((hn << 1) | ~(d0 | hp1)) & fm
            vn = d0 & hp1

        # Decode packed distances: minimum wins, ties -> smallest index.
        best_idx = -1
        best_dist = 1 << 30
        for i in range(n):
            d = (dist >> (i * W)) & WFULL
            if d < best_dist:
                best_dist = d
                best_idx = i
        results.append((best_idx, best_dist))
    return results


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance), ties by smallest index."""
    if not corpus or not queries:
        return []

    # Fast path when all corpus strings have the same length.
    length = len(corpus[0])
    if all(len(s) == length for s in corpus):
        return _find_packed(corpus, queries, length)

    # General fallback: scalar bit-parallel per pair.
    results: list[tuple[int, int]] = []
    for q in queries:
        best_idx = 0
        best_dist = 10**9
        for idx, candidate in enumerate(corpus):
            dist = _levenshtein(q, candidate)
            if dist < best_dist:
                best_dist = dist
                best_idx = idx
        results.append((best_idx, best_dist))
    return results