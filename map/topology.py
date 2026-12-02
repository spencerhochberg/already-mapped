#!/usr/bin/env python3
"""Idea topology v1: data, validation and the private interactive page.

Usage: python3 -I topology.py <out_dir>
Writes idea-topology.json (canonical) and index.html. Exit 1 on any validation error.
Same input -> same bytes. Nothing here publishes, posts or sends anything.

Source talks (GBrain, private): projects/spencer/talks/2026-11-22-0622-error-correcting-meaning,
-0708-snow-globes, -0736-flowers-for-the-weird, -0757-annealing-tech-deck-mario,
-0813-intention-is-all-you-need; specs 2026-11-22-raptor-production-team, -raptor-integration-gate;
his 8:56 AM PT dictation (Spencer Fleet thread cmsg_017YmpjQybQ7r8FAocKBcRiqBs4Ag8qVpgKor8LPdsJ62c).
Credits marked (recall) were not checked against a primary source in this pass.
"""
import hashlib, html, json, math, os, sys

PILLARS = {
    "R": dict(name="Root", color=("#52514e", "#c3c2b7")),
    "A": dict(name="Atoms: what ideas are made of", color=("#2a78d6", "#3987e5")),
    "B": dict(name="Intuition: how you come to know what you want", color=("#eb6834", "#d95926")),
    "C": dict(name="The loop: how convergence is kept honest", color=("#1baf7a", "#199e70")),
    "D": dict(name="Emergence: why it matters at scale", color=("#eda100", "#c98500")),
}
KINDS = {"combo": "his combination of borrowed parts",
         "move": "his new movement (a coinage or image with no close precedent found yet)",
         "borrowed": "mostly borrowed, credited"}
RUNGS = ["remark", "explainer", "cinematic"]  # plain narrative PDF, interactive page, Marvel piece
AUDIENCES = {"me": "Spencer first (intuition)", "math": "Mathematicians", "ai": "AI and tech", "public": "The public"}

# Each node: id, pillar, parent, title (existing title in quotes if it is one of his), proposed (True if the
# title is an agent proposal), claim, mine, borrowed [(credit, note)], kind, fit {rung: 0..3}, have {rung: note},
# proof (rank or None, claim, status), deps (cross-links: this idea uses that one), src.
N = []
def node(**k):
    k.setdefault("deps", []); k.setdefault("have", {}); k.setdefault("proposed", False)
    N.append(k)

node(id="R", pillar="R", parent=None, title="Intention Is All You Need",
     claim="You never finish the atom; you converge on your intention. Every pursuit shows the atom is not done yet, and that is the steady state, not a failure.",
     mine="Treating intention (not attention) as the target signal of one closed loop that works for a person and for a society at once, with intuition as its ingredient and convergence, not completion, as the definition of done.",
     borrowed=[("Vaswani et al., 2017, 'Attention Is All You Need'", "the title shape he inverts"),
               ("Norbert Wiener, Cybernetics, 1948 (recall)", "closed-loop control toward a goal"),
               ("Calculus: limits and monotone convergence", "you approach without arriving")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=3),
     proof=(8, "Skeleton only: if each revision provably lowers an error bounded below, the sequence of revisions converges (monotone convergence; in Mathlib). That it converges to his intention is an empirical premise, not a theorem.", "skeleton provable; premise measured"),
     deps=["A", "B", "C", "D"], src="talk 0813 I11-I12; dictation 8:56 AM; candidate root visual: AND Gate or OR Gate on Humanity")

node(id="A", pillar="A", parent="R", title="Understanding, Utilizing and Creating the Atomic Unit",
     claim="Ideas are atoms made of atoms. Understanding is seeing the parts, utilizing is combining them, creating is the rare new part.",
     mine="The three verbs as one ladder, and the atom that is never finished but keeps getting wrapped into one bigger atom.",
     borrowed=[("W. Brian Arthur, The Nature of Technology, 2009 (recall)", "technologies are combinations of earlier technologies"),
               ("Arthur Koestler, The Act of Creation, 1964 (recall)", "bisociation: creation as joining two frames")],
     kind="combo", fit=dict(remark=3, explainer=2, cinematic=2), proof=(None, "", "framing"), src="dictation 8:56 AM; talk 0813 I6")

node(id="A1", pillar="A", parent="A", title="No New Tricks, Almost", proposed=True,
     claim="Most new unicycle tricks are new combinations of existing movements. Every so often someone makes a new movement and a whole area opens; the next generation sees it first.",
     mine="His own lived case: Dan Heaton opened roll tricks, Spencer's generation combined them, the next generation called that an atom. Knowing from the inside what the start of a lineage feels like.",
     borrowed=[("Dan Heaton (per Spencer)", "roll tricks as the spawn of a new area"),
               ("The unicycling community's trick lineage", "the crank flip as a new movement (who first landed it not checked)")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=2),
     proof=(2, "Counting lemma: with n movements and tricks of length L, adding one new movement makes the share of tricks that use it 1 - (n/(n+1))^L, which tends to 1 as L grows. A new movement makes most of the space new.", "easy; a few lines of Lean"),
     deps=["A2"], src="dictation 8:56 AM")

