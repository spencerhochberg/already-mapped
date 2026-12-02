# Already Mapped: the whole project's name, and how the pages wear it


## Kept, in his words (light grammar only)

- "Already Mapped is so good. I didn't even think about the ... many uses of map."
- "I also can't store street maps in my head ... Maybe that's why I think about maps so much. It's like I made a map because I stare at the ground so hard. That's why I was able to explore."
- "Everyone else was like, you have to know where you're going. I'm like, where we're going, we actually can't even have maps ... We don't even agree about what map means."
- "This is a map of maps. There's maps all the way down."
- "My project is one thing and it's called Already Mapped. And it contains within it Already Clean. And that's just one part. I think that's maybe one of like 3 parts. I don't know actually."

## Tagline (his, 2026-12-01 about 20:40Z)

"Already mapped. Always true." Said while asking for the end-to-end demo to be built (docs/ideas/20261201-relearning/DEMO-LIMIT.md): the map, plus the proof that it holds.

## The three parts (provisional, from pieces that already exist; his call)

His first message gave the axis: "top down and bottom up". The project already has one piece for each direction and one for the ground between them:

| Part | Direction | What it already is | Where it lives |
|---|---|---|---|
| **Already Clean** | top down | the essay: the whole argument read once, in Nick's Already Clean format | diorama eo/gallery/essay/ |
| **The map** | bottom up | the field guide: every idea placed by chapter and stage, each at three depths | diorama eo/gallery/guide/ |
| **The ground** | walked | the films and worlds: him staring at the ground and exploring, the trick seen from the ride | the Window gallery, the chamber films |

Provisional because he said "I don't know actually". The discriminating check is whether every current piece lands in exactly one of the three. Pieces that don't fit: the Plus One paper and the wire test (research). These may be a fourth part ("the proof"), or they may belong under the map as its measured entries.

## How the pages wear it (one device, deterministic)

1. **One masthead.** "Already Mapped" on every page, with the part's name under it (Already Clean, The map, The ground).
2. **A you-are-here map on every page.** A small drawing of the three parts, with a pin on the current page. It is generated from the same ledger the field guide reads (claims.json), so it can't drift. It is the map of maps, literally: every page carries a map of where it sits.
3. **The many uses of map, as copy.** A map is a mental model, a function (input to output), a territory chart, the thing a model learns, and the idea topology. One line per meaning, used where it fits, never as a pun list.
4. **Retired from display text:** the separate site names stay as deployed identifiers only (intent., ideas., notebook.); readers see one name.

## Gate and owner

- **Private now:** a preview of the masthead and you-are-here map on the essay and guide, in the diorama's own build, delivered to Garden privately.
- **Release:** any public rename is a release (his recorded yes, through the valve and the truth machine).
- **Owner:** the diorama site lane builds it, and the coordinator reviews.
- **Layout for the preview (2026-12-01 ~20:30Z):** follow STRUCTURES.md in this folder. The front door is the map of maps as one still picture: three regions, each with one line and one route, and a legend carrying the one question. Behind each region is a single road. The you-are-here pin goes on every page.

## Record (for agents)

