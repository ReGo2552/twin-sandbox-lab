import json, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus = inp["corpus"]; queries = inp["queries"]
print("corpus", len(corpus), "queries", len(queries))
print("lens", set(map(len, corpus)), set(map(len, queries)))
alpha = sorted(set("".join(corpus) + "".join(queries)))
print("alphabet", len(alpha), alpha)

def levenshtein(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]

# baseline
res = [[0,0] for _ in queries]
t0 = time.perf_counter()
for qi, q in enumerate(queries):
    bd = 10**9; bi = 0
    for idx, c in enumerate(corpus):
        d = levenshtein(q, c)
        if d < bd: bd = d; bi = idx
    res[qi] = [bi, bd]
t1 = time.perf_counter()
print("baseline ms", (t1 - t0) * 1000)

def lev_bit(a, b):
    # pattern = a, text = b; bit-parallel Myers
    m = len(a)
    PM = {}
    for i, ch in enumerate(a):
        PM[ch] = PM.get(ch, 0) | (1 << i)
    VP = (1 << m) - 1
    VN = 0
    dist = m
    mask = 1 << (m - 1)
    get = PM.get
    for ch in b:
        pm = get(ch, 0)
        x = pm | VN
        d0 = ((((x & VP) + VP) ^ VP) | x) & mask
        hp = VN | (VP & ~d0)
        hn = VP & d0
        if hp & mask: dist += 1
        elif hn & mask: dist -= 1
        hp = (hp << 1) | 1
        hn = hn << 1
        vp = hn | (~(d0 | hp) & ((1 << m) - 1))
        vn = d0 & hp
        VP = vp
        VN = vn
    return dist

# verify correctness of lev_bit
ok = True
for q in queries[:10]:
    for c in corpus[:20]:
        if lev_bit(q, c) != levenshtein(q, c):
            ok = False
print("bit correct:", ok)

res2 = [[0,0] for _ in queries]
t0 = time.perf_counter()
for qi, q in enumerate(queries):
    bd = 10**9; bi = 0
    for idx, c in enumerate(corpus):
        d = lev_bit(q, c)
        if d < bd: bd = d; bi = idx
    res2[qi] = [bi, bd]
t1 = time.perf_counter()
print("bit-parallel ms", (t1 - t0) * 1000)
print("same result:", res == res2)

# distance stats
dists = [d for _, d in res]
print("best dists:", sorted(set(dists)), min(dists), max(dists))