node(id="A2", pillar="A", parent="A", title="All Mine and None Mine", proposed=True,
     claim="Every connection he holds is his because he curated it, and almost none are his because they are other people's parts. Credit is the honest record of both.",
     mine="Foraging as a method: rediscover others' connections, stack them, and keep the provenance visible like trick credits.",
     borrowed=[("Bernard of Chartres via Newton, 'shoulders of giants'", "standing on prior work"),
               ("Kirby Ferguson, Everything Is a Remix (recall)", "copy, transform, combine")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1),
     proof=(None, "Not a theorem. Its proof is a data structure: this page's provenance graph.", "demonstrated, not proven"),
     src="dictation 8:56 AM")

node(id="A3", pillar="A", parent="A", title="Snow Globes All the Way Down",
     claim="A snow globe is a format, not a thing: an anything-ball for one idea, nestable, giftable, and a vehicle of compression like a word. Everyone has one, mostly built by accident.",
     mine="The globe as the universal container, particles that resolve into globes up close, and empathy at scale by looking into others' globes from inside your own.",
     borrowed=[("Charles and Ray Eames, Powers of Ten, 1977", "the camera that keeps scaling"),
               ("'Turtles all the way down' (folk)", "infinite nesting")],
     kind="move", fit=dict(remark=1, explainer=3, cinematic=3),
     have=dict(explainer="Build sheet rev 10 rows RS-INS-05..07 (held, not built)"),
     proof=(11, "A recursive type can hold any content and nest without bound. True and nearly free in Lean, but it says little.", "trivial, low payoff"),
     deps=["A2"], src="talk 0708 S1-S9")

node(id="A4", pillar="A", parent="A", title="Opaque Atoms", proposed=True,
     claim="Each field's atoms are opaque to outsiders. Everyone feels this in their own field and cannot imagine it applying elsewhere. Words form a space where compression and teleportation apply.",
     mine="Naming language itself as a topological space mathematicians already know how to walk.",
     borrowed=[("Michael Crichton, 'Gell-Mann amnesia'", "trusting the news outside your field"),
               ("Word embeddings and latent space (recall)", "meaning as geometry")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1), proof=(None, "", "framing"), src="talk 0813 I13, I16")

node(id="B", pillar="B", parent="R", title="Intuition Before Intention", proposed=True,
     claim="Intention is built on intuition, intuition is built by exploring, and exploring improves with iteration rate and time spent.",
     mine="The dependency chain itself: if intention is all you need, intuition is an ingredient, so the first audience is himself.",
     borrowed=[("K. Anders Ericsson, deliberate practice (recall)", "time and feedback build skill"),
               ("Simulated annealing", "explore hot, settle cold (his 7:57 AM talk)")],
     kind="combo", fit=dict(remark=3, explainer=2, cinematic=1), proof=(None, "", "framing"), src="dictation 8:56 AM; talk 0757")

node(id="B1", pillar="B", parent="B", title="The Elevation Doesn't Matter",
     claim="Math is a trail. A trail is interesting for the trail, not its height above a far sea. Asking a mathematician what it is really about is asking a hiker their elevation.",
     mine="The trail picture, aimed at mathematicians; exploring is inventing, curating and discovering at once.",
     borrowed=[("William Thurston, 'On Proof and Progress in Mathematics', 1994 (recall)", "understanding over results")],
     kind="move", fit=dict(remark=3, explainer=2, cinematic=2),
     have=dict(remark="Draft C in tao-connections/20261122-flowers-for-the-weird.md"),
     proof=(None, "", "narrative"), deps=["A4"], src="talk 0813 I15")

node(id="B2", pillar="B", parent="B", title="Carrot and Stick in One Skater", proposed=True,
     claim="Alyssa Liu models both extremes in one life: trained hard as a child, then freedom, then freedom as the superpower. Both work; the experience differs.",
     mine="Reading her story as a single proof-by-example that freedom plus early training beats either alone, and that she communicates it authentically.",
     borrowed=[("Alyssa Liu (public story; facts not checked this pass)", "the example"),
               ("Deci and Ryan, self-determination theory (recall)", "intrinsic motivation")],
     kind="combo", fit=dict(remark=1, explainer=2, cinematic=3), proof=(None, "", "narrative"), src="dictation 8:56 AM")

node(id="B3", pillar="B", parent="B", title="The Headlamp Has No Shadows", proposed=True,
     claim="He sees by a headlamp, so he never sees his own shadows, and knows they exist. He cannot map the space for you; he can show you how to explore, and we add up to the same room.",
     mine="The headlamp twist: the explorer's own light is why the shadows are invisible to him, so teach the method, not the map.",
     borrowed=[("Plato, the cave", "shadows as partial views"),
               ("Mitra and Pauly, Shadow Art, 2009", "one volume, a different shadow per viewpoint (graft library)")],
     kind="move", fit=dict(remark=2, explainer=3, cinematic=3), proof=(None, "", "narrative"), deps=["A2"], src="dictation 8:56 AM")

