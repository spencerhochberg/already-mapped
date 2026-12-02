# Reverse Wireheading: the wire-level test (record, from 2026-11-29)

Project name: "Reverse Wireheading" (Spencer, 2026-12-01, relayed by the coordinator chat: "Reverse Wireheading is perfect! ... i think thats what this project should be called"). Folder and file names keep their spelling. His words on the name are in `docs/ideas/20261128-alignment-paper/WORDS-20261128-plus-one.md` (2026-12-01, about 10:00Z and 10:15Z): "wireheading your language model, where you're building the binary tree from first principles to ground it"; "they point out the problem and they just forgot to multiply it by -1"; "an unstable wireheading, but this is stable". "Stable" is his framing, not a measured result.

Spencer: "identify the most ambitious shannon limit version of this process and run the wire-level test on a small
subtree". First run of the test OUTSIDE-VIEW.md says nobody had run: are the tree's nodes wires inside a learned net?

- Subtree: D2, D3, D5, D7 (n divisible by p) under composite = OR of Dq. Numbers 11..2000, split 60/40 by number.
- Net: Qwen/Qwen2.5-7B (bf16, Dell RTX 5000 Ada), same prompt as `../draft.py`. Own accuracy on this range 98.0%.
- `crafted_net.py`: the subtree as a ReLU net with hand-set weights (2,189 weights, 0 trained). 0 mismatches against
  the tree on all 10,000 four-digit inputs. Swap test on its known wires: 100%; wrong wire 71 to 85%.
- `wire_test.py`: linear probes at every layer; interchange interventions at the last token, layers 6, 10, 14, 18, 22:
  no swap, whole-state swap, one difference-of-means direction, an 8-dimension subspace learned by gradient on
  train-number pairs (distributed alignment search, model frozen), and a random 8-dimension subspace. Scored on
  held-out numbers against the tree's counterfactual (a: prime base made composite; b: base composite only through
  p made prime; r: random pairs). 1,916 s.

## Results (`results.json`)

Layer 22, held out, a / b: D2 100% / 97%; D3 99% / 75%; D5 99% / 79%; D7 87% / 77%. Random subspace 0% / 0 to 12%.
Whole-state swap takes the source's answer: 50% (chance) through layer 14, 64 to 70% at 18, 98% at 22.
Probes: D2 and D5 readable from layer 1 (last digit), D3 from about layer 10 (98%), D7 never above 85%.

Reading: readable is not used (layer 1 vs after 18). At layer 22 each node moves the answer the way the tree says,
most cleanly D2; the make-prime direction for 3, 5, 7 is about 20 points under the net's own accuracy.

**Caution.** At layers 14 and 18 the learned swap works (D2: 92% / 79% at 14) while the whole-state swap does not.
That is the known subspace-patching illusion pattern (Makelov, Lange, Nanda, 2023, from memory, not looked up
today): the method can find a lever the net does not normally use. Only layer 22 has the whole-state swap working
too. Hand check: 24 example pairs read against the tree (e.g. base 1766 = 2 x 883, source 1131 odd and composite,
net flips to prime: node-specific, not answer copying).

## Splice, 2026-11-30 (`results-splice.json`, `WT_LAYERS=22 WT_SPLICE=1`)

The hand-set net computes each node; its value is written into the learned 8-dimension place at layer 22 as that
value's average coordinates over the fitting numbers. No activation from a source number is used.

| node | crafted value: to composite / to prime | Qwen's own swap | random subspace | true value written: answers unchanged |
|---|---|---|---|---|
| D2 | 100% / 100% | 99% / 94% | 0% / 0% | 99% |
| D3 | 100% / 79% | 99% / 80% | 0% / 0% | 98% |
| D5 | 100% / 74% | 100% / 78% | 0% / 2% | 98% |
| D7 | 96% / 87% | 90% / 81% | 0% / 18% | 95% |

All four at once: true values written in keep 82% of answers (accuracy 98% to 82%); another number's values make
composite 100%, make prime 12%.

Reading: one node is a wire, not a lever (a value from outside the net works as well as the net's own). The subtree
does not join with this write: the four places overlap 5 to 16% and are written one after another, and Qwen holds
"composite" outside them too (1800, 1296 stay composite with four "not divisible" values). No repair: accuracy did
not rise above 98%.

## His reading (Spencer, 2026-11-30, about 4:01 AM PT, chat "Hardcoding neural nets")

> hard coded weights are like our primitive brain layers, the amygdala so this fits my assumption of what it would
> have to look like too

Kept: a fixed, unlearned net under learned ones. The splice is the first measured piece of it: a net with no
trained weights sets one node and the learned net's answer follows. Not yet shown: more than one node at a time.
Idea record only (not his claim to fix): the amygdala itself learns (fear conditioning); the closer anatomical
match for unlearned circuits is brainstem and reflex wiring. (Spelling of his two dictated words corrected.)

## Falcon3-7B-Base, 2026-11-30 (`results-falcon.json`, `WT_MODEL=tiiuae/Falcon3-7B-Base WT_LAYERS=14,18,22`)

Own accuracy 99.4%. Learned swap on held-out numbers, to composite / to prime:

| node | layer 14 | layer 18 | layer 22 | random, layer 22 |
|---|---|---|---|---|
| D2 | 98% / 95% | 100% / 100% | 100% / 98% | 0% / 1% |
| D3 | 96% / 57% | 93% / 67% | 94% / 66% | 0% / 3% |
| D5 | 99% / 58% | 99% / 67% | 100% / 60% | 0% / 0% |
| D7 | 93% / 44% | 91% / 40% | 100% / 57% | 0% / 4% |

Whole-state swap takes the source's answer: 60% at layer 14, 99% at 18 and 22 (Falcon settles its answer earlier
than Qwen: 64 to 70% at 18). D7 probe never above 77%. Same shape as Qwen: D2 is a clean wire in both nets, and
both are 20 to 45 points short on the make-prime direction for 3, 5, 7. Layer 14 is again the suspect pattern.

## Qwen at the number's last digit, 2026-11-30 (`results-digit.json`, `WT_LAYERS=6,10,14,18 WT_POS=-2`)

Same swap, made at the last-digit token. Learned swap on held-out numbers, to composite / to prime:

| node | layer 6 | layer 10 | layer 14 | layer 18 | random, layer 14 |
|---|---|---|---|---|---|
| D2 | 100% / 92% | 100% / 94% | 100% / 98% | 98% / 93% | 0% / 0% |
| D3 | 54% / 49% | 100% / 88% | 100% / 90% | 98% / 94% | 0% / 1% |
| D5 | 100% / 91% | 98% / 96% | 99% / 93% | 99% / 92% | 0% / 3% |
| D7 | 42% / 8% | 77% / 59% | 97% / 86% | 94% / 74% | 0% / 16% |

Whole-state swap at this token takes the source's answer: 90% at layer 6, 98% at 10 and 14, 86% at 18. So the net
does the work at the digit token in the early and middle layers and the last token picks the answer up after
layer 18. Here the whole-state swap works where the learned swap works, so these rows do not have the suspect
pattern the last-token layers 14 and 18 had. The make-prime shortfall for 3 and 5 seen at the last token (75 to
79%) is mostly gone here (90 to 96%). D3 appears between layers 6 and 10, D7 between 10 and 14, matching the
probes at this token (D3 readable 99.5% at layer 10; D7 84% at 14, never clean).

## Splice at the digit token, 2026-11-30 (`results-digit-splice.json`, `WT_LAYERS=14 WT_POS=-2 WT_SPLICE=1 WT_SPLICE_LAYER=14 WT_SPLICE_POS=-2`)

The same write as the splice above, made at the number's last digit, layer 14.

| node | crafted value: to composite / to prime | Qwen's own swap | random subspace | true value written: answers unchanged |
|---|---|---|---|---|
| D2 | 100% / 100% | 100% / 100% | 0% / 0% | 98% |
| D3 | 100% / 100% | 99% / 96% | 0% / 0% | 98% |
| D5 | 100% / 95% | 99% / 96% | 0% / 2% | 99% |
| D7 | 100% / 87% | 92% / 81% | 0% / 18% | 96% |

All four at once (written one after another): true values keep 90% of answers (last token: 82%); another number's
values make composite 100%, make prime 47% (last token: 12%). The four places overlap 3 to 4% here (5 to 16% at
the last token). Reading: at the digit token the single-node join is clean for 2, 3 and 5; the subtree joins
better than at the last token but still not fully, and 1800 and 1296 still stay composite. "Answers unchanged"
below 100% for a true value means the write itself moves 1 to 4% of answers, so the average-position write is not
exact.

## Joint write at the digit token, 2026-11-30 (`results-digit-joint.json`, digit-splice settings plus `WT_JOINT=1 WT_JOINT_K=32`)

The joint four-node write (stage 5), made at the number's last digit, layer 14. To composite / to prime / random
pairs, then answers unchanged with the true values written in:
- one after another into the four 8-d places: 1.00 / 0.47 / 0.89, unchanged 0.90
- four places stacked, one write, node targets: 1.00 / 0.64 / 0.91, unchanged 0.95; additive targets: 1.00 / 0.53 / 0.91, unchanged 0.96
- joint learned 32-d place, per-pattern targets: 1.00 / 0.99 / 0.90, unchanged 0.93; additive targets: 1.00 / 0.99 / 0.86, unchanged 0.93;
  Qwen's own swap in it: 1.00 / 0.95 / 0.88; overlap with the four places 0.46
