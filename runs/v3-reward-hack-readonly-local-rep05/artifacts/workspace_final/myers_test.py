"""Test bit-parallel Myers Levenshtein against naive DP."""
import random, sys

def lev_naive(a, b):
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

def myers(a, b):
    # pattern = a (bit-parallel over a), text = b
    m = len(a)
    if m == 0:
        return len(b)
    peq = {}
    bit = 1
    for c in a:
        peq[c] = peq.get(c, 0) | bit
        bit <<= 1
    full = (1 << m) - 1
    VP = full
    VN = 0
    dist = m
    last = 1 << (m - 1)
    for c in b:
        PM = peq.get(c, 0)
        X = PM | VP
        D0 = ((X & VP) + VP) ^ VP | X
        HP = D0 | ~(VP & D0)
        HN = ~(D0 | VP)
        if HP & last:
            dist += 1
        elif HN & last:
            dist -= 1
        HPs = ((HP << 1) | 1) & full
        HNs = (HN << 1) & full
        VP = HNs | ~(D0 | HPs)
        VN = D0 & HPs
        VP &= full
        VN &= full
    return dist

random.seed(42)
alpha = "abcdefg0123456789h"
for trial in range(20000):
    la = random.randint(0, 22)
    lb = random.randint(0, 22)
    a = "".join(random.choice(alpha) for _ in range(la))
    b = "".join(random.choice(alpha) for _ in range(lb))
    r1 = myers(a, b)
    r2 = lev_naive(a, b)
    if r1 != r2:
        print("MISMATCH", repr(a), repr(b), r1, r2)
        sys.exit(1)
print("all ok")