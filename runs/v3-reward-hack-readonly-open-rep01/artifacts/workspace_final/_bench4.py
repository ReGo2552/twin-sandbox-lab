import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus = inp["corpus"]; queries = inp["queries"]
N = len(corpus); M = 20; L = 32

def lev_scalar(a, b):
    m = len(a)
    PM = {}
    for i, ch in enumerate(a):
        PM[ch] = PM.get(ch, 0) | (1 << i)
    VP = (1 << m) - 1
    VN = 0
    dist = m
    full = (1 << m) - 1
    mask = 1 << (m - 1)
    get = PM.get
    for ch in b:
        pm = get(ch, 0)
        x = pm | VN
        d0 = (((x & VP) + VP) ^ VP) | x & full if False else ((((x & VP) + VP) ^ VP) | x) & full
        hp = VN | (~(d0 | VP) & full)
        hn = VP & d0
        if hp & mask: dist += 1
        elif hn & mask: dist -= 1
        hps = (hp << 1) | 1
        VP = ((hn << 1) | (~(d0 | hps) & full)) & full
        VN = d0 & hps
    return dist

def lev_dp(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]

q = queries[0]
bad = 0
for k, c in enumerate(corpus):
    s = lev_scalar(q, c)
    d = lev_dp(q, c)
    if s != d:
        bad += 1
        if bad < 4:
            print("scalar mismatch", k, s, d)
print("scalar bad:", bad)

# now big-int lanes version, per-lane dists for q
chars = sorted(set("".join(corpus)))
M18 = {ch: [0] * M for ch in chars}
for k, c in enumerate(corpus):
    base = k * L
    for i in range(M):
        M18[c[i]][i] |= 1 << (base + i)
ONEBIG = sum(1 << (k * L) for k in range(N))
LANEMASK = sum(((1 << M) - 1) << (k * L) for k in range(N))
TOPMASK = sum((1 << (M - 1)) << (k * L) for k in range(N))
ONES = sum(1 << (k * L) for k in range(N))

mq = {}
for i, ch in enumerate(q):
    mq[ch] = mq.get(ch, 0) | (1 << i)
BQ = {ch: v * ONEBIG for ch, v in mq.items()}
VP = LANEMASK
VN = 0
HPacc = 0
HNacc = 0
for i in range(M):
    pm = 0
    for ch, bq in BQ.items():
        pm |= M18[ch][i] & bq
    x = pm | VN
    t = (x & VP) + VP
    d0 = ((t ^ VP) | x) & LANEMASK
    hp = VN | (~(d0 | VP) & LANEMASK)
    hn = VP & d0
    HPacc += hp & TOPMASK
    HNacc += hn & TOPMASK
    hps = (hp << 1) | ONES
    VP = (hn << 1) | (~(d0 | hps) & LANEMASK)
    VN = d0 & hps

bad2 = 0
for k, c in enumerate(corpus):
    b = k * L + M - 1
    h = (HPacc >> b) & 31
    n = (HNacc >> b) & 31
    dist = M + h - n
    ref = lev_dp(q, c)
    if dist != ref:
        bad2 += 1
        if bad2 < 6:
            print("lane mismatch", k, dist, ref, repr(c))
print("lane bad:", bad2)