node(id="C", pillar="C", parent="R", title="Close the Loop", proposed=True,
     claim="Convergence on intention needs a closed loop: inference proposes, deterministic code accepts or rejects, humans steer and only tap.",
     mine="Raptor's rule as a general claim: put inference only where meaning must be read; everything else is plumbing you can prove.",
     borrowed=[("Control theory and feedback", "closed loops"), ("Linux kernel maintainer model", "the right to say no")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1), proof=(None, "", "framing"), src="talk 0622 M1; integration gate spec")

node(id="C1", pillar="C", parent="C", title="Error-Correcting Meaning",
     claim="Phones are portals with error correction on the bits, not the idea. Communication needs correction at the level of intended meaning.",
     mine="Building the correction loop for Weaver's level B: carry the intent, check 'is this what you meant?', count repeats as the loss.",
     borrowed=[("Warren Weaver, 1949, intro to Shannon's theory", "levels A (technical), B (semantic), C (effect)"),
               ("Marwick and boyd, 2011, context collapse", "every frame reads at once"), ("H. P. Grice, implicature", "said vs meant")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=2),
     have=dict(explainer="Live sensor: intent-loss repeat rate, Nov 21 baseline 58 of 165 notes (model-judged)"),
     proof=(None, "No meaning analogue of Shannon's limit exists; this can be measured, not proven.", "measured only"),
     deps=["A4"], src="talk 0622 M1-M8")

node(id="C2", pillar="C", parent="C1", title="The Format Is the Priority", proposed=True,
     claim="Format choice is a statement of priorities: Alpöge's plain remark.pdf, an interactive explainer, a Marvel film. Formats form a volume, not a line; yes-and every community in the form it wants.",
     mine="Style transfer of one idea across the whole volume, by default, instead of fighting a community's norms.",
     borrowed=[("Marshall McLuhan, 'the medium is the message', 1964", ""),
               ("Levent Alpöge, remark.pdf (alpo.ge/remark.pdf)", "four plain pages of narrative"),
               ("'Always Clean' interactive post by Nick (author and URL not checked)", "the interactive white paper"),
               ("Distill.pub (recall)", "interactive research articles")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1), proof=(None, "", "framing"), deps=["B3"], src="dictation 8:56 AM")

node(id="C3", pillar="C", parent="C", title="Supersonic Tsunami",
     claim="The wave reaches you before the warning can. By the time you face your trolley problem it is often already too late.",
     mine="Using supersonic flow as a lens on history and decisions: the remedy is upstream design, not braver choices at the moment.",
     borrowed=[("Gas dynamics: Mach cone and zone of silence", "disturbances cannot travel upstream in supersonic flow")],
     kind="move", fit=dict(remark=2, explainer=3, cinematic=3),
     proof=(6, "Core lemma: if the wave is faster than the warning (v > c) and both start at the event, the wave arrives first for every distance (d/v < d/c). So no reactive warning works; protection must be placed before the event.", "core lemma easy; control generalization hard"),
     src="talk 0813 I7-I9")

node(id="C4", pillar="C", parent="C", title="Weld the Binoculars",
     claim="Titanic's lookouts lacked binoculars over a locker key. Designed with foresight, you weld them where they are needed so that human error cannot occur that way.",
     mine="Pairing the Titanic with the supersonic tsunami: since warnings lose the race, make the failure unreachable in advance.",
     borrowed=[("Shigeo Shingo, poka-yoke", "mistake-proofing"), ("Titanic binocular locker key (historical account; details not checked)", "")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=3),
     proof=(7, "Reachability invariant: in the design's state machine, the failure state is unreachable. Model-checkable with TLA+ today; a Lean proof for a small model is moderate.", "model-checkable"),
     deps=["C3"], src="talk 0813 I10")

node(id="C5", pillar="C", parent="C", title="The Valve Is the Control Surface",
     claim="Steering happens at the output valve: nothing leaves without a deterministic check and, at consequence gates, his tap. Grounded means nothing is published, posted or sent.",
     mine="Treating the release valve, not the model, as the place where control lives.",
     borrowed=[("Aircraft control surfaces", "small surfaces steer big things"),
               ("Deterministic valve policy (his draft, not deployed)", "projects/spencer/decisions/2026-11-21-deterministic-valve-policy-draft")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1),
     proof=(9, "Safety invariant: no effect without a matching tap. GateSafe and HoldSafe already pass TLC within bounds in the Raptor test stand; an unbounded proof is harder.", "checked within bounds"),
     deps=["C4"], src="valve draft; test stand")

node(id="C6", pillar="C", parent="C", title="Clay In, Clean Sheet Out",
     claim="Prototype in clay with any tool; only typed rows enter the sheet; code accepts or rejects; the maintainer may only subtract.",
     mine="The whole loop as Spencer's working method: mess is welcome in clay and never ships.",
     borrowed=[("Automotive clay modelling", "clay for the sculptor, surfaced CAD for production"),
               ("Ford, Parsons and Kua, fitness functions", "automated architecture checks")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=1),
     have=dict(explainer="Integration gate design page and rows RS-INT-01..15 (sheet revs 6 to 9)"),
     proof=(5, "Subtract-only: whatever the maintainer accepts is a subset of what was proposed, and the gate is a pure function (same input, same report). Both are a few lines in Lean.", "easy"),
     deps=["C5"], src="integration gate spec")

