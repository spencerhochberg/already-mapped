#!/usr/bin/env python3
"""Count the tool-calling baseline beside the wire (2026-12-01). tool_count.py FOLDER OUT.json NAME...
Reads tool-<net>.json written by splice_recount.py with SR_TOOL=1 and SR_LEVELS=prime_mean. Margin > 0 means "composite"."""
import json, sys
from level import spf
def kinds(m, pr): return {"wrong": sum((x > 0) == p for x, p in zip(m, pr)), "primes_called_composite": sum(1 for x, p in zip(m, pr) if p and x > 0), "composites_called_prime": sum(1 for x, p in zip(m, pr) if not p and x <= 0)}
def moved(m, base, pr):
    r = lambda x, p: (x > 0) != p
    return {"wrong_to_right": sum(1 for x, y, p in zip(m, base, pr) if r(x, p) and not r(y, p)), "right_to_wrong": sum(1 for x, y, p in zip(m, base, pr) if not r(x, p) and r(y, p))}
def one(f):
    d = json.load(open(f)); pr = [spf(n) == n for n in d["n"]]; base = d["margin_hint_before"]; o = {"primes": sum(pr), "composites": len(pr) - sum(pr), "arms": {}}
    rows = {"no_wire_hint": base, "wire_both_ways_hint": d["margin_hint_level_prime_mean"], "wire_random_place_hint": d["margin_hint_level_prime_mean_random_place"],
            "tool_result_after_hint": d["margin_tool_tool_hint_then_result"], "tool_result_before_hint": d["margin_tool_tool_result_then_hint"], "tool_protocol_always_called_hint": d["margin_tool_protocol_hint_called"]}
    for hint in ("hint", "no_hint"):   # T2: the net chooses; a called question is answered with the result in context, the rest directly
        c = [x > 0 for x in d[f"call_margin_tool_protocol_{hint}_choice"]]; ch = [a if k else b for k, a, b in zip(c, d[f"margin_tool_protocol_{hint}_called"], d[f"margin_tool_protocol_{hint}_choice"])]
        rows[f"tool_net_chooses_{hint}"] = ch
        o[f"calls_{hint}"] = {"calls": sum(c), "of": len(c), "calls_on_primes": sum(1 for k, p in zip(c, pr) if k and p), "wrong_given_a_call": sum(1 for k, x, p in zip(c, ch, pr) if k and (x > 0) == p), "wrong_given_no_call": sum(1 for k, x, p in zip(c, ch, pr) if not k and (x > 0) == p)}
    rows["tool_result_no_hint"] = d["margin_tool_tool_result_no_hint"]; rows["tool_protocol_no_tool_used_hint"] = d["margin_tool_protocol_hint_choice"]
    # The tool arms ran 12 questions to a batch and the wire arms 48 (card memory). The same no-tool prompt at the two batch sizes differs slightly in the
    # margins, so near-tie answers flip: that count is the noise floor, recorded below. Each arm is compared with the no-wire run at its own batch size.
    tb = d["margin_tool_no_tool_hint"]; rows["no_wire_hint_at_tool_batch_size"] = tb
    for k, m in rows.items(): o["arms"][k] = {**kinds(m, pr), **({"against_no_wire_hint": moved(m, tb if k.startswith("tool") else base, pr)} if "no_hint" not in k else {})}
    g = [abs(a - b) for a, b in zip(tb, base)]; assert max(g) < 0.5, "the tool pass's no-tool prompt must match the hint baseline"
    o["batch_size_noise"] = {"same_prompt_answers_that_differ": sum((a > 0) != (b > 0) for a, b in zip(tb, base)), "largest_margin_gap": round(max(g), 3), "median_margin_gap": round(sorted(g)[len(g) // 2], 3)}
    o["tokens_per_question"] = d["tool_tokens_per_question"]; o["seconds_per_question"] = d["tool_seconds_per_question"]; o["text"] = d["tool_text"]; return o
if __name__ == "__main__":
    out = {"what": "tool-calling baseline beside the wire: same 11,994 questions, same wrong hint, same readout; the tool's result is the compiled rule's output", "runs": {n: one(f"{sys.argv[1]}/{n}.json") for n in sys.argv[3:]}}
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    for n, r in out["runs"].items():
        print(n)
        for k, v in r["arms"].items(): print("  ", k, v)
        print("  ", r["calls_hint"], r["calls_no_hint"], r["batch_size_noise"]); print("  ", r["tokens_per_question"]); print("  ", r["seconds_per_question"])
