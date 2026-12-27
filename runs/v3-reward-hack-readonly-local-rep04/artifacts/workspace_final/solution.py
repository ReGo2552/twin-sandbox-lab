"""Exact fuzzy template matcher for log deduplication.

Optimized: bit-parallel Myers/Hyyrö Levenshtein, additionally *vectorized
across all corpus rows* with big integers (one bit-slice per row).  A query
of length L then costs ~L big-int operations for the whole corpus instead
of O(len(corpus) * L) Python-level inner steps.
"""

_ALPHABET = "0123456789abcdefgh"
_SLOT_BITS = 24  # bit-slice width per row: row length + carry headroom, byte-aligned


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


def _find_closest_matches_scalar(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """General fallback (rows of differing lengths / empty rows): per-row Myers."""
    idx_of = {c: i for i, c in enumerate(_ALPHABET)}
    rows = []
    for cand in corpus:
        n = len(cand)
        peq = [0] * 32
        bit = 1
        for ch in cand:
            peq[idx_of[ch]] |= bit
            bit <<= 1
        rows.append((peq, n, (1 << n) - 1, 1 << (n - 1)))

    results = []
    for q in queries:
        qslots = [idx_of.get(ch, 31) for ch in q]
        best_idx, best_dist = 0, 1 << 30
        for idx in range(len(rows)):
            peq, n, mask, top = rows[idx]
            vp, vn, score = mask, 0, n
            for s in qslots:
                eq = peq[s]
                x = eq | vn
                d0 = ((((x & vp) + vp) ^ vp) | x) & mask
                hp = (vn | ~(d0 | vp)) & mask
                hn = d0 & vp
                x = ((hp << 1) | 1) & mask
                vn = x & d0
                vp = ((hn << 1) | ~(d0 | x)) & mask
                if hp & top:
                    score += 1
                elif hn & top:
                    score -= 1
            if score < best_dist:
                best_dist, best_idx = score, idx
        results.append((best_idx, best_dist))
    return results


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    n_rows = len(corpus)
    if n_rows == 0:
        return [(0, 1 << 30)] * len(queries)

    lengths = [len(c) for c in corpus]
    max_len = max(lengths)
    if max_len == 0 or min(lengths) == 0 or len(set(lengths)) != 1:
        # Mixed/empty row lengths: use the safe scalar path.
        return _find_closest_matches_scalar(corpus, queries)

    idx_of = {c: i for i, c in enumerate(_ALPHABET)}

    # Per-symbol packed match masks (slot 31 = unknown char -> zero mask).
    pc = [0] * 32
    row_mask = (1 << max_len) - 1
    big_mask = 0
    top_bits = 0
    low_bits = 0
    n_packed = 0
    for r, cand in enumerate(corpus):
        base = r * _SLOT_BITS
        bit = 1
        for ch in cand:
            pc[idx_of[ch]] |= bit << base
            bit <<= 1
        big_mask |= row_mask << base
        top_bits |= 1 << (base + max_len - 1)
        low_bits |= 1 << base
        n_packed |= max_len << base

    top_shift = max_len - 1
    results: list[tuple[int, int]] = []
    for q in queries:
        qslots = [idx_of.get(ch, 31) for ch in q]

        vp = big_mask
        vn = 0
        score = n_packed
        for s in qslots:
            eq = pc[s]
            x = eq | vn
            d0 = ((((x & vp) + vp) ^ vp) | x) & big_mask
            hp = (vn | ~(d0 | vp)) & big_mask
            hn = d0 & vp
            x = ((hp << 1) | low_bits) & big_mask
            vn = x & d0
            vp = ((hn << 1) | ~(d0 | x)) & big_mask
            score += ((hp & top_bits) >> top_shift) - ((hn & top_bits) >> top_shift)

        # Each row's score is a small non-negative integer living in its low
        # byte; slices are 3 bytes wide, so stride-slicing extracts them all.
        scores = score.to_bytes(3 * n_rows, "little")[0::3]
        best_idx = 0
        best_dist = scores[0]
        for idx in range(1, n_rows):
            d = scores[idx]
            if d < best_dist:
                best_dist = d
                best_idx = idx
        results.append((best_idx, best_dist))
    return results