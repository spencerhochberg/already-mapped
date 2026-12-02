#!/usr/bin/env python3
"""Build the data files behind already-mapped.spencerhochberg.com (site/index.html reads them in the browser).

    python3 site/build.py          writes site/data/*.json; exit 1 if a check fails

What it writes:
  data/ideas.json                  the reader-facing projection of map/idea-topology.json: every idea's title, claim,
                                   his part, credits, kind, pillar, parent and links, plus the four reading routes.
                                   Working fields (source notes, build state) are left out. Same ids, same routes, so
                                   the weights and every number the page computes are the ones map/spencer_limit.py prints.
  data/results-*.json              byte copies of the two wire-test result files the page draws from.

Checks (the page computes the same things in JavaScript; these pin them):
  H, L and log2 38 from the projection equal map/spencer_limit.py's to 12 decimals.
  Each run's climb, computed the page's way, equals map/trail.json.
Standard library only.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "map"))
import spencer_limit  # noqa: E402

KEEP = ("id", "pillar", "parent", "title", "claim", "mine", "kind", "deps")
WORKING_NOTE = re.compile(r"projects/|GBrain|\(his [^)]*talk\)|\.md\b|\.py\b")


def credit(c, note):
    note = "" if WORKING_NOTE.search(note) and "/" in note else WORKING_NOTE.sub("", note).strip()
    return [c, note]


def climbs(nodes):
    """Other ideas you need first: closure over parent + deps, minus the base lodge (root and the four lifts) and self."""
    by = {n["id"]: n for n in nodes}
    lodge = {"R", "A", "B", "C", "D"}
    out = {}
    for n in nodes:
        if n["id"] == "R":
            continue
        seen, stack = set(), [n["id"]]
        while stack:
            x = stack.pop()
            for y in ([by[x]["parent"]] if by[x]["parent"] else []) + by[x]["deps"]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        out[n["id"]] = len(seen - lodge - {n["id"]})
    return out


def main():
    d = json.loads((REPO / "map/idea-topology.json").read_text())
    nodes = []
    for n in d["nodes"]:
        m = {k: n[k] for k in KEEP}
        m["borrowed"] = [credit(c, note) for c, note in n["borrowed"]]
        nodes.append(m)
    out = {
        "from": "map/idea-topology.json",
        "root": d["root"],
        "pillars": {k: {"name": v["name"], "color": v["color"][0]} for k, v in d["pillars"].items()},
        "kinds": d["kinds"],
        "audiences": d["audiences"],
        "sequences": d["sequences"],
        "nodes": nodes,
    }
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    blob = json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True)
    (data / "ideas.json").write_text(blob + "\n")
    # inline the same bytes into the page so the map draws on the first paint, with no fetch before it
    page = (HERE / "index.html").read_text()
    inline = json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    page = re.sub(r'(<script type="application/json" id="ideas-data">).*?(</script>)',
                  lambda m: m.group(1) + inline + m.group(2), page, count=1, flags=re.S)
    (HERE / "index.html").write_text(page)
    for f in ("results-compiled-write.json", "results-all-recount.json"):
        shutil.copyfile(REPO / "ground/wire-test" / f, data / f)

    errs = []
    want = spencer_limit.limit()
    got = spencer_limit.limit(data / "ideas.json")
    for k in ("ideas", "H", "L", "log2N"):
        if round(want[k], 12) != round(got[k], 12):
            errs.append(f"{k}: {got[k]} != {want[k]}")
    trail = {r["id"]: r["climb"] for r in json.loads((REPO / "map/trail.json").read_text())["runs"]}
    mine = climbs(nodes)
    if mine != trail:
        errs.append("climb differs from map/trail.json: " + ", ".join(k for k in trail if mine.get(k) != trail[k]))
    for e in errs:
        print("FAIL", e)
    if errs:
        return 1
    print(json.dumps({"ideas": got["ideas"], "H": round(got["H"], 3), "L": round(got["L"], 3), "flat": round(got["log2N"], 3),
                      "runs": len(mine), "ideas_sha256": hashlib.sha256(blob.encode()).hexdigest()[:12]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
