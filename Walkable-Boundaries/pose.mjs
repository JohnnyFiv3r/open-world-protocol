// Prevalidated endpoints use integer millimetres. Poses use metres and m/s.
// Right-handed, +Y up. Each endpoint's local +Z points out of its world.
const normalXZ = { '+z': [0, 1], '+x': [1, 0], '-z': [0, -1], '-x': [-1, 0] };

export function mapPose(a, b, { feet, velocity, forward }) {
  const [ax, az] = normalXZ[a.outward];
  const [bx, bz] = normalXZ[b.outward];

  function rotate([x, y, z]) {
    // Project onto A's right (up cross normal) and outward axes.
    const right = az * x - ax * z;
    const out = ax * x + az * z;
    // Turn 180 degrees about up, then express in B's axes.
    return [-bz * right - bx * out, y, bx * right - bz * out].map(v => v === 0 ? 0 : v);
  }

  const offset = feet.map((v, i) => v - a.origin_mm[i] / 1000);
  return {
    feet: rotate(offset).map((v, i) => v + b.origin_mm[i] / 1000),
    velocity: rotate(velocity),
    forward: rotate(forward),
  };
}

async function test() {
  const { default: assert } = await import('node:assert/strict');
  function check(actual, expected, label) {
    for (const key of ['feet', 'velocity', 'forward']) {
      assert.equal(actual[key].length, 3);
      expected[key].forEach((v, i) => {
        assert.ok(Math.abs(actual[key][i] - v) < 1e-10,
          `${label} ${key}[${i}] expected ${v}, got ${actual[key][i]}`);
      });
    }
  }

  const a = { origin_mm: [10000, 2000, 20000], outward: '+z' };
  const b = { origin_mm: [100000, 5000, 30000], outward: '+x' };
  const pose = { feet: [11, 2, 20.25], velocity: [0, 0, 2], forward: [0, 0, 1] };
  const mapped = mapPose(a, b, pose);
  check(mapped, { feet: [99.75, 5, 31], velocity: [-2, 0, 0], forward: [-1, 0, 0] }, 'golden');
  check(mapPose(b, a, mapped), pose, 'golden return');

  // Explicit quarter-turns give an independent oracle for all 16 pairs.
  const axes = ['+z', '+x', '-z', '-x'];
  const turn = [
    ([x, y, z]) => [x, y, z],
    ([x, y, z]) => [z, y, -x],
    ([x, y, z]) => [-x, y, -z],
    ([x, y, z]) => [-z, y, x],
  ];
  const sample = { feet: [1.25, 2.5, -0.75], velocity: [-1, 2, 3], forward: [0, 0.6, 0.8] };
  for (const [i, from] of axes.entries()) {
    for (const [j, to] of axes.entries()) {
      const src = { origin_mm: [500, 1250, -1000], outward: from };
      const dst = { origin_mm: [-125, 375, 2000], outward: to };
      const label = `${from} to ${to}`;
      const expectedTurn = turn[(j - i + 6) % 4];
      const result = mapPose(src, dst, sample);
      check(result, {
        feet: expectedTurn([0.75, 1.25, 0.25]).map((v, k) => v + [-0.125, 0.375, 2][k]),
        velocity: expectedTurn(sample.velocity),
        forward: expectedTurn(sample.forward),
      }, label);
      check(mapPose(dst, src, result), sample, label + ' return');
    }
  }
  console.log('PASS  golden pose, 16 orientation pairs and all 17 round trips');
}

if (typeof process !== 'undefined' && process.argv?.[1]) {
  const { pathToFileURL } = await import('node:url');
  if (import.meta.url === pathToFileURL(process.argv[1]).href) await test();
}
