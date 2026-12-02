import json, collections, sys
S = sys.argv[1]
P = (2, 3, 5, 7); bits = lambda n: tuple(int(n % p == 0) for p in P)
RUNS = [("qwen", 0, f"{S}/swap-qwen.json"), ("falcon", 0, f"{S}/swap-falcon.json"), ("qwen", 7, f"{S}/sw15/swap7-qwen.json"),
        ("falcon", 7, f"{S}/sw15/swap7-falcon.json"), ("qwen", 101, f"{S}/sw15/swap101-qwen.json"), ("falcon", 202, f"{S}/sw15/swap202-falcon.json")]
out = {"what": "the swap check on four draws of 600 pairs: the first draw, a shared new draw (seed 7), and one draw of its own per net (seeds 101, 202)", "runs": []}
seen = {"qwen": collections.defaultdict(set), "falcon": collections.defaultdict(set)}
D = {}
for net, seed, f in RUNS:
    c = json.load(open(f))['swap_check_held']; a = c['to_composite_pairs']; b = c['to_prime_pairs']; D[(net, seed)] = c
    n7 = sum(1 for x in a if bits(x[1]) == (0, 0, 0, 1)); f7 = sum(1 for x in a if x[2] != x[3] and bits(x[1]) == (0, 0, 0, 1))
    tt = collections.Counter(x[0] for x in b); ft = collections.Counter(x[0] for x in b if x[2] != x[3])
    for t in tt: seen[net][t].add(t in ft)
    out["runs"].append({"net": net, "draw_seed": seed if seed else "first draw", "file": f.split('/')[-1], "to_composite": c['to_composite'], "to_prime": c['to_prime'],
                        "composite_fails_source_divisible_by_7_alone": f7, "pairs_source_divisible_by_7_alone": n7,
                        "composite_fails_any_other_source": sum(1 for x in a if x[2] != x[3]) - f7,
                        "prime_fails": sum(ft.values()), "prime_distinct_targets": len(tt), "prime_failing_targets": sorted(ft),
                        "failing_targets_fail_every_time_in_this_run": all(ft[t] == tt[t] for t in ft)})
for net in seen:
    out[f"{net}_targets_seen_in_more_than_one_run"] = sum(1 for t in seen[net])  # replaced below
    multi = collections.Counter()
    for n2, seed, f in RUNS:
        if n2 == net:
            for t in {x[0] for x in D[(net, seed)]['to_prime_pairs']}: multi[t] += 1
    out[f"{net}_targets_seen_in_more_than_one_run"] = sum(1 for t in multi if multi[t] > 1)
    out[f"{net}_targets_failing_in_one_run_and_passing_in_another"] = sorted(t for t in seen[net] if len(seen[net][t]) == 2)
    out[f"{net}_targets_that_ever_fail"] = sorted(t for t in seen[net] if True in seen[net][t])
q, f = D[("qwen", 7)], D[("falcon", 7)]
out["shared_new_draw_pairs_where_the_nets_answer_differently"] = sum(1 for z in ('to_composite_pairs', 'to_prime_pairs') for x, y in zip(q[z], f[z]) if x[2] != y[2])
qa, fa = set(out["qwen_targets_that_ever_fail"]), set(out["falcon_targets_that_ever_fail"])
out["targets_failing_in_both_nets"] = sorted(qa & fa); out["targets_failing_in_qwen_only"] = sorted(qa - fa); out["targets_failing_in_falcon_only"] = sorted(fa - qa)
allseen = {n: set(seen[n]) for n in seen}
out["qwen_only_fails_that_falcon_was_asked_and_passed"] = sorted(t for t in qa - fa if t in allseen["falcon"])
out["falcon_only_fails_that_qwen_was_asked_and_passed"] = sorted(t for t in fa - qa if t in allseen["qwen"])
json.dump(out, open('results-swap-draws.json', 'w'), indent=1)
for r in out["runs"]: print(r["net"], r["draw_seed"], r["to_composite"], r["to_prime"], r["composite_fails_source_divisible_by_7_alone"], r["pairs_source_divisible_by_7_alone"], r["composite_fails_any_other_source"], r["prime_fails"], r["failing_targets_fail_every_time_in_this_run"])
print(json.dumps({k: v for k, v in out.items() if k not in ("runs", "what")}, indent=1))
