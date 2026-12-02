# Counts the two-way write runs (SR_TWOWAY=1): the compiled rule writes "has a factor" where it fires and a "prime"
# code where it is silent. Usage: two_way_count.py FOLDER (holding two-qwen.json, two-falcon.json).
import json, sys
def spf(n):
    p = 2
    while p * p <= n:
        if n % p == 0: return p
        p += 1
    return n
S = sys.argv[1]; out = {"held": 11994, "setups": {}}; W = {}
KEYS = [("before", "margin_before"), ("rule_pushes_toward_composite_only", "margin_compiled_gate"), ("two_way_none_code", "margin_two_way_none_code"),
        ("two_way_prime_mean", "margin_two_way_prime_mean"), ("two_way_prime_mean_random_place", "margin_two_way_prime_mean_random_place")]
G = {}
for k in ("qwen", "falcon"):
    d = json.load(open(f"{S}/two-{k}.json")); n = d["n"]; pr = [spf(x) == x for x in n]
    g = json.load(open(f"raw/20261201-gate-{k}.json"))
    G[k] = max(abs(a - b) for a, b in zip(d["margin_compiled_gate"], g["margin_compiled_gate"]))
    for name, key in KEYS:
        m = d[key]; w = {x for x, mm, p in zip(n, m, pr) if (mm > 0) == p}
        W[(k, name)] = w
        out["setups"].setdefault(name, {})[k] = {"wrong": len(w), "primes_called_composite": sum(1 for x, mm, p in zip(n, m, pr) if p and mm > 0), "composites_called_prime": sum(1 for x, mm, p in zip(n, m, pr) if not p and mm <= 0)}
    b = W[(k, "rule_pushes_toward_composite_only")]
    for name, _ in KEYS[2:]:
        out["setups"][name][k]["of_the_leftover_fixed"] = len(b - W[(k, name)]); out["setups"][name][k]["newly_wrong"] = len(W[(k, name)] - b)
for name, _ in KEYS: out["setups"][name]["both"] = len(W[("qwen", name)] & W[("falcon", name)])
out["rerun_max_margin_gap_vs_landed_gate_run"] = G
json.dump(out, open("results-two-way.json", "w"), indent=1)
for name, _ in KEYS: print(name, json.dumps(out["setups"][name]))
print(G)
