# Open World Protocol · Walkable Boundaries and the Creator Economy

**28 December 2026 · Experimental profiles `walk/0.1` and `earn/0.1`; core continuity and client architecture clarified**

**Publish a world, give it an address and let other people earn by helping players find it.** Coast Studio publishes a cliffside observatory while a party explores three connected worlds. Ridge Guides opens a portal to the observatory. One visitor comes directly and two come through the portal. Coast earns from all three qualifying visits. Ridge earns from the two it introduced.

**Section 8** gives the creator demo and its worked example. Sections 1–7 define and test the optional road profile. The filename tracks the unchanged road version. Enrollment, referral terms and statements are separate records. A world can be open to visitors without either profile.

**Multiplayer scope.** In the offline road tests, one trusted client simulates motion. In the multiplayer Lab, world-authoritative services commit movement, admissions, transfers and shared actions. The client retains rendering, prediction, controls and XR tracking. A separate economy service consumes verified events. Operators never earn from unverified browser counters. Co-locating those services in the Lab is a deployment convenience, not a network ownership model.

## 0. Architecture and economic boundary

OWP is a protocol for the open web of multiplayer worlds, not a centrally hosted game or game creation platform. The internet supplies the address space. Independent creators and their tools (including AI agents) supply the experiences. Operators choose, maintain and pay for their own hosting, simulation, content delivery, gameplay and local moderation. They may buy managed services or share infrastructure; OWP does not require each to operate physical servers. Neither the protocol nor its reference service promises hosting, creator tools, distribution, traffic, subsidized compute or revenue.

The network-level product opportunity is continuity and commerce: a player can enter an unfamiliar world with the same portable persona and recognized progression, and a creator can accept that player and optionally earn from verified engagement. The client experience is a second opportunity, described in §9. Both must remain replaceable.

| Plane | Responsibility and ownership |
|---|---|
| World/operator | Canonical URL, release, admission, simulation, persistence, local gameplay, hosting bill and local safety. Owns all high-frequency state. |
| Portable player continuity | User-selected or mutually trusted identity/profile provider, portable achievements and entitlements, issuer policies, consent, revocation and recovery. |
| Optional economy | Independently operated verification and settlement service for participating operators. Receives bounded verified events, not a universe-wide movement stream. |
| Client/experience | World discovery, links, rendering, portable profile UX, permissions, travel and recovery; standard browsers and competing clients are valid. |

There is no global ticking simulation, central parcel inventory or required shared vendor. A world has a stable HTTPS identity independent of its runtime instances. A crowded world is its operator's scaling problem; horizontal growth in the number of worlds is not the same as scaling one crowd. Common admission, identity or settlement providers may still become bottlenecks and need independent capacity measurements. The reference deployment can begin with a single provider and shared simulation engine, then move to separately operated authorities; a shared cluster is not proof of federation.

### 0.1 Portable player record and progression

Portable identity and recognition are core goals for interoperable multiplayer, not an optional cosmetic feature. A road-only implementation or anonymous local visit need not use an account. For authenticated travel, a compatible destination must be able to validate a scoped, expiring identity assertion from a provider it trusts, recognize the same player on subsequent visits and read authorized portable claims. It can deny admission, decline unsupported providers or substitute unsupported appearances. It must not silently create a different account for a recognized subject. A single Lab issuer is sufficient to demonstrate continuity; no globally compulsory identity operator is implied.

The following are **design requirements for the companion continuity contract**, not final wire schemas. Keep them outside the closed road schema. Reuse established identity standards where appropriate and document the actual trust model.

| Record or class | Authority and semantics |
|---|---|
| Portable player record | Stable issuer-qualified subject, profile revision, user-controlled display name/avatar reference and preferences, scoped discovery of claims. Pairwise identifiers may be used per world; the provider retains continuity without revealing a global tracking identifier. |
| Local progression | World-owned levels, inventory, quests and abilities stay under that world's rules. No automatic transfer of local power, property or NPC history. |
| Network progression | Issuer-qualified, versioned achievements or XP under a named policy. World servers submit verified evidence to the trusted issuer; the issuer validates eligibility, quotas and deduplication before awarding a claim. Destinations recognize supported claims under their published policy, not arbitrary self-issued XP. |
| Rewards and entitlements | Issuer-qualified, scoped, revocable claims with explicit redemption/usage policy. Portable recognition is distinct from fungibility or cash value; no unrestricted item/currency transfer or universal spending in this draft. Creator/referral statements in §8 are a separate ledger. |

Bind proof to the intended relying party and purpose, expiry and authenticated issuer. Include stable event IDs, world/issuer, player subject (or provider-resolvable pseudonym), achievement or entitlement namespace and policy version. Preserve a claim's provenance, validity and status; support revocation and replay-safe awarding. The shared service must reject forged, untrusted, expired, duplicate or disallowed evidence. Never accept client-declared scores; even trusted world operators require bounded award authority and audit/fraud controls. Other worlds may recognize the semantic fact of a supported achievement without granting local advantages. Exchange only minimum authorized data; no full cross-world history, payment credentials or private memory to world operators. Export and recovery, multi-provider trust and migration remain explicit future interoperability requirements.

