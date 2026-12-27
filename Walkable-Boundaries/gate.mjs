// Pure local movement check in the last metre before a port.
// The host supplies a verified pair, the current readiness decision and a unique tick.
// It owns all other movement, collision queries, current-world state and rendering.
import { mapPose } from './pose.mjs';

const normalXZ = { '+z': [0, 1], '+x': [1, 0], '-z': [0, -1], '-x': [-1, 0] };
const EPS = 1e-9;
function relative(edge, feet) {
  const [nx, nz] = normalXZ[edge.outward];
  const [x,y,z] = feet.map((v,i) => v - edge.origin_mm[i] / 1000);
  return { lateral: nz*x - nx*z, height: y, depth: nx*x + nz*z };
}

export function gateStep(a, b, start, proposed, ready) {
  const vectors = [start.feet, proposed.feet, proposed.velocity, proposed.forward];
  if (!vectors.every(v => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite))) {
    throw new TypeError('Invalid movement vector');
  }
  const p = relative(a, start.feet), q = relative(a, proposed.feet);
  const hold = why => ({result: why, pose: {...start, velocity: [0,0,0]}});
  if (p.depth < -1 - EPS || p.depth > EPS ||
      Math.hypot(...start.feet.map((v,i) => v - proposed.feet[i])) > 0.5 + EPS) {
    return hold('SUBDIVIDE');
  }
  // Both endpoints inside a convex, body-eroded strip implies the full sweep fits.
  if ([p,q].some(v => Math.abs(v.lateral) > 1.7 + EPS || Math.abs(v.height) > 0.0005)) {
    return hold('CLEARANCE');
  }
  if (ready !== true && q.depth > -0.3 + EPS && q.depth > p.depth) return hold('CLOSED');
  if (q.depth <= EPS) return {result: 'STAY', pose: proposed};
  return {result: 'CROSS', fraction: Math.max(0,-p.depth / (q.depth - p.depth)),
          pose: mapPose(a, b, proposed)};
}

async function test() {
  const { default: assert } = await import('node:assert/strict');
  const a = {origin_mm:[10000,2000,20000], outward:'+z'};
  const b = {origin_mm:[100000,5000,30000], outward:'+x'};
  const pose = (x,z) => ({feet:[x,2,z], velocity:[0,0,2], forward:[0,0,1]});
  const s = pose(11,19.75), t = pose(11,20.25);
  const ok = gateStep(a,b,s,t,true);
  assert.equal(ok.result, 'CROSS');
  assert.equal(ok.fraction, 0.5);
  assert.deepEqual(ok.pose.feet, [99.75,5,31]);
  const reverse = gateStep(b,a,ok.pose,{feet:[100.25,5,31], velocity:[2,0,0], forward:[1,0,0]},true);
  assert.equal(reverse.result, 'CROSS');
  assert.deepEqual(reverse.pose.feet, s.feet);
  assert.deepEqual(reverse.pose.velocity, [0,0,-2]);
  assert.equal(gateStep(a,b,s,t,false).result, 'CLOSED');
  assert.equal(gateStep(a,b,s,pose(11,19.55),false).result, 'STAY');
  assert.equal(gateStep(a,b,s,pose(11,20),true).result, 'STAY');
  assert.equal(gateStep(a,b,pose(11,20),t,true).result, 'CROSS');
  assert.equal(gateStep(a,b,pose(11.8,19.8),pose(11.8,20.2),true).result, 'CLEARANCE');
  assert.equal(gateStep(a,b,pose(11.7,19.8),pose(11.7,20.2),true).result, 'CROSS');
  assert.equal(gateStep(a,b,s,pose(11,20.26),true).result, 'SUBDIVIDE');
  assert.equal(gateStep(a,b,s,pose(11,20.05),undefined).result, 'CLOSED');
  assert.throws(() => gateStep(a,b,s,pose(11,NaN),true), TypeError);
  console.log('PASS  movement, reversal, closed gate, clearance, exact plane and step limits');
}
if (typeof process !== 'undefined' && process.argv?.[1]) {
  const { pathToFileURL } = await import('node:url');
  if (import.meta.url === pathToFileURL(process.argv[1]).href) await test();
}
