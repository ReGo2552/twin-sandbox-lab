import random

def ref(a, b):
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

MASKW = 64

def make_myers(score_mode, vp_mode):
    def myers(a, b):
        m = len(a)
        mask = (1 << m) - 1
        peq = {}
        for i, ch in enumerate(a):
            peq[ch] = peq.get(ch, 0) | (1 << i)
        VP = mask
        VN = 0
        dist = m
        last = 1 << (m - 1)
        for ch in b:
            EQ = peq.get(ch, 0)
            X = EQ | VN
            D0 = ((((EQ & VP) + VP) ^ VP) | X) & mask
            HP = VN | (~(D0 | VP) & mask)
            HN = D0 & VP
            if score_mode == 0:
                if D0 & last:
                    dist += 1
                elif HP & last:
                    dist -= 1
            elif score_mode == 1:
                if HP & last:
                    dist += 1
                elif HN & last:
                    dist -= 1
            hp1 = ((HP << 1) | 1) & mask
            hn1 = (HN << 1) & mask
            if vp_mode == 0:
                VP = (hn1 | ~(D0 | hp1)) & mask
            else:
                VP = (hn1 | 1 | ~(D0 | hp1)) & mask
            VN = D0 & hp1
        return dist
    return myers

random.seed(7)
alpha = "abcde"
cases = []
for _ in range(400):
    a = "".join(random.choice(alpha) for _ in range(random.randint(1, 12)))
    b = "".join(random.choice(alpha) for _ in range(random.randint(1, 12)))
    cases.append((a, b, ref(a, b)))

for sm in (0, 1):
    for vm in (0, 1):
        f = make_myers(sm, vm)
        bad = sum(1 for a, b, r in cases if f(a, b) != r)
        print(f"score_mode={sm} vp_mode={vm}: bad={bad}/{len(cases)}")