# Walkable Boundaries · Offline kit

**Multiplayer creator demo.** Start with the handoff’s `START-HERE.md`. This directory contains the original offline road exercise. For the live demo use Harbor 8, Pines 14 and Ridge 1. Publish Coast through the creator workflow. The following checks remain independent of the economy.

Open `Open-World-Boundaries-v0.1.md` for the specification. The kit answers two questions. Can a new builder attach a road from the public instructions alone? Can a verifier distinguish a safe rebuild from a blocked approach, even if both sides still declare a match?

The examples use reserved `.example` addresses. All checks read local files. The kit includes six original static GLB scenes across three worlds and their alternate builds. It has no web server, rendering client, production authorization service or XR runtime.

## Run the checks

Use Python 3.10+ with `jsonschema` 4.x and Node.js 20+. Tested with Python 3.12.16, jsonschema 4.26.0 and Node 24.24.0. The JavaScript needs no packages. Run the following commands from this directory. Only dependency installation may need network access. Skip that step if the Python package is installed.

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest -v
node pose.mjs
node gate.mjs
node route.mjs
```

Expected results are 25 Python tests, 16 cardinal orientation pairs plus a worked example and all inverse checks, local gate behavior, then 320 quarter-metre steps across four boundaries on an 80 m round trip. The two distinct roads are each crossed twice. The route test assumes verified readiness. The Python suite checks the actual GLBs separately, including 393 floor samples on the authored parts of the route. These probes do not certify general navigability.

## Reproduce the decisions

Each command below accepts one local manifest for a build check, or two manifest and port pairs for a bilateral check. The pair check validates both scenes. Success returns 0. Expected refusals return 1.

| Experiment | Command | Expected |
|---|---|---|
| Original route | `python3 check.py` | PASS |
| Lookout added | `python3 check.py harbor/world.json quay variants/rebuilt.json east` | PASS |
| Same joins, one-metre obstruction | `python3 check.py harbor/world.json quay variants/blocked.json east` | FAIL OBSTRUCTED |
| Ridge on its own | `python3 check.py ridge/world.json` | PASS |
| Only Ridge has accepted | `python3 check.py variants/rebuilt.json west ridge/world.json trailhead` | FAIL CLOSED |
| Pines accepts Ridge | `python3 check.py variants/extended.json west ridge/world.json trailhead` | PASS |
| First road still connected | `python3 check.py harbor/world.json quay variants/extended.json east` | PASS |
| Harbor adds a vacant south road | `python3 check.py harbor/expanded.json quay variants/extended.json east` | PASS |

The alternate filenames are offline snapshots of the same canonical world URLs. In Pines, release 12 is the original. Rebuilt and blocked are competing candidates for release 13. Choose only the rebuilt candidate. Release 14 adds the Ridge connection without touching the rebuilt scene. Harbor release 8 is an optional expansion of release 7. The offline checker deliberately has no persistent publication log. The tests exercise two-snapshot update rules separately.

## Reproduce the independent build

A separate coding agent received the public interface in `Builder-Brief.md` and `world.schema.json`, with no access to the other scenes or validator. It produced the Windmill Ridge submission in `ridge/`. We inserted the supplied `reciprocal.json` into the vacant Pines port as the simulated operator’s acceptance. No edits to the submitted scene or manifest were required. The current brief also makes explicit that terrain may sit beside the reserved road.

For a fresh test, give a builder **only** `Fourth-World-Brief.md` and `world.schema.json`. Harbor release 8 exposes the vacant edge. Record the first build outcome before giving the builder any feedback. Run the single-world check and review the scene. Check that the new pair fails against Harbor release 8. In a separate candidate, simulate authorized approval by changing only Harbor’s south join to the supplied reciprocal object and increasing the release to 9. Keep this candidate beside its referenced GLB. Verify both roads. Existing peers should require no change.

## Build the first client

Start a separate Three.js application with one trusted scene loader, player rig and simulation loop. Use release 8 Harbor, release 14 Pines and release 1 Ridge for the current demo. Use Harbor 7 only for the original regression fixture. For live tests, publish each chosen snapshot at its own HTTPS manifest URL, replace the reserved hostnames consistently in every matching record, and keep the scene filenames and bytes beside the manifests. Use separate allowed origins and CORS. Keep the client’s URL policy separate from the authored data.

Implement the state transitions and freshness rules in §4 before turning on immersive mode. Use `mapPose` for inertial vectors and coordinates. Use `gateStep` only for grounded near-plane movement after subdivision and collision checks. The caller owns current-world identity, stale events, readiness and one-commit-per-tick enforcement. Never pass a constant ready value in a live client. The fixed sequence in `route.mjs` is a regression oracle, not runtime navigation logic.

Log both releases, join ID, decision, load time, frame interval and pre/post crossing pose errors in local test mode. Do not log persistent user IDs or headset tracking paths. Run the refusal cases as well as the normal walk. Report device and browser versions alongside measured results.
