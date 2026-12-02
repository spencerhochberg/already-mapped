#!/usr/bin/env python3
"""The Spencer limit: how many yes/no questions it takes, on average, to reach any idea on the map.

    python3 map/spencer_limit.py            prints H, L, log2 N and L/H
    python3 map/spencer_limit.py --json     the same as JSON

Weight per idea = 1 + the number of the four audience reading sequences that include it (a provisional demand
proxy until real visit data exists). H is the entropy of those weights (Shannon 1948): no index, menu or search
can average fewer questions. L is the average depth of a Huffman tree over the same weights (Huffman 1952),
which always lands in H <= L < H + 1. log2 N is a flat list with no weights. Standard library only.
"""
import heapq
import itertools
import json
import math
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "idea-topology.json"


def weights(d):
    seq = d["sequences"]
    return {n["id"]: 1 + sum(n["id"] in s for s in seq.values()) for n in d["nodes"]}


def entropy(ws):
    tot = sum(ws)
    return -sum(v / tot * math.log2(v / tot) for v in ws)


def huffman_depths(w):
    """Depth of every leaf in a Huffman tree; ties break by first-seen order (same rule as plan/build.py)."""
    c = itertools.count()
    heap = [(v, next(c), [k]) for k, v in w.items()]
    heapq.heapify(heap)
    depth = {k: 0 for k in w}
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        for k in a[2] + b[2]:
            depth[k] += 1
        heapq.heappush(heap, (a[0] + b[0], next(c), a[2] + b[2]))
    return depth


def limit(path=DATA):
    d = json.loads(Path(path).read_text())
    w = weights(d)
    tot = sum(w.values())
    H = entropy(list(w.values()))
    depth = huffman_depths(w)
    L = sum(w[k] * depth[k] for k in w) / tot
    flat = math.log2(len(w))
    assert H <= L < H + 1, (H, L)
    return {"ideas": len(w), "H": H, "L": L, "log2N": flat, "ratio": L / H}


def main():
    r = limit()
    if "--json" in sys.argv:
        print(json.dumps(r, indent=2))
        return
    print(f"ideas on the map        {r['ideas']}")
    print(f"H, the Spencer limit    {r['H']:.3f} questions (entropy of the idea weights)")
    print(f"L, the Huffman tree     {r['L']:.3f} questions")
    print(f"log2 {r['ideas']}, a flat list   {r['log2N']:.3f} questions")
    print(f"ratio L/H               {r['ratio']:.2f}")


if __name__ == "__main__":
    main()
