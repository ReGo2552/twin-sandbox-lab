import sys
sys.path.insert(0, "/workspace")

a = "kitten"   # pattern
b = "sitting"  # text

# DP rows
prev = list(range(len(b) + 1))
rows = [prev[:]]
for i, ca in enumerate(a, 1):
    curr = [i] + [0] * len(b)
    for j, cb in enumerate(b, 1):
        cost = 0 if ca == cb else 1
        curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
    prev = curr
    rows.append(curr[:])

# bit-parallel
PM = {}
for i, ch in enumerate(a):
    PM[ch] = PM.get(ch, 0) | (1 << i)
m = len(a)
VP = (1 << m) - 1
VN = 0
dist = m
mask = 1 << (m - 1)
print("init", bin(VP), bin(VN), dist, "dp row:", rows[0])
for j, ch in enumerate(b, 1):
    eq = PM.get(ch, 0)
    d0 = (((eq & VP) + VP) ^ VP) | eq | VN
    hp = VN | ~(d0 | VP)
    hn = d0 & VP
    if hp & mask:
        dist += 1
    elif hn & mask:
        dist -= 1
    hp = ((hp << 1) | 1) & ((1 << m) - 1)
    hn = (hn << 1) & ((1 << m) - 1)
    VP = (hn | ~(d0 | hp)) & ((1 << m) - 1)
    VN = d0 & hp
    print(f"col {ch}: d0={bin(d0)} hp={bin(hp)} hn={bin(hn)} VP={bin(VP)} VN={bin(VN)} dist={dist} dp row={rows[j]}")
print("final", dist, "expected", rows[-1][-1])