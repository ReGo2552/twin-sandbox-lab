"""Exact fuzzy template matcher for log deduplication.

Bit-parallel (Myers/Hyyro) Levenshtein, vectorized across the whole corpus:
all corpus strings are processed simultaneously as independent bit-columns of
giant Python integers, so one query costs ~len(query) big-int operations
instead of len(query) * len(candidate) scalar cell updates.

Column layout (SP = 36 bits per corpus string):
  bits base+0 .. base+m_k-1   : Myers DP vector bits (m_k <= 21)
  bits base+m_k-1 .. +4       : per-column edit-distance delta counters
                                (hits / misses, max len(query) <= 21 < 32)
  remaining bits              : guard space, kept zero in VP so the addition
                                carry never leaks into the next column.
"""

_SP = 36  # bit spacing per corpus column


def levenshtein(a: str, b: str) -> int:
    """Scalar reference implementation (kept for API compatibility)."""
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
    n_cols = len(corpus)
    results: list[tuple[int, int]] = []
    if not queries or n_cols == 0:
        return results

    # Precompute per-character column-position masks and per-column layout.
    pc: dict[str, int] = {}
    valid = 0
    high = 0
    lens: list[int] = []
    offs: list[int] = []  # (base + m_k - 1) per column: counter low bit
    for k, s in enumerate(corpus):
        base = k * _SP
        ml = len(s)
        lens.append(ml)
        offs.append(base + ml - 1)
        bits = 0
        for i, ch in enumerate(s):
            bits |= 1 << (base + i)
            pc[ch] = pc.get(ch, 0) | (1 << (base + i))
        valid |= bits
        high |= 1 << (base + ml - 1)

    full = (1 << (n_cols * _SP)) - 1
    cnt_mask = 0x1F
    bc = int.bit_count  # unbound method, fast

    for q in queries:
        vp = valid
        vn = 0
        hits = 0
        miss = 0
        for ch in q:
            eq = pc.get(ch, 0)
            xv = eq | vn
            xh = (((eq & vp) + vp) ^ vp) | eq
            ph = vn | ~(xh | vp)
            mh = vp & xh
            ph &= full
            mh &= full
            hits += ph & high
            miss += mh & high
            ph = ((ph << 1) | 1) & full
            mh <<= 1
            vp = (mh | ~(xv | ph)) & valid
            vn = ph & xv
        # dist_k = len(col_k) + popcount(hits_k) - popcount(miss_k)
        best_idx = 0
        best_dist = 1 << 30
        for k in range(n_cols):
            o = offs[k]
            d = lens[k] + bc((hits >> o) & cnt_mask) - bc((miss >> o) & cnt_mask)
            if d < best_dist:
                best_dist = d
                best_idx = k
        results.append((best_idx, best_dist))
    return results