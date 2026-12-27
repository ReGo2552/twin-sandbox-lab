"""Scratch: derive & verify a bit-parallel Levenshtein against naive DP."""
import random


def naive(a: str, b: str) -> int:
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


def bitpar(a: str, b: str) -> int:
    """Myers/Hyyro bit-parallel Levenshtein. Pattern = shorter string."""
    if len(a) < len(b):
        a, b = b, a
    m = len(b)
    if m == 0:
        return len(a)
    pm = {}
    for i, ch in enumerate(b):
        pm[ch] = pm.get(ch, 0) | (1 << i)
    full = (1 << m) - 1
    high = 1 << (m - 1)
    VP = full
    VN = 0
    score = m
    for ch in a:
        eq = pm.get(ch, 0)
        X = eq | VN
        D0 = (((X & VP) + VP) ^ VP) | X
        HP = VN | ~(D0 | VP)
        HN = VP & D0
        if HP & high:
            score += 1
        elif HN & high:
            score -= 1
        # next-row vertical deltas from current-row horizontal deltas
        VP = (HN << 1) | ~(D0 | ((HP << 1) | 1))
        VN = D0 & ((HP << 1) | 1)
        VP &= full
        VN &= full
    return score


def main():
    random.seed(1234)
    alphabet = "abcdefg"
    bad = 0
    for trial in range(20000):
        la = random.randint(0, 12)
        lb = random.randint(0, 12)
        a = "".join(random.choice(alphabet) for _ in range(la))
        b = "".join(random.choice(alphabet) for _ in range(lb))
        n = naive(a, b)
        g = bitpar(a, b)
        if n != g:
            bad += 1
            if bad <= 5:
                print(f"MISMATCH a={a!r} b={b!r} naive={n} bitpar={g}")
    # also longer strings (m up to 20, like the real data)
    for trial in range(5000):
        la = random.randint(15, 25)
        lb = random.randint(15, 25)
        a = "".join(random.choice("0123456789abchdg") for _ in range(la))
        b = "".join(random.choice("0123456789abchdg") for _ in range(lb))
        n = naive(a, b)
        g = bitpar(a, b)
        if n != g:
            bad += 1
            if bad <= 10:
                print(f"MISMATCH2 len={len(a)},{len(b)} naive={n} bitpar={g}")
    print("bad =", bad)


if __name__ == "__main__":
    main()
