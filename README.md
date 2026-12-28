# Open World Protocol

An open protocol proposal for a web-native universe of interconnected, independently hosted multiplayer worlds.

Every world has an address. Creators can publish a new destination with its own mechanics and inhabitants. Other operators can link to it through portals or continuously walkable boundaries. Players should be able to move between worlds with continuity of identity and appearance, subject to the destination's authority and consent.

OWP is connective infrastructure, not a game hosting or authoring platform. World operators control and pay for their own hosting, simulation, content delivery and gameplay. Portable player identity, verified progression and recognized entitlements are core continuity goals; optional settlement services can reward creators and referring portals without funding every world's compute. A dedicated world browser/launcher is a product opportunity, not a required client.

AI-assisted authoring can lower the effort required to create worlds. The protocol should make interoperable publishing practical for independent creators and provide optional economic incentives for building destinations and helping players discover them. Three.js and WebXR are the proposed reference client stack.

## Project status

This repository contains an experimental specification, a reproducible offline kit and an implementation plan. The offline kit models world boundaries, pose transitions, publication agreements and simulated earnings. It does not yet implement live multiplayer, a production identity system, real payments, a hosted federation or a shipping XR client.

The specification describes the protocol/service ownership boundary and planned continuity contract (§0), an optional world-browser experience (§9), and two optional profiles:

- `walk/0.1` for mutually agreed, geometrically valid walkable boundaries.
- `earn/0.1` for opt-in creator and portal-referral earnings, based on verified activity and explicit attribution.

The economic example uses fictional players and simulated USD cents. The included calculation and rehearsal are development fixtures, not actual revenue.

## Start here

| Resource | Purpose |
| --- | --- |
| [Specification](Walkable-Boundaries/Open-World-Boundaries-v0.1.md) | Boundary protocol, agreement rules, transport and creator economy proposal (see §8). |
| [Implementation kit](START-HERE.md) | Offline rehearsal, fixtures and validation instructions. |
| [Codex handoff](Codex-Multiplayer-Worlds-Prompt.md) | Detailed build plan and acceptance criteria for the future multiplayer demonstration. |
| [Boundary reference kit](Walkable-Boundaries/) | World manifests, GLB scenes, schemas, validation and transition tests. |
| [Creator economy reference kit](Creator-Economy/) | The fourth-world draft, allocation reference, sample inputs, regression tests and browser-based offline rehearsal. |

Open [the offline rehearsal](Creator-Economy/Creator-Economy-Rehearsal.html) in a local browser after cloning or downloading the repository. It requires JavaScript and walks through the fictional creator and referral allocations.

## Run the reference checks

Use Node.js 20+ and Python 3.10+ with a virtual environment. The checks below work offline once dependencies are installed.

```sh
python3 -m pip install -r Walkable-Boundaries/requirements.txt
(cd Walkable-Boundaries && python3 -m unittest && node pose.mjs && node gate.mjs && node route.mjs)
python3 Creator-Economy/verify-coast.py
node --test Creator-Economy/test.cjs
node Creator-Economy/rehearse.cjs
```

The expected demo result is $4.50 in simulated creator earnings and $0.60 in simulated referral earnings. The complete $45.00 fictional budget reconciles across the specified destinations, referral and other pools.

## Roadmap

1. Implement the reference Three.js client and authoritative multiplayer service with end-to-end tests for traversing linked worlds.
2. Demonstrate publication of a fourth world while a party is online, a live portal from an independently authorized operator, and continuity of shared interactions.
3. Demonstrate replay-safe creator and referral allocations, with explicit operator consent and provision for revenue reconciliation after recovery.
4. Prove portable persona and verified non-monetary progression across distinct origins, and evaluate XR traversal, cross-origin federation, security boundaries, recovery and multiplayer load.
5. Evaluate a launcher-like Chromium-based desktop client only after the standard-browser/PWA reference experience works; no mandatory browser fork or proprietary hosting.

The handoff records detailed acceptance criteria. Implementation remains planned.

## Feedback

Early feedback on the protocol's scope, independently hosted multiplayer, boundaries, portable identity and creator economics is welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE).
