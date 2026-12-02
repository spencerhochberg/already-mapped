# Level judge for the wire test (2026-12-01). A "level" is one way of writing the proved rule's output into a net.
# It passes only by rule, from result files alone:
#   1. beats the control: far fewer wrong than the same write into a random place
#   2. beats the level inside it: fewer wrong than the baseline level
#   3. holds from a second start (if a second-start file is given): still passes 1 and 2 there
#   4. does no harm: makes at most HARM new mistakes against the baseline level
# It then sorts what is left by kind, which names the next level.
# Usage: level.py KEY BASELINE_KEY RANDOM_KEY FILE [SECOND_START_FILE]     (keys are margin_* fields in the run files)
import json, sys
HARM = 5
def spf(n):
    p = 2
    while p * p <= n:
        if n % p == 0: return p
        p += 1
    return n
def judge(f, key, base, rnd):
    d = json.load(open(f)); n = d["n"]; pr = [spf(x) == x for x in n]
    wrong = lambda k: {x for x, m, p in zip(n, d[k], pr) if (m > 0) == p}
    w, b, r = wrong(key), wrong(base), wrong(rnd)
    left = {"primes_called_composite": sum(1 for x in w if spf(x) == x), "composites_called_prime": sum(1 for x in w if spf(x) < x)}
    by = {}
    for x in w: by[len(str(x))] = by.get(len(str(x)), 0) + 1
    checks = {"beats_control": len(w) * 4 < len(r), "beats_level_inside": len(w) < len(b), "does_no_harm": len(w - b) <= HARM}
    return {"file": f.split("/")[-1], "model": d["model"], "wrong": len(w), "level_inside_wrong": len(b), "control_wrong": len(r), "fixed": len(b - w), "new_mistakes": len(w - b),
            "checks": checks, "left_by_kind": left, "left_by_digits": dict(sorted(by.items())), "largest_kind_left": max(left, key=left.get) if w else None}
if __name__ == "__main__":
    key, base, rnd = sys.argv[1:4]; res = [judge(f, key, base, rnd) for f in sys.argv[4:]]
    ok = all(all(r["checks"].values()) for r in res); out = {"level": key, "against": base, "control": rnd, "starts": len(res), "passes": ok, "held_from_second_start": (len(res) > 1 and ok) if len(res) > 1 else None, "runs": res}
    print(json.dumps(out, indent=1)); sys.exit(0 if ok else 1)
