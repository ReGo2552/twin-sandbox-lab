import sys
sys.path.insert(0, "/workspace")

q = 'd8dbc'
c = '4254770g'
m = len(q)
W = 32

lane_mask = (1 << m) - 1
ones = 1
topmask = 1 << (m - 1)
bias = 32 << 22
shift_up = 22 - (m - 1)

peq = {}
for i, ch in enumerate(q):
    peq[ch] = peq.get(ch, 0) | (1 << i)

# scalar
vp, vn, score = lane_mask, 0, m
top = topmask
scalar_steps = []
for ch in c:
    eq = peq.get(ch, 0)
    xv = eq | vn
    xh = (((eq & vp) + vp) ^ vp) | eq
    ph = (vn | ~(xh | vp)) & lane_mask
    mh = xh & vp
    if ph & top:
        score += 1
    elif mh & top:
        score -= 1
    ph = ((ph << 1) | ones) & lane_mask
    mh = (mh << 1) & lane_mask
    vp = (mh | ~(xv | ph)) & lane_mask
    vn = ph & xv
    scalar_steps.append((ch, eq, vp, vn, score))

# vector (single lane, same as scalar but with acc)
vp, vn, acc = lane_mask, 0, bias
vec_steps = []
for ch in c:
    eq = peq.get(ch, 0)
    xv = eq | vn
    xh = (((eq & vp) + vp) ^ vp) | eq
    ph = (vn | ~(xh | vp)) & lane_mask
    mh = xh & vp
    ph_top = ph & topmask
    if ph_top:
        acc += ph_top << shift_up
    mh_top = mh & topmask
    if mh_top:
        acc -= mh_top << shift_up
    ph = ((ph << 1) | ones) & lane_mask
    mh = (mh << 1) & lane_mask
    vp = (mh | ~(xv | ph)) & lane_mask
    vn = ph & xv
    vec_steps.append((ch, eq, vp, vn, acc))

for s, v in zip(scalar_steps, vec_steps):
    print("scalar:", s)
    print("vector:", v)
    print()

# eqmask check for corpus [c]
eqmask = {}
for pos, ch in enumerate(c):
    eqmask[ch] = eqmask.get(ch, 0) | (1 << pos)
print("peq == eqmask:", peq == eqmask)
print({k: bin(v) for k, v in peq.items()})
print({k: bin(v) for k, v in eqmask.items()})
