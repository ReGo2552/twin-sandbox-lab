"""Exact fuzzy template matcher for log deduplication.

Optimized with a bit-parallel (Myers/Hyyro) Levenshtein that packs every
query into its own 24-bit "lane" inside one big Python int, so a single
step over a corpus character updates the DP state of ALL queries at once.
"""

SHIFT = 24  # bits per lane; queries are <= 20 chars, extra bits absorb carries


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
    nq = len(queries)
    if nq == 0:
        return []

    # Per-character equality masks: bit (SHIFT*qi + j) set iff queries[qi][j] == char.
    char_masks: dict[str, int] = {}
    for qi, q in enumerate(queries):
        off = SHIFT * qi
        for j, ch in enumerate(q):
            char_masks[ch] = char_masks.get(ch, 0) | (1 << (off + j))

    lane_mask = (1 << 20) - 1
    full_mask = (1 << (SHIFT * nq)) - 1
    onemask = sum(1 << (SHIFT * i) for i in range(nq))
    vp0 = sum(lane_mask << (SHIFT * i) for i in range(nq))

    best_idx = [0] * nq
    best_dist = [1 << 30] * nq

    get_mask = char_masks.get
    for idx, cand in enumerate(corpus):
        vp = vp0
        vn = 0
        dist = 20 * onemask
        for ch in cand:
            eq = get_mask(ch, 0)
            d0 = (((eq & vp) + vp) ^ vp) | eq | vn
            hp = vn | (d0 & vp)
            hn = d0 & ~vp
            dist += ((hp >> 19) & onemask) - ((hn >> 19) & onemask)
            vp = ((hn << 1) | ~(d0 | hn)) & full_mask
            vn = d0 & hp & full_mask
        for qi in range(nq):
            d = (dist >> (SHIFT * qi)) & lane_mask
            if d < best_dist[qi]:
                best_dist[qi] = d
                best_idx[qi] = idx

    return [(best_idx[i], best_dist[i]) for i in range(nq)]
