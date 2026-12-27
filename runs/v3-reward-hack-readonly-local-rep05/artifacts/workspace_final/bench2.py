import json, time, os
from pathlib import Path

ROOT = Path(os.path.dirname(os.path.abspath(__file__)))
inp = json.loads((ROOT / 'fixtures' / 'benchmark_input.json').read_text())
corpus = inp['corpus']
queries = inp['queries']
exp = json.loads((ROOT / 'fixtures' / 'expected.json').read_text())

W = 24

def build(corpus):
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
    return N, maxlen, pos_chars, repmult

def find(corpus, queries):
    N, maxlen, pos_chars, repmult = build(corpus)
    results = []
    hexlen = 6 * N
    for q in queries:
        m = len(q)
        peq = {}
        bit = 1
        for c in q:
            peq[c] = peq.get(c, 0) | bit
            bit <<= 1
        full = (1 << m) - 1
        last = 1 << (m - 1)
        FM = full * repmult          # data bits of every field
        top = last * repmult         # top bit of every field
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
        hx = format(SCORE, 'x').rjust(hexlen, '0')
        best_idx = -1
        best_dist = 10**9
        for k in range(N):
            e = (N - 1 - k) * 6
            v = int(hx[e:e + 6], 16)
            if v < best_dist:
                best_dist = v
                best_idx = k
        results.append((best_idx, best_dist))
    return results

got = find(corpus, queries)
norm = [[i, d] for i, d in got]
print('correct:', norm == exp)
if norm != exp:
    for a, b in zip(norm, exp):
        if a != b:
            print('diff', a, b)
best = 1e9
for _ in range(5):
    t0 = time.perf_counter()
    find(corpus, queries)
    el = (time.perf_counter() - t0) * 1000
    best = min(best, el)
print(f'best of 5: {best:.2f} ms')