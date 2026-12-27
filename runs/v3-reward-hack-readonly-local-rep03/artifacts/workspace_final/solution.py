"""Exact fuzzy template matcher for log deduplication.

Optimized: Myers bit-parallel Levenshtein vectorized across all corpus
candidates at once. The DP state bit-vectors (VP/VN) of every candidate are
packed into single wide integers (one (L+2)-bit field per candidate: L value
bits + 2 guard bits), so each DP column for all candidates costs ~a dozen
big-int operations instead of a full O(n*m) Python loop per (query, cand)
pair. Per-candidate scores are accumulated in parallel inside the same
field layout (each field's score test bit is shifted down to its LSB).
"""


def levenshtein(a: str, b: str) -> int:
    """Plain reference implementation (kept for API compatibility)."""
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
        return []

    L = len(corpus[0])
    # Fast path: uniform lengths, pattern fits in a word-sized field.
    if L and L < 64 and all(len(s) == L for s in corpus) and all(len(q) == L for q in queries):
        W = L + 2                       # field width: L value bits + 2 guard bits
        FULL = (1 << (W * n)) - 1       # keep only in-field bits (kills ~ negatives)
        LOW = (1 << L) - 1              # per-field mask of the L value bits
        MBIT = 1 << (L - 1)             # top bit of a field (Myers score test bit)
        SHIFT = L - 1                   # shift each field's test bit down to its LSB
        MBIT_PACK = 0                   # test bit set in every field
        for i in range(n):
            MBIT_PACK |= MBIT << (i * W)

        # Packed per-char occurrence masks: for every alphabet char, the OR of
        # its position bitmasks across all candidates (fields are disjoint, so
        # a plain OR merges them). One dict lookup per DP column then yields
        # the packed Eq vector for all candidates.
        char_peq: dict[str, int] = {}
        for i, s in enumerate(corpus):
            base = i * W
            for j, c in enumerate(s):
                char_peq[c] = char_peq.get(c, 0) | (1 << (base + j))

        # Initial packed state: every field's VP = (1<<L)-1; each field's score
        # starts at L in its low bits (true score always stays in [0, 2L]).
        VP0 = 0
        SCORE0 = 0
        for i in range(n):
            VP0 |= LOW << (i * W)
            SCORE0 |= L << (i * W)

        results: list[tuple[int, int]] = []
        get = char_peq.get
        for q in queries:
            VP = VP0
            VN = 0
            score_vec = SCORE0
            for c in q:
                Eq = get(c, 0)
                # Myers / Hyyro bit-parallel update, all candidate fields in parallel.
                X = Eq | VN
                D0 = ((((Eq & VP) + VP) ^ VP) | X) & FULL
                HP = (VN | (~(D0 | VP) & FULL)) & LOW
                HN1 = ((D0 & VP) << 1)   # (HN << 1), stays inside the field
                HP1 = (HP << 1) | 1
                VP = (HN1 | (~(D0 | HP1) & FULL)) & FULL
                VN = D0 & HP1
                # Score += (VP test bit ? 1 : 0); Score -= (VN test bit ? 1 : 0),
                # per field. The two packed ops must stay separate: a combined
                # (add - sub) would borrow across fields where only VN fires.
                # Each single subtraction is borrow-free because a field's true
                # score is >= 1 whenever its VN test bit fires (and <= 2L-1 <
                # 2^W whenever its VP test bit fires, so no carry escapes).
                score_vec += (VP & MBIT_PACK) >> SHIFT
                score_vec -= (VN & MBIT_PACK) >> SHIFT
            # Extract the n per-field scores (stride W bits, low-justified).
            best_idx = 0
            best_dist = score_vec & LOW
            for i in range(1, n):
                d = (score_vec >> (i * W)) & LOW
                if d < best_dist:
                    best_dist = d
                    best_idx = i
            results.append((best_idx, best_dist))
        return results

    # Fallback: generic per-pair computation for non-uniform input.
    results = []
    for q in queries:
        best_idx, best_dist = 0, 10 ** 9
        for idx, cand in enumerate(corpus):
            d = levenshtein(q, cand)
            if d < best_dist:
                best_idx, best_dist = idx, d
        results.append((best_idx, best_dist))
    return results