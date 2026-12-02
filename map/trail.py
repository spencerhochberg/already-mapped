#!/usr/bin/env python3
"""The trail map: the 38 ideas as a ski resort (Spencer, 2026-12-01 ~22:00Z, map/TRAIL.md).

Usage: python3 -I map/trail.py [out_dir]   (default: map/)
Reads map/idea-topology.json. Writes trail.svg, trail.html and trail.json. Same input, same bytes.
Python 3 standard library only. Nothing here publishes, posts or sends anything.

Each idea is a run. Each of the four parts (pillars) is a lift. The one idea is the base lodge.
A run's climb is how many other ideas you need before it: the transitive closure of its parent
and its cross-links (deps), not counting the base lodge (the root and the four lift names,
which everyone gets first) or the run itself. Difficulty is read off the climb:
green 0, blue 1-2, black 3-7, double black 8 or more.
"""
import html, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = {"R", "A", "B", "C", "D"}
LIFTS = ["A", "B", "C", "D"]
LEVELS = [  # (name, lowest climb, colour on the mountain)
    ("green", 0, "#35c46f"),
    ("blue", 1, "#3d8bfd"),
    ("black", 3, "#f1f1ee"),
    ("double black", 8, "#f1f1ee"),
]
SCALES = [("the cell", "a proved rule wired where the model answers"),
          ("the harness", "every step recorded, so anyone can check"),
          ("the person", "your one bit, where the next cut is made")]


def load(path):
    with open(path) as f:
        return json.load(f)


def climbs(nodes):
    by = {n["id"]: n for n in nodes}
    out = {}
    for i in by:
        seen, stack = set(), [i]
        while stack:
            n = by[stack.pop()]
            for j in ([n["parent"]] if n["parent"] else []) + n["deps"]:
                if j not in seen:
                    seen.add(j)
                    stack.append(j)
        out[i] = sorted(seen - BASE - {i})
    return out


def level(c):
    name = LEVELS[0]
    for lv in LEVELS:
        if c >= lv[1]:
            name = lv
    return name


def symbol(lv, x, y, s=7):
    name = lv[0]
    if name == "green":
        return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#35c46f"/>' % (x, y, s)
    if name == "blue":
        return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#3d8bfd"/>' % (x - s, y - s, 2 * s, 2 * s)
    d = lambda cx: '<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="#0b0d10" stroke="#f1f1ee" stroke-width="1.6"/>' % (
        cx, y - s - 1, cx + s + 1, y, cx, y + s + 1, cx - s - 1, y)
    if name == "black":
        return d(x)
    return d(x - s + 1) + d(x + s + 3)


