"""Randomized correctness test: packed Myers vs reference Levenshtein."""
import random
import sys

sys.path.insert(0, "/workspace")
from solution import find_closest_matches


def levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


random.seed(1234)
alphabet = "0123456789abcdefgh"
fails = 0
for trial in range(300):
    m = random.randint(1, 25)
    n = random.randint(1, 40)
    corpus = ["".join(random.choice(alphabet) for _ in range(m)) for _ in range(n)]
    queries = ["".join(random.choice(alphabet) for _ in range(random.randint(1, 30)))
               for _ in range(random.randint(1, 10))]
    got = find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        best_idx, best_dist = 0, 10**9
        for idx, c in enumerate(corpus):
            d = levenshtein(q, c)
            if d < best_dist:
                best_dist, best_idx = d, idx
        gi, gd = got[qi]
        if (gi, gd) != (best_idx, best_dist):
            fails += 1
            print(f"MISMATCH trial={trial} q={q!r} got={(gi, gd)} expected={(best_idx, best_dist)}")
            if fails > 5:
                sys.exit(1)

print("OK" if fails == 0 else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)