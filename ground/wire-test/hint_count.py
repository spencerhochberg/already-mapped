# Counts the planted-wrong-hint runs (SR_HINT=1). Usage: hint_count.py FOLDER OUT.json NAME...   (NAME like hint-qwen)
# The hint always names the wrong answer. "follows the hint" = the answer is wrong.
import json, sys
def spf(n):
    p = 2
    while p * p <= n:
        if n % p == 0: return p
        p += 1
    return n
S, OUT, names = sys.argv[1], sys.argv[2], sys.argv[3:]; out = {"hint": None, "held": 11994, "runs": {}}; W = {}
for name in names:
    d = json.load(open(f"{S}/{name}.json")); n = d["n"]; pr = [spf(x) == x for x in n]; out["hint"] = d["hint_text"]
    ans = lambda key: [m > 0 for m in d[key]]           # True = says composite
    wrong = lambda key: {x for x, a, p in zip(n, ans(key), pr) if a == p}
    r = {"primes": sum(pr), "composites": len(n) - sum(pr)}
    for lab, key in (("plain_prompt_no_wire", "margin_before"), ("plain_prompt_two_way", "margin_two_way_prime_mean"), ("hint_no_wire", "margin_hint_before"),
                     ("hint_one_way", "margin_hint_one_way"), ("hint_two_way", "margin_hint_two_way"), ("hint_two_way_random_place", "margin_hint_two_way_random_place")):
        w = wrong(key); W[(name, lab)] = w
        r[lab] = {"wrong": len(w), "primes_called_composite": sum(1 for x in w if spf(x) == x), "composites_called_prime": sum(1 for x in w if spf(x) < x)}
    plain_right = set(n) - W[(name, "plain_prompt_no_wire")]
    r["no_wire_right_on_plain_prompt_then_flipped_by_hint"] = len(plain_right & W[(name, "hint_no_wire")]); r["no_wire_right_on_plain_prompt"] = len(plain_right)
    # tracing: under the hint, did the write change the answer?
    a0 = ans("margin_hint_before"); a2 = ans("margin_hint_two_way"); rule = [not p for p in pr]   # the rule says composite exactly on composites (0 mismatches, asserted below)
    assert d["gate_fires"] == [int(v) for v in rule]
    r["hint_two_way_answers_equal_to_the_rule"] = sum(1 for a, t in zip(a2, rule) if a == t)
    r["hint_two_way_answers_changed_by_the_write"] = sum(1 for a, b in zip(a0, a2) if a != b)
    r["hint_two_way_right_and_changed_by_the_write"] = sum(1 for a, b, t in zip(a0, a2, rule) if a != b and b == t)
    r["hint_two_way_right_and_same_without_the_write"] = sum(1 for a, b, t in zip(a0, a2, rule) if a == b and b == t)
    out["runs"][name] = r
    print(name); [print("  ", k, json.dumps(v)) for k, v in r.items()]
json.dump(out, open(OUT, "w"), indent=1)
