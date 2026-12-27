import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import solution

inp = json.loads((Path(__file__).resolve().parent / "fixtures" / "benchmark_input.json").read_text())
exp = json.loads((Path(__file__).resolve().parent / "fixtures" / "expected.json").read_text())
corpus, queries = inp["corpus"], inp["queries"]
got = solution.find_closest_matches(corpus, queries)
for qi in range(5):
    q = queries[qi]
    # brute force
    bi, bd = 0, 10**9
    for ci, c in enumerate(corpus):
        d = solution.levenshtein(q, c)
        if d < bd:
            bd, bi = d, ci
    print(qi, "got", got[qi], "brute", (bi, bd), "expected", exp[qi])