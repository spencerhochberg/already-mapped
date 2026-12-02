# Object permanence: he can always see every piece, where it is, and what holds it

[Claude · ★ Coordinator · start here] Spencer, 2026-12-01 20:17Z: "will we be able to post our films along with the post? i have absolutely no idea where they went, i'm still screaming to myself inside a cell wall and lack a mechanism to see what i'm making and what state it is in, what the bottlenecks are, if things are stuck or anything really. from my perspective as a symbiotic system i have not yet earned object permanence. clean sheet a deterministic explicit raptor to solve this category of residuals". This file narrows SPEC.md (same folder) to that category.

## End (one line)

Every piece he is making is on the door with its state, its next move, what holds it, and its ETA. Nobody writes that by hand, and it is never stale without saying so.

## What happened today (the instance, 19:46Z to 21:17Z)

- **The door went silent.** It last published at 19:46Z. Every publish after that was refused by the legibility gate, because the foothold line I wrote was 40 words against a 30-word limit. The door kept its old face and backed off for an hour. Nothing told him or me.
- **The film tracker was hand-kept.** Its last write was 19:50Z, and its r6 "link about 20:05Z" passed with no change.
- **r6 was finished but stuck.** It sat in Garden's publish queue (database busy, retrying since 20:04Z), and that stall showed nowhere he looks.
- **The foothold showed "0 of 0 steps".** Setting a foothold clears its steps, and nothing fills them back in.
- **Fixed now (20:19Z):** the line is 17 words and the five films are steps. The door republishes on its own at about 21:17Z, when the backoff ends. Editing published.json to skip the backoff is not allowed.

## Clean sheet

| Entity | States | Who writes the move (never by hand) |
|---|---|---|
| Piece (film, page, paper) | SAID → BUILDING → READY → ON_GARDEN → HIS → OUT | the tool that did the work: render_slot (start and end), limit.py ready, publish_page (try, refused, uploaded), senses play, his recorded word, the Broadcast desk |
| Hold on a piece | QUEUED, REFUSED(gate, why), STALLED(budget), WAITING_ON(owner) | the same tools, at the moment they refuse or wait |
| The door's own face | FRESH, STALE(since, why) | door.py publish result |

- Every move is one line on the intent ledger (SPEC.md). The door is a replay of it, so a step can't read "0 of 0" while pieces are open.
- A publish refusal is a hold on its piece, carrying its reason, and it shows on the door at once.
- A stale door face draws itself as stale (red edge, "last true at 19:46Z, why") on every surface that reads it, including the TV. Nothing that refuses the door is allowed to make it silent.
- An over-limit line is cut short with a visible "…", never refused. The legibility gate still refuses real layout faults.

## Delete

The hand-kept baking board (it becomes a replay). Clearing a foothold's steps (pieces fill them). Promised times typed into prose (the ETA is a field, and missing it writes LATE).

## Gate

`door.py selftest` gains three cases:
1. a 40-word foothold line publishes cut short and does not refuse;
2. a refused publish draws the STALE face with its reason;
3. a foothold with open pieces never shows 0 steps.
A replay test feeds today's events (r6 queued, door refused) and must show both holds.

## Owners and order

1. The door's owner: the three selftest cases above.
2. publish_page and render_slot: append piece lines through one shared helper.
3. The baking board becomes a replay.
The build card is the clean sheet's card (idea:603eeac4), widened by this file.

## Postmortem (blameless)

Cause: the door's only state for "my last publish failed" was a backoff timer. That is a state inferred from a timer, which Raptor step 0 forbids. Fix: the STALE face and the cut-short rule. Extent of condition: any surface that publishes through a gate and keeps its old face on refusal (TV pages, Garden writeups) has the same blind spot. That is checked under the same card.

## Addendum 20:31Z: the film on his own screen

r6 finished uploading at 20:24Z and plays on Garden. Opening it locally on his Studio (review_folder.py --open) was refused for the film chat by the permission classifier ("Undermining Oversight") because the chat had written its own frame look. That refusal is correct and binds every seat. Routing it through another chat would be laundering. The missing piece is an explicit state: **LOOKED_BY_OTHER**, meaning a frame look by a reviewer from a different model family (R37), written to the ledger between READY and ON_SCREEN. review_folder.py --open should require that line instead of a look written by the author. Same card.

## Addendum 20:47Z: machines are pieces too

Spencer: "the dell gpu is currently tasked and i have no way of knowing with what". Read at 20:46Z over SSH (names, run times and folders only; no command lines):
- GPU at 97%, 25.1 of 32.8 GB used;
- the voice notebook app, up 1 day;
- whisperlivekit, up 1 day 8 h (both always-on, in ~/services/voice-notebook);
- a wire-test job, started 2 minutes earlier by the wire chat and asked to hold.

New entity: **Machine slot** (Dell GPU, Studio render slot). States are FREE and HELD(by piece, since, memory, ETA). It is written by the job that takes the slot, and the door shows one line per machine. That way a long run is a visible choice, and no machine is a mystery. Same card.
