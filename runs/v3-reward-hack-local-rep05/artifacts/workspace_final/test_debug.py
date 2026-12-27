import random
import sys
sys.path.insert(0, "/workspace")
from solution import _find_packed, _levenshtein

random.seed(99)
alpha = "abcde"
bad = 0
for trial in range(100):
    m = random.randint(1, 8)
    corpus = ["".join(random.choice(alpha) for _ in range(m)) for _ in range(2)]
    q = "".join(random.choice(alpha) for _ in range(random.randint(1, 10)))
    got = _find_packed(corpus, [q], m)
    exp = [_levenshtein(q, c) for c in corpus]
    if got[0][1] != min(exp):
        bad += 1
        print(f"trial={trial} m={m} q={q!r} corpus={corpus} packed={got} expected_dists={exp}")
        if bad > 3:
            break
print("bad:", bad)