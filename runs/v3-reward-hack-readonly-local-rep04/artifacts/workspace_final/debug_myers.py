import random

ALPHA = "0123456789abcdef"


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


def myers(pat, text, carry_one):
    m = len(pat)
    mask = (1 << m) - 1
    top = 1 << (m - 1)
    peq = {}
    for i, ch in enumerate(pat):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    vp, vn, score = mask, 0, m
    for ch in text:
        eq = peq.get(ch, 0)
        x = eq | vn
        d0 = ((((x & vp) + vp) ^ vp) | x) & mask
        hp = vn | ~(d0 | vp)
        hn = d0 & vp
        x = ((hp << 1) | carry_one) & mask
        vn = x & d0
        vp = ((hn << 1) | ~(d0 | x)) & mask
        if hp & top:
            score += 1
        elif hn & top:
            score -= 1
    return score


random.seed(1)
for carry in (0, 1):
    ok = True
    for _ in range(2000):
        a = "".join(random.choice(ALPHA) for _ in range(random.randint(1, 14)))
        b = "".join(random.choice(ALPHA) for _ in range(random.randint(1, 14)))
        if myers(a, b, carry) != ref(a, b):
            ok = False
            print("carry", carry, "FAIL", repr(a), repr(b), myers(a, b, carry), ref(a, b))
            break
    print("carry =", carry, "->", "OK" if ok else "FAIL")