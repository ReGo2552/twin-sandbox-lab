import json, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus = inp["corpus"]; queries = inp["queries"]
N = len(corpus); M = 20; L = 32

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

ref = []
for q in queries:
    bd = 10**9; bi = 0
    for idx, c in enumerate(corpus):
        d = lev_dp(q, c)
        if d < bd: bd = d; bi = idx
    ref.append((bi, bd))

chars = sorted(set("".join(corpus)))
FULL = (1 << M) - 1
# SEL[ch][i]: full-lane masks for candidates whose i-th char == ch
SEL = {ch: [0] * M for ch in chars}
for k, c in enumerate(corpus):
    base = k * L
    for i in range(M):
        SEL[c[i]][i] |= FULL << base

ONEBIG = sum(1 << (k * L) for k in range(N))
LANEMASK = sum(FULL << (k * L) for k in range(N))
TOPMASK = sum((1 << (M - 1)) << (k * L) for k in range(N))
ONES = sum(1 << (k * L) for k in range(N))

def solve():
    res = []
    for q in queries:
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
                pm |= SEL[ch][i] & bq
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
        dists = []
        for k in range(N):
            b = k * L + M - 1
            h = (HPacc >> b) & 31
            n = (HNacc >> b) & 31
            dists.append(M + h - n)
        bd = min(dists)
        res.append((dists.index(bd), bd))
    return res

got = solve()
print("correct:", got == ref)
if got != ref:
    for qi, (g, r) in enumerate(zip(got, ref)):
        if g != r: print(qi, g, r)

t0 = time.perf_counter()
for _ in range(5):
    solve()
t1 = time.perf_counter()
print("ms avg:", (t1 - t0) * 1000 / 5)