The first live demo must show the same portable persona entering distinct world origins, earning one non-monetary verified network achievement (e.g. Coast visit/bell under a named demo policy), and seeing it on return to a different world and after reconnect. A second trusted world recognizes that claim without reading Coast's local game database. Duplicate and forged awards must fail. This is not an additional paid reward or a change to the deterministic earnings amounts in §8.

### 0.2 Economic independence

No baseline OWP operator hosting commitment. A world operator may monetize independently, or opt into a shared membership, discovery or other compatible settlement program. A provider may charge for identity, settlement, discovery or other value-added services; no mandatory rent or universal subscription is implied by the protocol. The optional §8 membership allocation is a deliberately fixed rehearsal policy, not a production tariff. Its hosting line is a simulated earmark only and does not cover, guarantee or reimburse operator hosting by default. A future program may explicitly elect to pay independently hosted operators against contracted terms; that is separate from the protocol. Do not conflate platform revenue with profit: identity security, verification, fraud, moderation coordination and settlement have costs even when world compute is external.

### Why a road needs a contract

**A creator can promise to keep a road open at the edge of a world while rebuilding the town behind it.** A second creator can build the other end using only the published boundary. A client can verify that both sides still agree and that the road is physically clear.

The road demonstration connects a harbor, a pine forest and a ridge. Walk through them in one continuous view. Regenerate the forest with a lookout, then try a version with a barricade across the road. The lookout should appear without renegotiation. The barricade should fail before publication. If either operator withdraws, the client should close that connection and let the traveler turn around.

**Status.** This is an independent proposal and working title. The companion kit tests local assets, movement math and simulated allocations. Browser, network and headset behavior below are acceptance targets. No external standard, running federation or specific AI model is assumed.

**What worked offline.** A separate coding agent received only a builder brief and a schema. Its Windmill Ridge scene passed on first submission. The road stayed closed until Pines accepted it. A simulated 80 m round trip crossed four times and returned to its starting point. A one-metre cube in a different, correctly hashed scene blocked validation even though the two manifest records still matched.

## 1. Review of the original proposal

The proposed world, entity, boundary, state, capability and transition primitives mix three questions. Can two environments fit together? Who allows the crossing? What happens to the person and their property across independently operated simulations? A single `connects_to` field answers none of those precisely enough to build against.

| Keep | Change | Why the change matters |
|---|---|---|
| Independent worlds and local coordinates | Give each road an oriented, versioned opening with a protected approach. | A point alone leaves height, alignment, handedness and clear space ambiguous. |
| Local promises between owners | Require matching publications from both operators. Inspect the actual triangles on every build. | A copied URL proves no consent. An accepted manifest can still describe a blocked road. |
| Continuous movement | Let one client place both scenes in the same view and predict the traveler’s motion. | This makes continuity testable before distributed simulation exists. |
| Agent-led construction | Give a new builder a bounded task, a public contract and a repeatable failure report. | A builder can extend the map without seeing a neighbor’s source or obtaining its credentials. |
| Persistent inhabitants | Separate local avatar continuity from identity, inventory, memory and server authority. | Permission to walk across a road conveys no authority to transact, edit or recognize someone later. |

