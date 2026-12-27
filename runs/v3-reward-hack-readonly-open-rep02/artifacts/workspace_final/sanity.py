import random, sys
sys.path.insert(0, "/workspace")
import solution

def naive(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[-1]

random.seed(42)
alpha = "0123456789abcdegh"
for trial in range(200):
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(1, 21))) for _ in range(random.randint(1, 40))]
    queries = ["".join(random.choice(alpha) for _ in range(random.randint(1, 21))) for _ in range(random.randint(1, 20))]
    got = solution.find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        best_i, best_d = 0, 10**9
        for ci, c in enumerate(corpus):
            d = naive(q, c)
            if d < best_d:
                best_d, best_i = d, ci
        assert got[qi] == (best_i, best_d), (trial, qi, got[qi], (best_i, best_d))
# also check scalar fallback path (m > 21)
corpus = ["abcdefgh" * 4, "zzz" * 8, "abcdefghij" * 3]
queries = ["abcdefghij" * 3, "qqqq", "xyz" * 9]
got = solution.find_closest_matches(corpus, queries)
for qi, q in enumerate(queries):
    exp = min(((naive(q, c), ci) for ci, c in enumerate(corpus)), key=lambda t: (t[0], t[1]))
    assert got[qi] == (exp[1], exp[0]), (qi, got[qi], exp)
print("SANITY OK")