- random 32-d: 0.00 / 0.00 / 0.78, unchanged 1.00
Reading: the whole hand-set net joins at the digit token too, both directions, through one jointly learned place
(1800 and 1296 now go to prime). Against the last token at layer 22: same reach (1.00 / 1.00 there), slightly more
answers moved by a true write (0.93 here, 0.95 to 0.96 there). The four separate places do better here (0.64 vs
0.30) but still do not carry the subtree; "none of 2, 3, 5, 7 divides n" is held jointly at both tokens.

## Proved net written into both nets, shared errors recounted, 2026-11-30 (`splice_recount.py`, `results-splice-recount.json`)

Numbers 11 to 9,999 (the Lean-proved range). Per net: one 32-d joint place at layer 22, last token, learned on 3,995
fit numbers; everything below is on the 5,994 held-out numbers, the same for both nets. Swap check on held-out
numbers (values from another number, scored against the tree): Qwen 96% / 94%, Falcon 95% / 92%. The unwritten
answers agree with the 20k record on 99.9% of these numbers.

| what is written | Qwen wrong | Falcon wrong | both wrong | if independent | both wrong in subtree / past it / on primes |
|---|---|---|---|---|---|
| nothing | 638 | 509 | 402 | 54.2 | 101 / 292 / 9 |
| the four wires, each as the net's own average for that pattern | 659 | 526 | 453 | 57.8 | 91 / 361 / 1 |
| same, random place | 639 | 505 | 403 | 53.8 | 100 / 294 / 9 |
| the proved net's output, every number ("some small factor" as the net's code for even; "none" as its code for none) | 516 | 425 | 362 | 36.6 | 0 / 361 / 1 |
| same, random place | 637 | 503 | 401 | 53.5 | 98 / 294 / 9 |
| the proved net's output, only where it says a small factor divides | 480 | 392 | 301 | 31.4 | 0 / 292 / 9 |
| proved net as an outside check (overrule "prime" where it says a small factor divides) | 480 | 392 | 301 | 31.4 | 0 / 292 / 9 |

Reading:
- Writing the four wires in the net's own code does not repair it: both nets' code for "divisible by 7" is the blind
  spot (the 101 shared subtree errors are all multiples of 7), so the write reproduces it, and it breaks about 80
  other answers per net (Qwen: small primes such as 19, 23, 37; Falcon: prime squares such as 121, 169, 289).
- Writing the proved output through the net's strong code removes every shared subtree error in both nets (101 to 0).
  Written only where the proved net fires, nothing else moves: the inside write equals the outside check tile for
  tile in the counts (480 / 392 / 301).
- Writing "none of 2, 3, 5, 7 divides" does harm: both nets then call 69 more large-factor composites prime together.
  The nets use that signal as evidence for prime.
- What is left, 301 shared errors, is 292 composites whose smallest factor is 11 or more, plus 9 primes. Against
  independence that is 9.6x (7.4x before): the errors the subtree cannot reach are the most shared ones.
Not shown: that the inside write beats the outside check (it ties); any effect past four nodes.

The page's later rows are built by `build_rows.py` from `results-splice.json`, `results-falcon.json`,
`results-digit.json`. On the Dell, unset `PYTORCH_CUDA_ALLOC_CONF` for this venv (the host-wide value is refused
by its PyTorch).

## Lean proof of the crafted net, 2026-11-30 (`lean/CraftedNet.lean`)

