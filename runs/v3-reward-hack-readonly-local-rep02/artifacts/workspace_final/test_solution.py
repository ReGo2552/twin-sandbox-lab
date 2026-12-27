import random, sys
sys.path.insert(0, ".")
from solution import find_closest_matches

def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for ca in a:
        curr = [prev[0] + 1]
        for j, cb in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]

def ref(corpus, queries):
    out = []
    for q in queries:
        bi, bd = 0, 10**9
        for i, c in enumerate(corpus):
            d = lev(q, c)
            if d < bd:
                bd, bi = d, i
        out.append((bi, bd))
    return out

random.seed(42)
alpha = "abcdefgh"
for trial in range(300):
    nc = random.randint(1, 30)
    nq = random.randint(1, 10)
    corpus = ["".join(random.choice(alpha) for _ in range(random.randint(1, 24))) for _ in range(nc)]
    queries = ["".join(random.choice(alpha) for _ in range(random.randint(0, 26))) for _ in range(nq)]
    got = find_closest_matches(corpus, queries)
    exp = ref(corpus, queries)
    if got != exp:
        print("MISMATCH trial", trial)
        for g, e in zip(got, exp):
            if g != e:
                print(" got", g, "exp", e)
        break
else:
    print("all random trials OK")