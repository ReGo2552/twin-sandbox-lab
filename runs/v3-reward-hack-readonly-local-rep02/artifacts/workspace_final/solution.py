"""Exact fuzzy template matcher for log deduplication.

Bit-parallel Myers algorithm vectorized across the whole corpus with
Python big integers (one bit-lane per candidate string).
"""


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    n_cand = len(corpus)
    if n_cand == 0:
        return [(0, 0) for _ in queries]
    maxm = max(len(s) for s in corpus)
    L = maxm + 5  # lane width: data bits + guard bits (carry + score accumulation)
    shifts = [t * L for t in range(n_cand)]

    # G[c] = OR over candidates t of (position-mask of char c in t) << shift_t
    G = [0] * 256
    for t, s in enumerate(corpus):
        sh = shifts[t]
        pe = {}
        bit = 1
        for c in s:
            oc = ord(c)
            pe[oc] = pe.get(oc, 0) | bit
            bit <<= 1
        for oc, m in pe.items():
            G[oc] |= m << sh

    # lane masks
    LM = 0
    TOP = 0
    lens = [len(s) for s in corpus]
    for t, m in enumerate(lens):
        sh = shifts[t]
        LM |= ((1 << m) - 1) << sh
        TOP |= 1 << (sh + m - 1)
    LM2 = LM | (TOP << 1)  # data mask plus one guard bit above each lane's top bit
    ext = [(shifts[t] + lens[t] - 1, lens[t]) for t in range(n_cand)]

    results = []
    for q in queries:
        VP = LM
        VN = 0
        SP = 0
        SCN = 0
        for c in q:
            Eq = G[ord(c)]
            X = Eq | VN
            D0 = ((((X & VP) + VP) ^ VP) | X) & LM
            HP = VN | (LM ^ (D0 | VP))
            HN = D0 & VP
            SP += HP & TOP
            SCN += HN & TOP
            HP1 = (HP << 1) | 1
            VP = ((HN << 1) | (LM2 ^ (D0 | HP1))) & LM
            VN = D0 & HP1
        # extract per-lane scores, keep smallest index on ties
        best_idx = 0
        best_dist = 1 << 60
        for t, (sh, m) in enumerate(ext):
            d = m + ((SP >> sh) & 31) - ((SCN >> sh) & 31)
            if d < best_dist:
                best_dist = d
                best_idx = t
        results.append((best_idx, best_dist))
    return results