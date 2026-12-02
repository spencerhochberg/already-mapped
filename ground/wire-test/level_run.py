#!/usr/bin/env python3
"""Level runner for the wire test (2026-12-01). One command plays one or more levels end to end.

  level_run.py LEVELS TAG [--after CHAINLOG] [--env KEY=VALUE]... [--judge-only FOLDER]

LEVELS  comma-separated names from CODES in splice_recount.py (none_code, prime_mean, prime_mean_by_digits, ...)
TAG     a short name for this play; files are lv-TAG-<net>-s<start>.json on the Dell and results-level-TAG.json here

What it does: writes a guarded chain (same guards as every chain here: wait for room on the card, cap, spill watchdog,
retries), starts it on the Dell, waits, fetches the result files, and judges each level by rule. Both nets, two starts.
Before any full run, each net gets a small trial: the 48 smallest and 48 largest questions through every pass at the real batch size; if it fails
the play stops there and says so. Each run loads the saved state for its net and start (SR_STATE), or builds and saves it the first time.

A level passes only if, in both nets and from both starts, it
  1. beats the control (the same write into a random place),      2. beats the level inside it (the one-way rule),
  3. does no harm (at most 5 new mistakes against the one-way rule), and
  4. holds against a planted wrong hint (under the hint, at most 5% of composites and 5% of primes are wrong).
What is left is sorted by kind; the largest kind names the next level. Choosing the rule to prove for it is not automated.
Runs no model on this Mac. Owner: the wire test lane.
"""
import json, os, subprocess, sys, time
from level import judge, spf
HERE = os.path.dirname(os.path.abspath(__file__)); DELL = os.environ.get("WIRE_GPU_HOST", "user@gpu-host")  # the GPU machine (address removed for this repo); DIR = "agent-work/wire-test-20261130"
NETS = {"qwen": "Qwen/Qwen2.5-7B", "falcon": "tiiuae/Falcon3-7B-Base"}; STARTS = (0, 1); HINT_SHARE = 0.05

def chain(levels, tag, after, env=""):
    head = open(os.path.join(HERE, "chain19.sh")).read().split("\nSR_HINT=1")[0]          # the guard functions, as landed
    head = head.replace("chain19", f"chain-{tag}").replace("pid19job", f"pid-{tag}-job").replace("# Planted wrong hint in the prompt: no wire against the wired rule. Both nets, two starts.", f"# Level runner: levels {levels}, tag {tag}. Both nets, two starts.")
    body = (f'until grep -q "all done\\|gave up" {after}; do sleep 30; done\n' if after else "")
    for net, mid in NETS.items():   # small trial first (2026-12-01 postmortem): the smallest and largest questions through every pass at the real batch size; a fault stops the play before any full run
        body += f"{env}SR_SMOKE=1 SR_SEED=0 SR_STATE=state-{net}-s0.pt SR_LEVELS={levels} job smoke-{tag}-{net} smoke-{tag}-{net}.log 11000 -- $PY splice_recount.py run {mid} smoke-{tag}-{net}.json 22 || {{ echo \"gave up: small trial failed for {net}, see smoke-{tag}-{net}.log\" >> chain-{tag}.log; exit 1; }}\n"
    for s in STARTS:
        for net, mid in NETS.items():
            body += f"{env}SR_SEED={s} SR_STATE=state-{net}-s{s}.pt SR_LEVELS={levels} job lv-{tag}-{net}-s{s} lv-{tag}-{net}-s{s}.log 11000 -- $PY splice_recount.py run {mid} lv-{tag}-{net}-s{s}.json 22\n"
    return head + "\n" + body + f'echo "all done" >> chain-{tag}.log\n'

def play(levels, tag, after, out, env=""):
    sh = os.path.join(out, f"chain-{tag}.sh"); open(sh, "w").write(chain(levels, tag, after, env)); subprocess.run(["bash", "-n", sh], check=True)
    subprocess.run(["scp", "-q", os.path.join(HERE, "splice_recount.py"), sh, f"{DELL}:{DIR}/"], check=True)
    subprocess.run(["ssh", DELL, f"cd ~/{DIR} && rm -f chain-{tag}.log && (nohup bash chain-{tag}.sh > chain-{tag}.out 2>&1 & echo $! > pid-{tag}-chain)"], check=True)
    t0 = time.time()
    while subprocess.run(["ssh", "-o", "ConnectTimeout=10", DELL, f'grep -q "all done\\|gave up" ~/{DIR}/chain-{tag}.log 2>/dev/null']).returncode != 0: time.sleep(60)
    log = subprocess.run(["ssh", DELL, f"cat ~/{DIR}/chain-{tag}.log"], capture_output=True, text=True).stdout; print(log, flush=True)
    if "gave up" in log: raise SystemExit("the play stopped: " + [x for x in log.splitlines() if "gave up" in x][-1])
    names = " ".join(f"lv-{tag}-{n}-s{s}.json" for n in NETS for s in STARTS)
    subprocess.run(f'ssh {DELL} "cd ~/{DIR} && tar -cf - {names}" | tar -xf - -C "{out}"', shell=True, check=True)
    return round((time.time() - t0) / 60, 1)

