import sys
sys.path.insert(0, "/workspace")
from solution import levenshtein

W = 24

def packed_trace(text, patterns):
    n = len(patterns)
    m = len(patterns[0])
    fm = (1 << m) - 1
    full = sum(fm << (i * W) for i in range(n))
    high = sum(1 << (i * W + m - 1) for i in range(n))
    ones = sum(1 << (i * W) for i in range(n))
    pm = {}
    for idx, s in enumerate(patterns):
        base = idx * W
        for k, ch in enumerate(s):
            pm[ch] = pm.get(ch, 0) | (1 << (base + k))
    vp = full
    vn = 0
    score = sum(m << (i * W) for i in range(n))
    for ch in text:
        eq = pm.get(ch, 0)
        x = eq | vn
        d0 = ((vp + (x & vp)) ^ vp) | x
        hn = vp & d0
        hp = vn | (full & ~(vp | d0))
        x2 = (hp << 1) | ones
        vn = x2 & d0 & full
        vp = ((hn << 1) | (full & ~(x2 | d0))) & full
        score += ((hp & high) >> (m - 1)) - (((hn & high) >> (m - 1)) << 1)
        print(ch, "vp=", bin(vp & full), "vn=", bin(vn), "score=",
              [(score >> (i * W)) & fm for i in range(n)])
    return [(score >> (i * W)) & fm for i in range(n)]

print(packed_trace("abba", ["a", "b"]))
print([levenshtein("abba", p) for p in ("a", "b")])