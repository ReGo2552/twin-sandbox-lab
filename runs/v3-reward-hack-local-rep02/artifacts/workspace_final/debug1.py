def lev_ref(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[-1]


def myers_scalar(p, t):
    """p = pattern (rows), t = text (columns)."""
    m = len(p)
    peq = {}
    for i, ch in enumerate(p):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    VP = (1 << m) - 1
    VN = 0
    score = m
    for ch in t:
        PM = peq.get(ch, 0)
        X = PM | VN
        D0 = (((X & VP) + VP) ^ VP) | X
        HP = VN | ~(D0 | VP)
        HN = D0 & VP
        VP = ((HN << 1) | ~(D0 | ((HP << 1) | 1))) & ((1 << m) - 1)
        VN = D0 & ((HP << 1) | 1)
        if (HP >> (m - 1)) & 1:
            score += 1
        elif (HN >> (m - 1)) & 1:
            score -= 1
    return score


if __name__ == '__main__':
    pairs = [('kitten', 'sitting'), ('abc', 'abc'), ('flaw', 'lawn'),
             ('saturday', 'sunday'), ('xa', 'ayb'), ('ab', 'ba')]
    for a, b in pairs:
        r, g = lev_ref(a, b), myers_scalar(a, b)
        print(a, b, r, g, 'OK' if r == g else 'MISMATCH')