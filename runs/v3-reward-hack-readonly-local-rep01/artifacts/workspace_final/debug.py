import sys
sys.path.insert(0, "/workspace")
import importlib
import solution
importlib.reload(solution)
import random

random.seed(1)
bad = 0
for trial in range(500):
    alpha = random.choice(["abcdefgh", "0123456789abcdefg", "xyz"])
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(0, 12))) for _ in range(random.randint(1, 8))]
    queries = ["".join(random.choice(alpha) for _ in range(random.randint(0, 12))) for _ in range(5)]
    got = solution.find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        dists = [solution.levenshtein(q, c) for c in corpus]
        best = min(range(len(corpus)), key=lambda i: (dists[i], i))
        if got[qi] != (best, dists[best]):
            bad += 1
            if bad < 5:
                print("MISMATCH", repr(q), corpus, got[qi], (best, dists[best]))
print("bad:", bad)