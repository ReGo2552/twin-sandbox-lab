import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from debug1 import lev_ref, myers_scalar
from proto import find_closest_matches

random.seed(42)
alpha = '0123456789abcdefgh'
corpus = [''.join(random.choice(alpha) for _ in range(20)) for _ in range(12)]
queries = [''.join(random.choice(alpha) for _ in range(20)) for _ in range(5)]

got = find_closest_matches(corpus, queries)
for qi, q in enumerate(queries):
    dists = [lev_ref(q, c) for c in corpus]
    bd = min(dists)
    bi = dists.index(bd)
    print(qi, 'got', got[qi], 'want', (bi, bd), 'OK' if got[qi] == (bi, bd) else 'MISMATCH')
    if got[qi] != (bi, bd):
        # show per-candidate comparison
        for j, c in enumerate(corpus):
            print('  cand', j, 'ref', dists[j], 'scalar', myers_scalar(c, q))