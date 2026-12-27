"""Scratch v3: careful anti-diagonal derivation with tiny-case brute force.

Layout decision (to be verified):
- DP table D[0..n][0..n], answer D[n][n].
- Anti-diagonals s = i+j, s = 0..2n.
- Within diagonal s, process cells in order of DECREASING j (increasing i).
- Bit position for cell (i,j): p = j-1? or p = n-1-j? TBD by experiment.

We brute-force search for a recurrence of the form:
  D0 = f(X, prevVP)
  HP/HN = g(D0, prevVP, ...)
  nextVP = h(...)
by testing candidate formulas on tiny cases against full DP.
"""
import itertools
import random


def full_dp(q: str, c: str) -> list[list[int]]:
    n, m = len(q), len(c)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i
    for j in range(1, m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if q[i - 1] == c[j - 1] else 1
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + cost)
    return D


def rowwise_myers(q: str, c: str) -> int:
    """Verified row-wise Myers: pattern=c, text=q. (sanity reference)"""
    a, b = q, c
    m = len(b)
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
        VP = (HN << 1) | ~(D0 | ((HP << 1) | 1))
        VN = D0 & ((HP << 1) | 1)
        VP &= full
        VN &= full
    return score


def main():
    random.seed(1)
    # sanity: rowwise matches full DP
    bad = 0
    for _ in range(2000):
        n = random.randint(0, 8)
        q = "".join(random.choice("ab") for _ in range(n))
        m = random.randint(0, 8)
        c = "".join(random.choice("ab") for _ in range(m))
        D = full_dp(q, c)
        if D[n][m] != rowwise_myers(q, c):
            bad += 1
    print("rowwise sanity bad:", bad)

    # Now: explore anti-diagonal structure on n=m=2, alphabet {a,b}
    # Print D tables and diagonal slices to understand dependencies.
    q = "ab"
    c = "ba"
    D = full_dp(q, c)
    print("D for q=%r c=%r:" % (q, c))
    for row in D:
        print(row)
    # diagonals s=i+j:
    for s in range(5):
        cells = [(i, s - i) for i in range(max(0, s - 2), min(2, s) + 1)]
        print(f"s={s}: cells={[(i, j, D[i][j]) for i, j in cells]}")


if __name__ == "__main__":
    main()