node(id="C7", pillar="C", parent="C", title="Hire the Spencer or Hire the Crew",
     claim="Cheap iteration runs solo; anything crossing a consequence door runs as a crew of specialists where no role accepts its own work.",
     mine="Stakes set the mode per job by a pure function, so the same work can be a garage project or a film crew.",
     borrowed=[("DO-178C software levels", "checks scale with consequence"), ("Separation of duties, four-eyes", "")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=2),
     proof=(10, "NoSelfAccept invariant in the TLA+ spec; the mode function is total and deterministic. Bounded model check exists in design; the value claim (crew is worth it) is empirical.", "partly checkable"),
     deps=["C8"], src="production team spec")

node(id="C8", pillar="C", parent="C", title="Battle Format",
     claim="A release is proven by passing the frozen gate set k times in a row, not by one lucky run. One miss resets the count.",
     mine="Bringing the competition battle format from unicycle and dance battles into software release.",
     borrowed=[("Yao et al., 2024, tau-bench pass^k (arXiv 2406.12045)", "consistency metric"), ("Battle formats in freestyle competition", "")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=2),
     proof=(1, "If each run passes with probability p, k passes in a row happen with probability p^k; a fault that shows with probability q per run escapes k runs with probability (1-q)^k. Pure probability; the easiest proof here.", "easiest"),
     deps=["A1"], src="production team spec")

node(id="D", pillar="D", parent="R", title="Emergence on Purpose", proposed=True,
     claim="Incubate people, let them pursue what they want, align their vectors through incentives, and emergence is good. Fighting still produces emergence, just not the kind you want.",
     mine="Society as an emergence engine you steer with incentives, shown through visualizations people can apply to themselves.",
     borrowed=[("P. W. Anderson, 'More Is Different', 1972", "emergence"), ("Mechanism design (recall)", "incentives that align")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=3), proof=(None, "", "framing"), deps=["C"], src="dictation 8:56 AM")

node(id="D1", pillar="D", parent="D", title="Grown, Not Built",
     claim="Not recreating nature, doing what nature did with our own atoms: a lighting rig that grows out of the ground like a plant, fixtures blooming like flowers.",
     mine="Technology grown like nature as the visual answer to tools-as-weapons.",
     borrowed=[("Disney, Fantasia, 1940", "the Sorcerer's Apprentice"), ("Runions et al., 2007, space colonization", "branching growth")],
     kind="combo", fit=dict(remark=1, explainer=2, cinematic=3),
     have=dict(cinematic="You Are a Gobo grown-rig treatment, gobo-grown-rig/treatment.html (held)"),
     proof=(None, "Growth is a pure function of (plot, seed, t): testable, not a theorem.", "testable"),
     deps=["A3"], src="talk 0813 I1-I3")

node(id="D2", pillar="D", parent="D", title="Thriving Blobs, Not Sad Spheres", proposed=True,
     claim="People are shaped like the Anthropic logo, then pushed through one round hole until they are sad spheres. Maybe the DSM is a menu of superpowers.",
     mine="The blob versus sphere image and the DSM-as-menu reframe.",
     borrowed=[("Judy Singer, 'neurodiversity', 1998 (recall)", ""), ("Anthropic logo shape (his visual reference)", "")],
     kind="move", fit=dict(remark=1, explainer=2, cinematic=3), proof=(None, "", "values"), deps=["B2"], src="dictation 8:56 AM")

node(id="D3", pillar="D", parent="D", title="Flowers for the Weird",
     claim="Unicycling had gravity as its judge so nobody had to be trusted; mathematics now has Lean. Give flowers for good work and add people's lights together.",
     mine="The rover move aimed at mathematics, and curation as adding lights.",
     borrowed=[("Lean and Mathlib", "the judge"), ("Levent Alpöge", "remark.pdf")],
     kind="combo", fit=dict(remark=3, explainer=2, cinematic=2),
     have=dict(remark="Drafts in tao-connections/20261122-flowers-for-the-weird.md; Robin skyline made"),
     proof=(None, "", "narrative"), deps=["A2", "B1"], src="talk 0736")

node(id="D4", pillar="D", parent="D", title="Succeed on Purpose", proposed=True,
     claim="Tools are dual-use; bigger tools on each other get scary. We are launching tomorrow with no avionics team. You cannot succeed by accident; you build the new atom on purpose.",
     mine="The new atom: the best of humanity plus the control system to make sense of it, closed-loop.",
     borrowed=[("The sum of great engineering achievements", "the shape of the work ahead")],
     kind="combo", fit=dict(remark=2, explainer=2, cinematic=3), proof=(None, "", "framing"), deps=["C3", "C5"], src="talk 0813 I4-I8")

