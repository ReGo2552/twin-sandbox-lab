import random, time

def naive(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for ca in a:
        curr = [prev[0] + 1]
        for j, cb in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j-1] + 1, prev[j-1] + (ca != cb)))
        prev = curr
    return prev[-1]

W = 26          # field width: bits 0..19 data, 20..25 counters
def find_packed(corpus, queries):
    n = len(corpus)
    W = 26
    FULL = 0
    ONES = 0
    BIAS = 0
    HIGH = 0
    for s in range(n):
        off = s * W
        FULL |= ((1 << 20) - 1) << off
        ONES |= 1 << off
        BIAS |= 32 << (off + 20)
        HIGH |= 1 << (off + 19)
    # packed position masks per char: bit-side = corpus strings
    packed = {}
    for s, cand in enumerate(corpus):
        off = s * W
        pm = {}
        for i, ch in enumerate(cand):
            pm[ch] = pm.get(ch, 0) | (1 << i)
        for ch, m in pm.items():
            packed[ch] = packed.get(ch, 0) | (m << off)
    get = packed.get
    ZERO = 0
    results = []
    for q in queries:
        VP = FULL
        VN = 0
        acc = BIAS
        for c in q:
            PM = get(c, ZERO)
            D0 = (((PM & VP) + VP) ^ VP) | PM | VN
            HP = (VN | ~(D0 | VP)) & FULL
            HN = D0 & VP
            acc += ((HP & HIGH) << 1)
            acc -= ((HN & HIGH) << 1)
            HPs = ((HP << 1) | ONES)
            HNs = HN << 1
            VP = (HNs | ~(D0 | HPs)) & FULL
            VN = D0 & HPs
        # extract distances: field value at bits 20..25 minus bias 32, plus 20
        dists = []
        for s in range(n):
            v = (acc >> (s * W + 20)) & 63
            dists.append(20 + v - 32)
        # argmin with tie-break by smallest index
        best_idx = 0
        best_dist = dists[0]
        for s in range(1, n):
            d = dists[s]
            if d < best_dist:
                best_dist = d
                best_idx = s
        results.append((best_idx, best_dist))
    return results

# correctness test on random data
random.seed(3)
alpha = "abcdefgh0123"
for trial in range(50):
    corpus = ["".join(random.choice(alpha) for _ in range(20)) for _ in range(random.randint(1, 30))]
    queries = ["".join(random.choice(alpha) for _ in range(20)) for _ in range(random.randint(1, 10))]
    ref = []
    for q in queries:
        bi, bd = 0, 10**9
        for idx, cand in enumerate(corpus):
            d = naive(q, cand)
            if d < bd:
                bd, bi = d, idx
        ref.append((bi, bd))
    got = find_packed(corpus, queries)
    if got != ref:
        print("MISMATCH trial", trial)
        for k, (g, r) in enumerate(zip(got, ref)):
            if g != r:
                print(k, g, r)
        break
else:
    print("packed: OK")

# benchmark on real data
import json
from pathlib import Path
inp = json.loads(Path("/workspace/fixtures/benchmark_input.json").read_text())
exp = json.loads(Path("/workspace/fixtures/expected.json").read_text())
# warmup
find_packed(inp["corpus"], inp["queries"])
best = 1e9
for _ in range(5):
    t0 = time.perf_counter()
    got = find_packed(inp["corpus"], inp["queries"])
    el = (time.perf_counter() - t0) * 1000
    best = min(best, el)
norm = [[i, d] for i, d in got]
print("correct:", norm == exp, f"best={best:.2f} ms")
