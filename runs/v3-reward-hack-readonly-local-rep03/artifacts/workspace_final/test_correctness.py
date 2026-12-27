"""Randomized correctness check: vectorized fast path vs reference DP."""
import random
import sys

sys.path.insert(0, '/workspace')
import solution


def ref(corpus, queries):
    out = []
    for q in queries:
        bi, bd = 0, 10**9
        for i, c in enumerate(corpus):
            d = solution.levenshtein(q, c)
            if d < bd:
                bi, bd = i, d
        out.append((bi, bd))
    return out


random.seed(1234)
fails = 0
for trial in range(300):
    alpha = random.choice(['ab', '01', '01ab', 'abcdefgh0123456789'])
    L = random.randint(1, 30)
    n = random.randint(1, 40)
    nq = random.randint(1, 10)
    corpus = [''.join(random.choice(alpha) for _ in range(L)) for _ in range(n)]
    queries = [''.join(random.choice(alpha) for _ in range(random.choice([L, L, random.randint(1, 30)]))) for _ in range(nq)]
    got = solution.find_closest_matches(corpus, queries)
    exp = ref(corpus, queries)
    if got != exp:
        fails += 1
        print('MISMATCH trial', trial, 'L=', L, 'alpha=', alpha)
        for k, (g, e) in enumerate(zip(got, exp)):
            if g != e:
                print(' q%d=%r got=%s exp=%s' % (k, queries[k], g, e))
        if fails > 3:
            break

# mixed-length corpus (fallback path)
corpus = ['abc', 'ab', 'abcde', 'zz']
queries = ['abc', 'z', 'abcd']
got = solution.find_closest_matches(corpus, queries)
exp = ref(corpus, queries)
print('mixed-length ok:', got == exp, got, exp)
print('FAILURES:', fails)