node(id="D5", pillar="D", parent="D", title="AND Gate or OR Gate on Humanity",
     claim="Stack every person as a blobby Claude-logo shape around one center and push the stack through a gate. AND (intersection) keeps only what everyone shares; OR (union) keeps everyone. Both round toward a sphere, one small and one big. Intention picks the gate.",
     mine="The whole stack as one image: thriving blobs, sad spheres, Shannon's gates and intention in one picture. Candidate root visual. The big sphere is OR, the union; AND is the cut-to-fit sad sphere.",
     borrowed=[("Claude Shannon, 1937 master's thesis (recall)", "Boolean logic as switching circuits"),
               ("Photoshop blend modes", "darken/lighten as per-pixel min/max"),
               ("Convex and star-body geometry: radial functions (recall)", "intersection takes the min radius, union the max"),
               ("Red pill or blue pill; the two-buttons meme", "the choice image")],
     kind="move", fit=dict(remark=3, explainer=3, cinematic=3),
     have=dict(explainer="2D check in idea-topology/gate_check.py: AND shrinks and OR grows as people are added; the plain average rounds fastest"),
     proof=(3, "Exact: over all rotations of one shape about its center, the AND is the ball of its smallest radius and the OR the ball of its largest. For many people, the AND radius can only shrink and the OR radius only grow as each person is added (a min over more sets). Both are short Lean proofs. Needs a shared center: an uncentered union is not round.", "easy; checked numerically in 2D"),
     deps=["D2", "A2"], src="talk 0938 (GBrain projects/spencer/sources/2026-11-22-and-or-gate-framing)")

node(id="D6", pillar="D", parent="D", title="Sprint Up the Spiral", proposed=True,
     claim="His avatar, styled as he wants and moving like Donald Glover, is thrust up a spiral like Juice WRLD in 'Empty Out Your Pockets': helped and hurt by his heroes, sprinting, needing solid structure at height. The sum of his influences, keeping the good and using the bad as the feedback signal.",
     mine="Sampling a video's motion and metaphor without showing it, and reading every failure as an FSD disengagement that becomes a deterministic fix.",
     borrowed=[("Juice WRLD, 'Empty Out Your Pockets' music video (director and credits not checked)", "the spiral and the flight"),
               ("Donald Glover", "movement reference"), ("Kanye West's sampling", "sampling as method"),
               ("Tesla FSD disengagement reports", "every failure is a labeled example")],
     kind="combo", fit=dict(remark=1, explainer=1, cinematic=3), proof=(None, "", "narrative"),
     deps=["D5", "C"], src="talk 0938")

node(id="D7", pillar="D", parent="D5", title="Base Camp",
     claim="The OR gate makes a clean big sphere only if everyone shares one center; misaligned, you get a blurry sphere. A shared frame of truth is base camp: agree where home is, then roam as far as you like and come home before dinner.",
     mine="Turning the geometric precondition into the social one: alignment on base reality is what makes more freedom safe, like the free-range childhood many people remember losing.",
     borrowed=[("Expedition base camps", "a shared point to return to"),
               ("Free-range childhood (cultural memory; no data checked)", "freedom with a curfew")],
     kind="move", fit=dict(remark=3, explainer=3, cinematic=3),
     have=dict(explainer="gate_check.py: an uncentered union of 300 blobs stays out of round (0.358)"),
     proof=(4, "Union of balls is a ball when they share a center and is not a ball when two different-sized balls have different centers. Short Lean proof; the blur is measured in gate_check.py.", "easy"),
     deps=["C1"], src="talk 0949 (GBrain projects/spencer/sources/2026-11-22-and-or-gate-framing)")

node(id="D8", pillar="D", parent="D5", title="Before and After", proposed=True,
     claim="Some arguments end at a graph: SpaceX and mass to orbit has a clear before and after. Stack enough indisputable data and lies lose their power, because everyone knows the right thing.",
     mine="Using data inflection points as the answers to a stack of obviously answerable questions.",
     borrowed=[("Launch cost per kilogram to orbit, before and after Falcon 9 (data source to cite; not checked this pass)", ""),
               ("NASA COTS program (recall)", "public funding that also shaped the before and after")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=2),
     proof=(None, "Weakest link of the story: 'make lies obvious and they lose power' runs against evidence that corrections often fail to undo belief (continued influence effect; Lewandowsky et al., 2012, recall). Needs its own evidence before any telling. Aim it at claims, not people.", "needs evidence"),
     deps=["D7"], src="talk 0949")

node(id="D9", pillar="D", parent="D5", title="Phantom Traffic Waves", proposed=True,
     claim="Braking too hard without a control system makes waves that travel back through traffic: you are stuck in it and causing it. A society in crisis does the same, so it needs enough diversity that some people stay calm.",
     mine="Calm people as the dampers of a society, and diversity as robustness, not decoration.",
     borrowed=[("Sugiyama et al., 2008, traffic jams without bottlenecks (recall)", "waves from nothing"),
               ("Stern et al., 2018, one automated car damping waves (recall)", "a few calm drivers smooth everyone")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=3), proof=(None, "String instability is simulable and well studied; the social mapping is an analogy.", "simulable"),
     deps=["C3"], src="talk 0949")

