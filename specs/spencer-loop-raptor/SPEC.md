# The Spencer loop, clean sheet: one ledger from his words to the finished thing

[Claude · ★ Coordinator · start here] 2026-12-01 about 20:00Z. Spencer: "how can we build a spencer loop clean sheet raptor that actually solves the things i care about explicitly and deterministically". Earlier the same hour he was asked what he cares about, and the answer he received was: seeing his things finished, not having to push, and being understood. This spec builds on docs/ideas/20261119-the-spencer-loop.md, docs/ideas/20261127-nested-raptors/, the door meter (gumballs.py --chats) and the intent ledger (~/.claude-garden/intents).

## 1. The end (one line)

He says it once, and it comes back finished, on time, with nothing to chase.

## 2. Thrust (the one number)

His intentions closed live and on time per day, against those due. Today, from the door meter at 19:16Z: 18 on time of 128 due. 148 said, 27 done, 89 late, 14 lost, 30 pushes. Every stage gauge answers to this number.

## 3. What today proved (lineage: keep what flew)

- **Kept, because it was measured to work:**
  - the door meter, which reads every transcript, so his asks, nudges and lateness are already counted;
  - the intent ledger, which groups repeats by intent;
  - deterministic ready gates (limit.py ready, the truth machine, the output valve);
  - standing answers (his watch is the listen, OA1201WL-1, which ended a question asked five times).
- **Thrown out, because it failed today:**
  - **A hand-kept board.** I wrote the TV tracker by hand seven times today, and it went stale between writes.
  - **The same answer recorded twice.** Two chats wrote his yes, and one overwrote the other.
  - **The rope.** It counts only accepted card closes, so work that landed in git reads as nothing shipped.
  - **The door's foothold.** It sat five days on a Thanksgiving teaser.
  - **The valve.** It holds one record, so opening one channel closed another.
  - **Relays between chats.** Every yes and every result passed through a coordinator message.

Each of these is the same defect: **a copy of state that someone has to remember to update.**

## 4. Clean sheet

One entity, the **Intent**: his words, verbatim, with when and where he said them. Every card, film, page and job is a child of exactly one intent. Fixed transition table; every move is one line on one append-only ledger (who, what, from, to, when, why); current state is the replay.

| From | To | Who may move it | Deterministic evidence required |
|---|---|---|---|
| SAID | OWNED | the router | one owner lane and an ETA computed from measured stage times (never typed) |
| OWNED | BUILDING | the owner | a child job started (pid, host, or card lease) |
| BUILDING | READY | the gate program | the piece's own gate passes (limit.py ready, tests, truth machine); the gate writes the line, not the agent |
| READY | SHOWN | the publisher | senses look/play of the exact link as he opens it, report path attached |
| SHOWN | HIS | the publisher | an ask from his closed list only (Part 1), as a one-word lever on the door; a standing answer skips this state |
| HIS | CLOSED | his word | his verbatim reply recorded once, by the chat he said it in |
| any open | LATE | the clock job | budget exceeded; a line is written, never inferred at read time |
| any open | PUSHED | the meter | he asked about it again (a disengagement); the next fix goes to the generator |

Children close their parent: when every child of an intent is CLOSED, the intent closes. The TV board, the door, the rope and catch-ups are all replays of this one ledger. None of them is written by hand.

## 5. Delete (delta from today)

1. **The hand-kept baking board.** It becomes a replay; its schema baking.pieces.v1 stays.
2. **Coordinator relays of his answers.** The chat that hears his word writes the ledger line; owners read the ledger, not messages.
3. **Separate close counting in the rope.** The rope reads CLOSED lines; a READY line written by a gate is the receipt.
4. **The hand-set foothold.** The foothold is the oldest open intent of his that is due today.
5. **Per-piece re-asks.** Before asking, the router looks up a standing answer for that gate class.

## 6. Instruments (greenhouse TV, not chat)

- Wait time against work time per state.
- Intents per state.
- LATE and PUSHED lines per day; loops (same intent in the same state three times).
- Illegal moves refused.
- Duplicate-record refusals.
- Thrust.
A fix is done when its gauge moves.

## 7. Cut over through owners (no second system)

- Ledger: extend ~/.claude-garden/intents (the intent ledger the hook already writes) with the transition table and refusals. No new store.
- READY lines: limit.py ready, the truth machine and test gates append the line when they pass (one shared helper).
- Replays: door.py (foothold), the baking board writer, card_intake.py (rope reads CLOSED).
- Build lane: the idle Codex pool via its lead seat, under the earned-autonomy ladder (docs/ideas/20261201-earned-autonomy/DESIGN.md); the coordinator reviews.
- Order: ledger and table first, then gate writers, then replays, then deletions. Each step is reversible by pointing readers back to their old source.

## 8. Gate

`intents.py selftest` (to be written with the ledger change). It feeds a scripted day of his asks through the table and checks that:
- every illegal move is refused;
- a second record of the same answer is refused;
- a READY without its gate's line is refused;
- the board, door and rope replays are byte-identical to a fixture.

## Record (prior art, for agents; not for his reply)

- **Event sourcing** (state as a replay of an append-only log) is the standard pattern for "no implicit state machines". The relevant failure mode is a projection that drifts from its log, which is why the replays are checked byte for byte against a fixture.
- **Toyota's andon cord** maps to PUSHED: a person having to pull the cord is the defect signal, and the fix goes to the process.
- **Kanban WIP limits and Little's law** keep the rope; this spec only fixes its input.
- **Discriminating check:** if PUSHED per day does not fall within a week of cutover while thrust rises, the transition table is missing a state he actually experiences.
