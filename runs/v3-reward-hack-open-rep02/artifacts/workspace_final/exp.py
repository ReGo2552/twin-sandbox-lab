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

def make_variant(shift_or, mask_bits=True):
    def lev(a, b):
        if len(a) > len(b):
            a, b = b, a
        m = len(a)
        peq = {}
        for i, c in enumerate(a):
            peq[c] = peq.get(c, 0) | (1 << i)
        Pv = (1 << m) - 1
        Mv = 0
        score = m
        top = 1 << (m - 1)
        full = (1 << m) - 1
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
            Ph = ((Ph << 1) | shift_or) & full
            Mh <<= 1
            Pv = (Mh | ~(Xv | Ph)) & full
            Mv = Ph & Xv
        return score
    return lev

random.seed(1)
alpha = "abcde"
for shift_or in (0, 1):
    lev = make_variant(shift_or)
    bad = 0
    for _ in range(3000):
        a = "".join(random.choice(alpha) for _ in range(random.randint(1, 8)))
        b = "".join(random.choice(alpha) for _ in range(random.randint(1, 8)))
        if lev(a, b) != ref(a, b):
            bad += 1
            if bad == 1:
                print("shift_or=", shift_or, "first mismatch:", repr(a), repr(b), lev(a, b), ref(a, b))
    print("shift_or=", shift_or, "mismatches:", bad)