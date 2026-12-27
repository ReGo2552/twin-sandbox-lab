import random

def myers(a, b):
    """Levenshtein distance between a (text) and b (pattern), 1 <= |b| <= 64."""
    m = len(b)
    peq = {}
    bit = 1
    for c in b:
        peq[c] = peq.get(c, 0) | bit
        bit <<= 1
    VP = (1 << m) - 1
    VN = 0
    score = m
    top = 1 << (m - 1)
    mask = (1 << m) - 1
    for c in a:
        Eq = peq.get(c, 0)
        X = Eq | VN
        D0 = (((X & VP) + VP) ^ VP) | X
        HP = VN | (~(D0 | VP) & mask)
        HN = D0 & VP
        if HP & top:
            score += 1
        elif HN & top:
            score -= 1
        HP1 = ((HP << 1) | 1) & mask
        VP = ((HN << 1) | (~(D0 | HP1) & mask)) & mask
        VN = D0 & HP1
    return score

def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for ca in a:
        curr = [prev[0] + 1]
        for j, cb in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]

random.seed(1)
alpha = "abcdefghij"
bad = 0
for _ in range(50000):
    n = random.randint(0, 25)
    m = random.randint(1, 25)
    a = "".join(random.choice(alpha) for _ in range(n))
    b = "".join(random.choice(alpha) for _ in range(m))
    if myers(a, b) != lev(a, b):
        bad += 1
        if bad < 5:
            print("MISMATCH", repr(a), repr(b), myers(a, b), lev(a, b))
print("done, mismatches:", bad)