"""Parallel brute force: python3 bf.py json qnum"""
import sys, json
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
sys.path.insert(0, ".")
import verify
data = json.load(open(sys.argv[1]))
q = data["questionsHe"][int(sys.argv[2]) - 1]
gen = list(verify.gap_combos(q) if q["type"] == "gapselect" else verify.cloze_combos(q))
with ThreadPoolExecutor(12) as ex:
    outs = list(ex.map(lambda t: verify.run(t[1]), gen))
matches = [g[0] for g, o in zip(gen, outs) if o == q["output"]]
print(len(gen), "combos; matches:", matches, "; answer:", gen[0][2])
print("OK" if len(matches) == 1 and matches[0] == gen[0][2] else "!!! PROBLEM")
c = Counter(o if not o.startswith("COMPILE") else "COMPILE ERROR" for o in outs)
for o, n in c.most_common(8): print(n, repr(o))
