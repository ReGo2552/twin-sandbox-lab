"""Exact fuzzy template matcher for log deduplication.

Optimized with a bit-parallel (Myers) Levenshtein implementation.
Corpus candidates are grouped by length; within each group all candidates
are packed into a single big integer (one bit-field per candidate), so a
whole query costs O(len(query)) big-int operations per group instead of
O(len(corpus) * len(query)^2) scalar DP cell updates.

Key identity used instead of Myers' incremental score tracking:
after processing the whole query (text), the vertical delta bit-vectors
VP/VN satisfy  dist = len(query) + popcount(VP) - popcount(VN).

Pure Python, no third-party extensions.
"""


def levenshtein(a: str, b: str) -> int:
    """Reference scalar implementation (kept for API compatibility)."""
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


_popcount = getattr(int, "bit_count", None)
if _popcount is None:  # Python < 3.8 fallback
    def _popcount(x: int) -> int:
        return bin(x).count("1")


def find_closest_matches(corpus: list[str], queries: list[str]) -> list[tuple[int, int]]:
    """For each query, return (best_index, min_edit_distance) breaking ties by smallest index."""
    if not corpus or not queries:
        return []

    # Group candidate indices by string length; each group is packed
    # into one big integer with a bit-field of width W per candidate.
    groups: dict[int, list[int]] = {}
    for idx, s in enumerate(corpus):
        groups.setdefault(len(s), []).append(idx)

    packed_groups = []
    for m, idxs in sorted(groups.items()):
        W = m + 2  # keeps the addition carry and <<1 shift inside the field
        low = (1 << m) - 1
        field_mask = 0
        for k in range(len(idxs)):
            field_mask |= low << (k * W)
        peq: dict[str, int] = {}
        for k, idx in enumerate(idxs):
            base = k * W
            for pos, ch in enumerate(corpus[idx]):
                peq[ch] = peq.get(ch, 0) | (1 << (base + pos))
        init = 0
        for k in range(len(idxs)):
            init |= low << (k * W)
        packed_groups.append((m, W, low, field_mask, peq, init, idxs))

    results: list[tuple[int, int]] = []

    for q in queries:
        nq = len(q)
        best_idx = 0
        best_dist = 10 ** 9
        for m, W, low, field_mask, peq, init, idxs in packed_groups:
            Pv = init
            Mv = 0
            peq_get = peq.get
            for ch in q:
                Eq = peq_get(ch, 0)
                Xv = Eq | Mv
                Xh = (((Eq & Pv) + Pv) ^ Pv) | Eq
                Ph = Mv | ~(Xh | Pv)
                Mh = Pv & Xh
                Phl = ((Ph << 1) | 1) & field_mask
                Mhl = (Mh << 1) & field_mask
                Pv = (Mhl | ~(Xv | Phl)) & field_mask
                Mv = Phl & Xv

            # Per-candidate distance: nq + popcount(VP) - popcount(VN).
            vp = Pv
            mv = Mv
            for k, idx in enumerate(idxs):
                d = nq + _popcount(vp & low) - _popcount(mv & low)
                if d < best_dist or (d == best_dist and idx < best_idx):
                    best_dist = d
                    best_idx = idx
                vp >>= W
                mv >>= W
        results.append((best_idx, best_dist))

    return results