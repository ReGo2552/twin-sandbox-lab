"""Exact fuzzy template matcher for log deduplication.

Optimized with a bit-parallel Myers/Hyyroed Levenshtein algorithm:
the distance between a query and a corpus string is computed in O(len)
word operations instead of O(m*n) DP cells. All queries are processed
simultaneously by packing their bit-vector states into one big integer
(one field per query, guard bits between fields contain carries).
"""


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    nq = len(queries)
    m = max(len(q) for q in queries)

    W = m + 4  # field width per query: m data bits + guard bits for carry/shift
    FULL = (1 << m) - 1
    HIGH = 1 << (m - 1)

    # Packed masks: for every alphabet character c, field r of peq[c] holds
    # the bit-mask of positions i where queries[r][i] == c.
    peq: dict[str, int] = {}
    for r, q in enumerate(queries):
        base = r * W
        for i, c in enumerate(q):
            peq[c] = peq.get(c, 0) | (1 << (base + i))

    # Packed constant states (identical in every field).
    VP0 = 0
    ONE = 0
    HIGHMASK = 0
    for r in range(nq):
        base = r * W
        VP0 |= FULL << base
        ONE |= 1 << base
        HIGHMASK |= HIGH << base

    dists: list[list[int]] = []
    append = dists.append
    peq_get = peq.get

    for cand in corpus:
        VP = VP0
        VN = 0
        for c in cand:
            Eq = peq_get(c, 0)
            X = Eq | VN
            D0 = ((((X & VP) + VP) ^ VP) | X) & VP0
            HP = (VN | ~(D0 | VP)) & VP0
            HN = D0 & VP
            HpS = ((HP << 1) | ONE) & VP0
            VP = ((~D0 & ~HpS) | (HN << 1)) & VP0
            VN = D0 & HpS
        # Extract per-query distance deltas from the high bits of HP/HN.
        hp = HP & HIGHMASK
        hn = HN & HIGHMASK
        row = [0] * nq
        for r in range(nq):
            b = r * W + m - 1
            row[r] = m + ((hp >> b) & 1) - ((hn >> b) & 1)
        append(row)

    # Per query: minimal distance with smallest corpus index on ties.
    results: list[tuple[int, int]] = []
    for col in zip(*dists):
        best = min(col)
        results.append((col.index(best), best))
    return results