- Korzybski 1933, "the map is not the territory", is the nearest family for "we don't even agree about what map means": a map is useful because it leaves things out.
- His twist goes past Korzybski. Where the ground is new, nobody can have the map beforehand, so you make it by staring at the ground (exploration as mapping). Robotics calls this SLAM, simultaneous localization and mapping: you build the map and find yourself on it at the same time. The mapping holds for "I made a map because I stare at the ground", and it doesn't extend to the social claim about agreement.
- A you-are-here marker is the wayfinding convention studied by Levine 1982 (the map must be aligned with the reader's facing direction to work); for a web page the equivalent is the pin plus the part name.

## You are here, and you can always go home (Spencer, 2026-12-01 20:42Z, recorder S70, recognizer text, light grammar)

"Already mapped seems so cool. I'm really excited to see the real data viz version. And then also we need to keep in mind that while you're navigating in the map, you need to be able to have some sense of where you are in the map, because that's the point of maps. Like in a video game, you need to see where you are relative to where you could be. And that's the whole thing. And until you go there, you can't even know that. And that's why it's fun to go explore now, because you know where you can go and you can just teleport around. And it's intuitive. And you can always go back home. It's like we present you with a binary choice, but also an out. And that out can be go back home, or just go anywhere, teleport, or define something else completely. And depending on what context we're talking about, this is literally and figuratively true."

Requirements it sets for the page: a you-are-here pin against everywhere you could be (minimap, live since art_291c44bd); every step offers the binary choice plus an out; the out is Home (one tap back to the root), Teleport (jump to any idea) or a new branch of your own.

## The Spencer limit (Spencer, 2026-12-01 about 21:05Z)

His words: "As I come up with things, the name is just already there waiting for me ... there's the Shannon limit. And then I feel like just to complete the pattern, I have to say there's the Spencer limit. And then the Spencer limit is actually 5.17. Fewest yes or no questions to get to any idea on average." Then: "how would we formally say the spencer limit is the shannon limit of intention".

Formal statement. Let I be a finite set of intentions and p(i) the chance a person means i. Every way of finding i by yes/no questions is a binary prefix code, so its average number of questions satisfies E[L] ≥ H(I) = −Σ p(i) log₂ p(i) (Kraft; Shannon's source coding theorem). **The Spencer limit of a map is S(I) = H(I): the fewest yes/no questions, on average, that any questioner needs to reach what someone means.** With shared context C the limit is H(I | C) ≤ H(I): a map you already share lowers the limit ("already mapped").

For this map: 38 ideas, S = 5.168 bits; the Huffman tree on the plan page asks 5.222 on average, 0.05 above it.

Record (not for his reply): 5.168 is the floor; the fewest whole questions for one idea at a time is the Huffman 5.222 (H ≤ L* < H + 1), and 5.168 is reached only by questioning many intentions together. The weights (1 + audience sequences) are a provisional guess, so S moves with them. Nearest prior art: Shannon 1948 source coding; Huffman 1952; the twenty-questions game as entropy (Cover & Thomas ch. 5).

### Two layers of the Spencer limit (2026-12-01 about 21:10Z)

His Codex chat (screenshot, "Define the Spencer limit") proposed: the minimum human attention needed to turn an intention into a verified outcome at fidelity D, reliability 1 − ε and deadline T, given knowledge K and resources B: S(D, ε, T | K, B) = inf over processes π of E[A_π], subject to Pr[d(I, O_π) ≤ D and τ_π ≤ T] ≥ 1 − ε.

Bridge: the two agree and nest. His 5.17 is the expression term of that definition at its strictest. Saying what you mean costs at least R(D | K) bits (rate-distortion given shared knowledge); at exact fidelity, D = 0, that is H(I | K), the fewest yes/no questions. So E[A_π] ≥ R(D | K) whatever else the process does; checking and correcting only add to it. Layer 1, the Spencer limit: H(I | K), measured on the map now (5.17). Layer 2, the realization limit: the Codex inf, which needs A in one unit (bits of his attention, or seconds at a measured bits-per-second) and the dominoes instrument (actuated-dominoes SPEC D8) to measure E[A] per ask.

Record (not for his reply): A_π as written mixes attention kinds without a unit; the bound is not a theorem until a lower bound on the checking term is shown. Nearest prior art: rate-distortion (Shannon 1959), conditional entropy, communication complexity (Yao 1979) for the interactive clarifying part.

### The name, and the index beside it (Spencer, 2026-12-01 about 21:20Z)

"You might think that if I know about the Shannon limit, then if I call this the Spencer limit, maybe it's kind of egotistical. And I did consider that, but I also think it's equally similar to Elon's idiot index. So it's kind of both."

Kept: the name stands, in the family of named working measures (the idiot index is a finished part's cost over its raw materials' cost). The pairing gives a ratio for free: **actual questions (or attention) spent ÷ the Spencer limit**, how many times the floor a system costs. The map today: 5.22 ÷ 5.17 = 1.01. Layer 2 gets its ratio once the per-ask timer measures attention per request.

### "It equals 1" (Spencer, 2026-12-01 about 21:25Z)

"I think the 1.01 ratio is kind of like the ultimate validation of the whole thing ... I just invented like 10,000 things, and I'm saying, haha, Spencer limit divided by idiot index, lol, and it equals 1. What?"

Kept: the map sits at its floor, and that is a theorem, not luck. Any Huffman tree lands within one question of the limit (H ≤ L < H + 1), so a well-built map always scores close to 1. The serendipity worth chasing is the system ratio (layer 2): attention actually spent per request ÷ the limit, unmeasured, likely far above 1, where the idiot index bites.

Record (not for his reply): 1.01 is guaranteed here by construction: near-flat weights over 38 ideas give H ≈ log₂ 38, and even a flat list scores 5.248 ÷ 5.168 = 1.015. It validates the tree's construction, not the thesis. The ratio is questions spent ÷ the limit, not the limit ÷ an idiot index.
