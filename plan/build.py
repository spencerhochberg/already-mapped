#!/usr/bin/env python3
"""Already Mapped, the plan page: the map of maps as a Huffman tree over his 38 ideas.

[Claude · Already Mapped plan page] 2026-12-01. Spencer asked for the Shannon limit of the format and a wargamed
plan to use it as a binary tree. Every number on the page is computed here from
docs/ideas/20261122-idea-topology/idea-topology.json; nothing is typed.

    python3 plan/build.py      writes index.html beside this file

Weight per idea = 1 + how many of the four audience reading routes include it (a provisional demand proxy until
real visit data exists). Huffman (1952): pop the two lightest, merge, repeat; ties break by first-seen order;
the lighter (first popped) child is 0, the other 1.

Made of: idea-topology.json (ideas, routes, layout), the field guide and essay world (spencerhochberg-diorama),
the chamber film engine, the intent ledger and the door. See the "Stacked from atoms we have" table.
"""
import heapq
import html
import itertools
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "map/idea-topology.json"  # already-mapped layout (source: project-garden docs/ideas/20261122-idea-topology/)

VOID, DEEP, CYAN, ICE, AMBER, PURPLE, EMBER = "#05070c", "#0c1a33", "#63d3ff", "#d6ecff", "#ffb54a", "#8d6bff", "#ff5a36"


def esc(s):
    return html.escape(str(s), quote=True)


def short(title, n=26):
    if len(title) <= n:
        return title
    out = ""
    for word in title.split():
        if len((out + " " + word).strip()) > n - 1:
            break
        out = (out + " " + word).strip()
    if not out:
        out = title[: n - 1]
    return out.rstrip(",-") + "…"


PLAN_MD = HERE / "PLAN.md"  # already-mapped layout: PLAN.md sits beside build.py


def inline(t):
    t = esc(t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def plan_section():
    """The integrated plan (PLAN.md beside this folder), rendered from the record so it cannot drift.

    Markdown subset: ## headings, paragraphs, | tables |, 1. lists, - bullets, **bold**. The H1 and the agent
    attribution line are skipped. A paragraph that directly follows a heading and runs past 30 words is set as a
    list of its sentences (of its clauses when it is one sentence) (Garden's legibility gate: the short version first)."""
    if not PLAN_MD.exists():
        return ""
    lines = PLAN_MD.read_text().split("\n")
    out, para, table, olist, ulist = [], [], [], [], []
    after_heading = False

    def flush():
        nonlocal para, table, olist, ulist, after_heading
        if para:
            text = " ".join(para).strip()
            if not text.startswith("[Claude"):
                if after_heading and len(text.split()) > 30:
                    parts = [p for p in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text) if p]
                    if len(parts) == 1:
                        parts = [p for p in re.split(r",\s+(?:and\s+)?", text.rstrip(".")) if p]
                    out.append("<ul class=\"pl\">" + "".join(f"<li>{inline(p)}</li>" for p in parts) + "</ul>")
                else:
                    out.append(f"<p>{inline(text)}</p>")
                after_heading = False
            para = []
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table if not re.match(r"^\|[\s|:-]+\|$", r.strip())]
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table = []
            after_heading = False
        if olist:
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in olist) + "</ol>")
            olist = []
            after_heading = False
        if ulist:
            out.append("<ul class=\"pl\">" + "".join(f"<li>{inline(x)}</li>" for x in ulist) + "</ul>")
            ulist = []
            after_heading = False

    for ln in lines:
        st = ln.strip()
        if st.startswith("# "):
            continue
        if st.startswith("## "):
            flush()
            out.append(f"<h3>{inline(st[3:])}</h3>")
            after_heading = True
        elif st.startswith("|"):
            if para or olist or ulist:
                flush()
            table.append(st)
        elif re.match(r"^\d+\.\s", st):
            if para or table or ulist:
                flush()
            olist.append(re.sub(r"^\d+\.\s", "", st))
        elif st.startswith("- "):
            if para or table or olist:
                flush()
            ulist.append(st[2:])
        elif not st:
            flush()
        else:
            if table or olist or ulist:
                flush()
            para.append(st)
    flush()
    return "\n".join(out)


def huffman(ids, w):
    """Returns (merges, kids, codes). merges: list of (left, right, parent, weight) in merge order."""
    c = itertools.count()
    heap = [(w[i], next(c), i) for i in ids]
    heapq.heapify(heap)
    merges, kids, k = [], {}, 0
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        pid = f"m{k}"
        k += 1
        kids[pid] = (a[2], b[2])
        merges.append((a[2], b[2], pid, a[0] + b[0]))
        heapq.heappush(heap, (a[0] + b[0], next(c), pid))
    root = heap[0][2]
    codes = {}

    def walk(x, p):
        if x in kids:
            walk(kids[x][0], p + "0")
            walk(kids[x][1], p + "1")
        else:
            codes[x] = p

    walk(root, "")
    return merges, kids, codes, root


def avg_len(codes, w):
    tot = sum(w[i] for i in codes)
    return sum(w[i] * len(codes[i]) for i in codes) / tot


def entropy(ws):
    tot = sum(ws)
    return -sum(v / tot * math.log2(v / tot) for v in ws)


