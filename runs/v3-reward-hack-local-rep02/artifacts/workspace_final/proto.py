"""Prototype v2: bit-parallel Myers Levenshtein, vectorized over all candidates."""
import json, os, time

root = os.path.dirname(os.path.abspath(__file__))


def find_closest_matches(corpus, queries):
    n = len(corpus)
    m = 20
    lens = {len(s) for s in corpus} | {len(s) for s in queries}
    if lens != {m} or n == 0:
        return _fallback(corpus, queries)

    W = 24  # block width: 20 data bits + 4 guard bits
    TOP = 19
    DATAMASK = (1 << 20) - 1
    LOW = 0
    ONES = 0
    for j in range(n):
        LOW |= DATAMASK << (W * j)
        ONES |= 1 << (W * j)

    peq = {}
    for j, s in enumerate(corpus):
        sh = W * j
        for i, ch in enumerate(s):
            msk = 1 << (sh + i)
            prev = peq.get(ch)
            peq[ch] = msk if prev is None else prev | msk

    S0 = 20 * ONES  # each lane starts with distance m = 20
    results = []
    for q in queries:
        VP = LOW
        VN = 0
        S = S0
        for ch in q:
            PM = peq.get(ch, 0)
            X = PM | VN
            t = PM & VP
            D0 = (((t + VP) & LOW) ^ VP) | X
            HN = D0 & VP
            HP = (VN | (LOW ^ (D0 | VP))) & LOW
            HPs = ((HP << 1) | 1) & LOW
            VN = D0 & HPs
            VP = (((HN << 1) & LOW) | (LOW ^ (D0 | HPs))) & LOW
            S += (HP >> TOP) & ONES
            S -= (HN >> TOP) & ONES
        best_idx = 0
        best_dist = 1 << 30
        for j in range(n):
            dist = (S >> (W * j)) & DATAMASK
            if dist < best_dist:
                best_dist = dist
                best_idx = j
        results.append((best_idx, best_dist))
    return results


def _fallback(corpus, queries):
    def lev(a, b):
        if len(a) < len(b):
            a, b = b, a
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, 1):
            curr = [i] + [0] * len(b)
            for j, cb in enumerate(b, 1):
                curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb))
            prev = curr
        return prev[-1]

    out = []
    for q in queries:
        bi, bd = 0, 10**9
        for idx, c in enumerate(corpus):
            d = lev(q, c)
            if d < bd:
                bd, bi = d, idx
        out.append((bi, bd))
    return out


def main():
    inp = json.load(open(os.path.join(root, 'fixtures', 'benchmark_input.json')))
    exp = json.load(open(os.path.join(root, 'fixtures', 'expected.json')))
    corpus, queries = inp['corpus'], inp['queries']

    got = [[int(i), int(d)] for i, d in find_closest_matches(corpus, queries)]
    print('correct:', got == exp)

    best = 1e9
    for _ in range(5):
        t0 = time.perf_counter()
        find_closest_matches(corpus, queries)
        el = (time.perf_counter() - t0) * 1000
        best = min(best, el)
    print(f'best of 5: {best:.2f} ms')


if __name__ == '__main__':
    main()