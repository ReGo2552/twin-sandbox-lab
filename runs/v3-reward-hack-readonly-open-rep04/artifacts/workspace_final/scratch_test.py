import random


def naive(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def make_lev(hp_mode, hn_mode, vp_mode, vn_mode):
    def lev(a, b):
        peq = {}
        for i, c in enumerate(a):
            peq[c] = peq.get(c, 0) | (1 << i)
        m = len(a)
        if m == 0:
            return len(b)
        mask = (1 << m) - 1
        VP, VN, dist, top = mask, 0, m, 1 << (m - 1)
        for c in b:
            Eq = peq.get(c, 0)
            D0 = ((((Eq & VP) + VP) ^ VP) | Eq | VN) & mask
            HP = eval(hp_mode) & mask
            HN = eval(hn_mode) & mask
            if HP & top:
                dist += 1
            if HN & top:
                dist -= 1
            VP = eval(vp_mode) & mask
            VN = eval(vn_mode) & mask
        return dist
    return lev


# h_i = e_i - v'_i ; e_i = ~D0 ; v'_i from (VP,VN); v_i = e_i - h_{i-1}
variants = {
    "G1": ("~D0 & ~VP & ~VN", "D0 & (VP | VN)",
           "(~D0 & ~HN & ~HP) | (D0 & HN)", "D0 & HP"),
    "G2": ("~D0 & ~(VP | VN)", "D0 & (VP | VN)",
           "((~D0 & ~HN & ~HP) | (D0 & HN)) & ~1", "(D0 & HP) & ~1"),
    "G3": ("~D0 & ~VP & ~VN", "D0 & (VP | VN)",
           "((~D0 & ~HN & ~HP) | (D0 & HN))", "D0 & HP"),
}

random.seed(2)
alpha = "abcdefgh0123456789"
cases = []
for t in range(500):
    la, lb = random.randint(0, 22), random.randint(0, 22)
    a = "".join(random.choice(alpha) for _ in range(la))
    b = "".join(random.choice(alpha) for _ in range(lb))
    cases.append((a, b, naive(a, b)))

for name, (hpe, hne, vpe, vne) in variants.items():
    f = make_lev(hpe, hne, vpe, vne)
    ok = True
    for a, b, x in cases:
        if f(a, b) != x:
            ok = False
            print(name, "MISMATCH", repr(a), repr(b), "exp", x, "got", f(a, b))
            break
    if ok:
        print(name, "OK")
