# The trail map


## Kept, in his words (light grammar only)

- "When I'm talking about the different abstractions and I go from a cell to the universe to an atom, people are like, what the hell is going on? ... Because I'm talking about patterns and they can't even see the patterns, they're like, why are you jumping around so much?"
- "If you see this mechanism in one spot and you're using that mechanism to move through the space, that's completely different than just teleporting, seemingly."
- "I have a whole pile of sand, and as soon as we take one step up the hill, you're like, what's this piece made out of? ... I'm okay talking to you about every rock you want ... but that's actually different than me telling you about the mountain."
- "I need to show someone intuitively: what pieces are there? How do they fit together? And what is the scope of this trek?"
- "How are you ever supposed to know which trail to go on if you don't know what shape it is? ... It's not fun to go hiking and get surprised."
- "Here's the map. Here's the ski resort and here's the different chairlifts and you can go anywhere ... this one's a double black diamond and this one's a green ... I recommend practicing on the small ones and then going to the big ones."
- "Nothing here is hard. Even a double black diamond, you can slide down on your butt. ... You just don't want to be surprised by it, or else you're going to have a bad day."

## How the picture answers him

| His need | On the map |
|---|---|
| What pieces are there | 38 ideas: the base lodge (the one idea) and 37 runs |
| How they fit | Four lifts (the four parts); each run hangs off its lift |
| Moving through scales without teleporting | The gondola: the same mechanism at three heights (the cell, the harness, the person) |
| Scope of the trek | Scope box: 37 runs, find any run in about 5 yes/no questions (5.17), average climb 4.2, hardest 17 |
| Difficulty, so no surprises | Climb = other ideas you need first; green 0, blue 1-2, black 3-7, double black 8+ |
| Where to start | Trail board lists each lift's runs easiest first; start on the greens |

## Record (for agents)

- Climb is the transitive closure of each idea's parent and cross-links (`deps`) in idea-topology.json, minus the base lodge (root and the four lift names) and the run itself. The links were recorded from his talks by agents and are provisional; a changed link changes a rating. Thresholds are a provisional pick.
- Two different numbers: 5.17 is the distance to *find* an idea (Spencer limit, map/spencer_limit.py); climb is the work to *understand* it. The trail map shows both.
- Next discriminating check: hand the picture to five people new to it; ask which run they would take first and how long the trek is. It works if four of five pick a green and give a scope within the right range.
