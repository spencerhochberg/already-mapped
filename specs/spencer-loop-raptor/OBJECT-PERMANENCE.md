# Object permanence: he can always see every piece, where it is, and what holds it

Question (2026-12-01): "will we be able to post our films along with the post? i have absolutely no idea where they went, i'm still screaming to myself inside a cell wall and lack a mechanism to see what i'm making and what state it is in, what the bottlenecks are, if things are stuck or anything really. from my perspective as a symbiotic system i have not yet earned object permanence. clean sheet a deterministic explicit raptor to solve this category of residuals". This file narrows SPEC.md (same folder) to that category.

## End (one line)

Every piece he is making is on the status board with its state, its next move, what holds it, and its ETA. Nobody writes that by hand, and it is never stale without saying so.

## What went wrong in the instance (2026-12-01, about 19:46Z to 21:17Z)

- **The board went silent.** Every publish after 19:46Z was refused by a legibility gate (a status line of 40 words against a 30-word limit). The board kept its old face and backed off for an hour. Nothing said so.
- **The film tracker was hand-kept.** Its last write was 19:50Z, and its promised "link about 20:05Z" passed with no change.
- **A finished film was stuck.** It sat in a publish queue (database busy, retrying), and that stall showed nowhere he looks.
- **The status line showed "0 of 0 steps".** Setting it cleared its steps, and nothing filled them back in.
- **Fixed:** the line is 17 words and the five films are its steps. Editing the published state to skip the backoff is not allowed.

## Clean sheet

| Entity | States | Who writes the move (never by hand) |
|---|---|---|
| Piece (film, page, paper) | SAID → BUILDING → READY → PUBLISHED → HIS → OUT | the tool that did the work: render start and end, the readiness check, the publisher (try, refused, uploaded), playback, his recorded word, the posting review |
| Hold on a piece | QUEUED, REFUSED(gate, why), STALLED(budget), WAITING_ON(owner) | the same tools, at the moment they refuse or wait |
| The board's own face | FRESH, STALE(since, why) | the publish result |

- Every move is one line on the intent ledger (SPEC.md). The board is a replay of it, so a step can't read "0 of 0" while pieces are open.
- A publish refusal is a hold on its piece, carrying its reason, and it shows on the board at once.
- A stale board face draws itself as stale (red edge, "last true at 19:46Z, why") on every surface that reads it. Nothing that refuses the board is allowed to make it silent.
- An over-limit line is cut short with a visible "…", never refused. The legibility gate still refuses real layout faults.

## Delete

The hand-kept baking board (it becomes a replay). Clearing a status line's steps (pieces fill them). Promised times typed into prose (the ETA is a field, and missing it writes LATE).

## Gate

The board's self-test gains three cases:
1. a 40-word status line publishes cut short and does not refuse;
2. a refused publish draws the STALE face with its reason;
3. a status line with open pieces never shows 0 steps.
A replay test feeds the day's events (a film queued, the board refused) and must show both holds.

## Order

1. The board's three self-test cases above.
2. The publisher and the render step append piece lines through one shared helper.
3. The baking board becomes a replay.

## Postmortem (blameless)

Cause: the board's only state for "my last publish failed" was a backoff timer. That is a state inferred from a timer, which Raptor step 0 forbids. Fix: the STALE face and the cut-short rule. Extent of condition: any surface that publishes through a gate and keeps its old face on refusal has the same blind spot.

## Addendum: the film on his own screen

A finished film that the same author had already looked at was refused for local opening by a review rule, and that refusal is correct: a check written by the author does not count. The missing piece is an explicit state: **LOOKED_BY_OTHER**, meaning a frame look by a reviewer from a different model family, written to the ledger between READY and ON_SCREEN. Opening a film should require that line instead of a look written by the author.

## Addendum: machines are pieces too

Spencer: "the dell gpu is currently tasked and i have no way of knowing with what". A check of the GPU box (names, run times and folders only) found the GPU at 97%, 25.1 of 32.8 GB used, with two always-on voice services and one research job started two minutes earlier.

New entity: **Machine slot** (a GPU, a render slot). States are FREE and HELD(by piece, since, memory, ETA). It is written by the job that takes the slot, and the board shows one line per machine. That way a long run is a visible choice, and no machine is a mystery.
