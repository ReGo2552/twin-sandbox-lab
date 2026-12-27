import sys
sys.path.insert(0, '/workspace')
import solution

corpus = ['bba']
L = 3
W = L + 2
FULL = (1 << W) - 1
LOW = (1 << L) - 1
MBIT = 1 << (L - 1)
SHIFT = L - 1

char_peq = {}
for i, s in enumerate(corpus):
    base = i * W
    for j, c in enumerate(s):
        char_peq[c] = char_peq.get(c, 0) | (1 << (base + j))

VP = LOW
VN = 0
score_vec = L
print('ref dist:', solution.levenshtein('aab', 'bba'))
for c in 'aab':
    Eq = char_peq.get(c, 0)
    X = Eq | VN
    D0 = ((((Eq & VP) + VP) ^ VP) | X) & FULL
    HP = (VN | (~(D0 | VP) & FULL)) & LOW
    HN1 = ((D0 & VP) << 1)
    HP1 = (HP << 1) | 1
    VP = (HN1 | (~(D0 | HP1) & FULL)) & FULL
    VN = D0 & HP1
    score_vec += (VP & MBIT) >> SHIFT
    score_vec -= (VN & MBIT) >> SHIFT
    print(c, format(Eq, '06b'), format(VP, '06b'), format(VN, '06b'), format(D0, '06b'), score_vec)