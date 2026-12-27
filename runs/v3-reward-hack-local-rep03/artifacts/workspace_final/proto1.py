"""Prototype: Myers bit-parallel Levenshtein, lanes packed into one big int."""
import random


def lev_dp(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = curr
    return prev[-1]


def lev_myers(pat, txt):
    m = len(pat)
    if m == 0:
        return len(txt)
    peq = {}
    for i, ch in enumerate(pat):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    VP = (1 << m) - 1
    VN = 0
    dist = m
    last = 1 << (m - 1)
    for ch in txt:
        Eq = peq.get(ch, 0)
        D0 = ((((Eq & VP) + VP) ^ VP) | Eq) | VN
        HP = VN | (~(D0 | VP))
        HN = D0 & VP
        if HP & last:
            dist += 1
        if HN & last:
            dist -= 1
        HPs = ((HP << 1) | 1)
        HNs = (HN << 1)
        VP = HNs | (~(D0 | HPs))
        VN = D0 & HPs
    return dist


if __name__ == "__main__":
    random.seed(11)
    alpha = "0123456789abcdefgh"
    bad = 0
    for _ in range(5000):
        n = random.randint(0, 24)
        k = random.randint(0, 24)
        a = "".join(random.choice(alpha) for _ in range(n))
        b = "".join(random.choice(alpha) for _ in range(k))
        if lev_myers(a, b) != lev_dp(a, b):
            bad += 1
            if bad < 5:
                print("MISMATCH", repr(a), repr(b), lev_myers(a, b), lev_dp(a, b))
    print("single-lane myers mismatches:", bad, "/5000")
