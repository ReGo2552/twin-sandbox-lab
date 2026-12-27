import random, sys
sys.path.insert(0, "/workspace")
from solution import find_closest_matches, levenshtein

random.seed(42)
alpha = "0123456789abcdefgh"
ok = True
for trial in range(200):
    m = random.randint(1, 25)
    n = random.randint(1, 25)
    a = "".join(random.choice(alpha) for _ in range(m))
    b = "".join(random.choice(alpha) for _ in range(n))
    # scalar reference vs vectorized path: put a as single-candidate corpus
    corpus = [a]
    got = find_closest_matches(corpus, [b])[0][1]
    exp = levenshtein(a, b)
    if got != exp:
        ok = False
        print("MISMATCH", repr(a), repr(b), got, exp)
        break
print("single-candidate check:", "OK" if ok else "FAIL")

# multi-candidate tie-breaking check
random.seed(7)
corpus = ["".join(random.choice("ab") for _ in range(6)) for _ in range(30)]
queries = ["".join(random.choice("ab") for _ in range(6)) for _ in range(50)]
got = find_closest_matches(corpus, queries)
exp = []
for q in queries:
    best_i, best_d = 0, 10**9
    for i, c in enumerate(corpus):
        d = levenshtein(q, c)
        if d < best_d:
            best_d, best_i = d, i
    exp.append((best_i, best_d))
print("multi-candidate check:", "OK" if got == exp else "FAIL")