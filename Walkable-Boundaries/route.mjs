// Offline movement regression. Both pairs are prechecked and the road is assumed clear.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gateStep } from './gate.mjs';
import { mapPose } from './pose.mjs';

const load = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const harbor = load('./harbor/world.json');
const pines = load('./variants/extended.json');
const ridge = load('./ridge/world.json');
const route = [harbor, pines, ridge, pines, harbor];
const planes = [], swaps = [];
let pose = { feet: [10, 2, 10], velocity: [0, 0, 2], forward: [0, 0, 1] };

// At 2 m/s, a 125 ms tick advances the walker by exactly 0.25 m.
for (let tick = 1; tick <= 320; tick++) {
  const proposed = { ...pose, feet: pose.feet.map((x, i) => x + pose.velocity[i] / 8) };
  const world = route[swaps.length], next = route[swaps.length + 1];
  const a = next && world.ports.find(p => p.join?.world === next.world).edge;
  if (a && Math.hypot(...pose.feet.map((x, i) => x - a.origin_mm[i] / 1000)) <= 1) {
    const b = next.ports.find(p => p.join?.world === world.world).edge;
    const step = gateStep(a, b, pose, proposed, true);
    if (step.result === 'CROSS') {
      assert.equal(step.fraction, 0);
      assert.deepEqual(mapPose(b, a, step.pose), proposed);
      swaps.push(tick);
    } else {
      assert.equal(step.result, 'STAY');
      if (proposed.feet.every((x, i) => x * 1000 === a.origin_mm[i])) planes.push(tick);
    }
    pose = step.pose;
  } else {
    pose = proposed;
  }
  if (tick === 160) {
    assert.equal(route[swaps.length], ridge);
    assert.deepEqual(pose, { feet: [-12, 8, 8], velocity: [0, 0, -2], forward: [0, 0, -1] });
    // Turn around in place.
    pose = { feet: pose.feet, velocity: [0, 0, 2], forward: [0, 0, 1] };
  }
}
assert.deepEqual(planes, [40, 120, 200, 280]);
assert.deepEqual(swaps, [41, 121, 201, 281]);
assert.equal(route[swaps.length], harbor);
assert.deepEqual(pose, { feet: [10, 2, 10], velocity: [0, 0, -2], forward: [0, 0, -1] });
console.log('PASS  Harbor → Pines → Windmill Ridge → Pines → Harbor, 80 m, 320 steps, 4 swaps');
