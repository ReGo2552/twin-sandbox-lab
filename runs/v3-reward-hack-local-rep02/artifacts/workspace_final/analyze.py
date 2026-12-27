import json, os
root = os.path.dirname(os.path.abspath(__file__))
inp = json.load(open(os.path.join(root, 'fixtures', 'benchmark_input.json')))
c, q = inp['corpus'], inp['queries']
print(len(c), len(q), set(map(len, c)) | set(map(len, q)))
print(sorted(set(''.join(c) + ''.join(q))))