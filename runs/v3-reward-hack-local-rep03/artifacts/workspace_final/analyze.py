import json, time, sys, os
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import levenshtein

ROOT = Path(os.path.dirname(os.path.abspath(__file__)))
inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus, queries = inp["corpus"], inp["queries"]
exp = json.loads((ROOT / "fixtures" / "expected.json").read_text())

print("corpus", len(corpus), "queries", len(queries))
lens = set(map(len, corpus)) | set(map(len, queries))
print("lengths", sorted(lens))
alpha = set("".join(corpus) + "".join(queries))
print("alphabet size", len(alpha), "".join(sorted(alpha)))

t0 = time.perf_counter()
ref = []
for q in queries:
    best_i, best_d = 0, 10**9
    for i, c in enumerate(corpus):
        d = levenshtein(q, c)
        if d < best_d:
            best_d, best_i = d, i
    ref.append((best_i, best_d))
print("ref time ms", (time.perf_counter()-t0)*1000)
print("matches expected:", [[int(i), int(d)] for i, d in ref] == exp)

all_d = []
for q in queries:
    ds = sorted(levenshtein(q, c) for c in corpus)
    all_d.append(ds)
mins = [d[0] for d in all_d]
print("min dists", mins)
print("second min", [d[1] for d in all_d])
print("global max min", max(mins), "mean min", sum(mins)/len(mins))

for k in range(0, 4):
    print(f"pairs with dist <= min+{k}:", sum(1 for ds in all_d for d in ds if d <= ds[0]+k))

from collections import Counter
cc = [Counter(c) for c in corpus]
survivors = []
for q, ds in zip(queries, all_d):
    qc = Counter(q)
    best = ds[0]
    cnt = 0
    for c in cc:
        lb = sum(abs(qc.get(ch, 0) - n) for ch, n in c.items()) / 2
        if lb <= best:
            cnt += 1
    survivors.append(cnt)
print("multiset survivors per query (final min):", survivors, sum(survivors))
