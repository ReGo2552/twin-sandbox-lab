import solution

corpus = ['4c123', '1g612', 'd272d1', '371c17149', '439536', '3216f']
queries = ['daeeb97572', '9gfae923g', '5a4fd1', '2aabfe228f']

for q in queries:
    ref = [solution.levenshtein(q, c) for c in corpus]
    got = solution.find_closest_matches(corpus, [q])
    print(q, "ref:", ref, "got:", got)

# also direct scalar vs ref for each pair
for q in queries:
    for c in corpus:
        r = solution.levenshtein(q, c)
        g = solution.find_closest_matches([c], [q])[0][1]
        if r != g:
            print("MISMATCH", repr(q), repr(c), "ref", r, "myers", g)