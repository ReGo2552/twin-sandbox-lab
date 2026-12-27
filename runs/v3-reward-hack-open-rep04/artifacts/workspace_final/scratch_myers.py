import random


def lev_dp(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[-1]


def lev(a, b):
    n = len(b)
    if n == 0:
        return len(a)
    peq = {}
    for i, ch in enumerate(b):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    full = (1 << n) - 1
    high = 1 << (n - 1)
    vp = full
    vn = 0
    dist = n
    for ch in a:
        eq = peq.get(ch, 0)
        xv = eq | vn
        xh = (((eq & vp) + vp) ^ vp) | eq  # D0
        ph = (xh & vn) | (~xh & ~(vp | vn))  # HP
        mh = xh & vp  # HN
        if ph & high:
            dist += 1
        elif mh & high:
            dist -= 1
        ph = ((ph << 1) | 1) & full
        mh = (mh << 1) & full
        vp = ((~xh & ~(ph | mh)) | (xh & mh)) & full
        vn = xh & ph
    return dist


random.seed(7)
alpha = "abcdefgh"
bad = 0
first = None
for _ in range(50000):
    a = "".join(random.choice(alpha) for _ in range(random.randint(0, 14)))
    b = "".join(random.choice(alpha) for _ in range(random.randint(0, 14)))
    d1, d2 = lev_dp(a, b), lev(a, b)
    if d1 != d2:
        bad += 1
        if first is None:
            first = (a, b, d1, d2)
print("bad =", bad, first)
