import random
import solution

random.seed(7)
alpha = "0123456789abcdefg"

# mixed lengths -> fallback path
for _ in range(200):
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(0, 10))) for _ in range(6)]
    queries = ["".join(random.choice(alpha) for _ in range(random.randint(0, 10))) for _ in range(4)]
    got = solution.find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        dists = [solution.levenshtein(q, c) for c in corpus]
        best_i = dists.index(min(dists))
        assert got[qi] == (best_i, dists[best_i]), (corpus, queries, got)
print("OK: mixed/empty lengths fallback matches reference")

# uniform multi-row fast path, longer strings
for _ in range(50):
    corpus = ["".join(random.choice(alpha) for _ in range(20)) for _ in range(30)]
    queries = ["".join(random.choice(alpha) for _ in range(20)) for _ in range(10)]
    got = solution.find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        dists = [solution.levenshtein(q, c) for c in corpus]
        best_i = dists.index(min(dists))
        assert got[qi] == (best_i, dists[best_i]), (qi, got[qi], best_i, dists[best_i])
print("OK: uniform 20-char multi-row fast path matches reference")