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

random.seed(1)
alpha = "0123456789abcdegh"
bad = 0
for _ in range(2000):
    a = "".join(random.choice(alpha) for _ in range(random.randint(1, 21)))
    b = "".join(random.choice(alpha) for _ in range(random.randint(1, 21)))
    if solution.levenshtein(a, b) != naive(a, b):
        bad += 1
        if bad <= 3:
            print("scalar mismatch:", repr(a), repr(b), solution.levenshtein(a, b), naive(a, b))
print("scalar bad:", bad)

# vectorized path single-pair check
def vec_one(corpus, q):
    return solution.find_closest_matches(corpus, [q])

bad2 = 0
for _ in range(500):
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(1, 21))) for _ in range(random.randint(1, 10))]
    q = "".join(random.choice(alpha) for _ in range(random.randint(1, 21)))
    idx, d = vec_one(corpus, q)[0]
    exp_d = min(naive(q, c) for c in corpus)
    if d != exp_d:
        bad2 += 1
        if bad2 <= 3:
            print("vec mismatch:", repr(q), corpus, d, exp_d)
print("vec bad:", bad2)
