# Already Mapped

**Already mapped. Always true.**

By Spencer Hochberg

## One idea

**A system can get better at what it does. It only finds out whether that is what you meant when a check enters at the place where it decides.**

The same mechanism, built three times at three sizes:

| Size | Where the check enters | What happened | Open it |
|---|---|---|---|
| **The cell** | A proved rule, wired into the place a model answers | Two models shared 1,172 wrong answers on "is n prime" (of 11,994). Wired in: 28. The same rule in a random place: 1,127. | [ground/wire-test/FINDINGS.md](ground/wire-test/FINDINGS.md) |
| **The harness** | A record of every step, so anyone can check what happened | Each idea, test and file traces back to its source; the numbers below rerun from one script. | [SOURCES.md](SOURCES.md), [map/](map/) |
| **The person** | Your one bit (Plus One), entering where the next cut is made | Two edits of a trick are both fine picks; his third choice names what both missed, and the next cut lands the way he meant. | [ground/STORY.md](ground/STORY.md) |

Learn it once at the cell; recognize it at the harness and at the person. Everything else in this repository sits behind these three.

## The trail map

![The trail map: 38 ideas as a ski resort. A base lodge, four lifts, 37 runs rated green to double black by how many other ideas each needs first, and a gondola through the three sizes.](trail.png)

Know the shape before you go. Each run is rated by how many other ideas you need first; start on the greens. Nothing here is hard: even a double black, you can slide down on your butt. ([map/TRAIL.md](map/TRAIL.md); rebuild with `python3 map/trail.py`)

## Where everything is

![The map: 38 ideas joined into a binary tree. Each ring out from the center is one yes/no question.](map.png)

Any of these 38 ideas in about five yes/no questions: the Spencer limit is 5.17.

| Part | Direction | What it is | Folder |
|---|---|---|---|
| **Already Clean** | top down | the essay: the claim stated whole | [clean/](clean/) |
| **The map** | bottom up | the field guide: 38 ideas, each with its address, and the math of the limit | [map/](map/) |
| **The ground** | in the world | the films and the measured tests (the wire test) | [ground/](ground/) |

Also here: [plan/](plan/) (the plan being implemented, and the page that draws the map above) and [specs/](specs/) (the build specs behind it). [SOURCES.md](SOURCES.md) lists where every file came from.

## The numbers

| | Questions to any idea, on average |
|---|---|
| H, the Spencer limit (entropy of the idea weights; no way of finding an idea by yes/no questions can average fewer) | 5.168 |
| L, the map's tree (Huffman 1952; always within one question of H) | 5.222 |
| A flat list (log₂ 38, every idea equal) | 5.248 |

Weight per idea = 1 + how many of the four audience reading routes include it. That is a provisional demand proxy until real visit data exists, so today's weights are nearly flat and the tree beats a flat list by only a little. With uneven weights the tree can beat a flat list by more.

## How to check the numbers

```
python3 map/spencer_limit.py && python3 map/test_spencer_limit.py
```

Python 3 standard library only. It reads [map/idea-topology.json](map/idea-topology.json) and prints H, L, log₂ 38 and L/H. `python3 plan/build.py` rebuilds the map page from the same file; it reproduces [plan/index.html](plan/index.html) byte for byte.
