import random


def columns(a, b):
    """True DP matrix; returns list of (vp, vn) per column j (after processing a[:j])."""
    n = len(b)
    # D[i][j]
    D = [[0] * (len(a) + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i
    for j in range(1, len(a) + 1):
        D[0][j] = j
        for i in range(1, n + 1):
            cost = 0 if a[j - 1] == b[i - 1] else 1
            D[i][j] = min(D[i - 1][j - 1] + cost, D[i - 1][j] + 1, D[i][j - 1] + 1)
    out = []
    for j in range(len(a) + 1):
        vp = vn = 0
        for i in range(1, n + 1):
            d = D[i][j] - D[i - 1][j]
            if d == 1:
                vp |= 1 << (i - 1)
            elif d == -1:
                vn |= 1 << (i - 1)
        out.append((vp, vn, D[n][j]))
    return out


def lev_trace(a, b):
    n = len(b)
    peq = {}
    for i, ch in enumerate(b):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    full = (1 << n) - 1
    high = 1 << (n - 1)
    vp = full
    vn = 0
    dist = n
    trace = [(vp, vn, dist)]
    for ch in a:
        eq = peq.get(ch, 0)
        xv = eq | vn
        xh = (((eq & vp) + vp) ^ vp) | eq
        ph = (xh & vn) | (~xh & ~(vp | vn))
        mh = xh & vp
        if ph & high:
            dist += 1
        elif mh & high:
            dist -= 1
        ph = ((ph << 1) | 1) & full
        mh = (mh << 1) & full
        vp = ((~xh & ~(ph | mh)) | (xh & mh)) & full
        vn = xh & ph
        trace.append((vp, vn, dist))
    return trace


a, b = "beh", "bh"
true = columns(a, b)
got = lev_trace(a, b)
for j, ((tvp, tvn, td), (gvp, gvn, gd)) in enumerate(zip(true, got)):
    mark = "" if (tvp, tvn, td) == (gvp, gvn, gd) else "  <-- MISMATCH"
    print(f"col {j}: true vp={tvp:0{len(b)}b} vn={tvn:0{len(b)}b} d={td} | got vp={gvp:0{len(b)}b} vn={gvn:0{len(b)}b} d={gd}{mark}")
