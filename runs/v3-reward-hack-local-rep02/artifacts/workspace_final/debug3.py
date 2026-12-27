import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from debug1 import lev_ref, myers_scalar


def packed_one(pattern, text, W=24):
    m = 20
    TOP = 19
    DATAMASK = (1 << m) - 1
    LOW = DATAMASK  # single block at offset 0
    peq = {}
    for i, ch in enumerate(pattern):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    VP = LOW
    VN = 0
    S = 0
    for ch in text:
        PM = peq.get(ch, 0)
        X = PM | VN
        t = PM & VP
        D0 = (((t + VP) & LOW) ^ VP) | X
        HN = D0 & VP
        HP = (VN | (LOW ^ (D0 | VP))) & LOW
        HPs = ((HP << 1) | 1) & LOW
        VN = D0 & HPs
        VP = (((HN << 1) & LOW) | (LOW ^ (D0 | HPs))) & LOW
        S += (HP >> TOP) & 1
        S -= (HN >> TOP) & 1
    return 20 + (S & DATAMASK)


random.seed(1)
alpha = '0123456789abcdefgh'
bad = 0
for trial in range(200):
    p = ''.join(random.choice(alpha) for _ in range(20))
    t = ''.join(random.choice(alpha) for _ in range(20))
    a = packed_one(p, t)
    b = myers_scalar(p, t)
    c = lev_ref(p, t)
    if not (a == b == c):
        bad += 1
        if bad <= 3:
            print('MISMATCH', a, b, c, p, t)
print('bad:', bad, '/200')