node(id="D10", pillar="D", parent="D5", title="Draft Day for the Bottleneck", proposed=True,
     claim="Swarm the society's critical bottleneck with the best people through a draft like the NBA's, where everyone wants the chance, never a wartime draft. Who do you want saving you, someone reluctant or someone who made it their life's mission?",
     mine="Volunteer drafting onto the current bottleneck as the default way to meet the permanent emergency.",
     borrowed=[("Eliyahu Goldratt, theory of constraints", "work the bottleneck"), ("The NBA draft", "a draft people want to be picked in")],
     kind="combo", fit=dict(remark=2, explainer=2, cinematic=3), proof=(None, "", "values"),
     deps=["D7", "C7"], src="talk 0949")

node(id="D11", pillar="D", parent="D7", title="Consensus Is Not Truth", proposed=True,
     claim="Aligning everyone's frame gives consensus, not truth: necessary, not sufficient. The aligned sphere is not in the right place yet; it is the input a closed-loop control system can then steer toward truth.",
     mine="Placing consensus as the measurement the loop needs, not the answer it gives.",
     borrowed=[("C. S. Peirce, fallibilism and the community of inquiry (recall)", "truth as what inquiry converges on"),
               ("Sensor fusion: a shared reference frame before estimation", "frames first, then the estimate")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=1), proof=(None, "", "framing"),
     deps=["C", "R"], src="talk 0955 (GBrain projects/spencer/sources/2026-11-22-and-or-gate-framing)")

node(id="D12", pillar="D", parent="D5", title="Intercept the Drone", proposed=True,
     claim="Existential risk is a competence race: to catch a drone that is running away you must outperform it physically and conceptually, accelerating into where it will be, which takes very good models.",
     mine="Framing what comes next as interception: prediction and control must beat the thing being chased.",
     borrowed=[("Proportional navigation (missile guidance)", "aim where the target will be"),
               ("W. Ross Ashby, law of requisite variety, 1956", "a controller needs at least the variety of what it controls")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=3),
     proof=(None, "Requisite variety is a proven information-theoretic bound; the mapping to existential risk is an analogy.", "bound exists; mapping is analogy"),
     deps=["C3", "D11"], src="talk 0955")

node(id="D13", pillar="D", parent="D11", title="Weighted Intention, Not Binary Votes", proposed=True,
     claim="Aggregate every person's intention with weights, closed-loop, instead of compressing a probability cloud into a binary vote. Defer to people who studied a domain without disenfranchising anyone.",
     mine="Democracy steering by what it is trying to do, not what it ends up doing, as an information problem.",
     borrowed=[("Kenneth Arrow, impossibility theorem, 1951", "the stacked paradoxes of voting"),
               ("Jason Brennan, Against Democracy, 2016 (recall)", "epistocracy"),
               ("Liquid (delegative) democracy", "each person chooses whom to defer to, per topic")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=1),
     proof=(None, "Strongest counterargument, kept beside it: expertise-weighted voice is epistocracy. Whoever sets the weights holds the lever, and that lever invites capture. Expertise covers facts, not values: a reactor engineer knows how, not what a society wants. David Estlund's demographic objection (recall): any competence test can encode existing bias. Letting each person pick whom to defer to on each topic answers part of this, not all.", "contested; needs its counterargument"),
     deps=["C1"], src="talk 0955")

node(id="D14", pillar="D", parent="D9", title="Vortices That Keep People Safe", proposed=True,
     claim="In a turbulent world, a vortex can be an insulated bubble that keeps people safe while chaos goes on around it. A colony of such bubbles, always growing, raises the next problem-solvers before we know what we need.",
     mine="Protected bubbles as the training ground for unknown future problems.",
     borrowed=[("Fluid dynamics: vortices in turbulent flow", ""), ("Protected research labs and tenure (recall)", "insulated time")],
     kind="combo", fit=dict(remark=1, explainer=2, cinematic=3), proof=(None, "", "analogy"), deps=["D7"], src="talk 0955")

node(id="D15", pillar="D", parent="D", title="Cul-de-Sacs of History", proposed=True,
     claim="History branches into dead ends (Neanderthals, dinosaurs), and counting them is like measuring a coastline: the number depends on how close you look. Keep growing problem-solvers or become one of the dead ends.",
     mine="Dead ends as a fractal, and continual incubation as how not to be one.",
     borrowed=[("Benoit Mandelbrot, 'How Long Is the Coast of Britain?', 1967", "length depends on the ruler"),
               ("Lewis Fry Richardson, coastline measurements", "")],
     kind="combo", fit=dict(remark=2, explainer=3, cinematic=3), proof=(None, "", "analogy"), deps=["D14"], src="talk 0955")

