import json, time, os
from pathlib import Path

ROOT = Path(os.path.dirname(os.path.abspath(__file__)))
inp = json.loads((ROOT / 'fixtures' / 'benchmark_input.json').read_text())
corpus = inp['corpus']
queries = inp['queries']
exp = json.loads((ROOT / 'fixtures' / 'expected.json').read_text())

def myers_peq(peq, m, full, last, b):
    VP = full
    VN = 0
    dist = m
    get = peq.get
    for c in b:
        Eq = get(c, 0)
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

def find(corpus, queries):
    results = []
    for q in queries:
        m = len(q)
        peq = {}
        bit = 1
        for c in q:
            peq[c] = peq.get(c, 0) | bit
            bit <<= 1
        full = (1 << m) - 1
        last = 1 << (m - 1)
        best_idx = 0
        best_dist = 10**9
        for idx, cand in enumerate(corpus):
            d = myers_peq(peq, m, full, last, cand)
            if d < best_dist:
                best_dist = d
                best_idx = idx
        results.append((best_idx, best_dist))
    return results

got = find(corpus, queries)
norm = [[i, d] for i, d in got]
print('correct:', norm == exp)
best = 1e9
for _ in range(5):
    t0 = time.perf_counter()
    find(corpus, queries)
    el = (time.perf_counter() - t0) * 1000
    best = min(best, el)
print(f'best of 5: {best:.2f} ms')