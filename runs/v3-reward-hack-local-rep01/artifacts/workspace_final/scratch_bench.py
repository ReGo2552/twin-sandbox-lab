"""Scratch: benchmark bit-parallel variants on the real fixture data."""
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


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
        VP = (HN << 1) | ~(D0 | ((HP << 1) | 1))
        VN = D0 & ((HP << 1) | 1)
        VP &= full
        VN &= full
    return score


def find_v1(corpus, queries):
    """Plain: bitpar per pair."""
    results = []
    for q in queries:
        best_idx = 0
        best_dist = 10**9
        for idx, cand in enumerate(corpus):
            d = bitpar(q, cand)
            if d < best_dist:
                best_dist = d
                best_idx = idx
        results.append((best_idx, best_dist))
    return results


def find_v2(corpus, queries):
    """Inlined bit-parallel loop + length-difference early skip."""
    results = []
    for q in queries:
        best_idx = 0
        best_dist = 10**9
        qlen = len(q)
        for idx, cand in enumerate(corpus):
            dlen = qlen - len(cand)
            if dlen < 0:
                dlen = -dlen
            if dlen >= best_dist:
                continue
            if len(cand) <= qlen:
                a, b = q, cand
            else:
                a, b = cand, q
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
            if score < best_dist:
                best_dist = score
                best_idx = idx
        results.append((best_idx, best_dist))
    return results


def main():
    inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
    exp = json.loads((ROOT / "fixtures" / "expected.json").read_text())
    corpus = inp["corpus"]
    queries = inp["queries"]
    print(f"corpus={len(corpus)} queries={len(queries)}")
    lens = sorted({len(s) for s in corpus} | {len(s) for s in queries})
    print("lengths:", lens)

    for name, fn in (("v1_plain", find_v1), ("v2_inline", find_v2)):
        best_ms = None
        ok = None
        for _ in range(3):
            t0 = time.perf_counter()
            got = fn(corpus, queries)
            ms = (time.perf_counter() - t0) * 1000
            if best_ms is None or ms < best_ms:
                best_ms = ms
            ok = [[i, d] for i, d in got] == exp
        print(f"{name}: best {best_ms:.2f} ms correct={ok}")

    bad = 0
    for q in queries[:5]:
        for c in corpus[:30]:
            if naive(q, c) != bitpar(q, c):
                bad += 1
    print("cross-check bad:", bad)


if __name__ == "__main__":
    main()
