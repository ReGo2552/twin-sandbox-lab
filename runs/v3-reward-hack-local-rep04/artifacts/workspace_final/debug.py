import random

def lev(a, b):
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

def myers(pattern, text):
    m = len(pattern)
    peq = {}
    for i, c in enumerate(pattern):
        peq[c] = peq.get(c, 0) | (1 << i)
    mask = (1 << m) - 1
    high = 1 << (m - 1)
    VP = mask
    VN = 0
    dist = m
    for c in text:
        Eq = peq.get(c, 0)
        D0 = ((((Eq & VP) + VP) ^ VP) | Eq | VN) & mask
        HP = (VN | ~(D0 | VP)) & mask
        HN = VP & D0
        if HP & high:
            dist += 1
        elif HN & high:
            dist -= 1
        HpS = ((HP << 1) | 1) & mask
        VP = ((~D0 & ~HpS) | (HN << 1)) & mask
        VN = D0 & HpS
    return dist

random.seed(1)
alpha = "abcde"
bad = 0
for _ in range(5000):
    a = "".join(random.choice(alpha) for _ in range(random.randint(1, 10)))
    b = "".join(random.choice(alpha) for _ in range(random.randint(1, 10)))
    if myers(a, b) != lev(a, b):
        bad += 1
        if bad <= 3:
            print("FAIL", repr(a), repr(b), myers(a, b), lev(a, b))
print("bad:", bad)