node(id="D16", pillar="D", parent="D13", title="No King, Just Frames", proposed=True,
     claim="No one decides who is right. The control algorithm carries no morality, like an elevator's deceleration curve or a Raptor whose thrust is its proof. Everyone agrees on the frames it must satisfy before applying their own, anyone can add frames to stress-test it, and it gets better under attack, like an MRI of concept space where more frames mean more error correction.",
     mine="Answering 'so you write the algorithm and become king?' by making the algorithm's tests the shared, open, growing part, and treating attacks as error correction.",
     borrowed=[("John Rawls, veil of ignorance, 1971", "agree on the rules before knowing your place"),
               ("Kenneth Arrow, 1951, and Gibbard-Satterthwaite (recall)", "limits: no aggregation rule meets every fairness criterion"),
               ("Bug bounties and red teaming", "paid, invited attack makes systems stronger"),
               ("Eric Raymond, 'given enough eyeballs, all bugs are shallow', 1999", "open-source review"),
               ("Tomography (CT, MRI)", "more projections, better reconstruction")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=2),
     proof=(None, "Honest limit: 'provably unbiased from any frame' cannot hold in full. Arrow and related results show no aggregation rule satisfies every fairness criterion at once, so choosing which frames are prerequisites is itself a value choice. The defensible version is explicit, contestable and attack-hardened: every frame is a published test, anyone can add one, and the record shows which frames it passes. Passing a declared test set is checkable; neutrality is not.", "tests checkable; neutrality impossible in full"),
     deps=["D13", "C6", "C8", "C1"], src="talk 0959 (GBrain projects/spencer/sources/2026-11-22-and-or-gate-framing)")

node(id="D17", pillar="D", parent="D16", title="A Bug Bounty for Society",
     claim="The claim that survives is explicit, open to challenge and hardened by attack: invite the most competent people to find the worst failure modes, because that is another way to plan. Planners plan and discoverers discover, and neither is punished for not being the other. Nobody is the coordinator: shared principles make everyone the coordinator of their own situation, with no maintainer of humanity's code base.",
     mine="Planning as failure-hunting, both temperaments kept, and coordination by principles instead of by a person.",
     borrowed=[("Bug bounty programs", "paid, invited attack"),
               ("F. A. Hayek, 'The Use of Knowledge in Society', 1945 (recall)", "coordination without a coordinator"),
               ("Stigmergy (recall)", "agents coordinate through shared traces, not a boss")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=2), proof=(None, "", "framing"),
     deps=["D16", "C6"], src="talk 1001 (GBrain projects/spencer/sources/2026-11-22-and-or-gate-framing)")

node(id="D18", pillar="D", parent="D17", title="Values Vote, Beliefs Bet", proposed=True,
     claim="Draft proposal from decentralized-trust practice: everyone gets an equal voice on values, found by bridging consensus. Beliefs about what works are weighted by track record, not credentials. Frames are filed as tests, bounty-style. Changes ship by rough consensus and running code. Forking stays possible as the last check.",
     mine="Splitting values from beliefs answers 'who sets the weights': the record sets them, and only for questions of fact.",
     borrowed=[("Robin Hanson, futarchy, 2000 (recall)", "'vote on values, bet on beliefs'"),
               ("Polis and vTaiwan; X Community Notes bridging (recall)", "rank what is agreed across groups that usually disagree"),
               ("Buterin, Hitzig and Weyl, quadratic funding, 2018; Gitcoin (recall)", "many small voices outweigh one large one"),
               ("IETF, 'rough consensus and running code' (RFC 7282)", "objections addressed, not votes counted; working code as proof"),
               ("Nakamoto consensus (Bitcoin, 2008)", "Sybil resistance: weight must be costly to fake"),
               ("The DAO hack and Ethereum hard fork, 2016 (recall)", "code-is-law failed; people overrode it, and the fork let both sides exit")],
     kind="combo", fit=dict(remark=3, explainer=3, cinematic=1),
     proof=(None, "Failure modes, kept beside the draft: weighting by stake or hash power is plutocracy (token voting: whales, low turnout); quadratic voting and funding break under fake identities and collusion, and proof of personhood is unsolved and in tension with privacy; prediction markets thin out and can be manipulated, and any welfare metric gets gamed (Goodhart); bridging tools still depend on who writes the questions; track records can entrench early winners. Mechanisms are checkable in simulation; legitimacy is not.", "draft; failure modes open"),
     deps=["D13", "C8"], src="bounded research pass from recall, 2026-11-22; sources not re-read")

