# Actuated dominoes: time from his ask to the thing in front of him, driven toward zero

Raptor clean sheet. 2026-12-01.

## His words (2026-12-01 about 15:10Z, typed mid-turn)

> "prove to me that the time it takes to do everything is actually well utilized. We need to optimize. We should have a clean sheet Raptor that's just deterministically and trying to take the loss function that I'm defining as our latency or time to completion of task to its minimum ... our system is made of dominoes that knock each other over ... they're not spring-loaded. They're actuated dominoes ... you can disengage it too ... all the dominoes are the same size, but they are different densities. And that means that we have this ball bearing gun effect ... we'll just use inference where we need inference, but everything else that could be shortened and optimized needs to be. There's no reason to have any delay except for where it's justifiable to wait."

## 1. The end (meme first)

**He asks; the thing is in front of him before he has looked away. The only waits left are the ones physics or inference require, and each one is named on the screen with its reason.**

Loss: wall-clock time from his message to the deliverable where he looks (the screen he looks at).
Each piece of that time is one of three things:
- **inference**: the model thinking or writing. It is needed, but its cost grows with how much it re-reads.
- **work**: a tool actually running.
- **wait**: a poll interval, a queue, a lock, or a human relay.

The limit is: wait = 0, work = what the job physically needs, and inference = one read of the smallest context that decides.

## 2. The measured baseline: his greenhouse request today (the session's own timestamps)

| | |
|---|---|
| Ask | 15:06:31Z ("see all of the pieces that we have in progress") |
| Board data written and the page change landed on main | about 15:11Z, 5.4 min: inference 3.3 min (60%), tools 2.2 min (40%), 31 tool calls |
| Largest single tool | the TV screenshot, 42 s |
| Context re-read per step | 123k tokens at the start, 188k at the end (about 9.3M tokens in all for this one request) |
| What I told him | "ETA: 40 min". That was padded about 7x: it counted the TV's half-hour poll and a verification step without measuring either. |
| What he saw | The checklist sat on step 1 while steps 1 to 3 were done, so the progress was invisible to him. |
| Last domino | The wall display follows main only every 30 min (FETCH_EVERY 1800): a pure wait. The clone had last fetched at 14:43Z. |

Verdict: the work was not slow. Three things were wasted:
- **Padding**: the ETA overstated the time.
- **An invisible checklist**: he could not see what was done.
- **One un-actuated domino**: the half-hour poll.

The model share is large because the session context is long: every step re-reads about 190k tokens. A fresh, short context re-reads a few thousand, which is why it feels fast.

## 3. Dominoes, as he described them

- **Actuated:** every step is pre-positioned before it is needed: a warm worktree, tools already loaded, the data path known. A step fires on an event, never on a timer.
- **Disengage:** after firing, a step returns to ready by itself. Nothing holds a lock or a lease while idle.
- **Density gradient (the ball-bearing gun):**
  - One heavy inference at the top decides, once, with the smallest context that can decide.
  - Every step after it is lighter: a deterministic script, a push, a reload.
  - Momentum is passed on and never re-derived. No later step re-reads the whole conversation.
- **Inference only where it is needed:** a step that a script can do is never a model step.

## 4. The dominoes in today's path, and each one's fix

| # | Domino | Today | Kind | Fix | Owner |
|---|---|---|---|---|---|
| D1 | TV follows main | poll every 30 min | wait | every 5-min tick, now; later, a push from the landing script | the wall script |
| D2 | ETA | a guess, padded | wait (his) | the ETA comes from the measured history of the same kind of task (D8) | the meter |
| D3 | Checklist | advanced by hand, late | his visibility | advance with every tool call; the instrument shows the stage live | every session (rule), D8 shows it |
| D4 | Context weight | 190k re-read per step | inference | hand bounded runs to fresh light contexts; restart the long context by its measured interval | the long-running session |
| D5 | Serial single shell calls | 3-6 in a row, flagged by the meter | inference | batch steps that need no decision between them | every session (the meter already warns) |
| D6 | Worktree per landing | a new one each time, 10-60 s | work | one warm detached worktree per session, reset with `git checkout --detach` to the main branch | the landing script |
| D7 | Wall capture to verify | 42 s per look | work | the page's own painted receipt first, pixels only on change | the screenshot tool |
| D8 | The instrument itself | none for wall-clock time | — | `inference_meter.py latency`: per ask, the times for ask, first visible, landed and seen, split into inference, work and wait, read from transcripts' timestamps only. The largest wait is named on the greenhouse. | the meter |

## 5. State (no implicit state machines)

Entity: an **ask**.
- States: HEARD, FIRST_VISIBLE, LANDED, ON_SCREEN, SEEN.
- Each transition is appended to one ledger with its time, replayed from the transcript and the TV's painted receipts.
- A stage open past its budget is a stall gauge, never a state.

Gauges on the greenhouse:
- median ask-to-on-screen;
- wait share;
- the single largest wait today, with its domino number;
- ETA error (said vs actual, signed).

## 6. Gate

`inference_meter.py latency --check` fails when today's median ask-to-on-screen or ETA error is worse than the held value (the same ratchet as `gate`).
The first held values are the baseline above.

## 7. Thrust

Asks closed live on time per day.
- Inside: each domino's own time.
- This engine: the dominoes as a whole.
- Serves: his intent-to-done.

## 8. Losses found and removed, 2026-12-01 afternoon (his ask: "remove losses from our system, so we can optimize the tuning of our actuated dominos")

Tuning needs clean dominoes first: a domino that stalls for an hour or drops a minute swamps every timing below it. Measured today:

A later pass removed measured stalls: a publish retry that held a status page stale for hours, voice-recovery gaps from recorder minutes that arrive 2 to 11 minutes late, unchanged files re-measured in every film check (37+ min per film), and a single render lane with the others waiting. Each was a wait or a piece of work that swamped the timings below it.

Still missing for tuning: D8, the per-ask instrument (`inference_meter.py latency` does not exist yet). Without it the dominoes can be cleaned but not tuned.
