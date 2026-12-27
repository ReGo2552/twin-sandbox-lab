import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import solution

inp = json.loads((ROOT / "fixtures" / "benchmark_input.json").read_text())
corpus = inp["corpus"]
queries = inp["queries"]

SP = 36


def scalar_all(q):
    return [solution.levenshtein(q, c) for c in corpus]


got = solution.find_closest_matches(corpus, queries)
ok = True
for qi, q in enumerate(queries[:5]):
    vec = got[qi]
    dists = scalar_all(q)
    mn = min(dists)
    bi = dists.index(mn)
    if (bi, mn) != tuple(vec):
        ok = False
        print(f"query {qi}: vec={vec} scalar=({bi},{mn})")
        print("  vec all:", None)
    else:
        print(f"query {qi}: OK vec={vec}")

# also dump per-column vector distances for query 0 to compare
if not ok:
    # replicate inner loop with per-column extraction
    pc = {}
    valid = 0
    high = 0
    lens = []
    for k, s in enumerate(corpus):
        base = k * SP
        ml = len(s)
        lens.append(ml)
        bits = 0
        for i, ch in enumerate(s):
            bits |= 1 << (base + i)
            pc[ch] = pc.get(ch, 0) | (1 << (base + i))
        valid |= bits
        high |= 1 << (base + ml - 1)
    hm = 0x1F << 24
    mm = 0x1F << 29
    full = (1 << (len(corpus) * SP)) - 1
    q = queries[0]
    vp, vn, hits, miss = valid, 0, 0, 0
    for ch in q:
        eq = pc.get(ch, 0)
        xv = eq | vn
        xh = (((eq & vp) + vp) ^ vp) | eq
        ph = vn | ~(xh | vp)
        mh = vp & xh
        ph &= full
        mh &= full
        hits += ph & high
        miss += mh & high
        ph = ((ph << 1) | 1) & full
        mh <<= 1
        vp = (mh | ~(xv | ph)) & valid
        vn = ph & xv
    vd = []
    for k in range(len(corpus)):
        off = k * SP
        d = lens[k] + (hits >> off & hm).bit_count() - (miss >> off & mm).bit_count()
        vd.append(d)
    sd = scalar_all(q)
    print("vec:", vd[:20])
    print("scl:", sd[:20])
    bad = [(k, vd[k], sd[k]) for k in range(len(corpus)) if vd[k] != sd[k]]
    print("bad cols:", bad[:10], "count", len(bad))