SEQUENCES = {
    "me": ["R", "B", "B3", "B2", "A", "A1", "A2", "A3", "C", "C1", "D", "D2", "D5", "D7", "D11"],
    "math": ["B1", "A1", "C8", "D5", "D7", "C6", "C3", "R", "D3"],
    "ai": ["R", "C1", "C2", "C5", "C6", "C7", "C8", "C4", "C3", "D4", "D13", "D16", "D17", "D18"],
    "public": ["D2", "D5", "D7", "D11", "D8", "D9", "D14", "D10", "D12", "D13", "D16", "D17", "D6", "R"],
}
STORY = {
    "me": "Intuition first: why the atom is never done, how you explore, what it is made of, then the loop and the stakes.",
    "math": "Start on the trail, prove two small things (new movements, battle format), then the gate and the tsunami lemma, and end at convergence and Lean as the judge.",
    "ai": "Lead with the inverted title, then the stack from meaning to valve to gate to crew to battle format, and close on why it has to be on purpose.",
    "public": "The gate spine, told as obviously answerable questions: what shape are we, what happens when we cut to fit, what if we keep everyone, why does it blur, where is base camp, what does the data say, why the traffic, who do you want saving you, and only then the one idea.",
}
FIRST_THREE = [
    ("R", "remark", "Write the root as a four-page plain narrative for yourself: 'You Never Finish the Atom'."),
    ("A1", "remark", "Write 'No New Tricks, Almost' with the counting lemma, and prove it and Battle Format's p^k lemma in Lean as the first pair."),
    ("C1", "explainer", "Make Error-Correcting Meaning the first interactive explainer; it already has a live sensor to show."),
]


def validate():
    errs, ids = [], [n["id"] for n in N]
    if len(ids) != len(set(ids)): errs.append("duplicate id")
    s = set(ids)
    for n in N:
        if n["pillar"] not in PILLARS: errs.append(n["id"] + ": pillar")
        if n["kind"] not in KINDS: errs.append(n["id"] + ": kind")
        if n["parent"] is not None and n["parent"] not in s: errs.append(n["id"] + ": parent")
        for d in n["deps"]:
            if d not in s: errs.append(n["id"] + ": dep " + d)
        if not n["mine"] or not n["borrowed"]: errs.append(n["id"] + ": provenance split missing")
        if set(n["fit"]) != set(RUNGS): errs.append(n["id"] + ": fit")
    for a, seq in SEQUENCES.items():
        for i in seq:
            if i not in s: errs.append(a + ": " + i)
    # acyclic over parent + deps (edge: node depends on target)
    g = {n["id"]: set(n["deps"]) for n in N}
    state = {}
    def visit(v):
        if state.get(v) == 1: errs.append("cycle at " + v); return
        if state.get(v) == 2: return
        state[v] = 1
        for w in g[v]: visit(w)
        state[v] = 2
    for v in g: visit(v)
    ranks = sorted(n["proof"][0] for n in N if n["proof"][0] is not None)
    if ranks != list(range(1, len(ranks) + 1)): errs.append("proof ranks not 1..n")
    return errs


def layout():
    # Hand-placed so labels do not collide; pillars sit on the diagonals around the root.
    pos = dict(R=(500, 500), A=(366, 366), B=(634, 366), C=(634, 634), D=(366, 634),
               A1=(110, 470), A2=(170, 320), A3=(285, 175), A4=(445, 120),
               B1=(625, 125), B2=(800, 230), B3=(880, 410),
               C1=(880, 545), C2=(860, 665), C3=(900, 790), C4=(790, 880), C5=(650, 930),
               C6=(525, 830), C7=(700, 770), C8=(540, 950),
               D1=(110, 600), D2=(130, 780), D3=(255, 880), D4=(390, 950), D5=(265, 735), D6=(55, 690), D7=(215, 655), D8=(40, 880), D9=(165, 965), D10=(0, 780), D11=(60, 1050), D12=(400, 1050), D13=(230, 1085), D14=(340, 1120), D15=(560, 1065), D16=(140, 1150), D17=(560, 1170), D18=(780, 1085))
    assert set(pos) == {n["id"] for n in N}
    return pos


def funnel():
    rows = []
    for n in N:
        best = max(RUNGS, key=lambda r: (n["fit"][r], -RUNGS.index(r)))
        rows.append(dict(id="IT-" + n["id"], idea=n["id"], title=n["title"], title_is_proposal=n["proposed"],
                         audiences=sorted(a for a, s in SEQUENCES.items() if n["id"] in s),
                         first_rung=best, proof_rank=n["proof"][0],
                         state="next-to-write" if any(f[0] == n["id"] for f in FIRST_THREE) else "held",
                         may_publish=False, may_build=False))
    return rows


def main():
    out = sys.argv[1]
    errs = validate()
    if errs: print("\n".join(errs)); return 1
    body = dict(schema="idea-topology.v1", root="R", pillars=PILLARS, kinds=KINDS, rungs=RUNGS, audiences=AUDIENCES,
                nodes=N, sequences=SEQUENCES, story=STORY, first_three=FIRST_THREE, layout=layout(), funnel=funnel(),
                valve="GROUNDED: nothing in this file is published, posted or sent; funnel rows never build.")
    blob = json.dumps(body, indent=1, sort_keys=True, ensure_ascii=False).encode()
    digest = hashlib.sha256(blob).hexdigest()
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "idea-topology.json"), "wb").write(blob)
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
    page = tpl.replace("/*DATA*/null", blob.decode().replace("</", "<\\/")).replace("{{SHA}}", digest[:12])
    open(os.path.join(out, "index.html"), "w").write(page)
    print(json.dumps(dict(nodes=len(N), titled_by_him=sum(not n["proposed"] for n in N),
                          provable=sum(n["proof"][0] is not None for n in N), sha256=digest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