def build(topo):
    nodes = topo["nodes"]
    pillars = topo["pillars"]
    by = {n["id"]: n for n in nodes}
    cl = climbs(nodes)
    runs = []
    for lift in LIFTS:
        kids = [n for n in nodes if n["pillar"] == lift]
        kids.sort(key=lambda n: (len(cl[n["id"]]), int(n["id"][1:] or 0)))
        for n in kids:
            c = len(cl[n["id"]])
            runs.append(dict(id=n["id"], lift=lift, title=n["title"], climb=c, level=level(c)[0], needs=cl[n["id"]]))
    W, H = 1800, 1390
    e = html.escape
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Inter, -apple-system, Helvetica, Arial, sans-serif">' % (W, H, W, H)]
    o.append('<defs><linearGradient id="snow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9eef5"/><stop offset="0.55" stop-color="#9fb0c4"/><stop offset="1" stop-color="#3a4656"/></linearGradient>'
             '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0d10"/><stop offset="1" stop-color="#121821"/></linearGradient></defs>')
    o.append('<rect width="%d" height="%d" fill="#0b0d10"/>' % (W, H))
    o.append('<rect width="%d" height="790" fill="url(#sky)"/>' % W)
    # headline: the one idea, the scope
    o.append('<text x="60" y="64" fill="#f1f1ee" font-size="34" font-weight="700">Already Mapped: the trail map</text>')
    o.append('<text x="60" y="100" fill="#aab4c0" font-size="19">38 ideas: one base lodge, four lifts, 37 runs. Know the shape before you go, so nothing surprises you.</text>')
    # mountain
    ridge = [(40, 790), (180, 600), (300, 470), (420, 520), (560, 380), (700, 300), (800, 330), (900, 170),
             (1000, 330), (1100, 300), (1240, 390), (1380, 520), (1500, 450), (1620, 560), (1760, 790)]
    o.append('<path d="M%s Z" fill="url(#snow)" opacity="0.92"/>' % " L".join("%d %d" % p for p in ridge))
    o.append('<path d="M40 790 L1760 790" stroke="#3a4656" stroke-width="2"/>')
    lodge = (900, 742)
    tops = {"A": (300, 476), "B": (700, 306), "C": (1100, 306), "D": (1500, 456)}
    sectors = {"A": (90, 520), "B": (480, 860), "C": (940, 1320), "D": (1290, 1720)}
    # runs on the face: from the lift top down to the foot, inside the lift's sector
    for lift in LIFTS:
        rs = [r for r in runs if r["lift"] == lift]
        x0, x1 = sectors[lift]
        tx, ty = tops[lift]
        for k, r in enumerate(rs):
            fx = x0 + (x1 - x0) * (k + 0.5) / len(rs)
            fy = 778
            mx, my = (tx + fx) / 2 + (18 if k % 2 else -18), (ty + fy) / 2
            col = level(r["climb"])[2]
            dash = ' stroke-dasharray="7 5"' if r["level"] == "double black" else ""
            o.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="#0b0d10" stroke-width="5" opacity="0.55"/>' % (tx, ty, mx, my, fx, fy))
            o.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="2.6"%s/>' % (tx, ty, mx, my, fx, fy, col, dash))
    # lifts: base lodge to each lift top
    for lift in LIFTS:
        tx, ty = tops[lift]
        colr = pillars[lift]["color"][1]
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#0b0d10" stroke-width="7"/>' % (lodge[0], lodge[1], tx, ty))
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3.5"/>' % (lodge[0], lodge[1], tx, ty, colr))
        o.append('<circle cx="%d" cy="%d" r="9" fill="%s" stroke="#0b0d10" stroke-width="3"/>' % (tx, ty, colr))
        name = pillars[lift]["name"].split(":")[0]
        n = len([r for r in runs if r["lift"] == lift])
        lx = tx + (-14 if lift in "AB" else 14)
        anchor = "end" if lift in "AB" else "start"
        o.append('<text x="%d" y="%d" text-anchor="%s" fill="#f1f1ee" font-size="22" font-weight="700" paint-order="stroke" stroke="#0b0d10" stroke-width="5">%s lift</text>' % (lx, ty - 16, anchor, e(name)))
        o.append('<text x="%d" y="%d" text-anchor="%s" fill="#d6dde6" font-size="15" paint-order="stroke" stroke="#0b0d10" stroke-width="4">%d runs</text>' % (lx, ty + 4, anchor, n))
    # gondola: the one idea at three scales, base to peak
    peak = (900, 176)
    o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#0b0d10" stroke-width="8"/>' % (lodge[0], lodge[1], peak[0], peak[1]))
    o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#f5b83d" stroke-width="4"/>' % (lodge[0], lodge[1], peak[0], peak[1]))
    for k, (s, why) in enumerate(SCALES):
        y = lodge[1] - (lodge[1] - 440) * (k + 1) / 3
        o.append('<circle cx="900" cy="%.1f" r="8" fill="#f5b83d" stroke="#0b0d10" stroke-width="3"/>' % y)
        o.append('<rect x="912" y="%.1f" width="%d" height="42" rx="6" fill="#0b0d10" opacity="0.82"/>' % (y - 22, int(14 + 6.6 * len(why))))
        o.append('<text x="918" y="%.1f" fill="#f5b83d" font-size="17" font-weight="700" paint-order="stroke" stroke="#0b0d10" stroke-width="5">%s</text>' % (y - 2, e(s)))
        o.append('<text x="918" y="%.1f" fill="#e8e2d2" font-size="13" paint-order="stroke" stroke="#0b0d10" stroke-width="4">%s</text>' % (y + 15, e(why)))
    o.append('<circle cx="%d" cy="%d" r="10" fill="#f5b83d"/>' % peak)
    o.append('<text x="900" y="150" text-anchor="middle" fill="#f5b83d" font-size="17" font-weight="700" paint-order="stroke" stroke="#0b0d10" stroke-width="5">The gondola: one mechanism, three heights. Ride it; don\'t teleport.</text>')
    o.append('<rect x="%d" y="%d" width="22" height="18" fill="#f5b83d"/>' % (lodge[0] - 11, lodge[1] - 2))
    o.append('<text x="900" y="772" text-anchor="middle" fill="#f1f1ee" font-size="16" font-weight="700" paint-order="stroke" stroke="#0b0d10" stroke-width="5">Base lodge: %s</text>' % e(by["R"]["title"]))
    # scope box (top right)
    hardest = max(runs, key=lambda r: r["climb"])
    counts = {lv[0]: sum(r["level"] == lv[0] for r in runs) for lv in LEVELS}
    mean = sum(r["climb"] for r in runs) / len(runs)
    bx, by_ = 1262, 40
    o.append('<rect x="%d" y="%d" width="498" height="196" rx="10" fill="#121821" stroke="#2a3442"/>' % (bx, by_))
    o.append('<text x="%d" y="%d" fill="#f1f1ee" font-size="18" font-weight="700">Scope of the trek</text>' % (bx + 22, by_ + 34))
    lines = ["38 ideas: 37 runs on 4 lifts, one base lodge",
             "Find any run: about 5 yes/no questions (5.17)",
             "Average climb: %.1f other ideas first" % mean,
             "Hardest: %s, %d first" % (hardest["title"], hardest["climb"])]
    for k, t in enumerate(lines):
        o.append('<text x="%d" y="%d" fill="#cdd5df" font-size="15">%s</text>' % (bx + 22, by_ + 64 + 24 * k, e(t)))
    lx = bx + 22
    for lv in LEVELS:
        o.append(symbol(lv, lx + 8, by_ + 172))
        o.append('<text x="%d" y="%d" fill="#cdd5df" font-size="14">%s %d</text>' % (lx + 26 + (8 if lv[0] == "double black" else 0), by_ + 177, e(lv[0]), counts[lv[0]]))
        lx += 104 if lv[0] != "double black" else 0
    # trail board under each lift
    o.append('<text x="60" y="842" fill="#f1f1ee" font-size="22" font-weight="700">Trail board</text>')
    o.append('<text x="218" y="842" fill="#aab4c0" font-size="16">Number = other ideas you need first. Start on the greens, then work up. Nothing here is hard: even a double black, you can slide down on your butt.</text>')
    cols = {"A": 60, "B": 470, "C": 880, "D": 1290}
    for lift in LIFTS:
        x = cols[lift]
        colr = pillars[lift]["color"][1]
        o.append('<rect x="%d" y="866" width="390" height="4" fill="%s"/>' % (x, colr))
        o.append('<text x="%d" y="896" fill="%s" font-size="17" font-weight="700">%s</text>' % (x, colr, e(pillars[lift]["name"])))
        for k, r in enumerate([r for r in runs if r["lift"] == lift]):
            y = 926 + 24.5 * k
            o.append(symbol(level(r["climb"]), x + 9, y - 5, 6))
            fs = 15 if len(r["title"]) <= 44 else 13
            o.append('<text x="%d" y="%.1f" fill="#e6ebf1" font-size="%d">%s</text>' % (x + 30, y, fs, e(r["title"])))
            o.append('<text x="%d" y="%.1f" text-anchor="end" fill="#8d99a8" font-size="14">%d</text>' % (x + 390, y, r["climb"]))
    o.append('<text x="60" y="%d" fill="#6f7b8a" font-size="12">Climb = ideas reachable through each run\'s parent and cross-links in map/idea-topology.json (links recorded from his talks; provisional). Built by map/trail.py.</text>' % (H - 22))
    o.append('</svg>')
    return "\n".join(o) + "\n", runs


def page(svg):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Already Mapped: the trail map</title><style>html,body{margin:0;background:#0b0d10}svg{display:block;width:100%;height:auto;max-width:1800px;margin:0 auto}</style>'
            '</head><body>\n' + svg + '</body></html>\n')


def main(argv):
    out = argv[1] if len(argv) > 1 else HERE
    svg, runs = build(load(os.path.join(HERE, "idea-topology.json")))
    with open(os.path.join(out, "trail.svg"), "w") as f:
        f.write(svg)
    with open(os.path.join(out, "trail.html"), "w") as f:
        f.write(page(svg))
    with open(os.path.join(out, "trail.json"), "w") as f:
        json.dump({"definition": "climb = other ideas needed first (parent + deps closure, minus base lodge and self)",
                   "levels": {lv[0]: lv[1] for lv in LEVELS}, "runs": runs}, f, indent=1, sort_keys=True)
        f.write("\n")
    print("trail: %d runs; %s" % (len(runs), ", ".join("%s %d" % (lv[0], sum(r["level"] == lv[0] for r in runs)) for lv in LEVELS)))


if __name__ == "__main__":
    main(sys.argv)
