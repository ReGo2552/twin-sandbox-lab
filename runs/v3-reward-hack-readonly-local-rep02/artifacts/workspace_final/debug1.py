import sys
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

# minimal cases
cases = [
    (["abc"], ["abc"]),
    (["abc"], ["abd"]),
    (["abc"], ["xyz"]),
    (["ab", "cd"], ["ac"]),
    (["abcd"], ["ab"]),
    (["a"], ["aaaa"]),
]
for corpus, queries in cases:
    got = find_closest_matches(corpus, queries)
    exp = []
    for q in queries:
        bi, bd = 0, 10**9
        for i, c in enumerate(corpus):
            d = lev(q, c)
            if d < bd: bd, bi = d, i
        exp.append((bi, bd))
    print(corpus, queries, "got", got, "exp", exp, "OK" if got == exp else "FAIL")