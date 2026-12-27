# Independent builder exercise

## Connect a fourth world

Create a place someone can walk into from the **south road in Harbor**. You receive one published edge, the manifest schema and the export rules below. You have no write access to Harbor. Hand back a scene, a proposed manifest containing your half of the join, and the reciprocal join for the Harbor operator to review. Do not deploy anything. Use the reserved example URL `https://coast.example/world.json`, a local scene called `coast.glb`, and a new join ID `harbor-coast-1`. Choose your own port origin and outward axis. Include a distinctive landmark and a walkable road from the landing into your world.

```json
{
  "profile": "walk/0.1",
  "world": "https://harbor.example/world.json",
  "edge": {"id":"south","revision":1,"origin_mm":[10000,2000,0],"outward":"-z"}
}
```

A port holds your own `edge` and a `join` with three fields. Put the new ID in `join.id`, the peer URL in `join.world` and an exact copy of the peer's edge in `join.edge`. For the reciprocal join, keep the join ID and substitute your URL and edge. The example URL is an identifier and is never fetched during this exercise. Compute lowercase hex SHA-256 over the full GLB bytes. Use positive integer revision and release counters starting at 1. See `world.schema.json` for the complete manifest shape.

## Build the road

All GLB positions are world coordinates in right-handed metres, +Y up. Edge coordinates are integer millimetres. Let O be your edge floor midpoint in metres, n its outward unit vector and u=(0,1,0). Convert a port-local vertex (x,y,z) to O + x(u × n) + yu + zn. All vertices must be at z ≤ 0 in that local frame.

- Leave a clear 4 m wide opening, centred at x=0. Terrain alongside the opening can reach the world edge. Keep the first 2 m of road inside your world empty for the host to fill.
- Supply exactly two upward-wound triangles forming a level rectangular landing. Its four corners have x=±2, y=0, z=−4 or −2, with either common diagonal.
- No other triangle's axis-aligned bounding box may enter −2 < x < 2, −0.05 ≤ y < 3, −4 < z ≤ 0. Split the ground at the pad edges. Continue the road from z=−4 further into the scene. These are local coordinates. Leave generous clearance around the pad.

## Export the Lab GLB

Use a glTF 2.0 binary container, little endian, a JSON chunk with space padding to 4-byte alignment (≤64 KiB), and one BIN chunk. At most 4 MiB total, 50,000 triangles and 32 primitives. Keep coordinates within ±1,000 metres. The following is the exact structure for one primitive with one illustrative triangle. Repeat primitive, material, accessor and view together, using matching zero-based indices. Update lengths, bounds, counts and offsets. Include no additional fields.

```json
{
  "asset":{"version":"2.0"},
  "scene":0,
  "scenes":[{"nodes":[0]}],
  "nodes":[{"mesh":0}],
  "meshes":[{"primitives":[{"attributes":{"POSITION":0},"material":0,"mode":4}]}],
  "materials":[{"doubleSided":true,"pbrMetallicRoughness":{
    "baseColorFactor":[0.2,0.6,0.4,1],"metallicFactor":0,"roughnessFactor":1
  }}],
  "buffers":[{"byteLength":36}],
  "bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":36,"target":34962}],
  "accessors":[{"bufferView":0,"componentType":5126,"count":3,"type":"VEC3",
                "min":[0,0,0],"max":[1,0,1]}]
}
```

Use contiguous, non-indexed, tightly packed float32 XYZ positions, three vertices per triangle. Compute min and max from packed coordinates. Each opaque base colour has RGB channels in [0,1] and alpha 1. The client will generate face normals. No extra buffers, images, URI references, transforms, scripts, indices, compression or extensions.

## Evidence

Report the world URL, port, scene hash, triangle count and any limitations. The operator must check the actual scene and both halves of the join. A submitted proposal alone cannot open the road.
