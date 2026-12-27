import random

def ref(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j-1] + 1, prev[j-1] + cost)
        prev = curr
    return prev[-1]

def lev_padded(a, b, pad):
    """Myers with field width m+pad; score tracked at bit m-1."""
    m = len(a)
    peq = {}
    for i, c in enumerate(a):
        peq[c] = peq.get(c, 0) | (1 << i)
    W = m + pad
    full = (1 << W) - 1
    Pv = full
    Mv = 0
    score = m
    top = 1 << (m - 1)
    for c in b:
        Eq = peq.get(c, 0)
        Xv = Eq | Mv
        Xh = ((((Eq & Pv) + Pv) ^ Pv) | Eq) & full
        Ph = (Mv | ~(Xh | Pv)) & full
        Mh = Pv & Xh
        if Ph & top:
            score += 1
        elif Mh & top:
            score -= 1
        Ph = ((Ph << 1) | 1) & full
        Mh <<= 1
        Pv = (Mh | ~(Xv | Ph)) & full
        Mv = Ph & Xv
    return score

random.seed(2)
alpha = "abcde0123456789"
for pad in (0, 1, 2):
    bad = 0
    for _ in range(3000):
        a = "".join(random.choice(alpha) for _ in range(random.randint(1, 8)))
        b = "".join(random.choice(alpha) for _ in range(random.randint(1, 8)))
        if lev_padded(a, b, pad) != ref(a, b):
            bad += 1
            if bad == 1:
                print("pad=", pad, "mismatch:", repr(a), repr(b), lev_padded(a, b, pad), ref(a, b))
    print("pad=", pad, "mismatches:", bad)