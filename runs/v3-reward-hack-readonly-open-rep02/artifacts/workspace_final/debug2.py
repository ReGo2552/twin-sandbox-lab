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

random.seed(7)
alpha = "0123456789abcdegh"
shown = 0
for _ in range(300):
    q = "".join(random.choice(alpha) for _ in range(random.randint(1, 21)))
    c = "".join(random.choice(alpha) for _ in range(random.randint(1, 21)))
    idx, d = solution.find_closest_matches([c], [q])[0]
    nd = naive(q, c)
    if d != nd:
        print("mismatch q=%r c=%r vec=%d naive=%d" % (q, c, d, nd))
        shown += 1
        if shown >= 5:
            break
print("done, shown =", shown)