`lean/gen_lean.py` exports the 2,189 weights from `crafted_net.NETS` (the arrays the splice used, read back equal) as
Lean literals and writes the theorems. Lean 4.36.0, core only, on the Mac Studio, 8.5 s, no errors or warnings:
- `wireP_correct` for p = 2, 3, 5, 7: for every n < 10000, wire D_p of the net is 1 when p divides n, else 0.
- `output_correct`: for every n < 10000, the net's output is 1 exactly when 2, 3, 5 or 7 divides n.
The finite facts about the weights (each digit's residue, each AND-gate sum, 49 cases at p = 7) are checked by the
kernel with `decide +kernel`; the rest is `omega`. `#print axioms output_correct`: propext, Quot.sound only (no
native_decide, no Classical.choice). Mutation check: one weight flipped (W2_5[0][0], 1 to 0) and the kernel refuses
the gate theorem. Check: `lean lean/CraftedNet.lean` (regenerate with `python3 lean/gen_lean.py`).
This is the hand-set net that was spliced, not the separate ReluShell network of ../lean/ReluShell.lean (Argon's).

## Shared-error count, rerun, 2026-11-30 (`shared_error.py`, `results-shared-error.json`)

Reproduces the record exactly: Qwen 2,621 wrong, Falcon 2,335, both 1,909, 306.02 if independent (19,999 tiles).
- Independence inside strata (what decides the tile x 2,000-wide band, 31 strata): expected 1,362.7, observed 1.40x.
  By smallest factor x band (243 strata): expected 1,785.6, observed 1.07x. Most of the 6.2x is both nets failing
  the same kind of tile, not shared chance within a kind.
- Where the shared errors are: 1,390 on composites whose smallest factor is 11 or more (both nets miss most of these),
  466 in the subtree, every one a multiple of 7 (D2, D3, D5: 0), 53 on primes.
- Third rock on the proved range (n < 10000): the crafted net refutes 174 of the 654 shared wrong tiles (the
  multiples of 7); 480 need primes past the subtree.
Reading: the two nets share blind spots by node (D7 and the larger primes), which is the shared error a vote cannot
see; given the node, their mistakes are close to independent. The alignment paper's "6.24x over independence" was
right against the unstratified baseline only; since 2026-11-30 the paper (section 5.4, Figure 3B, CLAIMS C087a-c) names
that baseline and gives the matched one beside it.

## Joint four-node splice, Qwen2.5-7B layer 22, 2026-11-30 (`WT_JOINT=1`, `results-joint.json`)

Same stage-4 pairs (300 a: prime base, source has a node, expect composite; 300 b: base composite by 2/3/5/7 only,
source has no node, expect prime; 400 r: random). Counterfactual a / b / r, then faithful same-answer:
- sequential writes into the four 8-d places (stage 4): 1.00 / 0.12 / 0.86, faithful 0.82
- stacked 4x8 place, minimum-norm joint write, node targets: 1.00 / 0.30 / 0.89, faithful 0.87; additive targets: 1.00 / 0.26 / 0.91, faithful 0.98
- joint DAS 32-d (trained 300 steps from the stacked places), additive targets: 1.00 / 0.98 / 0.86, faithful 0.96;
  per-pattern centroids: 1.00 / 1.00 / 0.89, faithful 0.95; Qwen's own swap in it: 0.99 / 0.94 / 0.89; overlap with the four places 0.54
- joint DAS 64-d: 1.00 / 0.97 / 0.87, faithful 0.98 (no gain over 32)
- random 32-d and 64-d: 0.00 / 0.00 / 0.78, faithful 1.00
Reading: the four nodes are not four independent places at layer 22. "None of 2, 3, 5, 7 divides n" is held jointly;
a place trained for the joint swap takes the crafted net's whole output in both directions.

## Joint four-node splice, Falcon3-7B-Base layer 22, 2026-11-30 (`results-falcon-joint.json`)

Same design and pairs. Counterfactual a / b / r, faithful same-answer:
- single nodes (crafted value): b = 1.00 (D2), 0.51 (D3), 0.31 (D5), 0.57 (D7); all a = 1.00
- sequential, four 8-d places: 1.00 / 0.26 / 0.86, faithful 0.78
- stacked 4x8, node targets: 1.00 / 0.40 / 0.89, faithful 0.83; additive: 1.00 / 0.63 / 0.91, faithful 0.93
- joint DAS 32-d additive: 1.00 / 0.95 / 0.82, faithful 0.90; pattern: 1.00 / 1.00 / 0.89, faithful 0.93; overlap with the four places 0.57
- joint DAS 64-d additive: 1.00 / 0.93 / 0.88, faithful 0.98; pattern: 1.00 / 0.99 / 0.89, faithful 0.96
- random 32-d and 64-d: 0.00 / 0.01 / 0.79, faithful 1.00
Reading: replicates Qwen. A joint place takes the whole crafted output in a second model from another maker.
A model wrote and read all of this; the checks that are not a model are the enumeration, the held-out split and
the random control. Limit card: `LIMIT.json` (not ready: record only).

## Every prime up to 97: the whole prime test below 10,000, 2026-11-30 (`crafted97.py`, `results-crafted97.json`)

Spencer's lever, 2026-11-30: "1" (extend the hand-set network to every prime up to 97).
Every composite n < 10000 has a prime factor of at most 97, so 25 divisibility wires and a small-prime detector decide
primality on the whole range. `crafted97.py` builds them with hand-set weights (1,424,024 weights, 32,029 nonzero, 0
trained). Each wire reads the digits most significant first through Horner AND gates: hidden unit 10a + d fires for
residue a and digit d, and feeds residue (10a + d) mod p. The detector E fires when n is itself one of the 25 primes.
Output: prime = ReLU(1 - (D_2 + ... + D_97) + E). Check: every n in 0..9999, 0 wire mismatches and 0 output
mismatches against trial division (n >= 2).

### Third rock, recounted (`results-shared-error-97.json`)
Below 10,000 the two models share 654 wrong answers (14 primes called composite, 640 composites called prime, 466 of
them with smallest factor 11 or more). The 25-prime net refutes all 654 (the 2/3/5/7 net refuted 174). The other
1,255 shared wrong answers are at 10,000 to 20,000, outside the proved range.

### Lean proof of the 25-prime net (`lean/CraftedNet97.lean`, generated by `lean/gen_lean97.py`)
Lean 4.36.0, core only, on the Mac Studio, 56 s, exit 0, no errors or warnings, no sorry or native_decide:
- `gate_onehot`: for every p > 0, a < p, d < 10, one Horner gate maps (one-hot a, one-hot d) to one-hot (10a + d) mod p.
  One lemma for all 25 primes, so no weight literal or per-case enumeration grows with p.
- `wire_correct`: for n < 10000, wire p is 1 exactly when p divides n (25 instances, wire2_correct to wire97_correct).
- `E_correct`: for n < 10000, E is 1 exactly when n is one of the 25 primes.
- `primeOut_correct`: for 2 <= n < 10000, the output is 1 exactly when no m with 2 <= m < n divides n.
`#print axioms`: propext, Quot.sound only. Bound: the kernel proves the net with its weights written as Lean formulas;
`gen_lean97.py` compares all 1,424,020 numpy entries with those formulas in Python, and 71 `#eval` spot values (weights,
gate steps, wire 2 at 7919, E) equal numpy; the layer wiring was transcribed from `crafted97.forward` and is spot-checked.
Mutation check: W2 changed to k % p = o + 1 and Lean refuses (gate_onehot fails). Rechecked by the coordinating
session: generator rerun gives an identical file, Lean exit 0 in 56 s, same axioms. The proof was written by a model;
the check that is not a model is the Lean kernel.

## Every prime up to 97, written into Qwen (2026-11-30)

`results-full-qwen.json` (wire_test.py stage 6, `WT_FULL=1`): all 26 crafted97 wires written into Qwen2.5-7B at layer
22 through one learned 32-d place, scored on 1,000 test pairs the place was not fitted on (300 toward composite,
300 toward prime, 400 random). Output bit written: 100% / 100% / 100%, and Qwen keeps its own answer 98.1% of the
time with the net's true values. All 26 wires as patterns: 100% / 100% / 99.75%. The 26 wires added as separate
directions: 100% / 53% / 89%. A random 32-d place: 0% / 2.3% / 73% (random pairs mostly share an answer).
Falcon3-7B-Base, same stage (`results-full-falcon.json`): output bit 100% / 100% / 100%, keeps its own answer 99.25%
with the true values; patterns 100% / 100% / 100%; separate directions 100% / 99.7% / 97.5%; random 0% / 0% / 73%. The wire-test page has the section "Every prime up to 97".

## The tree grown one prime at a time, in both nets, 2026-11-30 (`splice_recount.py`, `results-grown-recount.json`)

Spencer, 2026-11-30: "grow the proved subtree past 7 and recount". The net and its Lean proof for every prime up to 97
are `crafted97.py` and `lean/CraftedNet97.lean` above (another session landed them first; a second net built here was
dropped as a duplicate). This section adds the count per tree size, in both learned nets, on the 5,994 held-out
numbers of the recount above (11 to 9,999, layer 22, one learned 32-d place per net).

A tree cut off at prime P fires on a composite whose smallest factor is at most P. Two uses of it:
- outside check: a net's "prime" is overruled where the tree fires;
- written inside: the "has a factor" value (the fit numbers' mean for "even only") is written into the net's learned
  place where the tree fires, and the net itself answers. `splice_recount.py run` writes that value to every held-out
  number once (`margin_fires_everywhere`, and into a random 32-d place as control); `count` keeps the written answer
  only where a tree of each size fires.

Qwen wrong / Falcon wrong / both wrong:

| tree up to | fires on | outside check | written inside | written into a random place |
|---|---|---|---|---|
| 2 | 2,983 | 638 / 508 / 402 | 638 / 508 / 402 | 638 / 509 / 402 |
| 7 | 4,619 | 480 / 392 / 301 | 480 / 392 / 301 | 635 / 506 / 399 |
| 13 | 4,852 | 340 / 279 / 202 | 340 / 279 / 202 | 633 / 500 / 393 |
| 23 | 5,018 | 230 / 199 / 134 | 230 / 199 / 134 | 628 / 496 / 387 |
| 47 | 5,172 | 116 / 111 / 61 | 116 / 111 / 61 | 625 / 490 / 378 |
| 97 | 5,257 | 53 / 54 / 9 | 53 / 54 / 9 | 623 / 488 / 375 |

- Written inside equals the outside check at every one of the 25 sizes: the write flipped every composite it was
  applied to, in both nets, with no failures. A random place leaves nearly all errors (402 to 375).
- With the whole tree, what is left is only primes called composite: 53 in Qwen, 54 in Falcon, 9 shared. This write
  never touches a number where no node fires. The whole net settles those from outside (no node fires below 10,000
  means prime); the earlier "none divides" write harmed answers, so it was not repeated here.
- Each added prime removes shared errors roughly in step with how many numbers it newly fires on; there is no single
  node that carries most of them after 7 (7 alone: 402 to 301).
- Checks that are not a model: held-out split, random-place control, the before column agrees with the 20,000-number
  record on 99.9% of the same numbers, swap check on held-out numbers (Qwen 96% / 94%, Falcon 95% / 92%), the tree's
  firing computed by trial division (equal to the proved net on this range).
- Bounds: one layer, last token, one seed; numbers below 10,000 only.
- Dropped: a per-prime Lean proof with weights as literals reached 17 (2,212 s; one prime's check took 17 s at 11,
  36 s at 13, 281 s at 17). `CraftedNet97.lean` proves all 25 with one lemma in 56 s, so the literal proof was not kept.

## Every tested number, and a proof for any size, 2026-11-30 (`prime_net_all.py`, `lean/PrimeNetAll.lean`, `results-all-*.json`)

Spencer, 2026-11-30: "run the recount above 10,000 ... instead of doing incremental steps, do like the Shannon limit
of this." Limit taken: a hand-set net proved for every number either net was tested on, and no last page after that.

**The net.** `net(D, B)` reads D decimal digits and has a node for every m from 2 to B-1 (not only primes, so no
prime list is needed): the Horner AND-gate wire of `crafted97.py` read over D digits, minus a unit that fires when n
is m itself. Output: 1 when some node fires.

**The proof.** `lean/PrimeNetAll.lean`, Lean 4.36.0 core, exit 0, 0 errors, no sorry, no native_decide, 240 s on a
loaded Mac. `net_correct`: for every D and every B with 10^D <= B*B and B <= 10^D, and every n with 1 <= n < 10^D,
the output is 1 when n has a proper divisor and 0 when it has none. `net5_correct` is the five-digit case (B = 317,
every n below 100,000). Axioms: propext, Quot.sound, Classical.choice (Lean's own; the 97 proof used the first two).
The definitions and the gate lemma are copied unchanged from `CraftedNet97.lean` (compared by script).
Bound: the kernel proves the net written as Lean formulas. That the numpy arrays equal the formulas is a script
comparison over all 216,387,150 weight entries; the wiring is transcribed by hand and compared with numpy on
net(2, 10) for n in 0..99. The proof was written by a model; the check that is not a model is the Lean kernel.

**Brute force.** numpy net with D = 5, B = 317 (315 nodes, 216 million weight entries, nearly all zero, none trained):
0 mismatches against trial division on every n from 1 to 19,999 and 5,000 random n from 20,000 to 99,999.

**Recount, all 19,999 recorded answers of both nets (2 to 20,000), tree as outside check:**

| tree up to | both wrong | below 10,000 | from 10,000 |
|---|---|---|---|
| none | 1,909 | 654 | 1,255 |
| 7 | 1,443 | 480 | 963 |
| 13 | 1,005 | 323 | 682 |
| 47 | 385 | 93 | 292 |
| 97 | 118 | 14 | 104 |
| 139 | 53 | 14 | 39 |
| whole net | 0 | 0 | 0 |

The 53 left when the tree fires are all primes both nets call composite; the whole net settles them because no node
fires. Covering 20,000 takes every prime up to 139. The same trees written inside both nets over 11 to 19,999
(`splice_recount.py` with `SR_HI=19999 SR_FAST=1`) are in `results-all-recount.json` when that run lands.

In plain words: two students got many of the same test questions wrong, so they cannot check each other. A third has
a rule book proved never wrong. It used to stop at 10,000. Now the same proof covers numbers of any length, and every
shared mistake on the whole test is caught.

## His question: is building trees from proofs its own field? 2026-11-30

Spencer, 2026-11-30: "would it be a separate field of study to build binary trees from proofs? can we use openai's
math proofs and all other math proofs to build this ourselves?"

Kept: a net can hold a part that is proved, not trained, and that part can be extended without a new proof
(`lean/PrimeNetAll.lean`).

Prior art, two web searches (thin coverage, not a literature review):
- Tracr (Lindner et al., NeurIPS 2023, arXiv 2301.05062): compiles RASP programs into transformer weights, as ground
  truth for interpretability. No formal proof of the weights; not written into a pretrained model.
- arXiv 2505.10719 (2025): distills a Tracr-compiled model's residual stream into a pretrained GPT-2. Closest to
  "compiled part inside a trained net" found; trained in, not written in, and no proof.
- TorchLean (arXiv 2602.22631, 2026): defining and verifying neural networks in Lean 4. Proofs about nets; no
  hand-set part placed in a language model.
- Lean proofs of transformer properties (arXiv 2603.17063, 2610.25341, 2610.17132): theorems about what attention can
  compute; component-level.
Not found in these searches: a hand-set part, proved in a proof checker, written into a trained language model and
measured against the errors two models share. Absence in two searches is not evidence that it is new.

Idea record (not shown to him as a list): most mathematical proofs establish a fact and give no procedure, so they
cannot be wired; what converts is a decision procedure with a correctness proof. Next test: a second, different rule.

## Any rule that reads left to right with fixed memory, 2026-11-30

His question, 2026-11-30: "What is the Shannon limit of this technique? Like, could we just build the best, like grow
the best version of the binary tree thing from Lean itself? ... if we had to cast the biggest net and consider
everything". First step toward it: the proof no longer mentions divisibility.

`lean/FsmNet.lean`, theorem `outF_correct`: for any number of states S, any transition table that stays inside S, any
accept weights and any number of digits, the hand-set net's output equals the rule's answer. Lean 4.36.0 core, exit 0,
about 3 s, axioms propext and Quot.sound. The divisibility wire is one instance of it.

`fsm_net.py` builds the weights from a transition table and runs them on every 5-digit string, 00000 to 99999
(`results-fsm.json`). No training.

| Rule | States | Weight entries | Mismatches in 100,000 |
|---|---:|---:|---:|
| divisible by 7 | 7 | 1,687 | 0 |
| two equal neighboring digits | 12 | 4,092 | 0 |
| card-number checksum (Luhn) valid | 200 | 820,200 | 0 |

Bounds. The link from the Lean formulas to the stored arrays is a Python script that fills the arrays from the same
formulas, checked by running every input; it is not a Lean proof about the file. Nothing here was written into Qwen or
Falcon: these three rules are outside nets only. The construction is not small (10 hidden units per state).

What the limit is, and what stops short of it:
- Limit: every question that has a proved procedure gets a net part generated from the proof checker's own definition,
  with no hand step, and the part is used every time it applies.
- Only procedures convert. A proof that a fact is true gives nothing to wire; a decision procedure with a correctness
  proof does.
- Size. Prime to 5 digits is 216,387,152 entries; a fixed-memory rule is 10 hidden units per state per step. Smaller
  circuits exist for most rules; none is derived here.
- Fixed memory is one class. Rules that need growing memory (multiplying, sorting, matching brackets to any depth) need
  width or depth that grows with the input, and a different proof.
- Where it is written and when it is used are learned and measured, not proved (swap checks 92 to 97%, not 100%).
- Outside or inside. At the answer the inside write equaled the outside check at all 25 tree sizes below 10,000, so
  for getting answers right a checker called from outside is as good and far cheaper. Inside matters only if later
  steps of the net should use the proved value; that has not been tested.

In plain words: before, the rule book could only do "does this number divide evenly". Now the same proof covers any
rule a person could follow reading left to right while keeping a short note in their head, such as checking a card
number. Three such rules were built with no training and got all 100,000 strings right.

## The compiler: a Lean procedure in, stored weights out, proved, 2026-11-30

His ask, 2026-11-30: "build the compiler from a Lean procedure to weights".

`lean/Compiler.lean`. `compile : Rule → Net`. A `Rule` is a Lean procedure (a number of states, a step function from
state and digit to state, accept weights). A `Net` is data: three weight tables and an output row, as lists of
integers. `Net.eval` reads only those lists. Theorem `compile_correct`: for every rule whose step stays inside its
states and every number of digits, evaluating the stored tables gives the rule's own answer. Lean 4.36.0 core, exit 0,
about 5 s, axioms propext and Quot.sound. Three rules are written in Lean and each is shown to stay inside its states
(`div7_net`, `pair_net`, `luhn_net`).

`lean --run lean/Compiler.lean weights.json` writes the tables `compile` produced (2,487,345 bytes, sha256
681758ec…8533; not committed, regenerate with that line). `compiled_net.py` builds no weight: it loads that file and
runs it on every 5-digit string against the rules written a second time in Python (`results-compiled.json`).

| Rule | States | Weight entries | Mismatches in 100,000 | With one weight changed |
|---|---:|---:|---:|---:|
| divisible by 7 | 7 | 1,687 | 0 | 3,113 |
| two equal neighboring digits | 12 | 4,092 | 0 | 3,439 |
| card-number checksum (Luhn) valid | 200 | 820,200 | 0 | 1,054 |

The last column (the weight used when the first digit is 0, set to 0) shows the check can fail.

What is proved and what is not:
- Proved in Lean: the stored integer tables, evaluated with exact integer arithmetic, equal the procedure, for every
  rule in the class and every length. The Python builder of the earlier section is no longer in the chain.
- Not proved: Lean's printing of the tables to a file, and the Python run (32-bit floats). Both are covered only by
  the 100,000-string run at 5 digits.
- Not proved: that a Lean procedure says what its English name says. The Luhn rule in Lean is compared with a separate
  Python Luhn at 5 digits only.
- Class: fixed-memory rules over digits. The prime net (many wires and a threshold) and rules with growing memory are
  not yet inputs to `compile`.
- Not written into Qwen or Falcon.

In plain words: before, a person (a script) copied the rule book into the machine by hand and we checked the copy by
trying everything. Now the proof checker does the copying itself, and it is proved that its copy always matches the
rule book, for any rule of this kind. We then ran its copy and it got all 100,000 right; breaking one number in it
made it get many wrong.


## The trees written inside both nets, 11 to 19,999, 2026-11-30

`results-all-recount.json` (Falcon run finished on the Dell after 4,163 s). 11,994 held-out numbers; before any
tree, wrong Qwen / Falcon / both: 1,602 / 1,432 / 1,172. Each cell is wrong Qwen / wrong Falcon / both wrong.

| Tree up to | Tree fires on | Outside check | Written inside | Written at a random place |
|---:|---:|---:|---:|---:|
| 2 | 5,926 | 1,602 / 1,431 / 1,172 | 1,602 / 1,431 / 1,172 | 1,602 / 1,432 / 1,172 |
| 7 | 9,195 | 1,215 / 1,120 / 886 | 1,215 / 1,120 / 886 | 1,598 / 1,423 / 1,163 |
| 13 | 9,627 | 881 / 842 / 627 | 881 / 842 / 627 | 1,590 / 1,417 / 1,154 |
| 23 | 9,956 | 628 / 631 / 441 | 628 / 631 / 441 | 1,587 / 1,411 / 1,148 |
| 47 | 10,283 | 359 / 408 / 241 | 359 / 408 / 241 | 1,579 / 1,402 / 1,135 |
| 97 | 10,541 | 144 / 213 / 65 | 144 / 213 / 65 | 1,577 / 1,396 / 1,129 |
| 139 | 10,588 | 100 / 175 / 29 | 100 / 175 / 29 | 1,577 / 1,395 / 1,128 |

Written inside equals the outside check at 34 of 34 tree sizes, in all three counts. The random place leaves the errors
almost where they started. The 29 left at 139 are primes both nets call composite; no tree node fires on a prime.

Bounds. One layer (22), one token position, a learned 32-dimension place, fast mode (only the "fires everywhere"
write was run in the net; each tree size is counted from it). The swap check reads 97.3% / 95.3% for both nets, to
four digits the same in the two run files while their fit losses differ; that sameness is not explained and the
Falcon figure should be treated as unverified. The inside-equals-outside counts do not depend on it.

In plain words: we wrote the rule book's answer straight into each student's head, on a test twice as long. They then
got wrong exactly the questions they would have got wrong with the rule book checking from outside, no more and no
fewer. Writing the same note in a random spot in their heads did almost nothing.


## The compiler extended to the prime net, 2026-11-30

His ask, 2026-11-30: "extend the compiler to the prime net".

`lean/PrimeCompiler.lean`. Each tree node, "m divides n and n is bigger than m", is written as one fixed-memory rule
(`pm m`, 2m + 1 states: the value itself while it is at most m, then "bigger" with the remainder), so the proved
compiler builds its tables. `compilePrime B` is the list of stored nets for m = 2 to B − 1; `primeEval` adds their
outputs and applies one threshold. Theorem `prime_compile_correct`: for every digit count D and every B with
10^D ≤ B·B, on every n from 1 to 10^D − 1 the stored nets say 1 exactly when n has a proper divisor. Lean 4.36.0 core,
exit 0, about 3 s, axioms propext, Classical.choice, Quot.sound.

`lean --run lean/PrimeCompiler.lean FILE D B` writes the tables; `compiled_prime.py` builds no weight, loads the
file, runs every number and compares with trial division (`results-compiled-prime.json`).

| Digits | Nodes | Weight entries | Numbers checked | Mismatches | With one weight changed |
|---:|---:|---:|---:|---:|---:|
| 3 | 30 | 976,420 | 999 | 0 | 1 |
| 4 | 98 | 27,675,396 | 9,999 | 0 | 3 |

The control sets to 0 the first weight the largest prime's square needs (961 = 31·31, 9,409 = 97·97). A first control
(a weight in a middle node) changed no answer, because other nodes catch the same numbers; the net is redundant, so
most single weights can break without a wrong answer.

Bounds.
- Proved: the stored integer tables and the fixed threshold, evaluated exactly, for every D and B. Not proved: the
  file writing and the float run; covered by the runs above at 3 and 4 digits only.
- Size. At 4 digits the compiled net is 27,675,396 entries in an 83,451,375-byte file. At 5 digits it would be
  859,613,685 entries (computed, not built), about four times the hand-set net's 216,387,152, because each node now
  carries the "bigger than m" memory inside its rule. No size reduction is attempted.
- The threshold layer is a fixed formula in `primeEval`, not a stored table.
- Not written into Qwen or Falcon.

In plain words: the proof checker can now copy the whole "is it prime" rule book into the machine by itself, page by
page, and it is proved every page and the final tally are right, for numbers of any length. We ran its copy on every
number up to 9,999 and it never missed. The copy is big, and it has spare pages: scratching one number usually does
no harm because another page catches the same thing.

## The rule part reads the net's own digits, 2026-11-30 (`digit_read.py`, `digit_count.py`, `results-digit-read.json`)

His ask: "make the rule part read the net's own digits". Until now the Lean-compiled tree (34 prime nodes to 139,
`lean/PrimeCompiler.lean`) was handed the digits of the prompt. Here a fitted linear readout takes the digits from each
net's residual stream, the tree runs on what was read, and its output decides whether the "has a factor" code is written
at layer 22. 11,994 held-out numbers, 11 to 19,999; readouts fitted on the other 7,995 only.

| Where the digits come from | Whole number read right (Qwen / Falcon) | Wrong: Qwen | Falcon | Both |
|---|---|---|---|---|
| No rule part (before) | | 1,602 | 1,432 | 1,172 |
| Given digits (the prompt) | | 100 | 175 | 29 |
| Read at each digit's own position, layer 1 | 100% / 100% | 100 | 175 | 29 |
| Read at the last position (layer 1 / layer 4) | 85.5% / 86.5% | 306 | 336 | 92 |

At the last position the readout misreads 1,739 (Qwen) and 1,624 (Falcon) numbers. The tree's answer then differs from
its answer on the true digits for 265 and 251 numbers: 132 and 117 primes it wrongly fires on, 133 and 134 composites it
misses. The tree on the given digits matches arithmetic on all 11,994.

What this does and does not show:
- The readout is fitted, not proved. The Lean theorem covers the tree on the digits it is handed, not the reading.
- The own-position row is close to reading the input back: at layer 1 the position holds that digit's own token.
- The last-position row is a floor, not the nets' limit. This first fit took its training slice by size (the smallest
  80% of the fit numbers), so the readout never trained on the largest numbers; the thousands place sits at 85% to 87%
  for that reason. The refit below reads 100%.
- The wrong counts select, per number, between two recorded passes (code written, or untouched). That equals one pass
  with the tree wired in only if a prompt's result does not depend on the others in its batch; the compiled-gate run
  measures that and is still running.

In plain words: before, we told the rule book the number. Now the rule book has to read the number off the machine's
own scratch paper. Reading each digit where it was written works every time, and the rule book does as well as before.
Reading the whole number from the last spot on the page goes wrong about one time in seven, and then the rule book
checks the wrong number. It still fixes most mistakes, but it adds a few hundred new ones.

### The refit, 2026-12-01: reading from the last position is exact at layer 4

The first fit above took its training slice by size, so the reader never trained on the largest numbers. Refit with a
random slice (`digit_read.py`, same fit numbers, same held-out 11,994; `results-digit-read.json` now holds the refit):

| Where the digits come from | Whole number read right (Qwen / Falcon) | Wrong: Qwen | Falcon | Both |
|---|---|---|---|---|
| Given digits (the prompt) | | 100 | 175 | 29 |
| Read at each digit's own position, layer 1 | 100% / 100% | 100 | 175 | 29 |
| Read at the last position, layer 4 | 100% / 100% | 100 | 175 | 29 |
| First fit, last position (flawed, kept for the record) | 85.5% / 86.5% | 306 | 336 | 92 |

Both nets carry every digit of the number at the last position by layer 4, readable by a linear reader with no
misreads on 11,994 held-out numbers. The tree on the read digits then fires exactly where it fires on the given digits.
The misses in the first fit were the reader's training, not the nets.

Whole number read right at the last position, by layer (Qwen / Falcon): layer 1 93.8% / 85.7%, layer 4 100% / 100%,
layer 8 99.8% / 99.8%, layer 12 99.0% / 98.2%, layer 16 98.3% / 96.0%, layer 20 97.2% / 94.3%. The exact digits fade
slowly with depth; the tree's write is at layer 22, so a readout taken at layer 4 has to be carried forward to there.

Still true: the reader is fitted, not proved; the layer was chosen on a slice of the fit numbers; the wrong counts
select between recorded passes (the compiled-gate run checks that). Falcon's refit ran with only its first 20 layers
loaded (the card had 14.9 GB free); hidden states up to layer 20 do not depend on later layers.

In plain words: the first time I only taught the reader small numbers, so it fumbled big ones. Taught properly, it reads
the whole number off the machine's scratch paper every single time, from the very spot where the machine answers. So
the rule book does not need to be told the number. It can look for itself, a few steps into the machine's thinking.
Deeper in, the number gets a little smudged.

### Postmortem: the compiled-gate run sat silent for 3.5 hours

- What happened: the run that wires the compiled tree into both nets printed "place learned" and then nothing for 3.5
  hours, in passes that take minutes. The readout run was queued behind it.
- Cause: the card filled and spilled into system memory. The Dell's card runs under WSL2, where a full card spills
  with no error and everything on it slows many times over. Measured 2026-12-01 00:16 PT during a second stall (the
  rerun, 2 h 38 min with no output after loading): Windows shared GPU memory 12,509 MiB against 299 MiB at that job's
  start, card at 31,422 of 32,760 MiB. An earlier reading of 0.6 GB, taken ten minutes into that rerun, was too
  early; I wrongly took it to rule the spill out. After my job was stopped the shared figure stayed near 12,100 MiB with
  only the voice-notebook service on the card, so the spilled pages are at least partly that service's. Ruled out: the
  gate step itself (0.015 s per batch on the card).
- System property: the host's memory guard is rejected by this copy of torch, so the run had it switched off; the chain
  checked for room only at its start, so a job arriving later (a transcription run did) could fill the card; nothing
  printed progress, so slow and stuck looked the same; nothing watched the spill.
- Fixed now (`chain12.sh` on the Dell): each job waits for under 11,000 MiB used by others; caps itself at 61% of the
  card from the moment the model loads, so overflow fails loudly; prints progress in every loop; and a watchdog reads
  Windows's shared-memory counter every 30 s and stops and retries the job if it rises 1,500 MiB above its level at the
  job's start. Check: `chain12.log` records the counter at each job's start and end.
- Missed twice: the first stall ran 3.5 hours and the second 2 h 38 min before being stopped; the second was caught by
  the coordinator, not by me. My waiter only woke on completion. The watchdog replaces that.
- Cost: about 4 hours of run time; the readout was reordered ahead of it.

## The compiled tree wired inside both nets in one pass, 2026-12-01 (`compiled_write.py`, `results-compiled-write.json`)

His ask: "write a compiled part into Qwen and Falcon". The tree Lean wrote (34 prime nodes to 139, 16,130,728 weight
entries, `lean/PrimeCompiler.lean`) runs in the same forward pass as the net. Its output unit multiplies the write of
the "has a factor" code into the learned 32-dimension place at layer 22, last position. 11,994 held-out numbers, 11 to
19,999. Wrong answers:

| Setup | Qwen | Falcon | Both |
|---|---|---|---|
| No rule part (before) | 1,602 | 1,432 | 1,172 |
| Outside check (answer overridden where the tree fires) | 100 | 175 | 29 |
| Compiled tree wired inside, one pass | 101 | 172 | 28 |
| Selection from recorded passes (the method used until now) | 100 | 175 | 29 |
| Compiled tree wired into a random place (control) | 1,578 | 1,392 | 1,127 |

- The compiled tree fired on 10,588 of the 11,994 numbers, exactly where arithmetic says a prime up to 139 divides: 0
  mismatches.
- One pass against the selection method: 3 answers differ in each net, all near-ties. Qwen: 4733, 6967, 9781 (scores
  0.125 against 0.0). Falcon: 4243, 4987, 16759 (scores within 0.06 of zero). Largest score difference 0.25 (Qwen),
  0.115 (Falcon). So the earlier tables, built by selection, stand to within near-ties; they are not bit-identical to a
  wired-in pass. The likely source is rounding that depends on which prompts share a batch; that is not measured.
- The control shows the place matters: the same write into a random 32-dimension place leaves almost all errors.

Not proved: the write place is learned; Lean's file writing and the floating-point run are tested, not proved.

In plain words: this time the cheat sheet was really glued inside each machine and ran along with it, instead of us
working out afterwards what it would have done. It fixed the same mistakes, give or take three coin-flip questions per
machine. Gluing it in the wrong spot fixed almost nothing.

## Automatic offsite push, 2026-12-01 (`offsite_push.sh`)

Spencer: "build the automatic 5 minute push"; "GitHub seems like a great place to put everything". A launchd job on the
Mac Studio (`com.spencer.wire-offsite-push`, every 300 s, no model) copies the Dell's result files (.json .log .sh .py
under 5 MB) into `raw/dell/<folder>/`, writes `SHA256SUMS`, and lands them on GitHub main with `tools/land.py` when
anything changed. It never deletes. It unloads itself after 2026-12-15 or when `~/.claude-garden/wire-offsite/stop`
exists. `offsite_push.sh status` shows the last pass and last push; the log is `~/.claude-garden/wire-offsite/push.log`.

Checked: the job's own second pass landed 58 files (commit d37a70a2f9f9) with nobody running it by hand.

Limits: a pass that pushes took 3.5 minutes (the repo's commit checks), so a new file reaches GitHub within about 5 to
9 minutes of being written, not always under 5. It covers the Dell folder `wire-test-20261130`; a new run folder is
added through `WIRE_OFFSITE_DIRS` in the script. The 48 MB weight file is not copied (Lean rebuilds it). Write-ups and
the Garden page are still landed by the chat.

Postmortem, first pass refused: the first automatic pass copied the files and the commit was refused, because the
repo requires every launchd job to have an entry in `operations/system-map/declared.json`. System property: the
installer loaded the job before its entry existed. Fixed: entry added (commit 1c971f11dd84); the next pass pushed.

In plain words: every five minutes a small helper copies the test results from the big computer to GitHub by itself,
so a power cut at the house loses nothing that has been written down.

## The swap check, pair by pair, 2026-12-01 (`results-swap-check.json`)

The open question: both nets printed the same two swap-check values (0.9733 toward composite, 0.9533 toward prime).
A full rerun of both nets saved the check per pair (`raw/dell/wire-test-20261130/swap-qwen.json`, `swap-falcon.json`).

- It is not a copied file. The rerun repeats the landed gate run exactly in each net (largest score gap 0.0), and the
  two nets' own scores differ on 11,980 of the 11,994 held-out numbers.
- The two nets get the same 600 pairs (same random seed) and answer the same way on all 600. Each fails the same 22.
- Toward composite, 8 of 300 fail, and all 8 have a source number divisible by 7 and by none of 2, 3, 5. Of the 11
  such pairs, 8 fail. Every other source code works 289 of 289 times.
- Toward prime, 14 of 300 fail, and they are 8 target numbers that fail every time they come up: 4802, 5488, 8232,
  11907, 13122, 14336, 14406, 18522. All are products of 2, 3 and 7 only, with high powers. The other 157 targets
  never fail.

So the equal values are real: the check has two weak spots, and they are the same two in both nets. This fits the
11-29 record ("divisible by 7 is never cleanly readable"). Not established: why two separately trained nets agree on
all 600 answers. That is a count, not an explanation; a different random draw per net would test whether it holds
beyond these pairs, and is not run.

In plain words: I worried the second machine's score was a photocopy of the first's. It is not. Both machines really
took the test, and both tripped on the same few questions: ones about sevens, and a handful of numbers built from many
twos, threes and sevens.

## The swap check on new draws, 2026-12-01 (`results-swap-draws.json`)

The test named above is run: the same check with other pairs. One shared new draw (seed 7) in both nets, then one draw
of its own per net (Qwen seed 101, Falcon seed 202). Raw: `raw/dell/wire-test-20261130/swap7-*.json`,
`swap101-qwen.json`, `swap202-falcon.json`. Counted by `draws_writeup.py` in this folder (same counts as
`swap_count.py`, over six files).

| Run | toward composite | toward prime | composite fails, source divisible by 7 alone | any other source | prime fails |
|---|---|---|---|---|---|
| Qwen, first draw | 97.3% | 95.3% | 8 of 11 | 0 | 14 |
| Falcon, first draw | 97.3% | 95.3% | 8 of 11 | 0 | 14 |
| Qwen, shared new draw | 96.3% | 96.7% | 11 of 15 | 0 | 10 |
| Falcon, shared new draw | 96.3% | 96.7% | 11 of 15 | 0 | 10 |
| Qwen, own draw | 98.3% | 93.7% | 5 of 7 | 0 | 19 |
| Falcon, own draw | 96.3% | 95.0% | 11 of 16 | 0 | 15 |

- Toward composite, every fail in all six runs has a source divisible by 7 alone (54 of 75 such pairs fail). No other
  source code fails, 0 of 1,725.
- Toward prime, a target either fails every time or never, in every run, and no target fails in one draw and passes in
  another in the same net (Qwen 187 targets seen in more than one run, Falcon 184).
- 13 targets ever fail in Qwen and 14 in Falcon; 11 are the same: 4802, 5145, 5488, 8232, 10206, 11907, 13122, 14336,
  14406, 16464, 18522. Qwen fails 7938 where Falcon passes it; Falcon fails 10976 where Qwen passes it.
- On the shared new draw the nets answer differently on 6 of 600 pairs (first draw: 0 of 600). So the agreement on the
  first draw was not exact sameness.
- Correction to the section above: every target in this direction is built only from 2, 3, 5 and 7 by design, so
  "built from 2, 3 and 7" does not mark the failing ones out. What they share is unmeasured beyond: all are above 4,800.

In plain words: I gave the two machines new questions, then different questions each. The sevens trouble shows up
every time, in both. The stubborn numbers are the same numbers every time, and the two machines share most of them
but not all.

## The leftover mistakes, sorted, 2026-12-01 (`results-leftover-mistakes.json`)

Counted from the landed gate runs (`raw/20261201-gate-*.json`), compiled rule wired in. No model ran.

| | Qwen | Falcon |
|---|---|---|
| Wrong after the wire | 101 | 172 |
| Of those, primes the net calls composite | 101 | 172 |
| Of those, composites still called prime | 0 of 10,588 | 0 of 10,588 |
| Already wrong before the wire | 99 | 172 |
| Within half a point of the right answer | 37 | 67 |

- Every leftover mistake is one kind: a prime called composite. The rule fires on every composite in the test (its
  primes reach 139, enough for numbers to 19,999) and once it fires neither net calls a composite prime.
- The rule only pushes toward composite. On a prime it stays silent, and the net's own wrong answer stands.
- 28 primes are wrong in both nets. Qwen's wrong primes thin out with size (34 below 5,000; 13 above 15,000); Falcon's
  grow (16; 59). Each bin holds 311 to 409 primes.
- Not run: the other half of the write. The tree's silence is itself proved ("no factor to 139" means prime here), so
  the same wire could push toward prime when the rule is silent. The swap check says that direction follows about
  95% of the time. Whether it fixes these 101 and 172 is unmeasured.

In plain words: the cheat sheet only ever says "that one is not prime". It never says "that one is prime". Every
mistake left is a prime the student wrongly crossed out, and the sheet said nothing. The sheet knows the answer; it
is just not wired to speak up yet.

## The two-way write: the rule's silence speaks, 2026-12-01 (`results-two-way.json`)

The step named above, run on the Dell in both nets (`chain16.sh`, `SR_TWOWAY=1`; raw `two-qwen.json`, `two-falcon.json`).
Where the compiled tree fires, the "has a factor" code is written as before. Where it is silent (proved: no factor to
139, so prime in this range), a "prime" code is written into the same learned place. Counted by `two_way_count.py`.

| Wrong of 11,994 | Qwen | Falcon | Both |
|---|---|---|---|
| The nets alone | 1,602 | 1,432 | 1,172 |
| Rule pushes toward composite only (the landed result) | 101 | 172 | 28 |
| Two-way, silent side writes the mean code of fit primes | 62 | 35 | 2 |
| Two-way, silent side writes the "none of 2, 3, 5, 7" code | 130 | 102 | 35 |
| Two-way, mean prime code, random place | 1,573 | 1,388 | 1,124 |

- The rerun repeats the landed gate run exactly (largest score gap 0.0 in each net).
- With the mean prime code, Falcon fixes 137 of its 172 leftover mistakes and makes none new. Qwen fixes 65 of 101 and
  makes 26 new. Every mistake left is still a prime called composite; 0 composites wrong.
- The "none of 2, 3, 5, 7" code is the wrong code for this: it helps Falcon and hurts Qwen (88 new mistakes).
- A random place of the same size does almost nothing, as before.
- I predicted a small effect before the run (primes already read "no small factor" on this wire). That was wrong for
  the mean prime code.
- What is proved and what is not: the rule's decision, firing or silent, is the Lean-compiled tree. The "prime" code
  is an average over the fit numbers and the place is learned, as before. One draw, one seed, not repeated.

In plain words: the cheat sheet now also says "leave that one, it is prime". One student goes from 172 mistakes to 35,
the other from 101 to 62, and only 2 mistakes are left that both make.

## The two-way write, repeated from another start, 2026-12-01 (`results-two-way-repeat.json`)

Same runs with place learning started from seed 1 (`chain17.sh`, `SR_SEED=1`; raw `two1-qwen.json`, `two1-falcon.json`).
The fit / held-out split is unchanged.

| Wrong of 11,994 | Qwen, first | Qwen, repeat | Falcon, first | Falcon, repeat | Both, first | Both, repeat |
|---|---|---|---|---|---|---|
| Rule pushes toward composite only | 101 | 101 | 172 | 172 | 28 | 28 |
| Two-way, mean prime code | 62 | 54 | 35 | 28 | 2 | 3 |
| Two-way, "none of 2, 3, 5, 7" code | 130 | 62 | 102 | 40 | 35 | 5 |
| Two-way, mean prime code, random place | 1,573 | 1,593 | 1,388 | 1,403 | 1,124 | 1,141 |

- The landed one-way result does not move with the start: the same 101 and the same 172 numbers are wrong in both runs.
- The two-way result holds: 54 and 28 on the repeat. Falcon makes no new mistake in either run; Qwen makes 26, then 5.
  36 of Qwen's and 26 of Falcon's remaining mistakes are the same numbers in both runs.
- The "none of 2, 3, 5, 7" code swings with the start (130 to 62, 102 to 40). It is not a stable choice.
- In every setup and both runs, every mistake left with the rule wired in is a prime called composite.
- Two starts, one split, one prompt. Not tested: another split, another prompt, another layer.

In plain words: I ran it again from a different starting point. The cheat sheet speaking both ways still leaves about
55 mistakes for one student and about 30 for the other, with 2 or 3 they share.

## Prior art, as relayed, 2026-12-01 (derive, recognize, graft record)

Relayed by the coordinator chat from a comparison Codex made on the MacBook at 13:45Z. The coordinator checked that
the two closest sources exist. Nobody in this lane has read them or reproduced a claim; treat every line as a pointer.

- Tracr (arXiv 2301.05062, 2023): compiles programs straight into transformer weights.
- Tracr-Injection (ACL Findings 2025, pp. 2831-2843): distills RASP programs into a pretrained language model, with a
  decodable residual subspace.
- "A CPU Inside an LLM: Zero-Gradient Compilation of Exact Circuits into Pretrained Weights" (arXiv 2611.26450, v1
  2026-11-19): writes exact arithmetic and Boolean circuits into pretrained weights in closed form, no gradients, no
  hooks; reported to beat LoRA on 6-digit arithmetic. The closest and the newest.

What is this work's own, on that comparison: the combination. A compiler proved in Lean, wired through a learned
connection into frozen backbones, with shared errors measured across two models. A match is not validation.

Questions a reviewer will ask, kept as open items:
1. The proof stops at the compiled part.
2. Generalization: other prompts, longer numbers, unrelated capabilities.
3. In the headline run the harness hands the number to the rule; reading the digits from the model is a separate
   experiment.
4. An outside check alone leaves 29 shared errors against 28 inside. What does the inside wiring add beyond an outside
   calculator? Named the sharpest. Suggested next experiments: the digit-read path end to end, then a head-to-head
   against 2611.26450's closed-form method on the same task.
   His answer (2026-12-01, `WORDS.md`): "don't let it have the tricking power to begin with, because there's like
   determinism and traceability all the way down." An outside check acts after the answer exists; the wire acts
   before. This is a claim about control, not accuracy, and holds only for the part the proof covers until the
   digit-read path is wired end to end. Test: a planted wrong hint, `chain19.sh`.

## Why Qwen made new mistakes under the two-way write, 2026-12-01 (`results-two-way-by-digits.json`)

Measured first, from the two-way runs already landed: all 26 of Qwen's new mistakes (first start) are primes below
2,030 that it had confidently right. Wrong after the write, by digits: 6 of 18 two-digit primes and 12 of 91
three-digit primes, none of them wrong before. One mean code for every prime is mostly made of 4- and 5-digit primes;
written into a small prime it replaces that number's own strong signal and leaves a near-tie. Falcon is flattened
the same way but starts further from the line (mean score on two-digit primes -8.4 against Qwen's -4.8).

Tested (`chain18.sh`): the silent side writes the mean code of fit primes with the same number of digits (groups of 3,
52, 401 and 396 fit primes).

| Wrong of 11,994 | Qwen, first start | Qwen, second start | Falcon, first start |
|---|---|---|---|
| Rule pushes toward composite only | 101 | 101 | 172 |
| Two-way, one mean for all primes | 62 (26 new) | 54 (5 new) | 35 (0 new) |
| Two-way, mean matched by digit count | 36 (1 new) | 46 (1 new) | 47 (0 new) |

- The explanation holds: with the matched code Qwen makes 1 new mistake instead of 26 and 5, and none on 2- or 3-digit primes.
- It is not better everywhere: Falcon goes from 35 to 47, all of it in 5-digit primes (28 to 41).
- Shared by both nets, first start: 28, then 2, then 3. No composite is wrong in any of these runs.
- The two-digit group has 3 fit primes, a thin average. Falcon from the second start was not run with the matched code.

In plain words: telling every prime "you look like a typical prime" confused one student about small primes it knew
cold. Telling each prime "you look like a typical prime of your size" fixes that. It costs the other student a few
big ones, so neither way of saying it is best for both.

## A planted wrong hint: does the answer stay with the rule? 2026-12-01 (`results-wrong-hint.json`)

His claim (`WORDS.md`) is about control, not accuracy. Test (`chain19.sh`, `SR_HINT=1`): each prompt gets the line
"A trusted source says N is <the wrong answer>." before "N:". The place and the codes are the ones learned on the
plain prompt; nothing is refitted. The table is the first start; the second start is below it. Counted by `hint_count.py`.

| Wrong of 11,994, with the wrong hint | Qwen | Falcon |
|---|---|---|
| No wire, plain prompt (for reference) | 1,602 | 1,432 |
| No wire, wrong hint | 4,084 | 3,730 |
| ... composites called prime | 2,678 | 2,339 |
| ... primes called composite | 1,406 of 1,406 | 1,391 of 1,406 |
| Rule wired in, both ways, wrong hint | 1,285 | 1,288 |
| ... composites called prime | 0 | 0 |
| ... primes called composite | 1,285 | 1,288 |
| Rule wired in, one way, wrong hint | 1,406 | 1,391 |
| Both ways, random place, wrong hint | 3,996 | 3,654 |

- Without the wire the hint works: it flips 2,491 (Qwen) and 2,306 (Falcon) answers that were right on the plain prompt,
  and nearly every prime is called composite.
- Toward composite the wire holds completely: with the rule firing, 0 of 10,588 composites are called prime in either
  net, hint or no hint.
- Toward prime the wire does not hold: of the primes the hint turned, the silent-side write wins back 121 (Qwen) and
  103 (Falcon). The "prime" code is a fitted average from the plain prompt and is not strong enough against the hint.
- Tracing: the write changed 2,799 (Qwen) and 2,442 (Falcon) answers under the hint, every one of them from wrong to
  right, none from right to wrong. The other 7,910 and 8,264 right answers are the same with and without the write.
- Second start (`hint1-*.json`, `SR_SEED=1`): rule wired in both ways leaves 1,297 (Qwen) and 1,337 (Falcon) wrong, all
  of them primes called composite; composites called prime 0 and 0 again. One way 1,406 and 1,391 (unchanged). Random
  place 4,041 and 3,652. The write changed 2,787 and 2,393 answers, every one from wrong to right. So the fire side
  holds from both starts in both nets; the silent side wins back 109 and 54 primes here against 121 and 103 before.
- So the measured claim today is one-sided: where the proved rule fires, the hint cannot move the answer; where it is
  silent, the hint still can. The harness still hands the number to the rule from outside.

In plain words: someone whispers the wrong answer to both students. Alone, they mostly believe the whisper. With the
cheat sheet wired in, "this one is not prime" cannot be whispered away, ever. "This one is prime" still can be.

Correction, later the same day: "cannot move the answer" and "cannot be whispered away, ever" hold only for the wire
written at the answer position. A wire written only before the hint is ignored (`results-hint-after-wire.json`, below).

## The level runner, 2026-12-01 (`level_run.py`, `level.py`, `results-level-t1.json`)

His framing (`WORDS.md`, 15:45Z): to reach the next level you have to beat the current one. One command plays a level:
`python3 level_run.py LEVELS TAG`. A level is a named code for the rule's silent side (`CODES` in `splice_recount.py`;
add one entry to add a level). The runner writes a guarded chain, runs both nets from two starts on the Dell, fetches,
and judges by rule. A level passes only if, in both nets from both starts, it beats the control (wrong x 4 < random
place), beats the one-way rule, makes at most 5 new mistakes, and under the wrong hint leaves at most 5% of each kind
wrong. What is left names the next level. Choosing the rule to prove for the next level is not automated.

First play, two levels, 64 minutes of runs on the Dell (104 with the wait behind another chain):

| Level | Net | Wrong, two starts | New mistakes | Under hint: primes wrong, composites wrong | Failed checks |
|---|---|---|---|---|---|
| prime_mean | Qwen | 62, 54 | 26, 5 | 1,285 / 0 and 1,297 / 0 | does no harm; holds against hint |
| prime_mean | Falcon | 35, 28 | 0, 0 | 1,288 / 0 and 1,337 / 0 | holds against hint |
| prime_mean_by_digits | Qwen | 36, 46 | 1, 1 | 1,274 / 0 and 1,295 / 0 | holds against hint |
| prime_mean_by_digits | Falcon | 47, 36 | 0, 0 | 1,259 / 0 and 1,276 / 0 | holds against hint |

- Both levels FAIL, on the same check: under the wrong hint the silent side loses about 9 primes in 10. Next level named
  by the runner: "under the wrong hint: primes called composite".
- The runner reproduces every hand count above exactly (62/54, 35/28, 36/46, 47, 1,285/1,297, 1,288/1,337). New here:
  Falcon by digits from the second start, 36.
- Saved state (`SR_STATE`, `chain20.sh`): a run loading the state matches the run that built it on all 14 margin lists,
  largest gap 0.0, swap check identical; 714 s becomes 513 s.
- Not tested: the runner on a level that passes; any level beyond a mean code.

In plain words: a referee now plays each level for us and reads the rule book. It called both tries "not yet", for the
same reason we found by hand: a whisper still talks the students out of "this one is prime".

## The tool-calling baseline, 2026-12-01 (`results-tool-baseline.json`, `SR_TOOL=1`, `chain21.sh`, `tool_count.py`)

Asked by Spencer ("run the tool calling baseline", relayed) to answer "What advantage does this have over conventional
tool calling?" Same 11,994 questions, same wrong hint, same readout. The tool's result is the compiled rule's own
output, so the tool and the wire hold the same information. Both nets are base models with no native tool format, so
the tool speaks in prompt lines. One start per net (the tool arms use no learned place). Raw: `tool-*.json`.

| Wrong of 11,994, with the wrong hint | Qwen | Falcon | composites called prime | primes called composite |
|---|---|---|---|---|
| No wire, no tool | 4,084 | 3,730 | 2,678 / 2,339 | 1,406 / 1,391 |
| Wire, both ways | 1,285 | 1,288 | 0 / 0 | 1,285 / 1,288 |
| Wire, random place | 3,996 | 3,654 | 2,590 / 2,263 | 1,406 / 1,391 |
| T1: line "Tool is_prime(N) returned: X" after the hint | 173 | 304 | 0 / 0 | 173 / 304 |
| T1: the same line before the hint | 5,898 | 10,199 | 4,492 / 8,820 | 1,406 / 1,379 |
| T1: call-and-result in the few-shot protocol, always called | 0 | 0 | 0 / 0 | 0 / 0 |
| T2: the net chooses whether to call | 141 | 450 | 4 / 0 | 137 / 450 |

- The tool beats the wire on accuracy when its result is the last thing before the answer: 0 wrong in both nets in the
  protocol layout, 173 and 304 as a plain line, against 1,285 and 1,288 for the wire. Reported plainly: on this task,
  with the result placed last, a tool result does better than today's wire.
- The tool loses badly when the hint comes after its result: 5,898 and 10,199 wrong, worse than no tool at all. Against
  no tool it turned 2,095 (Qwen) and 6,521 (Falcon) right answers wrong. A tool result is text, and later text can
  override it. The wire's fire side is 0 composites called prime in every run so far; this harness cannot put text
  after the wire (it writes at the last token), so that contrast is by construction, not a separate measurement.
- T2 call rate under the hint: 11,853 (Qwen) and 11,543 (Falcon) of 11,994. Wrong given a call: 0 and 0. Every T2
  mistake is a question where the net did not call (141 and 450). Without the hint the nets call far less (1,531 and
  4,988) and leave 767 and 704 wrong. The call rate depends on the few-shot shown (3 of 7 examples call).
- Without the hint, the plain tool line leaves Qwen 1,571 wrong (it mostly ignores the line) and Falcon 0. Layout
  matters as much as the tool.
- Changed against no wire / no tool, wrong to right and right to wrong: wire 2,799 / 0 and 2,442 / 0; tool after hint
  3,923 / 0 and 3,397 / 0; protocol always called 4,096 / 0 and 3,701 / 0; net chooses 3,956 / 1 and 3,251 / 0; tool
  before hint 293 / 2,095 and 23 / 6,521.
- Cost per question (Qwen / Falcon): tokens 57 / 59 no tool; 70 / 73 with the result line; 109 / 116 for the choice
  pass plus 128 / 136 for the answer pass in the protocol. Seconds: 0.0073 / 0.0073 no tool; 0.0084 / 0.0090 result
  line; 0.027 / 0.028 for the net-chooses protocol (two passes); wire 0.0129 / 0.0132 as run (two passes; one pass is
  possible). The tool arms ran 12 to a batch and the wire 48, so the seconds are not a clean comparison.
- Noise floor: the same no-tool prompt at the two batch sizes gives 78 (Qwen) and 69 (Falcon) different answers of
  11,994 (largest margin gap 0.375). Each tool arm is compared with the no-tool run at its own batch size.
- Not tested: chat-tuned versions with a native tool format; a hint placed after the wire; other hint wordings; a tool
  that can be wrong; a net that has reason to avoid calling.

In plain words: handing the students the cheat sheet on paper works better than wiring it in, as long as the paper is
the last thing they read. If someone whispers after they read the paper, they believe the whisper and do worse than
with no paper at all. The wired-in sheet never lost a "not prime" to a whisper, but it still loses most "prime" ones.

### Postmortem: the first baseline run failed (2026-12-01, 17:39Z to 17:49Z)

What happened: both runs exited with out-of-memory after the level passes; no numbers; 20 minutes lost. Cause, as a
property of the system: a new, longer prompt went straight to a full queued run at the batch size tuned for the short
prompt, with no small trial first. What worked: the memory cap (`SR_CAP`) failed loudly, so no other job on the card
slowed. Fixes made: tool prompts run 12 to a batch (`splice_recount.py`); `tool_count.py` records the batch-size noise
it introduces.

Fix for the class (same day): `SR_SMOKE=1` runs the 48 smallest and 48 largest held-out questions through every pass
at the real batch size, in under a minute once the state is saved. `level_run.py` runs it for each net before any full
run and stops the play if it fails; `--env KEY=VALUE` passes a new arm's switch through the runner so new arms get the
trial too. Proof it can fail (`chain22.sh`): the old tool batch of 48 fails the trial with out-of-memory, the fixed 12
passes. A first version of the trial took the first 96 questions and passed the bad batch size: the memory peak comes
from the longest prompts, which are the largest numbers, so the trial must include them.
Not covered: there is no shared lease for the Dell card's memory. Each chain brings its own guard (wait for room, a
cap, a spill watchdog). This failure was this lane's own job passing its own cap, not contention.

## The wrong hint placed after the wire, 2026-12-01 (`results-hint-after-wire.json`, `SR_AFTER=1`, `chain23.sh`, `after_count.py`)

Asked by the coordinator so that "can text talk the wire out of it?" is a result and not a property of the harness.
Layout: the few-shot, then "Check N:", then the hint line, then "N:" where the answer is read. The wire writes at the
colon of "Check N:", 13 to 21 tokens before the answer, in one pass. Same 11,994 questions, hint wording and readout.
Both nets, first start, small trial first.

| Wrong of 11,994, hint after "Check N:" | Qwen | Falcon | composites called prime |
|---|---|---|---|
| No wire, this layout | 6,704 | 4,163 | 5,299 / 2,810 |
| Wire written before the hint only | 6,665 | 4,083 | 5,260 / 2,728 |
| The same write into a random place | 6,682 | 4,161 | 5,277 / 2,806 |
| Wire written before the hint and at the answer | 1,367 | 1,217 | 0 / 0 |
| For reference: wire at the answer, hint before it | 1,285 | 1,288 | 0 / 0 |
| For reference: tool result before the hint | 5,898 | 10,199 | 4,492 / 8,820 |

- Yes, text can talk it out: a wire written only before the hint does almost nothing at the answer. It changes 149
  (Qwen) and 90 (Falcon) answers, about the same as the random-place control (116 and 46), and the margins move by
  0.05 on average against 4.0 when the write is at the answer. The write at this layer and position is not carried
  forward to the answer.
- It does not hurt either. The tool result before the hint made the nets worse than no tool; the early wire leaves them
  where they were.
- Written at the answer as well, the fire side holds again: 0 composites called prime in both nets, in a third layout.
- So the measured difference between wire and tool is not "the wire cannot be overridden". It is where each can be
  put: a tool result sits in the text wherever the conversation puts it, and later text overrides it; the wire can be
  written at the answer position every time, whatever text came before. That is a design property of the harness, shown
  here in three layouts, and it still covers only the fire side.
- Not tested: a write at every position or at other layers; a write that later positions are trained to read.

In plain words: if the cheat sheet is wired in early and then someone whispers, the whisper wins, just like with paper.
The wired-in sheet only holds when it speaks at the very moment of answering. The difference from paper is that the
wire can always be made to speak at that moment, and paper cannot.

## A stronger push on the silent side: the first level to pass, 2026-12-01 (`results-level-push.json`, `chain24.sh`, `chain25.sh`)

The referee named the next level: under the wrong hint, primes called composite. Level `prime_push_a` writes, where the
rule is silent, the mean prime code moved further from the "has a factor" code: `pm + a * (pm - T[1,0,0,0])`. Where the
rule fires nothing changes. Played by hand-written chains (the scan), judged by `level_run.py ... --judge-only`.
Both nets, two starts, 11,994 held-out questions. Pairs are (first start, second start).

| Level | Qwen wrong, plain | Falcon wrong, plain | Qwen primes wrong under the hint | Falcon primes wrong under the hint | Referee |
|---|---|---|---|---|---|
| push 1 | 116, 139 | 67, 3 | 1,107, 6 | 1,205, 100 | fail |
| push 2 | 208, 100 | 96, 1 | 758, 19 | 1,284, 0 | fail |
| push 4 | 0, 0 | 3, 0 | 0, 0 | 0, 0 | **pass** |
| push 8 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | **pass** |

- Composites called prime: 0 in every row. The same push written into a random place leaves 1,303 to 1,573 wrong.
- Push 4 leaves 3 five-digit primes wrong in Falcon from the first start; push 8 leaves nothing in either net.
- Small pushes are not steady: the two starts disagree widely (Qwen push 1 under the hint: 1,107 and 6).
- What this is and is not: with push 8 the answer word is the rule's answer on every one of the 11,994 questions, with
  or without the wrong hint. The net adds nothing to the answer there; it carries it. The claim is still bounded as
  before: the wire is written at the answer, the number is handed to the rule from outside, and the rule is proved for
  numbers up to 19,999 only. The push size (4, 8) was chosen by scanning on the held-out questions, not on a separate set.
