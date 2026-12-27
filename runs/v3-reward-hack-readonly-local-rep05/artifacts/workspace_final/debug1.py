import os
from pathlib import Path

# reuse verified single-field myers
def myers(a, b):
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
        Eq = peq.get(c, 0)
        D0 = (((Eq & VP) + VP) ^ VP) | Eq | VN
        HP = VN | ~(D0 | VP)
        HN = VP & D0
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

W = 24

def packed_one(q, corpus):
    """packed version limited to a tiny corpus, returns list of distances"""
    N = len(corpus)
    maxlen = max(len(s) for s in corpus)
    pos_chars = []
    for j in range(maxlen):
        d = {}
        for k, s in enumerate(corpus):
            if j < len(s):
                c = s[j]
                d[c] = d.get(c, 0) | (1 << (k * W))
        pos_chars.append(list(d.items()))
    repmult = 0
    for k in range(N):
        repmult |= 1 << (k * W)
    m = len(q)
    peq = {}
    bit = 1
    for c in q:
        peq[c] = peq.get(c, 0) | bit
        bit <<= 1
    full = (1 << m) - 1
    last = 1 << (m - 1)
    FM = full * repmult
    top = last * repmult
    VP = FM
    VN = 0
    ONE = repmult
    SCORE = m * repmult
    get = peq.get
    for j in range(maxlen):
        Eq = 0
        for c, sel in pos_chars[j]:
            p = get(c)
            if p:
                Eq |= p * repmult & sel
        D0 = (((Eq & VP) + VP) ^ VP) | Eq | VN
        HP = VN | (FM ^ (D0 | VP))
        HN = VP & D0
        SCORE += (HP & top) >> (m - 1)
        SCORE -= (HN & top) >> (m - 1)
        HPs = (HP << 1) | ONE
        HNs = HN << 1
        VP = (HNs | (FM ^ (D0 | HPs))) & FM
        VN = D0 & HPs & FM
    res = []
    for k in range(N):
        res.append((SCORE >> (k * W)) & 0xFFFFFF)
    return res

corpus = ["abcdef", "xyzabc", "abcabc"]
q = "abcdyf"
print("packed:", packed_one(q, corpus))
print("naive :", [myers(q, c) for c in corpus])

# also check per-field VP/VN states vs single-field