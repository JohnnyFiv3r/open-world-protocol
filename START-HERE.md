# Publish Coast and earn from discovery

**Give this entire folder to Codex.** The implementation request is in `Codex-Multiplayer-Worlds-Prompt.md`. The updated specification is in `Walkable-Boundaries/Open-World-Boundaries-v0.1.md`. Read §0 for independence and portable identity, §8 for the economy and §9 for the world-browser experience.

> Read START-HERE.md and execute Codex-Multiplayer-Worlds-Prompt.md end to end. Prioritize the live creator publication, party crossing and earnings demo. Use the included Coast upload. Run the supplied checks, build the app and show the evidence.

## Rehearse now

Open `Creator-Economy/Creator-Economy-Rehearsal.html` in a browser with JavaScript enabled. It runs offline with an image rendered from the included scene. Use the forward button to present each step. Open **See the $45 breakdown** at any time. The walkthrough replays a fictional month. It has no server, real payments or multiplayer controls.

| Moment | What to point out |
|---|---|
| Publish Coast | “A creator can put a world online with its own address. Players can come directly.” |
| Open the portal | “A second operator can introduce players from inside another world. Seeing the portal earns nothing.” |
| C rings the bell | “Our direct visitor played for a minute. The creator earned $1.50. No one referred C.” |
| A and B arrive | “Each visitor gives Coast the same share. Ridge earns an additional 30 cents per discovery from the separate referral budget.” |
| Close the month | “The creator earned $4.50 and the guide earned 60 cents. We can account for every cent of the original $45.” |

The price, amounts, caps and short activity windows are demo assumptions. Each member already has 240 qualified seconds at Harbor. Spending a minute at Coast gives Coast 20% of that member’s creator pool. This is a worked example of proportional allocation. There is no fixed bounty per person.

## What Codex builds

Start three live worlds and a private fourth draft. Publish the fourth from the creator view, connect it from a separate portal operator view while the party is moving and show the same shared bell to all three players. Compute live balances from server events, close once and recover after restart. The prompt also specifies independent operators, a fifth world, a portable persona and one verified cross-world achievement, a persistent launcher-like web shell, fault handling, XR and load testing. World operators fund their own hosting; the simulated hosting earmark is not a subsidy. A Chromium-based desktop shell is a follow-on evaluation, not a requirement to finish the first demo.

| Included input | Purpose |
|---|---|
| `Walkable-Boundaries/` | Original road fixtures, validation code and the updated spec. Start with Harbor 8, Pines 14 and Ridge 1. |
| `Creator-Economy/Coast-Draft.zip` | Select this file in the future publisher. The matching unpacked files are in `Coast-Draft/`. |
| `Creator-Economy/coast-runtime.json` | Host-owned, release-specific spawn candidates and bell interaction metadata. Validate occupancy and movement before use. |
| `Creator-Economy/scenario.json` and `expected.json` | Input facts, seven checkpoints and expected cent allocations for three fictional memberships. |
| `Creator-Economy/reference.cjs` and `test.cjs` | Deterministic allocation and regression checks. Use as a comparison for results from the real server. |

## Run the offline checks

Use Node.js 20+ and Python 3.10+ with jsonschema 4.x. Run from the extracted root. Skip package installation if the dependency is present.

```sh
python3 -m pip install -r Walkable-Boundaries/requirements.txt
(cd Walkable-Boundaries && python3 -m unittest && node pose.mjs && node gate.mjs && node route.mjs)
python3 Creator-Economy/verify-coast.py
node --test Creator-Economy/test.cjs
node Creator-Economy/rehearse.cjs
```

Expect 25 Python tests, pose, gate and 80 m route checks, Coast approval checks, 25 economy tests and a JSON report. No public origin is contacted by the tests. The reserved addresses ending in `.example` need a local mapping in the future app.

## Implementation notes

The offline calculator reads a single period of already verified facts in order. Time intervals include their starting second and exclude the ending second. Fixture time runs independently per member. The examples omit unrelated movement and use one release per world. The optional `previouslyAdmitted` array holds compact JSON strings of `[member,worldURL]` pairs. The real service must maintain that history across changes, adjudicate time and consent, enforce permissions and persist its own transaction log. Only fictional users appear in the rehearsal.

Keep Harbor’s south gate closed until Harbor accepts the reciprocal proposal. A portal is independent of that gate. The creator uploads only the draft archive. The operator may separately regenerate the asset for inspection with `python3 Creator-Economy/tools/generate-coast.py`. That command writes three files beside the generator. Never execute code supplied by a world. The observation deck, bell and outdoor plaza are the playable scene. The observatory door is decorative.
