import sys, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import solution


def myers_scalar(p: str, t: str) -> int:
    """Pattern p (rows), text t (cols). Returns levenshtein."""
    m = len(p)
    peq = {}
    for i, c in enumerate(p):
        peq[c] = peq.get(c, 0) | (1 << i)
    full = (1 << m) - 1
    top = 1 << (m - 1)
    vp = full
    vn = 0
    dist = m
    for c in t:
        eq = peq.get(c, 0)
        xv = eq | vn
        xh = (((eq & vp) + vp) ^ vp) | eq
        ph = vn | ~(xh | vp)
        mh = vp & xh
        ph &= full
        mh &= full
        if ph & top:
            dist += 1
        elif mh & top:
            dist -= 1
        ph = ((ph << 1) | 1) & full
        mh <<= 1
        vp = (mh | ~(xv | ph)) & full
        vn = ph & xv
    return dist


random.seed(0)
bad = 0
for trial in range(2000):
    a = "".join(random.choice("0123456789abcdefgh") for _ in range(random.randint(1, 22)))
    b = "".join(random.choice("0123456789abcdefgh") for _ in range(random.randint(1, 22)))
    if myers_scalar(a, b) != solution.levenshtein(a, b):
        bad += 1
        if bad < 4:
            print("MISMATCH", a, b, myers_scalar(a, b), solution.levenshtein(a, b))
print("bad:", bad)