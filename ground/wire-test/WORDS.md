# Reverse Wireheading, the wire test: his words

Spencer's words about this work, verbatim, with the time. Relayed text is marked as relayed.

## 2026-12-01, about 15:05Z, typed into the coordinator chat (relayed by the coordinator)

Asked what wiring the rule inside adds over checking the answer from outside (reviewer question 4):

> if you check it from the outside, Claude, you'll know that like you can't control when it's happening the first time. So like if you allow it to think about what to do to like trick you, then you have something to be tricked, then you're screwed. You must make it impossible to be like, don't let it have the tricking power to begin with, because there's like determinism and traceability all the way down. And it's like, why did it do the thing? I have no idea. That is unacceptable. Why did the rocket explode? I don't know. We must not have been paying attention to it. No, that's not how this works.

## 2026-12-01, about 15:45Z, dictated in the chat "Hardcoding neural nets"

> It seems like there is some path to get to the learned net from the lean kernel. And it's just like, you must go through the abstractions. Like, you have to realize that it's like a sphere that's growing outward, and it's growing outward like a tree is growing its cylinder, but it's spherical. And in order to be able to get to the next level, you have to like beat the current level, like a video game. Do you agree with me? And how would you like automate this pipeline to be able to like speed run the like learned part of a net?

## 2026-12-01, about 16:10Z, typed into the coordinator chat (relayed by the coordinator)

Asked by someone "What advantage does this have over conventional tool calling?":

> run the tool calling baseline

## Kept

- K1. An outside check acts after the answer exists, so the first bad answer always gets out. His words: "you can't control when it's happening the first time"
- K2. The thing being checked has room to work against the check; wiring the rule inside removes that room. His words: "don't let it have the tricking power to begin with"
- K3. Every answer should trace back to a part whose behavior is known. His words: "determinism and traceability all the way down"
- K4. The proved part grows outward one layer at a time, and a layer is entered only after the one inside it is passed. His words: "in order to be able to get to the next level, you have to like beat the current level"
- K5. The wire is measured against the ordinary way of doing the same job before any advantage is claimed. His words: "run the tool calling baseline"

Form: keep

## Record notes (agent, not his words)

- This is a claim about control and traceability, not accuracy. The 28 against 29 shared mistakes does not test it.
- Scope today: it holds only for the part the proof covers. The headline run still hands the number to the rule from
  outside; the place the rule writes into and the code it writes are learned. Until the digit-read path is wired end
  to end, the net is not closed to the outside.
- Test in progress (2026-12-01): a planted wrong hint in the prompt, no wire against the wired rule, with the share of
  answers changed by the write (`chain19.sh`).
- Tool-calling baseline run 2026-12-01 (`results-tool-baseline.json`): with its result placed last, the tool beats
  today's wire on accuracy (0 wrong against 1,285 and 1,288). With the hint placed after the result, the tool does worse
  than no tool (5,898 and 10,199 wrong). So accuracy is not the wire's advantage today; what is left of K1 to K3 is
  that a tool result is text that later text can override. That contrast is by construction here, not yet measured.
- Hint placed after the wire, run 2026-12-01 (`results-hint-after-wire.json`): a wire written only before the hint does
  almost nothing at the answer (6,665 and 4,083 wrong against 6,704 and 4,163 with no wire). So "text cannot talk the
  wire out of it" is false as a general claim. What holds: written at the answer position, the fire side lost no
  composite to the hint in three layouts; and the wire can always be written there, where a tool result's place in
  the text is not fixed. K2 ("don't let it have the tricking power") is supported only in that narrower form today.