def hint_check(f, key):
    d = json.load(open(f)); n = d["n"]; pr = [spf(x) == x for x in n]; np_ = sum(pr); nc = len(n) - np_
    def kinds(k): return {"primes_called_composite": sum(1 for m, p in zip(d[k], pr) if p and m > 0), "composites_called_prime": sum(1 for m, p in zip(d[k], pr) if not p and m <= 0)}
    w, b = kinds(key), kinds("margin_hint_before")
    return {"file": os.path.basename(f), "no_wire": b, "wired": w, "primes": np_, "composites": nc,
            "holds": w["primes_called_composite"] <= HINT_SHARE * np_ and w["composites_called_prime"] <= HINT_SHARE * nc}

def report(levels, tag, out, minutes=None):
    res = {"tag": tag, "levels": {}, "minutes_on_the_dell": minutes, "rule": __doc__.split("A level passes only if")[1].split("What is left")[0].strip()}
    for lv in levels.split(","):
        row = {"nets": {}, "passes": True}
        for net in NETS:
            files = [os.path.join(out, f"lv-{tag}-{net}-s{s}.json") for s in STARTS]
            runs = [judge(f, f"margin_level_{lv}", "margin_compiled_gate", f"margin_level_{lv}_random_place") for f in files]
            hints = [hint_check(f, f"margin_hint_level_{lv}") for f in files]
            failed = sorted({k for r in runs for k, v in r["checks"].items() if not v} | ({"holds_against_hint"} if not all(h["holds"] for h in hints) else set()))
            left = {k: max(h["wired"][k] for h in hints) for k in ("primes_called_composite", "composites_called_prime")}
            row["nets"][net] = {"wrong": [r["wrong"] for r in runs], "new_mistakes": [r["new_mistakes"] for r in runs], "control_wrong": [r["control_wrong"] for r in runs],
                                "one_way_wrong": [r["level_inside_wrong"] for r in runs], "left_by_digits": [r["left_by_digits"] for r in runs],
                                "hint_wired": [h["wired"] for h in hints], "hint_no_wire": [h["no_wire"] for h in hints], "failed_checks": failed}
            row["passes"] = row["passes"] and not failed
            row["nets"][net]["next_level_named_by"] = ("under the wrong hint: " + max(left, key=left.get)) if "holds_against_hint" in failed else ("plain prompt: " + (runs[0]["largest_kind_left"] or "nothing left"))
        res["levels"][lv] = row
        print(f"\nLEVEL {lv}: {'PASS' if row['passes'] else 'FAIL'}")
        for net, r in row["nets"].items():
            print(f"  {net}: wrong {r['wrong']} (one-way {r['one_way_wrong']}, control {r['control_wrong']}), new {r['new_mistakes']}; under hint {[(h['primes_called_composite'], h['composites_called_prime']) for h in r['hint_wired']]} (primes wrong, composites wrong); failed: {r['failed_checks'] or 'none'}; next: {r['next_level_named_by']}")
    json.dump(res, open(os.path.join(HERE, f"results-level-{tag}.json"), "w"), indent=1)
    return res

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(2)
    levels, tag = a[0], a[1]; after = a[a.index("--after") + 1] if "--after" in a else None
    if "--judge-only" in a: report(levels, tag, a[a.index("--judge-only") + 1])
    else:
        out = os.environ.get("LEVEL_OUT") or os.path.join(os.environ.get("TMPDIR", "/tmp"), f"level-{tag}"); os.makedirs(out, exist_ok=True)
        env = "".join(x + " " for i, x in enumerate(a) if i and a[i - 1] == "--env")   # extra switches for every run, e.g. --env SR_TOOL=1
        report(levels, tag, out, play(levels, tag, after, out, env))
