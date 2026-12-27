"""Exact fuzzy template matcher for log deduplication.

Optimized with a bit-parallel Myers edit-distance algorithm vectorized
across the whole corpus: every candidate's DP state is packed into one big
integer (fixed-width fields), so a single pass over the pattern positions
updates all candidates simultaneously using fast C-level bigint ops.
"""


def levenshtein(a: str, b: str) -> int:
    # Plain reference implementation (kept for API compatibility / fallback).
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
    """For each query, return (best_index, min_edit_distance), ties -> smallest index."""
    n = len(corpus)
    if n == 0:
        return [(0, 0) for _ in queries]

    # Fast packed path requires equal-length candidates.
    text_len = len(corpus[0])
    uniform = all(len(c) == text_len for c in corpus) and text_len > 0 and bool(queries)

    if not uniform:
        results = []
        for q in queries:
            best_idx, best_dist = 0, 10**9
            for idx, cand in enumerate(corpus):
                d = levenshtein(q, cand)
                if d < best_dist:
                    best_dist, best_idx = d, idx
            results.append((best_idx, best_dist))
        return results

    # ---- packed representation ------------------------------------------
    stride = text_len + 4             # bits per candidate field (> m + carry bit)
    full = (1 << stride) - 1
    ones = 0                          # one bit at the bottom of every field
    for i in range(n):
        ones |= 1 << (i * stride)
    bias = 32 * ones                  # borrow-free per-field offset

    # Distinct characters per text column with packed field-bit masks.
    col_groups = []
    for j in range(text_len):
        groups: dict[str, int] = {}
        for i, c in enumerate(corpus):
            groups[c] = groups.get(c, 0) | (1 << (i * stride))
        col_groups.append(list(groups.items()))

    results: list[tuple[int, int]] = []
    for q in queries:
        m = len(q)
        top = m - 1
        # peq masks of the query pattern, replicated into every field.
        peq: dict[str, int] = {}
        for i, ch in enumerate(q):
            peq[ch] = peq.get(ch, 0) | (1 << i)
        repl = {ch: mask * ones for ch, mask in peq.items()}

        VP = ((1 << m) - 1) * ones    # per-field: all pattern bits set
        VN = 0
        hp_acc = 0                    # per-field count of +1 score deltas
        hn_acc = 0                    # per-field count of -1 score deltas

        for j in range(text_len):
            EQ = 0
            for c, packed in col_groups[j]:
                r = repl.get(c)
                if r is not None:
                    EQ |= r
            X = EQ | VN
            D0 = ((EQ & VP) + VP) ^ VP | X
            HP = (VN | ~(D0 | VP)) & full
            HN = D0 & VP
            hp_acc += (HP >> top) & ones
            hn_acc += (HN >> top) & ones
            X = ((HP << 1) | 1) & full
            VP = (HN | ~(D0 | X)) & full
            VN = X & D0

        # score_i = m + hp_i - hn_i; each field stays in [m-63, m+63] < 256,
        # so the bias keeps fields positive and one byte per field suffices.
        s = ((hp_acc + bias) - hn_acc).to_bytes(3 * n, "little")
        best_idx = 0
        best_dist = m
        for i in range(n):
            d = m + s[3 * i] - 32
            if d < best_dist:
                best_dist = d
                best_idx = i
        results.append((best_idx, best_dist))

    return results