def main():
    d = json.loads(DATA.read_text())
    nodes = d["nodes"]
    seq = d["sequences"]
    aud = d["audiences"]
    pillars = d["pillars"]
    layout = d["layout"]
    ids = [n["id"] for n in nodes]
    by = {n["id"]: n for n in nodes}
    w = {i: 1 + sum(i in s for s in seq.values()) for i in ids}
    tot = sum(w.values())
    H = entropy(list(w.values()))
    merges, kids, codes, root = huffman(ids, w)
    L = avg_len(codes, w)
    FLAT = math.log2(len(ids))
    n_sources = sum(len(n.get("borrowed", [])) for n in nodes)
    depths = [len(c) for c in codes.values()]
    assert H <= L < H + 1, (H, L)

    # weights and layout positions of every tree node (internal = weighted midpoint of its children)
    wt = dict(w)
    pos = {i: layout[i] for i in ids}
    for a, b, p, pw in merges:
        wt[p] = pw
        pos[p] = [(wt[a] * pos[a][0] + wt[b] * pos[b][0]) / pw, (wt[a] * pos[a][1] + wt[b] * pos[b][1]) / pw]

    # radial layout: leaves in tree order around the circle, internal nodes at the middle of their leaf span
    leaf_order = []

    def order(x):
        if x in kids:
            order(kids[x][0])
            order(kids[x][1])
        else:
            leaf_order.append(x)

    order(root)
    ang, depth, span = {}, {}, {}
    for k, leaf in enumerate(leaf_order):
        ang[leaf] = -math.pi / 2 + 2 * math.pi * (k + 0.5) / len(leaf_order)
        span[leaf] = (ang[leaf], ang[leaf])

    def fill(x, dpt):
        depth[x] = dpt
        if x in kids:
            fill(kids[x][0], dpt + 1)
            fill(kids[x][1], dpt + 1)
            span[x] = (span[kids[x][0]][0], span[kids[x][1]][1])
            ang[x] = (span[x][0] + span[x][1]) / 2

    fill(root, 0)
    parent = {}
    for p, (a, b) in kids.items():
        parent[a] = (p, "0")
        parent[b] = (p, "1")

    # top labels on a phone: heaviest first, then shallowest, then data order
    rank = sorted(ids, key=lambda i: (-w[i], len(codes[i]), ids.index(i)))
    phone_top = rank[:8]

    tree_nodes = []
    for x in list(ids) + [m[2] for m in merges]:
        leaf = x not in kids
        tree_nodes.append({
            "id": x, "leaf": leaf, "w": wt[x], "lx": pos[x][0], "ly": pos[x][1],
            "a": round(ang[x], 5), "d": depth[x],
            "p": parent.get(x, (None, None))[0], "bit": parent.get(x, (None, None))[1],
            "code": codes.get(x, ""),
            "title": by[x]["title"] if leaf else "",
            "short": short(by[x]["title"]) if leaf else "",
            "phone": short(by[x]["title"], 10) if leaf else "",
            "pillar": by[x]["pillar"] if leaf else "",
            "claim": by[x]["claim"] if leaf else "",
            "graph_parent": by[x].get("parent") if leaf else None,
            "top": x in phone_top,
        })

    payload = {
        "dataset": "docs/ideas/20261122-idea-topology/idea-topology.json",
        "n": len(ids), "H": H, "L": L, "flat": FLAT, "root": root, "lit": d["root"],
        "max_depth": max(depths), "merges": [[a, b, p] for a, b, p, _ in merges],
        "nodes": tree_nodes, "pillars": {k: v["name"] for k, v in pillars.items()},
    }

    # ---------- section diagrams (static SVG, drawn here from the same numbers) ----------
    # Figures: marks are SVG with no text; every word is HTML beside its mark (Garden's legibility gate).
    def svg_questions():
        rows = [("Spencer limit", H, "H, the entropy"), ("the map", L, f"L, this tree, {L - H:.2f} above"), ("flat list", FLAT, "log₂ 38")]
        out = ['<div class="qs">']
        for tag, v, gloss in rows:
            waste = max(0.0, v - H)
            out.append(f'<div class="qr"><div class="ql"><b>{tag}</b><span>{gloss}</span></div>'
                       f'<div class="qb"><i style="width:{H / 6 * 100:.2f}%"></i>'
                       + (f'<em style="left:{H / 6 * 100:.2f}%;width:{waste / 6 * 100:.2f}%"></em>' if waste else "")
                       + '<s></s><s></s><s></s><s></s><s></s></div>'
                       f'<div class="qn">{v:.3f}</div></div>')
        out.append('<div class="qr qa"><div class="ql"></div><div class="qx"><span>0</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6 questions</span></div><div class="qn"></div></div></div>')
        return "".join(out)

    # (a) the door: route first (2 bits), Huffman inside each route
    route_keys = list(seq.keys())
    route_bits = {k: format(i, "02b") for i, k in enumerate(route_keys)}
    route_stats = {}
    for k in route_keys:
        rids = list(dict.fromkeys(seq[k]))
        _, rk, rc, rroot = huffman(rids, w)
        route_stats[k] = {"ids": rids, "codes": rc, "kids": rk, "root": rroot, "L": avg_len(rc, w)}
    unrouted = [i for i in ids if not any(i in s for s in seq.values())]
    door_avg = sum(2 + route_stats[k]["L"] for k in route_keys) / len(route_keys)

    def svg_door():
        k0 = route_keys[0]
        st = route_stats[k0]
        rk, rc = st["kids"], st["codes"]
        leaves = []

        def lo(x):
            if x in rk:
                lo(rk[x][0])
                lo(rk[x][1])
            else:
                leaves.append(x)

        lo(st["root"])
        row = 22
        ys, xs, dep = {}, {}, {}
        for k, leaf in enumerate(leaves):
            ys[leaf] = row / 2 + k * row

        def place(x, dd):
            dep[x] = dd
            if x in rk:
                place(rk[x][0], dd + 1)
                place(rk[x][1], dd + 1)
                ys[x] = (ys[rk[x][0]] + ys[rk[x][1]]) / 2

        place(st["root"], 0)
        maxd = max(len(c) for c in rc.values())
        step = 22
        for x in dep:
            xs[x] = 14 + dep[x] * step if x in rk else 14 + maxd * step
        width = 14 + maxd * step + 8
        lit = d["root"] if d["root"] in rc else None
        par = {c: p for p, cs in rk.items() for c in cs}
        litpath = set()
        x = lit
        while x in par:
            litpath.add((par[x], x))
            x = par[x]
        hgt = len(leaves) * row
        svg = [f'<svg class="px" style="width:{width}px;height:{hgt}px" width="{width}" height="{hgt}" viewBox="0 0 {width} {hgt}" aria-hidden="true">']
        svg.append(f'<path d="M0 {ys[st["root"]]} H{xs[st["root"]]}" class="edge lit"/>')
        for p, (a, b) in rk.items():
            for c in (a, b):
                svg.append(f'<path d="M{xs[p]} {ys[p]} V{ys[c]} H{xs[c]}" class="{"edge lit" if (p, c) in litpath else "edge"}"/>')
        for p in rk:
            svg.append(f'<circle cx="{xs[p]}" cy="{ys[p]}" r="2.5" class="ring"/>')
        for leaf in leaves:
            svg.append(f'<circle cx="{xs[leaf]}" cy="{ys[leaf]}" r="{1.6 * math.sqrt(w[leaf]) + 1:.1f}" fill="{AMBER if leaf == lit else ICE}"/>')
        svg.append("</svg>")
        names = "".join(f'<li class="{"on" if leaf == lit else ""}"><span class="code">{route_bits[k0]}·{rc[leaf]}</span> {esc(by[leaf]["title"])}</li>' for leaf in leaves)
        folded = "".join(f'<li><span class="code">{route_bits[k]}</span> {esc(aud[k])}: {len(route_stats[k]["ids"])} ideas, 2 + {route_stats[k]["L"]:.2f} = {2 + route_stats[k]["L"]:.2f} questions</li>' for k in route_keys[1:])
        return (f'<div class="door"><div class="dq">Question 1, which road are you on? (2 bits) · <span class="code">{route_bits[k0]}</span> {esc(aud[k0])}: '
                f'{len(leaves)} ideas, 2 + {st["L"]:.2f} = {2 + st["L"]:.2f} questions</div>'
                f'<div class="dt">{"".join(svg)}<ol class="dl">{names}</ol></div><ol class="df">{folded}</ol></div>')

    def path_glyph(code):
        sx, sy = 14, 14
        x0 = 6 * sx + 8
        pts = [(x0, 6)]
        x = x0
        for k, b in enumerate(code):
            x += -sx if b == "0" else sx
            pts.append((x, 6 + (k + 1) * sy))
        dd = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
        wdt, hgt = 2 * x0, 6 + len(code) * sy + 6
        return (f'<svg class="px" style="width:{wdt}px;height:{hgt}px" width="{wdt}" height="{hgt}" viewBox="0 0 {wdt} {hgt}" aria-hidden="true"><path d="{dd}" class="edge lit"/>'
                + "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="2.6" fill="{AMBER}"/>' for a, b in pts) + "</svg>")

    deepest = [i for i in rank if len(codes[i]) == max(depths)]
    addr_ids = [d["root"], next(i for i in rank if i != d["root"] and len(codes[i]) == 5), deepest[0]]

    def svg_address():
        cards = "".join(f'<div class="ad">{path_glyph(codes[i])}<div class="code big">…/{codes[i]}</div><div>{esc(by[i]["title"])}</div></div>' for i in addr_ids)
        return f'<div class="ads">{cards}</div>'

    def leaves_under(x):
        if x in kids:
            return leaves_under(kids[x][0]) + leaves_under(kids[x][1])
        return [x]

    thread_leaf = deepest[0]

    def svg_thread():
        steps, x = [], thread_leaf
        while x in parent:
            p, bit = parent[x]
            steps.append((p, bit))
            x = p
        steps.reverse()
        rows = []
        for k, (p, bit) in enumerate(steps):
            cells = []
            for j, b in enumerate("01"):
                lv = leaves_under(kids[p][j])
                lead = max(lv, key=lambda i: (w[i], -ids.index(i)))
                cells.append(f'<div class="pill{" on" if b == bit else ""}"><span class="code">{b}</span> {len(lv)} idea{"s" if len(lv) > 1 else ""}, led by {esc(short(by[lead]["title"], 24))}</div>')
            rows.append(f'<div class="post">post {k + 1}</div>' + "".join(cells))
        return (f'<div class="thread">{"".join(rows)}</div>'
                f'<p class="amb">Lands on {esc(by[thread_leaf]["title"])} · <span class="code">{codes[thread_leaf]}</span> · {len(steps)} posts</p>')

    porder = ["R", "A", "B", "C", "D"]
    pin_pillar = "D"
    pin_idea = next(i for i in rank if by[i]["pillar"] == "D")

    def svg_zoom():
        W_ = 760
        n_ideas = len(ids)
        # level 1: four pillars spread across; level 2: 38 ideas; level 3: all sources. Same left-to-right order.
        px = {p: 60 + k * (W_ - 120) / 3 for k, p in enumerate(["A", "B", "C", "D"])}
        flat_ideas = [i for p in porder for i in ids if by[i]["pillar"] == p]
        ix = {i: 10 + k * (W_ - 20) / (n_ideas - 1) for k, i in enumerate(flat_ideas)}
        srcs = [(i, s) for i in flat_ideas for s in range(len(by[i].get("borrowed", [])))]
        sx = {k: 6 + k * (W_ - 12) / (len(srcs) - 1) for k in range(len(srcs))}
        pin_src = next(k for k, (i, s) in enumerate(srcs) if i == pin_idea and s == 0)
        out = [f'<svg viewBox="0 0 {W_} 150" aria-hidden="true">']
        for p, x in px.items():
            out.append(f'<circle cx="{x:.1f}" cy="16" r="9" fill="{AMBER if p == pin_pillar else ICE}"/>')
        for i, x in ix.items():
            out.append(f'<circle cx="{x:.1f}" cy="75" r="{6 if i == pin_idea else 4.2}" fill="{AMBER if i == pin_idea else ICE}" opacity="{1 if i == pin_idea else .8}"/>')
        for k, x in sx.items():
            out.append(f'<circle cx="{x:.1f}" cy="134" r="{5 if k == pin_src else 3}" fill="{AMBER if k == pin_src else CYAN}"/>')
        out.append(f'<path d="M{px[pin_pillar]:.1f} 25 L{ix[pin_idea]:.1f} 69 M{ix[pin_idea]:.1f} 81 L{sx[pin_src]:.1f} 129" class="edge lit"/>')
        out.append("</svg>")
        names = " · ".join((f'<span class="amb">{p} {esc(pillars[p]["name"].split(":")[0])}</span>' if p == pin_pillar else f'{p} {esc(pillars[p]["name"].split(":")[0])}') for p in ["A", "B", "C", "D"])
        src0 = by[pin_idea]["borrowed"][0][0]
        return (f'<div class="zoom"><div class="zl">Top row, 4 pillars: {names}. Middle, {n_ideas} ideas. Bottom, {n_sources} sources, in the same order.</div>'
                f'{"".join(out)}<div class="zl amb">You are here: {pin_pillar} → {esc(by[pin_idea]["title"])} → {esc(src0)}</div></div>')

    have = [i for i in ids if by[i].get("have")]

    def svg_alive():
        xs_ = [layout[i][0] for i in ids]
        ys_ = [layout[i][1] for i in ids]
        s = min(300 / (max(xs_) - min(xs_)), 360 / (max(ys_) - min(ys_)))

        def P(i):
            return 12 + (layout[i][0] - min(xs_)) * s, 12 + (layout[i][1] - min(ys_)) * s

        wdt = 24 + (max(xs_) - min(xs_)) * s
        hgt = 24 + (max(ys_) - min(ys_)) * s
        out = [f'<svg class="map" viewBox="0 0 {wdt:.0f} {hgt:.0f}" aria-hidden="true">']
        for i in ids:
            gp = by[i].get("parent")
            if gp:
                (x1, y1), (x2, y2) = P(i), P(gp)
                out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="gedge"/>')
        for i in ids:
            x, y = P(i)
            on = i in have
            r = 1.6 * math.sqrt(w[i]) + 1
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + (1.5 if on else 0):.1f}" fill="{AMBER if on else DEEP}" stroke="{AMBER if on else CYAN}" stroke-opacity="{1 if on else .5}"/>')
        out.append("</svg>")
        items = "".join(f'<li><span class="code">{codes[i]}</span> {esc(by[i]["title"])}</li>' for i in have)
        return (f'<div class="alive">{"".join(out)}<div><p class="amb">Lit: {len(have)} of {len(ids)} ideas have a recorded piece (the “have” field).</p>'
                f'<ol class="dl">{items}</ol><p class="small">Built version: replayed from the intent ledger, so a node lights the day its piece closes.</p></div></div>')

    # ---------- tables ----------
    wargame = [
        ("Kit", "How it looks: anything extra and he talks only about the look.",
         "Every mark is a datum: dot size is weight, rings are questions, sparks are readers.",
         "Delete test: remove any element; if nothing is lost, it goes."),
        ("AI researcher", "“Cute. Where’s the number?”",
         "The first branch is the proof: the wire test numbers one tap from the door.",
         "Taps from the door to 1,172 → 28: at most 2."),
        ("Scroller", "Won’t answer questions.",
         "The first screen reads with no interaction; the default path is already lit.",
         "Five-second test: four of five can say what it is."),
        ("Skeptic", "“A binary tree forces false choices.”",
         "The questions are about the reader, not the ideas. The map stays a graph; the tree is only its fastest index.",
         "Every idea keeps its graph links on its page."),
        ("Phone reader", "Labels collide at 390 px.",
         "Only the eight heaviest ideas carry labels on a phone; the rest open on touch.",
         "Phone screenshot: no overlapping words."),
        ("Drift", "The map goes stale between hand edits.",
         "Generated from the ledger and the topology file, never kept by hand.",
         "Build from the file twice: identical page."),
        ("X, the platform", "Posts with links get less reach.",
         "Native image or video in each post; the link sits in the last reply.",
         "Every post carries media; one link per thread."),
        ("Spencer", "Too much.",
         "The first screen is one picture; everything else waits below it.",
         "First screen: one picture, at most 12 words of display type."),
    ]
    atoms = [
        ("idea-topology.json", "project-garden docs/ideas/20261122-idea-topology/", "the 38 ideas, four routes and layout: every dot here"),
        ("Huffman tree generator", "this folder, build.py", "computes every number on this page from the file"),
        ("Field guide", "spencerhochberg-diorama eo/gallery/guide/", "the road behind The map: each leaf opens there at three depths"),
        ("Essay world", "spencerhochberg-diorama eo/gallery/essay/world.js", "the road behind Already Clean, read top down"),
        ("Chamber film engine", "project-garden prototypes/chamber-home/", "the film that flies the tree"),
        ("Intent ledger", "~/.claude-garden/intents (door meter)", "the replay source: a node lights when its piece closes"),
        ("The door", "project-garden garden/static/door.html, tools/manager/door.py", "the one place he looks; previews land there first"),
    ]
    build_order = [
        ("This plan", "done: this page, computed from the file"),
        ("The hybrid tree generator", "route first (2 bits), Huffman inside each route; one JSON the pages read"),
        ("Front door preview", "the atlas with the tree as its index, private, on the door"),
        ("The film flies the tree", "the chamber engine rides root to leaf along a lit path"),
        ("The thread", "one walk per thread, two replies per post, at most six posts"),
    ]

    def table(head, rows, cls="", ids_=None):
        h = "".join(f"<th>{c}</th>" for c in head)
        b = "".join((f'<tr data-go="{ids_[k]}" tabindex="0">' if ids_ else "<tr>") + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for k, r in enumerate(rows))
        return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

    src_rows = []
    for i in sorted(ids, key=lambda i: codes[i]):
        src_rows.append((f'<span class="code">{i}</span>', esc(by[i]["title"]), by[i]["pillar"], w[i],
                         f'<span class="code">{codes[i]}</span>', len(codes[i])))
    sources_table = table(
        ["id <i>measured</i>", "title <i>measured</i>", "pillar <i>measured</i>", "weight <i>computed</i>",
         "code <i>computed</i>", "depth <i>computed</i>"], src_rows, "src", sorted(ids, key=lambda i: codes[i]))

    ex = addr_ids
    repl = {
        "/*DATA*/": json.dumps(payload, separators=(",", ":")),
        "{{H}}": f"{H:.2f}", "{{L}}": f"{L:.2f}", "{{FLAT}}": f"{FLAT:.2f}",
        "{{H3}}": f"{H:.3f}", "{{L3}}": f"{L:.3f}", "{{FLAT3}}": f"{FLAT:.3f}",
        "{{WASTE_L}}": f"{L - H:.3f}", "{{WASTE_L2}}": f"{L - H:.2f}", "{{GAIN}}": f"{FLAT - L:.3f}", "{{WASTE_F}}": f"{FLAT - H:.3f}",
        "{{N}}": str(len(ids)), "{{NSRC}}": str(n_sources), "{{DMIN}}": str(min(depths)), "{{DMAX}}": str(max(depths)),
        "{{ROOTCODE}}": codes[d["root"]], "{{ROOTTITLE}}": esc(by[d["root"]]["title"]),
        "{{SVG_Q}}": svg_questions(), "{{SVG_DOOR}}": svg_door(), "{{SVG_ADDR}}": svg_address(),
        "{{SVG_THREAD}}": svg_thread(), "{{SVG_ZOOM}}": svg_zoom(), "{{SVG_ALIVE}}": svg_alive(),
        "{{DOOR_AVG}}": f"{door_avg:.2f}", "{{UNROUTED}}": ", ".join(esc(by[i]["title"]) for i in unrouted),
        "{{NUNROUTED}}": str(len(unrouted)),
        "{{WARGAME}}": table(["Who", "Complains about", "Counter", "Check"], [tuple(map(esc, r)) for r in wargame]),
        "{{ATOMS}}": table(["Atom", "Where it lives", "Role here"], [(esc(a), f'<span class="code">{esc(b)}</span>', esc(c)) for a, b, c in atoms]),
        "{{BUILD}}": "".join(f"<li><b>{esc(a)}</b>: {esc(b)}</li>" for a, b in build_order),
        "{{SOURCES}}": sources_table, "{{TOT}}": str(tot), "{{PLAN}}": plan_section(), "{{IDIOT}}": f"{L / H:.2f}",
        "{{F_A}}": ",".join(route_stats[route_keys[0]]["ids"]), "{{F_B}}": ",".join(addr_ids),
        "{{F_C}}": thread_leaf, "{{F_D}}": ",".join(i for i in ids if by[i]["pillar"] == pin_pillar),
        "{{F_E}}": ",".join(have),
    }
    page = TEMPLATE
    for k, v in repl.items():
        page = page.replace(k, v)
    assert "{{" not in page, page[page.index("{{"):page.index("{{") + 40]
    (HERE / "index.html").write_text(page)
    print(f"wrote {HERE / 'index.html'}  H={H:.3f} L={L:.3f} flat={FLAT:.3f} root={codes[d['root']]} "
          f"depth {min(depths)}-{max(depths)} sources={n_sources} door_avg={door_avg:.2f}")


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Already Mapped: the plan</title>
<style>
:root{--void:#05070c;--deep:#0c1a33;--cyan:#63d3ff;--ice:#d6ecff;--amber:#ffb54a;--purple:#8d6bff;--ember:#ff5a36}
*{box-sizing:border-box}
html,body{margin:0;background:var(--void);color:var(--ice);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
#hero{position:relative;height:100vh;min-height:560px;overflow:hidden;background:radial-gradient(ellipse at 60% 50%,#0c1a33 0%,#05070c 70%)}
#c{position:absolute;inset:0;width:100%;height:100%}
.hud{position:absolute;left:32px;top:28px;pointer-events:none;max-width:360px}
.hud h1{margin:0;font-size:38px;font-weight:650;letter-spacing:-.01em;line-height:1.05}
.hud .sub{font-size:17px;color:var(--cyan);margin:6px 0 18px}
.hud .row{display:flex;align-items:baseline;gap:10px;font-size:13px;color:#9fb7d0;margin:2px 0}
.hud .row b{font:600 22px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--ice);min-width:62px}
.hud .row.lim b{color:var(--cyan)}
.cap{position:absolute;left:32px;bottom:22px;right:32px;display:flex;justify-content:space-between;gap:24px;font-size:13px;color:#9fb7d0;pointer-events:none}
.cap #stage{color:var(--cyan)}
.cap .fn{text-align:right;max-width:430px}
#mini{position:fixed;top:16px;right:16px;z-index:5;width:168px;padding:8px;background:rgba(5,7,12,.86);border:1px solid rgba(99,211,255,.25);border-radius:8px;transition:transform .25s ease,opacity .25s ease}
#mini.away{transform:translateY(-130%);opacity:0}
#mc{cursor:pointer}
#home{display:block;width:100%;margin-top:6px;background:#0c1a33;color:#ffb54a;border:1px solid rgba(255,181,74,.6);border-radius:6px;font:600 13px -apple-system,BlinkMacSystemFont,sans-serif;padding:5px 0;cursor:pointer}
#step{position:absolute;left:32px;top:300px;width:330px;background:rgba(12,26,51,.92);border:1px solid rgba(99,211,255,.3);border-radius:8px;padding:10px 12px;font-size:13px;color:#c4d8ec}
#step .t{color:#d6ecff;font-weight:600;font-size:14px;margin:4px 0}#step .cl{margin:4px 0 8px}
#step button{font:13px -apple-system,BlinkMacSystemFont,sans-serif;cursor:pointer;border-radius:14px;padding:4px 10px;margin:3px 4px 3px 0;background:#05070c;color:#d6ecff;border:1px solid rgba(99,211,255,.45);text-align:left}
#step button.on{border-color:#ffb54a;color:#ffb54a}#step button.out{color:#ffb54a;border-color:rgba(255,181,74,.6)}
#step .bits button{padding:2px 7px;border-radius:4px;font-family:ui-monospace,Menlo,monospace}
#step .lab{font-size:12px;color:#86a0bb;margin-top:6px}
table.src tr[data-go]{cursor:pointer}table.src tr[data-go]:hover td{background:#0c1a33}
#mc{display:block;width:150px;height:150px;margin:0 auto}
#crumb{font:12px/1.35 ui-monospace,SFMono-Regular,Menlo,monospace;color:#9fb7d0;margin-top:4px;text-align:center}
#crumb b{color:#ffb54a;font-weight:600}
@media (max-width:700px){#step{left:8px;right:8px;top:auto;bottom:8px;width:auto;display:none;z-index:4;background:#0c1a33;box-shadow:0 -8px 24px rgba(5,7,12,.9)}#step.open{display:block}#home{font-size:12px;padding:3px 0;margin-top:3px}#mini{top:8px;right:8px;width:auto;padding:4px}#mc{width:64px;height:64px}#crumb .full{display:none}#crumb{margin-top:2px}}
#tip{position:absolute;pointer-events:none;background:rgba(12,26,51,.95);border:1px solid rgba(99,211,255,.4);padding:8px 10px;border-radius:6px;font-size:13px;max-width:300px;display:none}
#tip b{color:var(--amber)}
main{max-width:860px;margin:0 auto;padding:64px 24px 40px}
section{margin:0 0 72px}
h2{font-size:26px;margin:0 0 8px;font-weight:650}
h3{font-size:18px;margin:28px 0 4px;color:var(--ice)}
h3 .k{color:var(--amber);font-family:ui-monospace,Menlo,monospace;margin-right:8px}
p{margin:6px 0 12px;color:#c4d8ec}
.lede{font-size:18px;color:var(--ice)}
td{overflow-wrap:anywhere}
.lede2{font-size:16px;color:var(--ice);border-left:2px solid var(--amber);padding-left:10px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--amber)}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:16px 0}
.three div{border-top:2px solid var(--cyan);padding-top:8px}
.three b{display:block;color:var(--ice);font-size:16px}
.three span{font-size:14px;color:#a9c0d8}
svg{width:100%;height:auto;display:block;margin:10px 0 4px;overflow:visible}
svg text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
svg .lab{fill:#d6ecff;font-size:13px}
svg .amb{fill:#ffb54a;font-size:13px}
svg .ax{fill:#86a0bb;font-size:12px}
svg .num{fill:#d6ecff;font:600 14px ui-monospace,Menlo,monospace}
svg .code{fill:#ffb54a;font-family:ui-monospace,Menlo,monospace}
svg .cell{fill:none;stroke:#2a3e5e}
svg .edge{fill:none;stroke:#63d3ff;stroke-opacity:.55;stroke-width:1.3}
svg .edge.lit{stroke:#ffb54a;stroke-opacity:1;stroke-width:2}
svg .gedge{stroke:#63d3ff;stroke-opacity:.25}
svg .ring{fill:#0c1a33;stroke:#63d3ff}
svg .post{fill:#0c1a33;stroke:#63d3ff;stroke-opacity:.6}
.note{font-size:14px;color:#9fb7d0;border-left:2px solid var(--purple);padding-left:12px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:12px 0}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid #1a2b47}
th{color:var(--cyan);font-weight:600;font-size:13px}
th i{font-style:normal;color:#7f97b2;font-weight:400;display:block;font-size:12px}
td:first-child{color:var(--ice);font-weight:600;white-space:nowrap}
table.src td:first-child{font-weight:400}
ol li{margin:6px 0;color:#c4d8ec}ul.pl{padding-left:20px}ul.pl li{margin:5px 0;color:#c4d8ec}
ol li b{color:var(--ice)}
.gate{border:1px solid rgba(255,181,74,.4);padding:10px 14px;border-radius:6px;color:var(--ice);font-size:15px}
.end{min-height:70vh;display:flex;align-items:center;justify-content:center;text-align:center;font-size:34px;font-weight:650;color:var(--ice);padding:24px}
.end span{color:var(--amber)}
.tw{overflow-x:auto}
@media (max-width:700px){
 .hud{left:18px;top:18px;right:18px}.hud h1{font-size:30px}.hud .sub{font-size:15px;margin-bottom:10px}
 .hud .rows{display:flex;flex-wrap:wrap;gap:4px 14px}.hud .row{gap:6px}.hud .gl{display:none}.hud .row b{font-size:17px;min-width:0}.cap{left:18px;right:18px;flex-direction:column;gap:4px;bottom:14px}.cap .fn{text-align:left}
.three{grid-template-columns:1fr}.end{font-size:26px}main{padding:48px 16px}
}
.qs{margin:14px 0}.qr{display:grid;grid-template-columns:120px 1fr 60px;gap:12px;align-items:center;margin:6px 0}
.ql b{display:block;font-weight:600;font-size:14px}.ql span{font-size:12px;color:#86a0bb}
.qb{position:relative;height:24px;border:1px solid #2a3e5e;display:flex}.qb s{flex:1;border-right:1px solid #2a3e5e;text-decoration:none}
.qb i{position:absolute;left:0;top:0;bottom:0;background:#63d3ff;opacity:.75}.qb em{position:absolute;top:0;bottom:0;background:#ff5a36}
.qn{font:600 14px ui-monospace,Menlo,monospace}.qx{display:flex;justify-content:space-between;font-size:12px;color:#86a0bb}
.qa{margin-top:0}
.door .dq{font-size:14px;color:#c4d8ec;margin:8px 0}.dt{display:flex;gap:6px;align-items:flex-start}
.dl{list-style:none;margin:0;padding:0;min-width:0;flex:1}.dl li{margin:0;height:22px;line-height:22px;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dl li.on{color:#ffb54a}.df{list-style:none;padding:0;margin:10px 0 0;font-size:13px}.df li{padding:4px 0;border-top:1px solid #1a2b47}
svg.px{width:auto;flex:none;margin:0}
.ads{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}.ad{text-align:center;font-size:13px}.ad svg{margin:0 auto 6px}
.code.big{font-size:17px}
.thread{display:grid;grid-template-columns:64px 1fr 1fr;gap:8px 8px;align-items:stretch;margin:12px 0}
.post{border:1px solid rgba(99,211,255,.6);background:#0c1a33;border-radius:4px;font-size:13px;display:flex;align-items:center;justify-content:center}
.pill{border:1px solid rgba(99,211,255,.35);background:#0c1a33;border-radius:14px;padding:4px 12px;font-size:13px}
.pill.on{border-color:#ffb54a;color:#ffb54a}
.amb{color:#ffb54a}.small{font-size:13px;color:#9fb7d0}
.zl{font-size:13px;color:#c4d8ec;margin:6px 0}
.alive{display:grid;grid-template-columns:minmax(0,320px) 1fr;gap:24px;align-items:start}.alive svg{margin:0}
@media (max-width:700px){.qr{grid-template-columns:84px 1fr 52px;gap:8px}.ads{grid-template-columns:1fr}.alive{grid-template-columns:1fr}.thread{grid-template-columns:52px 1fr 1fr}.pill{font-size:12px;padding:4px 8px}}
</style></head><body>
<div id="hero">
<canvas id="c" aria-label="38 ideas joined into a binary tree, two lightest first"></canvas>
<div class="hud">
 <h1>Already Mapped</h1>
 <div class="sub">any idea in about five questions</div>
 <div class="rows"><div class="row lim"><b>{{H}}</b><span>the Spencer limit<span class="gl"> · “fewest yes or no questions to get to any idea, on average”</span></span></div>
 <div class="row"><b>{{L}}</b><span>the map<span class="gl"> · this tree, {{WASTE_L2}} above the limit</span></span></div>
 <div class="row"><b>{{FLAT}}</b><span>flat list<span class="gl"> · log₂ 38, every idea equal</span></span></div></div>
</div>
<div class="cap"><span id="stage"></span><span class="fn">dot size = weight: how many of the four reading routes need this idea. Provisional, until real visit data exists.</span></div>
<div id="tip"></div>
<div id="step" aria-live="polite"></div>
</div>
<div id="mini" aria-label="minimap: where you are in the tree"><canvas id="mc" title="tap a dot to teleport"></canvas><div id="crumb"></div><button id="home" type="button">⌂ Home</button></div>

<main>
<section>
<h2 data-focus="" data-name="the plan: whole map">The plan we are implementing</h2>
<p>Integrated 2026-12-01 about 21:15Z (PLAN.md in this folder). Each line points to the record that holds its detail.</p>
{{PLAN}}
</section>

<section>
<h2 data-focus="" data-name="the limit: whole map">The limit</h2>
<p class="lede">“The Spencer limit is {{H}}: fewest yes or no questions to get to any idea, on average.” <span class="small">Spencer, 2026-12-01</span></p>
<p class="lede2">Like an idiot index for meaning: questions spent ÷ the Spencer limit. This map: {{L}} ÷ {{H}} = {{IDIOT}}.</p>
<p>The map’s tree gets there in {{L}} questions on average, {{WASTE_L2}} above the limit. The limit is computed as the entropy H = {{H3}} bits of the idea weights (Shannon 1948).</p>
<div class="three">
 <div><b>Questions</b><span>Any idea in about {{H}} one-bit choices. No index, menu or search can average fewer (Shannon 1948; Huffman 1952).</span></div>
 <div><b>Ink</b><span>Every mark on the page is a datum. Nothing is decoration, so there is nothing to object to.</span></div>
 <div><b>Pointers</b><span>Every compressed claim opens to its source, and every idea’s address is its bit path.</span></div>
</div>
<div class="fig">{{SVG_Q}}</div>
<p>Huffman’s tree always lands within one question of the limit: <span class="code">H ≤ L &lt; H + 1</span>, here {{H3}} ≤ {{L3}} &lt; {{H3}} + 1. Ember is the distance above the limit: {{WASTE_L}} questions for the map, {{WASTE_F}} for a flat list.</p>
<p class="note">Honest size of the win: today’s weights are nearly flat, so the tree beats a flat list by only {{WASTE_F}} − {{WASTE_L}} = {{GAIN}} questions. Weight = 1 + the number of the four audience routes that include the idea (provisional). The gap grows once real visit data shows which ideas people want.</p>
</section>

<section>
<h2 data-focus="" data-name="five uses: whole map">Yes, and: five ways to use the format</h2>
<p>Each is drawn from the same {{N}} ideas and the same tree.</p>

<h3 data-focus="{{F_A}}" data-name="a · the AI road"><span class="k">a</span>The twenty-questions door</h3>
<p>The reader answers about five one-bit questions and lands on their piece. His thesis, turned on the reader: <b>One bit. Yours.</b></p>
<div class="fig">{{SVG_DOOR}}</div>
<p class="note">Huffman picks which ideas sit near the top; the question at each split is written by hand. Road first costs more ({{DOOR_AVG}} questions on average across the four roads) but every question is about the reader. {{NUNROUTED}} ideas sit on no road yet ({{UNROUTED}}); they open from the full map.</p>

<h3 data-focus="{{F_B}}" data-name="b · three addresses"><span class="k">b</span>The address is the path</h3>
<p>Every piece’s link is its bits, so the link says where it sits: 0 is left, 1 is right.</p>
<div class="fig">{{SVG_ADDR}}</div>

<h3 data-focus="{{F_C}}" data-name="c · one thread"><span class="k">c</span>A thread is a walk</h3>
<p>On X a thread is one root-to-leaf path. Each post ends with two replies, one per branch, so no thread runs longer than the tree is deep ({{DMAX}}).</p>
<div class="fig">{{SVG_THREAD}}</div>

<h3 data-focus="{{F_D}}" data-name="d · pillar D"><span class="k">d</span>Zoom is the same map again</h3>
<p>Four pillars, {{N}} ideas, {{NSRC}} borrowed sources: the same shape at each level, with a you-are-here pin carried down.</p>
<div class="fig">{{SVG_ZOOM}}</div>

<h3 data-focus="{{F_E}}" data-name="e · ideas with a piece"><span class="k">e</span>The map is alive</h3>
<p>The built map replays the intent ledger (docs/ideas/20261201-spencer-loop-raptor/SPEC.md), so a node lights when its piece closes. Today’s lights come from the topology file.</p>
<div class="fig">{{SVG_ALIVE}}</div>
</section>

<section>
<h2 data-focus="" data-name="wargame: whole map">Wargame</h2>
<p>Who will complain, about what, the counter built into the page, and the check that proves it.</p>
<div class="tw">{{WARGAME}}</div>
</section>

<section>
<h2 data-focus="" data-name="atoms: whole map">Stacked from atoms we have</h2>
<p>Nothing here is new machinery. Each part already exists and has an owner.</p>
<div class="tw">{{ATOMS}}</div>
<h3>Build order</h3>
<ol>{{BUILD}}</ol>
<p class="gate">Gate: anything public is a release: his recorded word, the valve, and the truth machine. Everything before that stays private on Garden.</p>
</section>

<section>
<h2 data-focus="" data-name="sources: whole map">Sources</h2>
<p>All {{N}} ideas, sorted by address. Tap a row to teleport there. Weights sum to {{TOT}}; depth runs {{DMIN}} to {{DMAX}}. Data: docs/ideas/20261122-idea-topology/idea-topology.json.</p>
<div class="tw">{{SOURCES}}</div>
</section>
</main>
<div class="end"><div>Any idea in about <span>five questions</span>.</div></div>

<script>
const D=/*DATA*/;
(function(){
const C={void:'#05070c',deep:'#0c1a33',cyan:'#63d3ff',ice:'#d6ecff',amber:'#ffb54a',purple:'#8d6bff',ember:'#ff5a36'};
const cv=document.getElementById('c'),ctx=cv.getContext('2d'),hero=document.getElementById('hero');
const stageEl=document.getElementById('stage'),tip=document.getElementById('tip');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
const byId={};D.nodes.forEach(n=>byId[n.id]=n);
const leaves=D.nodes.filter(n=>n.leaf), inner=D.nodes.filter(n=>!n.leaf);
const mergeIdx={};D.merges.forEach((m,k)=>mergeIdx[m[2]]=k);
const T_MERGE=1.6,DT=0.15,T_GLIDE=T_MERGE+D.merges.length*DT+0.25,GLIDE=1.8,T_HOLD=T_GLIDE+GLIDE;
let W,H,dpr,cx,cy,R6,phone,lsx,lsy,lox,loy;
const minx=Math.min(...leaves.map(n=>n.lx)),maxx=Math.max(...leaves.map(n=>n.lx));
const miny=Math.min(...leaves.map(n=>n.ly)),maxy=Math.max(...leaves.map(n=>n.ly));
function size(){
 dpr=Math.min(2,devicePixelRatio||1);W=hero.clientWidth;H=hero.clientHeight;
 cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);
 phone=W<700;
 if(phone){layoutPhone();}
 else{cx=W>1100?W*0.6:W*0.55;cy=H*0.52;const reach=Math.min(H*0.5-48,W-cx-20);R6=reach-175;}
 const reach=R6+(phone?60:150);
 const s=Math.min(2*reach/(maxx-minx),2*reach/(maxy-miny));lsx=s;lox=cx-(minx+maxx)/2*s;loy=cy-(miny+maxy)/2*s;
}
let plabels=[];
function layoutPhone(){
 const hr=hero.getBoundingClientRect();
 const hudB=document.querySelector('.hud').getBoundingClientRect().bottom-hr.top;
 const capT=document.querySelector('.cap').getBoundingClientRect().top-hr.top;
 const top8=leaves.filter(n=>n.top);
 const up=top8.filter(n=>Math.sin(n.a)<0),dn=top8.filter(n=>Math.sin(n.a)>=0);
 const rowH=36,gap=10,upRows=Math.ceil(up.length/2),dnRows=Math.ceil(dn.length/2);
 const avail=capT-hudB-gap*3-(upRows+dnRows)*rowH;
 R6=Math.max(60,Math.min(W*0.46,avail/2))-6;cx=W/2;
 const used=(upRows+dnRows)*rowH+2*(R6+6)+gap*3;
 const slack=Math.max(0,capT-hudB-used);
 cy=hudB+gap+slack*0.25+upRows*rowH+R6+6;
 const colW=(W-32)/2;plabels=[];
 [[up,-1],[dn,1]].forEach(([g,side])=>{
  const byX=g.slice().sort((a,b)=>Math.cos(a.a)-Math.cos(b.a));const half=Math.ceil(byX.length/2);
  [byX.slice(0,half),byX.slice(half)].forEach((col,ci)=>{
   col.sort((a,b)=>side*(Math.sin(b.a)-Math.sin(a.a)));
   col.forEach((n,ri)=>{const x=12+ci*(colW+8);
    const y=side>0?cy+R6+6+gap+ri*rowH:cy-R6-6-gap-(ri+1)*rowH;
    plabels.push({n,x,y,w:colW,h:rowH-4,side});});});});
}
function wrap2(text,first,maxW){const words=text.split(' ');const lines=['',''];let li=0;
 for(const wd of words){const cand=(lines[li]?lines[li]+' ':'')+wd;const lim=li===0?maxW-first:maxW;
  if(ctx.measureText(cand).width<=lim)lines[li]=cand;else if(li===0){li=1;lines[1]=wd;}else{lines[1]=lines[1]+'…';break;}}
 while(ctx.measureText(lines[1]).width>maxW&&lines[1].length>2)lines[1]=lines[1].slice(0,-2)+'…';return lines;}
size();addEventListener('resize',size);
const rad=w=>1.6*Math.sqrt(w)+1;
function lpos(n){return [lox+n.lx*lsx,loy+n.ly*lsx];}
function tpos(n){const r=R6*n.d/D.max_depth;return [cx+r*Math.cos(n.a),cy+r*Math.sin(n.a)];}
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
function pos(n,t){
 const a=lpos(n);if(t<T_GLIDE)return a;const b=tpos(n);
 const g=ease(Math.min(1,(t-T_GLIDE)/GLIDE));return [a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g];
}
function born(n){return n.leaf?0:T_MERGE+mergeIdx[n.id]*DT;}
let lit=D.lit,cur=D.lit;
function pathTo(id){const p=[];let x=byId[id];while(x){p.unshift(x);x=x.p?byId[x.p]:null;}return p;}
let litPath=pathTo(lit);
let stage='ideas',t0=performance.now(),tracers=[],lastT=0;
const totalW=leaves.reduce((s,n)=>s+n.w,0),RATE=7;
function draw(now){
 let t=reduced?T_HOLD+1:(now-t0)/1000;
 const dt=Math.min(.05,t-lastT);lastT=t;
 stage=t<T_MERGE?'ideas':t<T_GLIDE?'merge':t<T_HOLD?'glide':'hold';
 ctx.clearRect(0,0,W,H);
 // the original idea graph (parent links), fading as the tree forms
 const ga=t<T_GLIDE?Math.min(1,t/1.0):Math.max(0,1-(t-T_GLIDE)/0.8);
 if(ga>0){ctx.strokeStyle='rgba(214,236,255,'+(0.16*ga)+')';ctx.lineWidth=1;
  leaves.forEach(n=>{if(!n.graph_parent)return;const a=pos(n,t),b=pos(byId[n.graph_parent],t);ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();});
  if(!phone){ctx.font='12px -apple-system,sans-serif';ctx.fillStyle='rgba(134,160,187,'+ga+')';ctx.textAlign='center';
   ['A','B','C','D'].forEach(k=>{const n=byId[k],p=pos(n,t);ctx.fillText(D.pillars[k].split(':')[0],p[0],p[1]-12);});}
 }
 if(phone&&stage==='hold'){const la=reduced?1:Math.min(1,(t-T_HOLD)/0.6);
  plabels.forEach(L=>{const p=tpos(L.n),isLit=litPath.includes(L.n);ctx.strokeStyle=isLit?'rgba(255,181,74,'+la+')':'rgba(99,211,255,'+(0.35*la)+')';ctx.lineWidth=1;
   ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(L.x+14,L.side>0?L.y:L.y+L.h);ctx.stroke();});}
 // tree edges
 inner.forEach(p=>{const b=born(p);if(t<b)return;const pp=pos(p,t);
  D.nodes.forEach(c=>{if(c.p!==p.id)return;const cp=pos(c,t);const age=t-b;
   const onLit=stage==='hold'&&litPath.includes(c);
   if(age<0.35&&!reduced){ctx.strokeStyle=C.amber;ctx.lineWidth=2;}
   else if(onLit){ctx.strokeStyle=C.amber;ctx.lineWidth=2.2;}
   else{ctx.strokeStyle='rgba(99,211,255,0.5)';ctx.lineWidth=1.1;}
   ctx.beginPath();ctx.moveTo(pp[0],pp[1]);ctx.lineTo(cp[0],cp[1]);ctx.stroke();
   if(onLit){ctx.fillStyle=C.amber;ctx.font='600 12px ui-monospace,Menlo,monospace';ctx.textAlign='center';
    const mx=(pp[0]+cp[0])/2,my=(pp[1]+cp[1])/2,nx=-(cp[1]-pp[1]),ny=cp[0]-pp[0],nl=Math.hypot(nx,ny)||1;
    ctx.fillText(c.bit,mx+nx/nl*10,my+ny/nl*10+4);}
  });});
 // tracers: readers' questions, spawned per leaf at a rate proportional to its weight
 if(stage==='hold'&&!reduced){
  leaves.forEach(n=>{if(Math.random()<RATE*n.w/totalW*dt)tracers.push({path:pathTo(n.id),s:0});});
  ctx.fillStyle=C.amber;
  tracers=tracers.filter(tr=>{tr.s+=dt*1.3;const seg=tr.path.length-1,f=tr.s*seg;if(f>=seg)return false;
   const i=Math.floor(f),u=f-i,a=tpos(tr.path[i]),b=tpos(tr.path[i+1]);
   ctx.globalAlpha=0.9;ctx.beginPath();ctx.arc(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,1.8,0,7);ctx.fill();ctx.globalAlpha=1;return true;});
 }
 // nodes
 D.nodes.forEach(n=>{const b=born(n);if(t<b)return;let p=pos(n,t);
  const appear=n.leaf?Math.min(1,Math.max(0,(t-leaves.indexOf(n)*0.025)/0.3)):1;if(appear<=0)return;
  const isLit=stage==='hold'&&litPath.includes(n);
  ctx.globalAlpha=appear;
  if(n.leaf){ctx.fillStyle=isLit?C.amber:C.ice;ctx.beginPath();ctx.arc(p[0],p[1],rad(n.w),0,7);ctx.fill();}
  else{ctx.fillStyle=C.deep;ctx.strokeStyle=isLit?C.amber:C.cyan;ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(p[0],p[1],Math.min(rad(n.w),phone?9:14),0,7);ctx.fill();ctx.stroke();}
  ctx.globalAlpha=1;});
 // depth rings legend: one ring per question, drawn faint at hold
 if(stage==='hold'||stage==='glide'){
  const ra=stage==='hold'?1:ease(Math.min(1,(t-T_GLIDE)/GLIDE));
  ctx.strokeStyle='rgba(99,211,255,'+(0.08*ra)+')';ctx.lineWidth=1;
  for(let d=1;d<=D.max_depth;d++){ctx.beginPath();ctx.arc(cx,cy,R6*d/D.max_depth,0,7);ctx.stroke();}
 }
 // labels at hold
 if(stage==='hold'){const la=reduced?1:Math.min(1,(t-T_HOLD)/0.6);
  ctx.font=(phone?'12px':'12px')+' -apple-system,BlinkMacSystemFont,sans-serif';
  if(phone){plabels.forEach(L=>{const n=L.n,isLit=litPath.includes(n);ctx.globalAlpha=la;
    ctx.font='12px ui-monospace,Menlo,monospace';const cw=ctx.measureText(n.code+' ').width;
    ctx.textAlign='left';ctx.textBaseline='top';ctx.fillStyle=isLit?C.amber:'rgba(99,211,255,0.9)';ctx.fillText(n.code,L.x,L.y+1);
    ctx.font='12px -apple-system,BlinkMacSystemFont,sans-serif';const ln=wrap2(n.title,cw,L.w);
    ctx.fillStyle=isLit?C.amber:'rgba(214,236,255,0.92)';ctx.fillText(ln[0],L.x+cw,L.y+1);if(ln[1])ctx.fillText(ln[1],L.x,L.y+16);ctx.globalAlpha=1;});}
  leaves.forEach(n=>{if(phone)return;const p=tpos(n);const r=rad(n.w)+6;
   const left=Math.cos(n.a)<0;ctx.save();ctx.translate(p[0],p[1]);ctx.rotate(left?n.a+Math.PI:n.a);
   ctx.globalAlpha=la;const isLit=litPath.includes(n);
   const label=phone?n.phone:n.short;
   ctx.textAlign=left?'right':'left';ctx.textBaseline='middle';
   ctx.fillStyle=isLit?C.amber:'rgba(214,236,255,0.86)';
   const x=left?-r:r;ctx.fillText(label,x,0);
   const tw=ctx.measureText(label+' ').width;
   ctx.font='12px ui-monospace,Menlo,monospace';ctx.fillStyle=isLit?C.amber:'rgba(99,211,255,0.85)';
   ctx.fillText(n.code,left?x-tw:x+tw,0);ctx.font='12px -apple-system,BlinkMacSystemFont,sans-serif';
   ctx.restore();});
 }
 // operator caption
 const mk=Math.min(D.merges.length,Math.max(0,Math.floor((t-T_MERGE)/DT)+1));
 stageEl.textContent=stage==='ideas'?D.n+' ideas from the idea topology, at their map positions':
  stage==='merge'?'Huffman: join the two lightest, repeat · join '+mk+' of '+D.merges.length:
  stage==='glide'?'the joins become a tree: each ring out from the center is one yes/no question':
  'amber sparks: readers’ paths, more often to heavier ideas · lit: '+(byId[lit].leaf?byId[lit].code+', '+byId[lit].title:codeOf(lit)+', a branch of '+leavesUnder(lit).length+' ideas');
 if(!reduced)requestAnimationFrame(draw);
}
window.__spell={state:()=>({dataset:D.dataset,stage,H:D.H,L:D.L,n:D.n,flat:D.flat,merges:D.merges.length,lit,tracers:tracers.length,tree_width:+(2*(R6+6)/W).toFixed(3),phone_labels:plabels.map(L=>({id:L.n.id,x:Math.round(L.x+L.w/2),y:Math.round(L.y+L.h/2)})),tip:tip.style.display==="block"})};
requestAnimationFrame(draw);
if(reduced)addEventListener('resize',()=>requestAnimationFrame(draw));
// hover or tap: light that idea's path and show its claim; a tap or click commits it and opens the choice
const kidsOf={};D.nodes.forEach(n=>{if(n.p){(kidsOf[n.p]=kidsOf[n.p]||[])[n.bit==='0'?0:1]=n;}});
function leavesUnder(id){const n=byId[id];return n.leaf?[n]:kidsOf[id].flatMap(c=>leavesUnder(c.id));}
function codeOf(id){let c='';pathTo(id).forEach((n,k)=>{if(k)c+=n.bit;});return c||'·';}
const esc=t=>String(t).replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]));
function pick(x,y){let best=null;
 if(phone)plabels.forEach(L=>{if(x>=L.x&&x<=L.x+L.w&&y>=L.y-2&&y<=L.y+L.h+2)best=L.n;});
 if(!best){let bd=phone?22:14;leaves.forEach(n=>{const p=tpos(n),d=Math.hypot(p[0]-x,p[1]-y);if(d<bd){bd=d;best=n;}});}
 return best;}
function tipAt(best,x,y){
 if(best){tip.style.maxWidth=Math.min(300,W-16)+'px';
  tip.innerHTML='<b>'+best.code+'</b> · '+esc(best.title)+'<br><span style="color:#9fb7d0">'+D.pillars[best.pillar]+' · weight '+best.w+'</span><br>'+esc(best.claim.slice(0,160))+(best.claim.length>160?'…':'');
  tip.style.display='block';const tw=tip.offsetWidth,th=tip.offsetHeight;
  tip.style.left=Math.max(8,Math.min(W-tw-8,x+14))+'px';tip.style.top=(y+14+th>H-8?Math.max(8,y-th-14):y+14)+'px';}
 else tip.style.display='none';}
function setLit(id){lit=id;litPath=pathTo(lit);if(reduced)requestAnimationFrame(draw);}
const stepEl=document.getElementById('step');
function choice(n,on){const lv=leavesUnder(n.id);const lead=lv.reduce((a,b)=>b.w>a.w?b:a);
 const txt=n.leaf?n.title:lv.length+' ideas, led by '+lead.title;
 return '<button type="button" data-go="'+n.id+'" class="'+(on?'on':'')+'"><span class="code">'+n.bit+'</span> '+esc(txt)+'</button>';}
function renderStep(){const n=byId[cur],path=pathTo(cur);let pre='';
 const bits=path.map((p,k)=>{if(k)pre+=p.bit;return '<button type="button" data-go="'+p.id+'" class="'+(p.id===cur?'on':'')+'">'+(pre||'·')+'</button>';}).join('');
 let h='<div class="lab">where you are</div><div class="bits">'+bits+'</div>';
 if(n.leaf)h+='<div class="t"><span class="code">'+n.code+'</span> '+esc(n.title)+'</div><div class="cl">'+esc(n.claim.slice(0,170))+(n.claim.length>170?'…':'')+'</div>';
 else h+='<div class="t"><span class="code">'+codeOf(cur)+'</span> a branch of '+leavesUnder(cur).length+' ideas</div>';
 if(n.leaf&&n.p){h+='<div class="lab">the yes/no choice here</div>'+kidsOf[n.p].map(c=>choice(c,c.id===cur)).join('');}
 else if(!n.leaf){h+='<div class="lab">your next yes/no choice</div>'+kidsOf[cur].map(c=>choice(c,false)).join('');}
 h+='<div class="lab">or take the out</div><button type="button" class="out" data-home="1">⌂ Home</button><button type="button" class="out" data-tele="1">Teleport: any dot, or the Sources list</button>';
 stepEl.innerHTML=h;}
function commit(id){cur=id;setLit(id);renderStep();tip.style.display='none';if(phone)stepEl.classList.add('open');}
function goHome(){cur=D.lit;setLit(cur);renderStep();tip.style.display='none';stepEl.classList.remove('open');scrollTo({top:0,behavior:reduced?'auto':'smooth'});}
function teleport(id){commit(id);scrollTo({top:0,behavior:reduced?'auto':'smooth'});}
stepEl.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if(b.dataset.home)goHome();else if(b.dataset.tele){const t=document.querySelector('table.src');if(t)t.scrollIntoView({behavior:reduced?'auto':'smooth'});}
 else if(b.dataset.go)commit(b.dataset.go);});
document.getElementById('home').addEventListener('click',goHome);
document.querySelectorAll('table.src tr[data-go]').forEach(tr=>{const go=()=>teleport(tr.dataset.go);tr.addEventListener('click',go);tr.addEventListener('keydown',e=>{if(e.key==='Enter')go();});});
function at(e){const r=cv.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];}
cv.addEventListener('mousemove',e=>{if(stage!=='hold'||phone)return;const [x,y]=at(e);const b=pick(x,y);setLit(b?b.id:cur);tipAt(b,x,y);});
cv.addEventListener('click',e=>{if(stage!=='hold')return;const [x,y]=at(e);const b=pick(x,y);if(b)commit(b.id);else if(phone)stepEl.classList.remove('open');});
cv.addEventListener('mouseleave',()=>{if(!phone){setLit(cur);tipAt(null);}});
renderStep();
// minimap: the same tree in miniature, a pin where you are, a breadcrumb of bits, fog over unvisited ideas
const mc=document.getElementById('mc'),mctx=mc.getContext('2d'),crumb=document.getElementById('crumb');
const heads=[...document.querySelectorAll('[data-focus]')];
const visited=new Set();
function visit(id){pathTo(id).forEach(n=>visited.add(n.id));}
function lca(ids){if(!ids.length)return D.root;let common=pathTo(ids[0]).map(n=>n.id);
 ids.slice(1).forEach(id=>{const p=pathTo(id).map(n=>n.id);let k=0;while(k<common.length&&k<p.length&&common[k]===p[k])k++;common=common.slice(0,k);});
 return common[common.length-1]||D.root;}
function bitsTo(id){let c='';return pathTo(id).map((n,k)=>{if(k)c+=n.bit;return c||'·';});}
let mode={name:'first screen: whole map',focus:[]},lastKey='';
function where(){const hb=hero.getBoundingClientRect().bottom;
 if(hb>innerHeight*0.5)return {name:'first screen: whole map',focus:[],hero:true};
 let cur=null;heads.forEach(h=>{if(h.getBoundingClientRect().top<innerHeight*0.45)cur=h;});
 if(!cur)return {name:'first screen: whole map',focus:[],hero:true};
 const f=cur.dataset.focus?cur.dataset.focus.split(','):[];return {name:cur.dataset.name,focus:f,hero:false};}
function drawMini(){
 const m=where();const sz=mc.clientWidth,dp=Math.min(2,devicePixelRatio||1);
 if(mc.width!==Math.round(sz*dp)){mc.width=Math.round(sz*dp);mc.height=Math.round(sz*dp);}
 mctx.setTransform(dp,0,0,dp,0,0);mctx.clearRect(0,0,sz,sz);
 const R=sz/2-4,c=sz/2,P=n=>{const r=R*n.d/D.max_depth;return [c+r*Math.cos(n.a),c+r*Math.sin(n.a)];};
 const focusSet=new Set();m.focus.forEach(id=>pathTo(id).forEach(n=>focusSet.add(n.id)));
 const pinId=m.hero?lit:(m.focus.length===1?m.focus[0]:lca(m.focus));
 visit(lit);m.focus.forEach(visit);
 const pinPath=new Set(pathTo(pinId).map(n=>n.id)),litSet=new Set(litPath.map(n=>n.id));
 D.nodes.forEach(n=>{if(!n.p)return;const a=P(byId[n.p]),b=P(n);
  let col='rgba(99,211,255,0.18)',lw=0.8;
  if(visited.has(n.id))col='rgba(255,181,74,0.35)';
  if(focusSet.has(n.id))col='rgba(214,236,255,0.8)';
  if(pinPath.has(n.id)||litSet.has(n.id)){col='#ffb54a';lw=1.6;}
  mctx.strokeStyle=col;mctx.lineWidth=lw;mctx.beginPath();mctx.moveTo(a[0],a[1]);mctx.lineTo(b[0],b[1]);mctx.stroke();});
 leaves.forEach(n=>{const p=P(n);const seen=visited.has(n.id)||m.hero&&false;
  mctx.globalAlpha=focusSet.has(n.id)||litSet.has(n.id)?1:seen?0.75:0.22;
  mctx.fillStyle=litSet.has(n.id)?'#ffb54a':focusSet.has(n.id)?'#d6ecff':'#63d3ff';
  mctx.beginPath();mctx.arc(p[0],p[1],Math.max(1.2,sz/150*(0.6*Math.sqrt(n.w)+0.8)),0,7);mctx.fill();});
 mctx.globalAlpha=1;
 // the pin
 const pp=P(byId[pinId]);mctx.fillStyle='#ffb54a';mctx.strokeStyle='#05070c';mctx.lineWidth=1.5;
 const ps=sz>100?5:3.5;mctx.beginPath();mctx.moveTo(pp[0],pp[1]);mctx.arc(pp[0],pp[1]-ps*1.6,ps,Math.PI*0.75,Math.PI*0.25);mctx.closePath();mctx.fill();mctx.stroke();
 const steps=bitsTo(pinId),code=steps[steps.length-1];
 const key=m.name+'|'+pinId+'|'+visited.size;
 if(key!==lastKey){lastKey=key;
  crumb.innerHTML='<span class="full">'+steps.join(' → ').replace(/[^ →]+$/,s=>'<b>'+s+'</b>')+'<br>'+m.name+' · '+(visited.size?[...visited].filter(id=>byId[id].leaf).length:0)+'/'+D.n+' seen</span><b class="short">'+(code==='·'?'all':code)+'</b>';
  crumb.querySelector('.short').style.display=phone?'inline':'none';}
 mode=m;
}
mc.addEventListener('click',e=>{const r=mc.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,sz=mc.clientWidth,R=sz/2-4,c=sz/2;
 let best=null,bd=Infinity;leaves.forEach(n=>{const rr=R*n.d/D.max_depth,px=c+rr*Math.cos(n.a),py=c+rr*Math.sin(n.a),d=Math.hypot(px-x,py-y);if(d<bd){bd=d;best=n;}});
 if(best&&bd<=Math.max(8,sz/10))teleport(best.id);});
const miniEl=document.getElementById('mini');let lastY=scrollY;
addEventListener('scroll',()=>{const y=scrollY,hh=hero.offsetHeight;
 if(!phone||y<hh*0.6)miniEl.classList.remove('away');else if(y>lastY+4)miniEl.classList.add('away');else if(y<lastY-4)miniEl.classList.remove('away');lastY=y;},{passive:true});
const _state=window.__spell.state;
window.__spell.state=()=>Object.assign(_state(),{cur,step_open:stepEl.classList.contains('open')||!phone,mini_hidden:miniEl.classList.contains('away'),minimap:{where:mode.name,pin:mode.hero?lit:(mode.focus.length===1?mode.focus[0]:lca(mode.focus)),seen:[...visited].filter(id=>byId[id].leaf).length}});
(function loop(){drawMini();requestAnimationFrame(loop);})();
})();
</script>
</body></html>
"""

if __name__ == "__main__":
    main()
