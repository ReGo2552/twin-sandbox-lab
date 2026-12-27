import random
from solution import find_closest_matches, levenshtein

random.seed(42)
alpha = "0123456789abcdefgh"
for trial in range(20):
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(15, 25))) for _ in range(random.randint(1, 60))]
    queries = ["".join(random.choice(alpha) for _ in range(random.randint(15, 25))) for _ in range(random.randint(1, 30))]
    got = find_closest_matches(corpus, queries)
    for qi, q in enumerate(queries):
        bi, bd = 0, 10**9
        for ci, c in enumerate(corpus):
            d = levenshtein(q, c)
            if d < bd:
                bd, bi = d, ci
        assert got[qi] == (bi, bd), (trial, qi, got[qi], (bi, bd))
print("random correctness OK")