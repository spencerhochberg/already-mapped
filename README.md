# Already Mapped

**Any of 38 ideas in about five yes/no questions.** By Spencer Hochberg.

## [Explore it at already-mapped.spencerhochberg.com](https://already-mapped.spencerhochberg.com)

[![The map: 38 ideas joined into a binary tree. Battle Format is picked, and its five yes/no answers, 10010, are lit from the center out.](images/map.png)](https://already-mapped.spencerhochberg.com)

**The map.** Tap any idea and its yes/no questions light up from the center out; the answers are its address.

[![Feel the limit: bars for H, the tree's average questions and a flat list, a demand slider, and the tree rebuilt for that demand.](images/limit.png)](https://already-mapped.spencerhochberg.com/#limit)

**The limit.** Make some ideas far more wanted and the floor drops. Entropy (Shannon 1948) and Huffman's tree (1952) are recomputed on every move.

[![The trail map: 38 ideas as a ski resort, with four lifts, runs rated green to double black, and a gold gondola through the cell, the harness and the person.](images/trail.png)](https://already-mapped.spencerhochberg.com/#trail)

**The trail map.** The same 38 ideas as a ski resort. Each run is rated by how many other ideas you need first; start on the greens.

[![The wire test: 1,172 shared mistakes as dots. Written in at the answer, 29 are left; the same rule in a random place leaves 1,128.](images/wire.png)](https://already-mapped.spencerhochberg.com/#wire)

**The wire test.** Two models shared 1,172 wrong answers on "is n prime" (of 11,994). The proved rule, grown to full size and written in where each model decides, leaves 29; the same rule in a random place leaves 1,128 (28 and 1,127 with the Lean-compiled rule wired in one pass). [FINDINGS.md](ground/wire-test/FINDINGS.md) has every row and its check.

The films are coming.

---

## The numbers

| | Questions to any idea, on average |
|---|---|
| H, the Spencer limit (entropy of the idea weights; no way of finding an idea by yes/no questions can average fewer) | 5.168 |
| L, the map's tree (Huffman 1952; always within one question of H) | 5.222 |
| A flat list (log₂ 38, every idea equal) | 5.248 |

Weight per idea = 1 + how many of the four audience reading routes include it, a provisional demand proxy until real visit data exists. Check them with `python3 map/spencer_limit.py && python3 map/test_spencer_limit.py` (Python 3 standard library only).

## What is here

[clean/](clean/) the essay · [map/](map/) the 38 ideas and the math of the limit · [ground/](ground/) the measured tests · [site/](site/) the page above, rebuilt with `python3 site/build.py` · [plan/](plan/) · [specs/](specs/) · [SOURCES.md](SOURCES.md) lists where every file came from.