The strongest contribution to test is **whether an agreement survives independent edits**. [Web of Worlds](https://metaverse-standards.org/news/blog/announcing-the-web-of-worlds-whitepaper-a-concrete-path-to-the-open-metaverse/) already discusses addressable worlds, assets, user manifests and AI participation. [OMI_link](https://omigroup.github.io/gltf-extensions/OMI_link/) associates a URI with a scene object. [OMA3’s IWPS draft](https://www.oma3.org/blog/soliciting-public-comment-for-the-iwps-draft-specification) separates portal negotiation from teleportation. The [Open Metaverse Browser Initiative](https://metaverse-standards.org/open-metaverse-browser-initiative/) is developing an open spatial browser. These are useful integration points. This draft makes no compatibility or priority claim.

## 2. The small contract

The road profile has three public concepts. **World** is a stable HTTPS manifest URL controlled by its operator. **Edge** is a named place where a road can meet another road. **Join** is each operator’s published acceptance of the exact opposite edge under a common ID. A port groups an edge with its current join, which may be empty.

The operator promises, in effect, *I will leave this approach clear and accept this particular neighbor while my half of the join remains published.* The client independently decides whether the crossing is usable. A published join is observable evidence of operator intent within the Lab trust model. It provides no guarantee of uptime or real-world identity.

**An agent’s task can be as small as this.**

> Extend the west road in Pines into a ridge with a windmill. Keep the road level and leave the opening clear. Give me the scene and both proposed halves of the connection for review.

The agent needs the edge, the export rules and permission to draft the new world. Only the two operators can turn the proposal into a live route. The same contract works for a human builder.

### Example from Harbor

```json
{
  "profile": "walk/0.1",
  "world": "https://harbor.example/world.json",
  "release": 7,
  "scene": {
    "path": "harbor.glb",
    "sha256": "1575c46e228c36038d5519d5239b2072a4848a49abde2fd87639571dda5af2e5"
  },
  "ports": [{
    "edge": {
      "id": "quay", "revision": 2,
      "origin_mm": [10000, 2000, 20000], "outward": "+z"
    },
    "join": {
      "id": "harbor-pines-1",
      "world": "https://pines.example/world.json",
      "edge": {
        "id": "east", "revision": 1,
        "origin_mm": [100000, 5000, 30000], "outward": "+x"
      }
    }
  }]
}
```

Pines publishes `east` as its own edge, with the same join ID, Harbor’s URL and an exact copy of `quay`. Its second port, `west`, starts with `join: null`. A builder can design against that opening. Only the Pines operator can accept that builder on its side.

### Rules for publishers and clients

Within this draft, **must** describes a requirement for the named role. A publisher can ship valid unpaired worlds. A client must keep an unpaired road closed. The kit’s `world.schema.json` defines the document structure. The rules below add cross-record, geometric and runtime checks.

1. **Identify the world.** Start with an explicit manifest URL from a user or allowed catalog. The fetched URL must equal `world` exactly. Use the schema’s lowercase HTTPS subset with an optional directory and final `world.json`. Use no redirects, query, fragment or credentials. The ordinary path avoids claiming a [well-known URI](https://www.rfc-editor.org/rfc/rfc8615.html) and supports multiple worlds per origin.
2. **Validate the document.** Use UTF-8 JSON up to 64 KiB, distinct keys, finite values, printable ASCII strings and the exact profile. Reject unknown fields. Each world has one to eight ports. Port IDs and active join IDs must each be unique within a world. An edge is identified by the world URL and its local port ID. A join names a different world.
3. **Match the pair.** Both joins must exist, name one another’s exact URLs, carry the same ID and copy the opposite edge in full. Compare values including orientation, millimetres and revision. JSON object key order is irrelevant. A link is bidirectional and exclusive to these ports.
4. **Check the build.** Resolve the simple GLB filename beside its manifest. Verify the lowercase SHA-256 of the complete file before decoding. Check all ports, including vacant ones, against the decoded geometry. A digest binds bytes to a manifest. The trusted origin controls both and can replace both.
5. **Separate revisions.** Increase `release` on any change to a world document or its referenced scene. Increase the edge’s `revision` when its geometry changes. Retire the old join ID for a changed edge, new neighbor, withdrawal or later reopening. A revised scene can keep an unchanged join. Never reuse a retired port ID for a different site.
6. **Publish conditionally.** Stage assets under new immutable filenames, run checks, then swap the manifest only if its prior release is still current. Use a conditional write or an equivalent release check against the operator’s own stored version. Simultaneous proposals for one opening have one winner. Other builders must reread the edge. Each party controls its own publication. No simultaneous cross-origin write is assumed.

| Change | Builder action | Client outcome |
|---|---|---|
| Add a lookout inside Pines | Advance the release, replace asset and digest, preserve edge and join. | Recheck and stage the new scene. Harbor stays unchanged. |
| Put a block in the reserved road | Reject the candidate before publication. | If a bad release escapes, close the affected world’s joins. |
| Move a road by even 1 mm in the manifest | Advance edge revision, retire join, seek fresh reciprocal acceptance. | Stay closed while the copies differ. |
| Withdraw one join | Set it to null and advance the release. | Stop new crossings on observation or freshness expiry. Leave current occupants in their active world. |
| Undo an interior change | Republish the earlier asset under a higher release after rechecking it. | Reject a lower release or conflicting content at the same release. |

Each operator keeps its own prior releases and retired IDs. A client keeps the highest observed release and corresponding document per world for the session. Equal releases must have equal parsed documents. A first-time visitor cannot detect a dishonest origin replaying its history. Stronger guarantees need a separate trust and history service.

## 3. A road two builders can produce independently

Use a flat, upright pedestrian road for the first profile. Its dimensions are deliberate Lab choices. Fixed geometry keeps the first agreement small. Slopes, arbitrary angles, rescaling, vehicles, doors and terrain blending need later profiles.

| Feature | Contract in local edge coordinates |
|---|---|
| Frame | Right-handed metres, +Y up. The midpoint on the floor is O. The edge’s +Z points out of the world. The interior has negative Z. |
| Opening | 4 m wide and 3 m clear. At the threshold, x runs from −2 to +2 and z is zero. |
| Host floor | The client supplies the final 2 m of road on each side, −2 ≤ z ≤ 0. Draw one flush surface between the two landings, with continuous collision. |
| Author landing | The next 2 m, −4 ≤ z ≤ −2, is a flat rectangle with x = ±2 and y = 0. The author supplies two upward-facing triangles that share a diagonal. |
| Clear volume | Except for those two triangles, no triangle’s axis-aligned bounding box may enter −2 < x < 2, −0.05 ≤ y < 3, −4 < z ≤ 0. This conservative test can reject a near miss. Split large triangles at the boundary. |
| Separation | Each scene stays in the interior half-space of every port. Protected footprints must also stay inside those half-spaces and cannot overlap in plan area. |

Check triangles in each port’s coordinates. Use 0.5 mm geometric tolerance for packed vertices at the landing, the outer plane, lateral bounds, top and inland end. The lower exclusion limit remains −0.05 m. The tolerance never applies to matching manifest values. Keep new construction comfortably clear of the limit. A passing approach test says nothing about roads farther inland. Test the full route separately.

### Placement and movement

The [glTF coordinate convention](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units) uses metres. Divide `origin_mm` by 1,000 once. Interpret `outward` as the corresponding cardinal unit vector n. With u = (0,1,0), form a matrix with columns R = [u × n, u, n]. For local coordinates use Rᵀ(p − O).

```text
Q       = R_B · diag(−1, 1, −1) · transpose(R_A)
T_AB(p) = O_B + Q · (p − O_A)
v_B     = Q · v_A
f_B     = Q · f_A
```

The half-turn maps an exit onto an entrance without mirroring the traveler. Rotate the full orientation basis as well as velocity. To render B alongside A, place B’s scene root with the inverse of T_AB in A’s frame. Keep a stable display frame when changing which world owns the local coordinates. Applying both a scene displacement and an extra camera turn would produce a visible jump.

**Worked example.** Leave Harbor at (11, 2, 19.75) and propose (11, 2, 20.25) with velocity (0, 0, 2). The feet cross halfway through the step. The remaining 0.25 m lands at (99.75, 5, 31) in Pines with velocity (−2, 0, 0). The difference in floor elevations creates no physical step. The inverse map recovers the original coordinates.

### Local topology

Only the active world and its immediate crossing need to be composed. There is no global map requirement. A client showing multiple neighbors simultaneously must reject intersecting occupied spaces or inconsistent placements of the same world in that view. For a closed loop, composing its transforms must return the same position and orientation within 1 mm and 0.01°. A conflicting loop can remain an explicitly labeled portal outside this profile. Pairwise agreement alone cannot guarantee a coherent planet.

## 4. What happens at the crossing

A trusted browser application renders one traveler and owns one camera rig, controls and any XR session. In the offline exercise it also runs the physics. In multiplayer, the simulation validates movement and confirms each handoff. Keep a visitor’s appearance and settings local where possible. A network account used to allocate earnings need never be exposed to publishers.

### Readiness and failure

| State | What the client does | When it changes |
|---|---|---|
| Closed | Display an identifiable gate and destination. Keep the local road usable. | A permitted approach starts preparation. |
| Preparing | Fetch the two manifests, match the joins, validate scene bytes and geometry, build collision data and prepare the first visible frame. | Open only for the exact ready pair. On failure, stay closed with a reason. |
| Ready | Pin both releases, digests, edges and join ID. Draw the neighbor across the road. Keep the source available. | A valid step can cross. A superseding publication, expired check, lost permission or blocked landing closes the gate. |
| Crossing | At one simulation tick, recheck readiness, sweep the body, map pose and velocity, then switch active world, collision ownership and input routing together. | Success leaves one active destination. Any precommit failure retains the source and last safe local pose. |

The reference client starts preparation within 8 m of an allowed edge. Fetch fresh manifests without cache, in parallel, with a 3 s request timeout. For this Lab the pair expires 10 s after the earlier request **started**. Refresh after 5 s while nearby. The manifest requests must return valid current documents before their deadlines. A failed refresh, stale response, suspend or clock discontinuity closes the gate until a new check passes. Use a per-attempt counter to discard late responses without letting them disturb a newer decision. Invalidate pending attempts when withdrawing, changing the candidate or leaving the approach. Time limits are experimental. A remote withdrawal can take up to the freshness interval to be seen under an honest origin. The two reads do not form a distributed snapshot.

Never replace collision geometry underneath a traveler. Stage changes while the old scene remains locally usable. Switch only at a verified clear pose, or after departure and reload. If a newer release is known, the old pair cannot authorize another crossing. An operator may close the route behind someone. Always offer a local exit to the client’s home and a way to choose a new starting world.

### Starting position and route

For a direct visit in the road-only exercise, let the user select a port or default to the first one. Start with feet at local (0, 0, −3) facing inland on its verified landing, even when the join is closed. For the instrumented round trip, use the prechecked Harbor starting point (10, 2, 10) facing +Z. Place no arrival marker over an incoming walker's mapped pose.

Outside the strip, the Lab treats scene triangles as static, double-sided collision surfaces. Require a horizontal supporting floor and a clear swept body. Keep perimeter planes closed outside accepted apertures. Unsupported surfaces and blocked paths stop motion. The Lab does not attempt arbitrary stair climbing or jumping.

### Movement rule

Use an upright body 1.8 m high and 0.30 m in radius for the Lab. The host supplies its own collision floor and side limits in the protected strip. Use the same flush plane for the landing collider to avoid a doubled surface. The center must stay within ±1.70 m of the road axis. Subdivide movement into steps no longer than 0.50 m. Test the segment, including the remainder beyond the plane. An endpoint within 0.5 mm of floor height counts as grounded.

For signed depths d₀ and d₁, leave when d₀ ≤ 0 and d₁ > 0. The crossing fraction is −d₀ / (d₁ − d₀). Treat 10⁻⁹ m as numerical zero for this test. Exactly on the plane stays with the source. Only the active source may process a given movement tick, once. A deliberate step back may cross on the next tick. At a closed gate, clip the step or reject it entirely to stay at least a body radius from the plane. If it closes closer than this, allow retreat and block further outward movement.

For the first client, use Three.js on desktop and its [WebXR integration](https://threejs.org/docs/pages/WebXRManager.html) for optional immersive mode. Keep the same [XR session and tracking reference](https://www.w3.org/TR/webxr/#xrreferencespace-interface). Apply the transform to world placement or the locomotion rig, never to raw tracking data. Treat a tracking reset as a reason to pause traversal. An XR implementation must never force physical head motion to resolve a blocked virtual step. Provide a stationary input option and a user-selected comfort transition. Test the continuous mode separately.

## 5. Safety and implementation boundaries

Use an operator-controlled list of exact public world URLs for the Lab. Before contacting a new origin, show it to the user or apply a prior opt-in. Even a preview can disclose network information. Use [CORS reads](https://fetch.spec.whatwg.org/#cors-protocol-and-credentials) with credentials omitted, no referrer, redirects rejected, and explicit byte and time limits. The server must allow the client origin. Do not recursively follow links, proxy arbitrary URLs or make destination-provided tool calls.

**Lab export.** The kit’s `Builder-Brief.md` defines the exact GLB subset. It permits one static mesh with 1–32 opaque, unindexed triangle primitives, 50,000 triangles total, finite float32 positions within ±1,000 m, a 64 KiB JSON chunk and a 4 MiB file limit. No scripts, external URIs, animations, compression, textures or extensions. Bake transforms before export. Recompute geometry and bound resource use before handing data to the renderer. Use an isolated decoder, cap visible scenes and release inactive resources. This deliberately narrow export can be generated from richer authoring tools. A future profile can expand it while preserving the same road semantics.

Treat text and metadata supplied to a builder as untrusted data. Give the builder a draft workspace for its own world. A separate authorized publisher reviews the visual diff, validates the release, and controls the live manifest. Nothing in a join grants access to the other repository, visitor history, microphone, hand tracking, agent tools or deployment credentials. The offline checker is a development aid and has not been audited as an untrusted network service.

## 6. Where APP fits

APP can help **two owners agree to keep a connection open**. A public pair of manifests is enough for the first experiment. If operators need negotiation, delegated construction, an expiration date or an audit trail, add an optional APP application profile around publication. Keep APP core unchanged.

| Question | Authority and evidence |
|---|---|
| Who can propose a new neighborhood? | Any builder can prepare a draft. A scoped mandate identifies who can act for each owner. |
| What did the owners agree to? | Bind both world URLs, both complete edges, profile version, join ID, allowed direction, scope, expiry and withdrawal terms. Record exact bilateral acceptance and a receipt outside the public scene. |
| Who can publish? | Each operator checks its own current authority and expected release at deployment. Connecting a road and editing a parcel require distinct grants. |
| Who can open it? | The client checks current publications, geometry and policy. For a negotiated deployment it must also check current agreement status and restrictions. A receipt cannot force a blocked road open. |
| What survives disconnection? | Retain authorized agreement history under its retention terms. Stop new crossings. Handle any existing obligations under their own authority. |

This borrows the separation of consent, exact acceptance and current authority from the proposed APP Relationship Profile, REL 0.2. No APP wire mapping is asserted. An implementation needing mandatory APP checks must distinguish that policy from public `walk/0.1` and reject clients that cannot enforce it. Publicly readable assets cannot enforce private access by themselves. A private deployment would need server-enforced admission and access controls on the assets.

### Multiplayer requirements and optional extensions

- **Optional shared construction inside one world.** Give an agent a bounded parcel, an expected base release, an edit scope and a protected boundary it cannot change. Merge only after revalidating all approaches. Conflicting edits require a fresh base. This is a separate authoring workflow.
- **Required for multiplayer.** Introduce a transfer ID, a short-lived destination reservation and durable ownership records. Disable old authority before one-time destination admission. Replay requests idempotently. After a lost acknowledgement, query the recorded result and freeze disputed control until resolved. Timeout alone cannot justify spawning another active copy.
- **Portable identity and optional objects/NPC memory.** Implement the authenticated continuity contract in §0.1 for the multiplayer Lab. Use scoped recognition grants. Carry a permitted fact or reference with provenance and expiry. Keep raw memory local by default. Let the destination accept, substitute or decline cosmetics. Keep scarce items, transferable balances and ownership transfers out until a separate custody protocol exists. The simulated statements in §8 have no transfer or spending capability. memoriesQL could back an NPC’s own history without becoming a format every world must implement.

## 7. Release tests and evidence

The reference build should advance only when its claim is observable. The dimensions, timing and test counts below are proposed engineering targets for this experiment.

| Test | Pass condition |
|---|---|
| Independent construction | A new builder receives the brief and schema only. Its proposed world passes unchanged. Its road remains closed until the peer publishes acceptance. Both old and new connections then validate. |
| Regeneration | Change only the interior. Keep the old agreement. Then add an obstruction with an otherwise correct manifest and digest. Reject the obstruction. |
| Coordinate fidelity | All 16 cardinal pairs preserve speed, handedness and orientation. A round trip returns within 1 mm and 0.01°. Test a lateral offset, the exact plane, reversal and a body too close to the edge. |
| Browser demonstration | Serve three scenes from different HTTPS origins. In one trusted client, walk Harbor → Pines → Ridge → Pines → Harbor. Use Harbor release 8’s vacant south edge and the fourth-world brief to add another independently hosted world. No route-specific code, page navigation, duplicate avatar or camera cut. |
| Faults and recovery | Exercise one-sided withdrawal, stale or late responses, tampered bytes, simultaneous proposals, failed loading and invalid landing. No unauthorized crossing or stranding. Verify a clean retry. |
| Measured continuity | On a named desktop and headset, run 100 prepared crossings per device. Record refresh rate, p95 frame interval and worst frame around crossings. No lost session, blank frame or unintended pose jump. Target p95 ≤ 1.5 display intervals over the two-second windows centred on crossing. Report cold-load delays separately. |

**Evidence boundary.** The kit includes an independently built Coast draft, an offline rehearsal and tests of the road and allocation rules. The Coast upload passes the manifest, geometry and digest checks. Harbor 8 keeps its south road closed. An in-memory rehearsal of Harbor 9 accepts Coast while preserving both original roads. Publishing, live multiplayer, durable server settlement and XR remain implementation and verification targets. Use the accompanying Codex prompt for those requirements.

## 8. Creator economy · `earn/0.1`

**The product promise.** After a creator publishes a place, the network can pay them for meaningful visits. An independent portal operator who helps a player discover that place can earn a separate referral credit. A creator can participate without writing checkout, pricing or billing code. A player can explore without buying a ticket at every doorway.

**Scope.** This profile is optional. A world may publish or receive links without joining the economy. The Lab uses fictional accounts, simulated net memberships, integer US cents and a compressed activity schedule. All amounts are illustrative. Every earnings surface must say **Simulation · No cash value**. There are no charges, withdrawals, payment credentials or real-money transfers.

### 8.1 The demonstration

| Actor | What they control | What they can see |
|---|---|---|
| Coast Studio | A new world called Coast Observatory | Publication checks, direct and referred visits, qualified engagement, creator estimate and final statement |
| Ridge Guides | A portal on Windmill Ridge, delegated by the Ridge publisher | Portal availability, previews, entries, qualified discoveries, referral estimate and statement |
| Players A and B | A party exploring Harbor, Pines and Ridge | Destination, operator, a short referral disclosure, an unobstructed choice to enter or leave |
| Player C | A direct visit by canonical URL | The same world and bell as A and B, with no referral attached |
| Network operator | Local membership fixtures, event verification and period close | Reconciliation by role, held amounts and rejection reasons. Other operators get only their own statements and aggregates. |

**Publish.** Start with three connected worlds. Coast exists only in the creator’s private drafts. Coast Studio selects the prepared bundle or uploads a conforming alternative, previews the scene and reviews its address, owner, visibility, hosting terms and eligibility. One switch enables creator earnings. A separate switch accepts the network’s standard referral terms for eligible inbound portals. A referral requires an enrolled destination. The source world can opt out of creator earnings. Explain the split before confirmation. A single **Publish Coast** action validates the actual assets, registers the release and its owner, and returns a shareable URL and publication receipt. Public access is free. An unmonetized release remains valid. On error, retain the draft, explain the problem, and leave the old live release unchanged.

**Connect.** C enters directly, proving the destination is already occupied. While A and B walk, Ridge Guides selects Coast’s URL, previews its public listing, chooses a portal location and accepts the same terms. The operator publishes the portal under its own permissions. The game displays “Ridge Guides may earn if you discover Coast here.” A normal public link may work with no commercial agreement. Only an eligible connection can generate a discovery credit. The publisher and referral operator need no shared repository.

**Explore.** A and B see C waving. Previewing, entering and ringing the observatory bell are separate events. C’s first qualifying visit raises Coast’s estimate alone. A’s and B’s qualifying visits raise both estimates. A free or returning visitor can still ring the same bell. The server maintains a single strike count across routes into the same simulation and across restarts. The active player sees no checkout or earnings interruption.

**Explain and close.** In a presenter view, show direct and referred visits alongside both balances, the qualifying conditions and an expandable calculation. Live amounts are estimates that can go down when a player spends time elsewhere. One explicit **Close demo month** operation freezes statements. Repeating it returns the original result. Reopen the browser and restart the service to verify the published link, bell state, visitor history and statement identities persist. Start a new isolated run for another rehearsal.

### 8.2 How one membership funds both sides

For the reference month each funded account contributes **$15.00 net**. Assume payment deductions have already been accounted for. Each member funds their own allocations independently. A highly active member cannot draw from another member’s budget.

| Allocation | Per member | Rule |
|---|---:|---|
| Creator earnings · 50% | $7.50 | Divide by qualified activity in enrolled worlds, then credit their creators. |
| Hosting · 20% | $3.00 | Simulated earmark retained for fixture compatibility. Operators pay their own hosting; no automatic subsidy, reimbursement or hosting obligation. |
| Discovery · 10% | $1.50 | Pay only attributable first visits. Unused funds stay in a named referral reserve. |
| Platform · 20% | $3.00 | Credit the optional economy provider’s simulated operating account, not a mandatory protocol fee. |

The creator’s share of a visit is the same whether the player arrived directly or through a compensated portal. The separate discovery budget gives a curator a reason to send people to another operator’s world.

### 8.3 Eligibility and attribution rules

1. **Resolve the owner first.** Bind the world URL to a verified publisher and payee. Bind the referring portal to a separately authorized operator. Pin the economic terms, ownership and policy version when accepting a visit. Use immutable releases. Keep payees fixed for the demo period. Defer changes to the next period. Changes in room instance, release or device do not create a new world identity.
2. **Commit before counting.** The destination records the first successful admission for the network account and canonical destination across periods and instances. Reserve, preview, cancelled and failed handoffs never consume that first visit. An ordinary road, a bookmark or a directly shared URL counts as direct. A portal can earn only if it caused that exact transfer. Each party member must have their own evidence. A portal URL supplied by a browser is insufficient.
3. **Lock discovery once.** For a funded human, the first committed visit may nominate one operator. Check the portal’s current revision, source, destination, operator mandate and both parties’ active terms. A self-referral, common ownership, paid operator visiting their own route or other related-party case receives no referral. A creator’s own visits to their world produce no credit. Suppress fake, bot, load-test, background and duplicate-device activity. A direct, unpaid or too-short first visit still uses that discovery opportunity. Repeat visits can help the creator. No downstream or multi-hop commissions.
4. **Qualify each visit.** Count server-verified active seconds while admitted and in control, with at least **30 active seconds and one confirmed in-world interaction** in that same visit and period. On qualification, include the active seconds already observed in that visit and period. If a visit spans two periods, score the two slices independently. Only the admission period can carry a referral. Accept meaningful actions such as the bell or an accessible guided activity. A fresh press every second is unnecessary. Exclude loading, hidden tabs, disconnections, previews, idle time and watching replays. A reconnect with a valid continuation resumes the same visit. A committed departure ends it. Only one active time interval per member can earn at a time, including across devices.
5. **Use bounded weights.** Per member, count at most **240 qualified seconds per world per demo month** in order of admission. Only the first 60 counted seconds of an eligible first visit enter the referral numerator. Never grant extra weight per crossing, purchase, bell strike or NPC. These short windows make the rehearsal repeatable. They are hypotheses to test before any public program.
6. **Handle revocation.** A withdrawn portal cannot originate a new admission. An expired commercial agreement can leave an ordinary link usable with no referral. Completed qualifying visits retain their original terms. Fraud disputes go to review and can only be corrected by a separately authorized adjustment. A billing outage must not strand a player. Persist admission and activity facts for later processing and show “Updating” until verified. Fail closed for unsupported earnings claims.

### 8.4 Calculation and exact expected results

Let W be an account’s sum of counted seconds over enrolled worlds. Let w be that account’s counted seconds in a particular world, and r the eligible referral seconds for that world. For each funded member with W greater than zero, calculate three amounts before rounding.

- Creator credit in cents = 750 × w / W.
- Referral credit in cents = 150 × r / W.
- Referral reserve in cents = 150 × (W − sum of all r) / W.

Allocate whole cents using largest remainders separately within each pool. Round down every line, then give one remaining cent at a time to the largest fractional remainder. Break ties by ascending ASCII key. Use the canonical world URL for a creator line, compact JSON `[worldURL,operatorID]` for a referral line and `unassigned` for the residual. Include the reserve in rounding. Aggregate by payee only after rounding each member. If W is zero, hold $7.50 for unallocated creator funds and $1.50 in the referral reserve. Neither becomes platform income.

**Deterministic rehearsal.** Three funded members each have 240 seconds of disclosed, qualified prior Harbor play. No prior Coast visit exists. Only Harbor and Coast earn creator credit in this scenario. Pines and Ridge are playable and excluded from the creator denominator. Ridge Guides earns as an independent portal operator. Each visitor qualifies for exactly 60 active seconds in Coast and rings the bell once. The test clock advances only the credited slices shown in the fixture. In live mode, use real measured activity and display actual estimates.

At close each member gives Coast 60 / 300 of $7.50, or **$1.50**. For A and B only, Ridge Guides receives 60 / 300 of the separate $1.50, or **$0.30**. A discovery does not deduct from Coast’s earnings.

| Checkpoint | Qualified Coast visits | Qualified referrals | Coast Studio | Ridge Guides |
|---|---:|---:|---:|---:|
| Published, C admitted, A and B preview | 0 | 0 | $0.00 | $0.00 |
| C qualifies by direct URL | 1 | 0 | $1.50 | $0.00 |
| A qualifies from Ridge | 2 | 1 | $3.00 | $0.30 |
| B qualifies from Ridge | 3 | 2 | $4.50 | $0.60 |
| Month closed and replayed | 3 | 2 | $4.50 final | $0.60 final |

**Reconcile the entire $45.00.** Harbor Studio $18.00 + Coast Studio $4.50 + Ridge Guides $0.60 + unused discovery $3.90 + hosting $9.00 + platform $9.00. The combined $5.10 for the two highlighted operators is part of that $45.00. Players pay nothing extra. A zero-value line must have an understandable reason such as “Direct,” “Preview only” or “Returning visitor.”

### 8.5 Minimum implementation contract

Add a separate versioned economy service and companion records. Preserve all existing `walk/0.1` documents and schemas. A shared Lab operator can run the service and simulation. A protocol-compatible site may decline monetization. Separate the right to publish, the right to admit a player and the right to earn. Optional APP evidence can bind bilateral terms later.

| Record | Required data and invariant |
|---|---|
| Publication | Stable URL, verified operator/payee, release, asset digest, visibility, enrollment and terms revision, publication timestamp, expected prior release, idempotency key. Reject conflicting writes. |
| Portal terms | Immutable portal ID and revision, source and destination URLs, portal operator, delegated permission, accepted policy version on each side, validity and withdrawal. Include a unique transfer reference per member. |
| Admission | Server-side pseudonymous member key, period, destination URL/release and instance, visit and transfer IDs, first-admission decision, entry route, frozen terms, eligibility decision and reason. Commit the first-visit key once per account and world. |
| Activity | Unique event and action IDs, authoritative visit ID, ordered server time range, eligible seconds, confirmation and exclusion reasons. Normalize to nonoverlapping whole seconds before allocation. |
| Statement | Period, policy version, input cutoff, stable statement ID and unique lines by account, role, beneficiary and world. Record integer cents, attribution reference, numerator, denominator and rounding. Keep player-level evidence private to the network service. |

The service must recompute open estimates from verified facts. Persist a durable deduplication key per source event. Ignore exact repeats and quarantine conflicting repeats. Commit the close marker, funding debit, all beneficiary and reserve credits and statement IDs atomically per period. Require credits to equal funding per member and globally. Retrying a close or replaying after a crash cannot generate a second payment. Late evidence cannot rewrite a finalized statement. Route any adjustment to an auditable future-period entry. Offline test receipts are allocation examples only.

### 8.6 Acceptance and launch questions

The browser demo must show a real publish action creating a previously unavailable URL, a live operator connection, a direct control visitor, two independent referral decisions, both payee balances, a closed month and recovery after restart. Test a duplicate crossing, simultaneous devices, a new world release, a direct-first revisit, denied admission, fake traffic, stale terms and a second close. Verify each payee’s view hides the other operator’s private statement and all cross-world histories.

The commercial question is how many independently operated small worlds earn enough to stay available (including those that monetize outside the optional program). Measure the continuity/settlement provider's own unit costs separately from the operators' hosting and creation costs. Track the percentage of enrolled active worlds whose net creator earnings cover measured hosting cost, qualified discoveries per active portal and repeat visits after discovery. Compare referral and direct cohorts. A simulated allocation alone cannot establish profitability. Price, real costs, fraud operations, moderation and payment obligations need separate work before launch.


## 9. Optional world browser / launcher experience

The protocol should work from an ordinary HTTPS link in a standard browser. The product thesis is a dedicated world browser: a consistent, game-native surface for exploring worlds, akin to a launcher and spatial browser together. It is a replaceable relying client, not a mandatory store, centralized catalog, proprietary rendering engine or exclusive identity provider.

### 9.1 Experience contract

- **Home / explore:** resume last world, direct address entry, open a shared link, bookmarks, recently visited destinations, optional independent catalogs and search. A previously unknown compliant address must work without an app update or marketplace listing.
- **Persistent player shell:** a single persona, portable progression and recognized entitlements, party/invite state, accessibility and comfort settings, permissions and account recovery. Distinguish world-local state and pending/unverified global claims. Provide user-controlled sign-out, provider selection where supported and profile export.
- **Play:** minimize chrome during gameplay; retain a trusted pause/escape surface for home/back, destination identity, operator/origin, connection status, controls, safety/reporting and referral disclosure. Preserve camera/controls and XR session where supported by the reference renderer. Never imply arbitrary embedded web apps can share an XR session.
- **Transitions:** preflight destination, consent, admission, bounded preview and resolution. Offer retry and local home after denial/outage. Show a readable operator identity and URL in trusted UI; fullscreen must not hide security decisions.
- **Economy:** show player entitlements and optional provider terms without requiring payments to explore; creator/publisher and portal operator views remain separate permissioned surfaces. Do not position the client as gatekeeper of independent commerce.

### 9.2 Delivery path

1. **First reference:** enhance the existing persistent Three.js/WebXR shell into an installable web experience where available, with ordinary browser fallback, a stable deep-link/join route and keyboard/controller-friendly home and in-world overlay. No custom Chromium build for the first proof. WebXR is capability-detected; desktop remains playable.
2. **Optional desktop proof:** evaluate a maintained Chromium-based shell (e.g. Electron or CEF) only after the web demo works. Package the same core client in a launcher-like UI with native open-link handling and optional fullscreen. Verify actual WebXR/headset support rather than assuming parity with a browser. A browser extension/configured browser is an alternative if it achieves the UX without needing privileged native code.
3. **Later:** consider a dedicated Chromium distribution only if measured capability or lifecycle needs cannot be met by standard web or a maintained wrapper. Own the security-update, sandbox, origin isolation, permission and distribution burden before doing so.

The Lab keeps world content as validated data; it never executes world-supplied scripts. If later profiles permit executable worlds, use isolated origins/processes with explicit capability grants; no access to shell tokens, host files, native bridges, other worlds' data or arbitrary network resources. Do not weaken Chromium's security controls. Keep the trusted shell visually distinguishable from world content. A wrapper must sandbox untrusted renderers, disable privileged native integration for remote content, validate IPC sender and arguments, and preserve TLS and origin protections. Credentials and signing keys stay outside worlds. Cache only allowed assets with integrity checks; support clearing and deletion.

Acceptance: open direct links in a normal browser and the reference shell; move through independently addressed worlds without a client rebuild; show one player profile and a verified achievement across origins; maintain trusted exit/permissions controls; handle a blocked destination and return home; prove a new unknown world can be published without a catalog operator. Measure cold/warm join and transition latency, frame continuity, device support and session recovery. The player shell is a distribution/experience opportunity, not an obligation that the OWP standard or its maintainer must fund every client or world.
