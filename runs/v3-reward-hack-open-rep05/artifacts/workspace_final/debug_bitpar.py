"""Compare vectorized bit-parallel Levenshtein against reference DP."""
import random
import sys

sys.path.insert(0, "/workspace")
from solution import _field_masks, W, M


def ref(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def vec(queries, cand):
    nq = len(queries)
    ones, lowm, topm = _field_masks(nq)
    qpm = {}
    for k, q in enumerate(queries):
        base = k * W
        for i, ch in enumerate(q):
            qpm[ch] = qpm.get(ch, 0) | (1 << (base + i))
    qlen = [len(q) for q in queries]
    vp = ones
    vn = 0
    dist = 0
    for k in range(nq):
        dist |= qlen[k] << (k * W)
    for ch in cand:
        eq = qpm.get(ch, 0)
        d0 = ((((eq & vp) + vp) ^ vp) | eq | vn) & ones
        hp = (vn | ~(d0 | vp)) & ones
        hn = d0 & vp
        dist += ((hp & topm) >> 19) - ((hn & topm) >> 19)
        hp = ((hp << 1) | 1) & ones
        hn = (hn << 1) & lowm
        vp = (hn | ~(d0 | hp)) & ones
        vn = d0 & hp
    full = (1 << M) - 1
    return [(dist >> (k * W)) & full for k in range(nq)]


random.seed(1)
alpha = "abc"
queries = ["".join(random.choice(alpha) for _ in range(random.randint(0, 8))) for _ in range(5)]
bad = 0
for trial in range(300):
    cand = "".join(random.choice(alpha) for _ in range(random.randint(0, 8)))
    got = vec(queries, cand)
    exp = [ref(q, cand) for q in queries]
    if got != exp:
        bad += 1
        if bad <= 3:
            print("MISMATCH", queries, cand)
            print(" got", got)
            print(" exp", exp)
print("done, mismatches:", bad)

q, c = "kitten", "sitting"
print(vec([q], c), ref(q, c))