import random
import solution

random.seed(42)
alpha = "0123456789abcdef"
for trial in range(300):
    a = "".join(random.choice(alpha) for _ in range(random.randint(1, 12)))
    b = "".join(random.choice(alpha) for _ in range(random.randint(1, 12)))
    got = solution.levenshtein(a, b)
    # cross-check via reversed roles: compute myers distance using internal logic
    # build a single-query call
    res = solution.find_closest_matches([b], [a])
    idx, dist = res[0]
    assert dist == got, (a, b, got, dist)
print("OK: myers matches reference on 300 random pairs")