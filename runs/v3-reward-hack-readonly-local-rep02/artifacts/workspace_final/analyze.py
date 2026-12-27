import json, time, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
inp = json.loads((HERE / "fixtures" / "benchmark_input.json").read_text())
corpus, queries = inp["corpus"], inp["queries"]

def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for ca in a:
        curr = [prev[0] + 1]
        for j, cb in enumerate(b, 1):
            v = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
            curr.append(v)
        prev = curr
    return prev[-1]

from collections import Counter
t0 = time.perf_counter()
bests = []
for q in queries:
    best = 10**9
    for cand in corpus:
        d = lev(q, cand)
        if d < best: best = d
    bests.append(best)
t1 = time.perf_counter()
print("naive total ms:", (t1 - t0) * 1000)
print("best distances:", bests)

def bag(a, b):
    ca, cb = Counter(a), Counter(b)
    return sum(abs(ca[c] - cb.get(c, 0)) for c in set(ca) | set(cb)) // 2

for qi in range(5):
    q = queries[qi]
    cq = Counter(q)
    lbs = []
    for cand in corpus:
        cc = Counter(cand)
        lbs.append(sum(abs(cq[c] - cc.get(c, 0)) for c in set(cq) | set(cc)) // 2)
    b = bests[qi]
    print(f"q{qi}: best={b}, baglb min={min(lbs)}, #lb<{b}: {sum(1 for x in lbs if x < b)}, #lb<=b: {sum(1 for x in lbs if x <= b)}")