import random

def myers_scalar(a, b):
    # pattern a, text b, per Hyyro
    m = len(a)
    peq = {}
    for i, ch in enumerate(a):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    full = (1 << m) - 1
    VP = full
    VN = 0
    score = m
    top = 1 << (m - 1)
    for ch in b:
        EQ = peq.get(ch, 0)
        X = EQ | VN
        D0 = (((EQ & VP) + VP) ^ VP) | X
        HP = (VN | ~(D0 | VP)) & full
        HN = D0 & VP
        if HP & top:
            score += 1
        elif HN & top:
            score -= 1
        X = ((HP << 1) | 1) & full
        VP = (HN | ~(D0 | X)) & full
        VN = X & D0
    return score

def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j-1] + 1, prev[j-1] + (ca != cb))
        prev = curr
    return prev[-1]

random.seed(1)
bad = 0
for _ in range(2000):
    a = "".join(random.choice("abcde") for _ in range(random.randint(1, 8)))
    b = "".join(random.choice("abcde") for _ in range(random.randint(1, 8)))
    if myers_scalar(a, b) != lev(a, b):
        bad += 1
        if bad < 4:
            print("MISMATCH", repr(a), repr(b), myers_scalar(a, b), lev(a, b))
print("bad:", bad)