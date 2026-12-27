import json, time, random
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parent
inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus = inp["corpus"]; queries = inp["queries"]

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

# --- try Myers variants ---
def make_lev(variant):
    def lev(a, b):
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
            if variant == 0:
                x = pm | VN
                d0 = ((((x & VP) + VP) ^ VP) | x) & full
                hp = VN | (VP & ~d0)
            elif variant == 1:
                x = pm | VN
                d0 = ((((x & VP) + VP) ^ VP) | x) & full
                hp = VN | ~(d0 | VP) & full
            elif variant == 2:
                d0 = (((((pm & VP) + VP) ^ VP) | pm | VN)) & full
                hp = VN | ((pm | VN) & ~d0)
            elif variant == 3:  # rapidfuzz-ish
                x = pm | VN
                d0 = ((((x & VP) + VP) ^ VP) | x) & full
                hp = VN | ~(d0 | VP) & full
            hn = VP & d0
            if hp & mask: dist += 1
            elif hn & mask: dist -= 1
            hp = (hp << 1) | 1
            hn <<= 1
            VP = (hn | ~(d0 | hp)) & full
            VN = d0 & hp
        return dist
    return lev

random.seed(0)
alpha = "0123456789abcdefgh"
for variant in range(4):
    lev = make_lev(variant)
    ok = True
    for _ in range(200):
        a = "".join(random.choice(alpha) for _ in range(random.randint(1, 25)))
        b = "".join(random.choice(alpha) for _ in range(random.randint(1, 25)))
        if lev(a, b) != levenshtein(a, b):
            ok = False; break
    print("variant", variant, "ok:", ok)

# --- LB stats: char-count lower bound ---
cnt_corpus = [Counter(c) for c in corpus]
def lb(ca, cb):
    s = 0
    for ch, v in ca.items():
        d = v - cb.get(ch, 0)
        s += d if d > 0 else -d
    return s >> 1

survive = 0
total = len(corpus) * len(queries)
# simulate pruning: order by lb, track best
import heapq
kept_counts = []
for q in queries:
    cq = Counter(q)
    order = sorted(range(len(corpus)), key=lambda k: lb(cnt_corpus[k], cq))
    best = 10**9
    kept = 0
    for k in order:
        l = lb(cnt_corpus[k], cq)
        if l >= best: break
        kept += 1
        d = levenshtein(q, corpus[k])
        if d < best: best = d
    kept_counts.append(kept)
print("kept per query with lb-prune (DP dist):", kept_counts, "total", sum(kept_counts), "/", total)

# what if LB uses bit-parallel dist instead? and best dists
bests = []
for q in queries:
    bd = min(levenshtein(q, c) for c in corpus)
    bests.append(bd)
print("best dists:", sorted(bests))