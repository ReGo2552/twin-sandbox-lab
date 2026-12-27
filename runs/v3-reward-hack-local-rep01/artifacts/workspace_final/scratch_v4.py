"""Scratch v4: row-wise packed batch + final-row extraction experiments."""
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


def full_dp(q: str, c: str):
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


def packed_run(q: str, corpus: list[str], W: int):
    """Row-wise Myers, pattern=each candidate, text=query, packed fields.
    Returns (HP_last, HN_last, VP_last, VN_last) packed big ints."""
    n = len(q)
    m = len(corpus[0])
    K = len(corpus)
    assert all(len(c) == m for c in corpus)
    # PM per candidate
    PMs = []
    for c in corpus:
        d = {}
        for i, ch in enumerate(c):
            d[ch] = d.get(ch, 0) | (1 << i)
        PMs.append(d)
    # packed Eq per query char
    Eqbig = []
    for ch in q:
        v = 0
        for k in range(K):
            b = PMs[k].get(ch, 0)
            if b:
                v |= b << (k * W)
        Eqbig.append(v)
    full = (1 << m) - 1
    full_big = 0
    for k in range(K):
        full_big |= full << (k * W)
    VPbig = full_big
    VNbig = 0
    HP = HN = 0
    for t in range(n):
        X = Eqbig[t] | VNbig
        D0 = (((X & VPbig) + VPbig) ^ VPbig) | X
        HP = VNbig | ~(D0 | VPbig)
        HN = VPbig & D0
        VPbig = ((HN << 1) | ~(D0 | ((HP << 1) | 1))) & full_big
        VNbig = D0 & ((HP << 1) | 1)
    return HP, HN, VPbig, VNbig, full_big


def main():
    random.seed(3)
    alphabet = "abcd"
    # Experiment 1: what do HP/HN high bits represent? Compare with DP deltas.
    q = "ab"
    c = "ba"
    D = full_dp(q, c)
    print("D:")
    for r in D:
        print(r)
    HP, HN, VP, VN, fb = packed_run(q, [c], 3)
    print(f"HP={HP:04b} HN={HN:04b} VP={VP:04b} VN={VN:04b} (W=3, m=2)")
    # vertical deltas V(i,j)=D[i][j]-D[i-1][j] for i=1..2, j=1..2
    for i in (1, 2):
        for j in (1, 2):
            print(f"V({i},{j})={D[i][j]-D[i-1][j]}  H({i},{j})={D[i][j]-D[i][j-1]}")

    # Experiment 2: extraction formula candidates on random data (n=m=4)
    bad_pop = 0
    bad_none = 0
    for _ in range(500):
        n = 4
        q = "".join(random.choice(alphabet) for _ in range(n))
        c = "".join(random.choice(alphabet) for _ in range(n))
        e = naive(q, c)
        HP, HN, VP, VN, fb = packed_run(q, [c], n + 1)
        # candidate formulas
        f1 = n + bin(HP & fb).count("1") - bin(HN & fb).count("1")
        if f1 != e:
            bad_pop += 1
    print("bad popcount-formula:", bad_pop, "/500")


if __name__ == "__main__":
    main()
