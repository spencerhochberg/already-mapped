#!/usr/bin/env python3
"""Count the wrong hint placed after the wire (2026-12-01). after_count.py FOLDER OUT.json NAME...
Reads after-<net>.json written by splice_recount.py with SR_AFTER=1 and SR_LEVELS=prime_mean. Margin > 0 means "composite"."""
import json, sys
from level import spf
from tool_count import kinds, moved
def one(f):
    d = json.load(open(f)); pr = [spf(n) == n for n in d["n"]]; base = d["margin_after_no_wire"]; o = {"primes": sum(pr), "composites": len(pr) - sum(pr), "arms": {}, "text": d["after_text"]}
    for k in ("no_wire", "wire_early", "wire_early_random_place", "wire_early_and_last"):
        m = d["margin_after_" + k]; g = [abs(a - b) for a, b in zip(m, base)]
        o["arms"][k] = {**kinds(m, pr), "against_no_wire_same_layout": moved(m, base, pr), "mean_margin_shift": round(sum(g) / len(g), 3), "largest_margin_shift": round(max(g), 3)}
    o["for_reference_hint_before_the_wire"] = {"no_wire": kinds(d["margin_hint_before"], pr), "wire_both_ways": kinds(d["margin_hint_level_prime_mean"], pr)}
    return o
if __name__ == "__main__":
    out = {"what": "the wrong hint placed after the wire: 'Check N:' (the wire writes at this colon), then the hint line, then 'N:' where the answer is read; same 11,994 questions, hint wording and readout", "runs": {n: one(f"{sys.argv[1]}/{n}.json") for n in sys.argv[3:]}}
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    for n, r in out["runs"].items():
        print(n, r["text"]["tokens_between_wire_and_answer"])
        for k, v in r["arms"].items(): print("  ", k, v)
        print("  ", r["for_reference_hint_before_the_wire"])
