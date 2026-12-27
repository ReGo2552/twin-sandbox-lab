"""Scratch v2: anti-diagonal DP, packed multi-candidate, verified vs naive."""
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


def make_batch(corpus: list[str], W: int):
    """Precompute packed structures for a fixed corpus (all same length n)."""
    n = len(corpus[0])
    K = len(corpus)
    # QM[k][c] = bitmask of positions i in cand_k where cand_k[i] == c
    QM = []
    for cand in corpus:
        d = {}
        for i, ch in enumerate(cand):
            d[ch] = d.get(ch, 0) | (1 << i)
        QM.append(d)
    # QMbig[t] = OR_k QM[k][corpus_k[t]] << (k*W)   (unshifted, field-local)
    QMbig = []
    for t in range(n):
        v = 0
        for k in range(K):
            m = QM[k].get(corpus[k][t], 0)
            if m:
                v |= m << (k * W)
        QMbig.append(v)
    full = (1 << n) - 1
    full_big = 0
    for k in range(K):
        full_big |= full << (k * W)
    high_big = 0
    for k in range(K):
        high_big |= 1 << (k * W + n - 1)
    return n, K, W, QMbig, full_big, high_big


def batch_lev(q: str, pre) -> list[int]:
    n, K, W, QMbig, full_big, high_big = pre
    # S = packed X for current diagonal, field-local bits 0..n-1
    S = (QMbig[0] << (n - 1)) & full_big
    VPbig = 0
    for k in range(K):
        VPbig |= ((1 << n) - 1) << (k * W)
    scores = [0] * K  # D[t][t] tracked incrementally; start 0
    lowmask = (1 << n) - 1
    for t in range(n - 1):
        # next diagonal's X: S' = (S >> 1) | ((QMbig[t+1] << (n-2-t)) & full_big)
        S = (S >> 1) | ((QMbig[t + 1] << (n - 2 - t)) & full_big)
        D0 = (((S & VPbig) + VPbig) ^ VPbig) | S
        HP = D0 | VPbig
        HN = (~(D0 & HP) >> 1) & VPbig
        VPbig = ((HN << 1) | 1) & ~(D0 | HP)
        # score deltas at high bit per field
        hp_high = HP & high_big
        hn_high = HN & high_big
        # extract per-field bits: positions k*W + n-1
        # vectorized extraction via bytes is complex; do simple loop but cheap:
        # use format-based bit extraction
        for k in range(K):
            b = (k * W) + n - 1
            if (hp_high >> b) & 1:
                scores[k] += 1
            if (hn_high >> b) & 1:
                scores[k] -= 1
    return scores


def main():
    random.seed(7)
    alphabet = "abcdefgh"
    bad = 0
    for trial in range(200):
        n = random.randint(1, 10)
        q = "".join(random.choice(alphabet) for _ in range(n))
        K = random.randint(1, 6)
        corpus = ["".join(random.choice(alphabet) for _ in range(n)) for _ in range(K)]
        pre = make_batch(corpus, n + 2)
        got = batch_lev(q, pre)
        for c, g in zip(corpus, got):
            e = naive(q, c)
            if e != g:
                bad += 1
                if bad <= 5:
                    print(f"MISMATCH q={q!r} c={c!r} naive={e} batch={g}")
    print("bad =", bad)


if __name__ == "__main__":
    main()
