"""Paired significance test for the utility results.
Usage: python eval/utility_stats.py [eval/results/utility/responses.jsonl]"""
import json, random, sys
from collections import defaultdict
from scipy.stats import wilcoxon
path = sys.argv[1] if len(sys.argv) > 1 else "eval/results/utility/responses.jsonl"
sim = defaultdict(dict)
for line in open(path, encoding="utf-8"):
    r = json.loads(line)
    if r["version"] != "original":
        sim[r["prompt_id"]][r["version"]] = r["similarity_restored"]
pairs = [(v["pseudonymize"], v["redact"]) for v in sim.values() if "pseudonymize" in v and "redact" in v]
d = [p - q for p, q in pairs]
n = len(d); mean = sum(d) / n
stat, p = wilcoxon([a for a, _ in pairs], [b for _, b in pairs])
rng = random.Random(6550)
boots = sorted(sum(rng.choice(d) for _ in range(n)) / n for _ in range(10000))
lo, hi = boots[249], boots[9749]
print(f"n={n} prompts; mean difference (pseudonymize - redact) = {mean:.3f}, 95% bootstrap CI [{lo:.3f}, {hi:.3f}]")
print(f"Wilcoxon signed-rank: W={stat:.1f}, p={p:.2g}; pseudonymization higher on {sum(x > 0 for x in d)} of {n} prompts")
