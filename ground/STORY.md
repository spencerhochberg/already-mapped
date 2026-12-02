# The story's shape: its limit, and where the current framing stands

[Claude · ★ Coordinator · start here] 2026-12-01 about 18:40Z. Spencer pasted a two-act framing from his Codex chat ("Reverse Wireheading builds the cell. Plus One gives the person a way to steer it") and asked: "Tell me the shannon limit of narrative topology in order to appeal to my target demographic". This file is the one place that holds the whole story's shape. Each revision of the framing updates it; it does not live only in chat.

## Audience (provisional, recorded with record_guess.py)

People who build or study AI: alignment and interpretability researchers, ML engineers, and technical founders. Anthropic reviewers are the sharpest edge of this group. The guess rests on where the pieces are headed (the Anthropic reviewer package, the open notebook of the wire test, the Plus One paper). It changes on his word.

What this audience already carries matters. They know specification gaming, reward hacking and outer alignment, so "a system can get better at doing something; how does it find out whether that's what I meant?" lands as the core problem, not a novelty. They discount analogy and trust measured numbers. They read "my method fixes alignment" as a red flag and "here is one unit, here is what fixed it, here is exactly where it still fails" as credible.

## The limit

Shannon's limit for a message is its shortest description. For a story, the counterpart is the shape with no wasted beats, judged against what this audience already knows. Checkable end state:

1. **One question, carried.** A single question is asked in the first minute and answered at the end, and every beat in between moves it. The framing already has it: "How does it find out whether that's what I meant?"
2. **Every edge is "therefore" or "but", never "and then".** Each beat is caused by the one before it. A beat whose removal changes nothing is cut.
3. **One mechanism, shown twice.** The second act is the first act one level up, so the audience learns the pattern once and then recognizes it. This is his Dawkins point ("it's the same thing. It's just one step up") used as structure. Recognition is the cheapest bit to deliver and the one people remember.
4. **Every setup is paid off and every payoff is set up.** No orphan nodes: each beat has an edge in and an edge out.
5. **The last line is decodable before it is said.** The audience can already say what "yours" means when "One bit. Yours." arrives. If they can, the line is the release of what they already hold, which is the shortest possible ending.
6. **For this audience: every claim sits on a measurement on screen.** Each number traces to its source, and the limits are said out loud (the 28 that remain).

## The current framing against the limit

| Limit row | Codex framing | Gap |
|---|---|---|
| 1 One question | Has it, stated plainly | none |
| 2 Therefore/but | Act 1 → Act 2 hinge is "Arithmetic gives you a way to check an answer. For a film, you may be the only person who can say what both cuts missed." That is a "but", which is right | The 28 remaining errors are checkable arithmetic, so they do not motivate Act 2 by themselves. The hinge has to be the checker, not the 28 |
| 3 Same mechanism twice | Present but unspoken: a proved rule wired into the place the model uses ↔ his third choice wired into the editor's next cut | Make it visible: the same picture (a signal entering the unit at the right place, versus a random place) shown in both acts |
| 4 No orphans | "Max belongs wherever someone asks" is a node with no edges | Place it or cut it from this piece (below) |
| 5 Decodable ending | "Save One bit. Yours. for the moment after the cut changes" | none: this is right |
| 6 Measured claims | 1,172 → 28, random place 1,127 (the wire record also has 29 / 1,128 at another size) | One version, sourced on screen; truth machine at release |

## The shape that meets the limit

1. **Cold open (stakes, 1 beat).** One shot of Max and him, the scholarship, the line about who looked up to whom. It answers "why should a direction matter to anyone" before the method starts. This is where the Max story earns an edge in (it opens) and an edge out (it sets up "what you meant").
2. **The question.** A system can get better at doing something. How does it find out whether that's what I meant?
3. **Act 1, the cell.** Two models get the same numbers wrong. Wire a proved rule into the place they learned to use: 1,172 shared errors become 28. The same rule in a random place leaves 1,127. Hold on the last 28 lights: one working unit, what corrected it, where it still fails.
4. **The hinge (but).** That worked because a checker existed: math can say what right means. Most of what we want has no checker except a person.
5. **Act 2, the same picture one level up.** Two cuts of his unicycle trick. Tighter, or on the beat: either is a fine pick. His third choice is "neither lets me see what he invented". It enters the editor at the right place, the next cut holds the setup and landing together, and it lands the way he meant. The audience sees the same entry-point picture as in Act 1 and recognizes it.
6. **Release.** "One bit. Yours."

The One Idea page and the Chamber are where people go afterwards, not beats in the film. One Idea lets a reader follow the argument; the Chamber lets a viewer feel the difference between the cuts.

## Next discriminating check

Show the cut to five people from the audience without narration of the thesis. Count how many can say, unprompted, (a) the question, (b) what the proved rule and his third choice have in common, and (c) what "yours" means. Rows 1, 3 and 5 hold if four of five can.

## Update 2026-12-01 ~19:00Z: the tool-calling baseline is in

The wire chat's baseline (landed 3e58a1af4d71, results-tool-baseline.json) answers "what advantage does this have over conventional tool calling": on accuracy, none when the tool's result is placed last. Wrong of 11,994 under the wrong hint (Qwen / Falcon): no wire 4,084 / 3,730; wire 1,285 / 1,288; tool result after the hint 173 / 304; the net choosing when to call 141 / 450, every miss a no-call. The tool fails only when the hint comes after its result (5,898 / 10,199, worse than nothing), and that contrast is by construction in this harness, not measured. Base models, one hint wording, one seed.

For the story: Act 1 keeps its claim (a proved rule wired into the place the model uses corrects it; the random place does not). It must not claim the wire beats tool calling. The honest line is the one the data supports: where you put the correction matters, inside or outside the model.

## Update 2026-12-01 ~19:50Z: hint after the wire (landed 3fbafe79c7d7)

"Can text talk the wire out of it?" Yes, when the wire is written only before the text. Wrong of 11,994, Qwen / Falcon: no wire 6,704 / 4,163; wire before the hint only 6,665 / 4,083 (random place 6,682 / 4,161); wire before the hint and at the answer 1,367 / 1,217 with no composite called prime. So the honest Act 1 line is: written at the moment of answering, the proved rule held against the hint in three layouts; written earlier it is ignored, but does no harm, where a tool result followed by contrary text did worse than no tool. The wire's edge is a design property (it can always be written at the answer), not immunity, and not accuracy over a tool placed last. Limits: base models, one hint wording, one start, one layer, one early position.
