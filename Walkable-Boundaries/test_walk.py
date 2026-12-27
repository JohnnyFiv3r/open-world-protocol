"""Regression tests. All inputs are local. No URLs are resolved."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from check import ROOT, check_world, compare_update, match
from geometry import Fault, check_geometry, local, parse_json, unpack_scene


def data(name):
    return json.loads((ROOT/name).read_text())


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = data("harbor/world.json"), data("pines/world.json")
        self.aa, self.bb = self.a["ports"][0], self.b["ports"][0]

    def bad(self, reason, fn, *args):
        with self.assertRaisesRegex(Fault, "^"+reason+"$"):
            fn(*args)

    def rejected(self, reason):
        self.bad(reason, match, self.a, "quay", self.b, "east")

    def test_reciprocal(self):
        a = check_world(ROOT/"harbor/world.json")
        b = check_world(ROOT/"pines/world.json")
        self.assertEqual(match(a,"quay",b,"east"),"harbor-pines-1")
        self.assertEqual(match(b,"east",a,"quay"),"harbor-pines-1")

    def test_rebuild(self):
        new = check_world(ROOT/"variants/rebuilt.json")
        compare_update(self.b, new)
        self.assertNotEqual(self.b["scene"]["sha256"], new["scene"]["sha256"])
        self.assertEqual(match(self.a,"quay",new,"east"), "harbor-pines-1")

    def test_geometry_overrides_matching_declarations(self):
        new = data("variants/blocked.json")
        self.assertEqual(match(self.a,"quay",new,"east"), "harbor-pines-1")
        self.bad("OBSTRUCTED",check_world,ROOT/"variants/blocked.json")

    def test_missing_landing(self):
        edge = self.aa["edge"]
        self.bad("LANDING",check_geometry,[edge],[])

    def test_overlapping_approaches(self):
        a = self.aa["edge"]
        b = deepcopy(a)
        b["origin_mm"][0] += 100
        self.bad("OVERLAP",check_geometry,[a,b],[])

    def test_independent_builder(self):
        ridge = check_world(ROOT/"ridge/world.json")
        prev = check_world(ROOT/"variants/rebuilt.json")
        ext = check_world(ROOT/"variants/extended.json")
        self.bad("CLOSED",match,prev,"west",ridge,"trailhead")
        compare_update(prev,ext)
        self.assertEqual(ext["ports"][1]["join"], data("ridge/reciprocal.json"))
        self.assertEqual(match(ext,"west",ridge,"trailhead"),"pines-ridge-1")
        self.assertEqual(match(self.a,"quay",ext,"east"),"harbor-pines-1")

    def test_fourth_world_opening(self):
        expanded = check_world(ROOT/"harbor/expanded.json")
        compare_update(self.a,expanded)
        self.assertIsNone(expanded["ports"][1]["join"])
        self.assertEqual(match(expanded,"quay",data("variants/extended.json"),"east"),
                         "harbor-pines-1")
        for path,doc in [("Builder-Brief.md",self.b),("Fourth-World-Brief.md",expanded)]:
            text = (ROOT/path).read_text()
            public = json.loads(text.split("```json")[1].split("```")[0])
            self.assertEqual(public,{"world":doc["world"],"profile":doc["profile"],
                                     "edge":doc["ports"][1]["edge"]})

    def test_demo_road_samples(self):
        # Beyond the host floor. Sample 3 tracks, every 25 cm, along authored
        # surfaces in the actual route. This is a fixture check, not a path planner.
        def covers(tri,x,z):
            signs = []
            for i,(x0,_,z0) in enumerate(tri):
                x1,_,z1 = tri[(i+1)%3]
                signs.append((x-x0)*(z1-z0) - (z-z0)*(x1-x0))
            return min(signs) >= -1e-7 and sum(signs) > 1e-7

        samples = 0
        for file, depth in [("harbor/world.json",10),("variants/extended.json",18),
                            ("ridge/world.json",10)]:
            doc = data(file)
            e = doc["ports"][0]["edge"]
            raw = (ROOT/file).parent / doc["scene"]["path"]
            floor = []
            for tri in unpack_scene(raw.read_bytes()):
                t = [local(e,p) for p in tri]
                xs,ys,zs = zip(*t)
                if min(xs) > 0.3 or max(xs) < -0.3 or max(zs) < -depth or min(zs) > -2:
                    continue
                self.assertTrue(max(ys) <= 0.0005 or min(ys) >= 1.8, file)
                if all(abs(y) <= 0.0005 for y in ys):
                    floor.append(t)
            for i in range(8,4*depth+1):
                for x in (-0.3,0,0.3):
                    self.assertTrue(any(covers(t,x,-i/4) for t in floor), (file,x,i))
                    samples += 1
        self.assertEqual(samples,393)

    def test_protrusion(self):
        self.bad("CROSSED_PLANE",check_geometry,[self.aa["edge"]],
                 [[(1,0,21),(1,0,20),(0,0,20)]])

    def test_unilateral_join_and_withdrawal(self):
        self.bb["join"] = None
        self.rejected("CLOSED")
        self.bad("CLOSED",match,self.a,"quay",self.b,"west")

    def test_different_id(self):
        self.aa["join"]["id"] += "-other"
        self.rejected("JOIN_MISMATCH")

    def test_impersonated_peer(self):
        self.b["world"] = "https://other.example/world.json"
        self.rejected("WRONG_WORLD")

    def test_rolled_edge(self):
        self.aa["edge"]["revision"] += 1
        self.rejected("EDGE_MISMATCH")

    def test_changed_geometry_same_revision(self):
        old = deepcopy(self.a)
        self.aa["edge"]["origin_mm"][0] += 1
        self.a["release"] += 1
        self.rejected("EDGE_MISMATCH")
        self.bad("STALE_EDGE",compare_update,old,self.a)

    def test_reuse_after_material_change(self):
        old = deepcopy(self.b)
        self.b["release"] += 1
        self.bb["edge"]["revision"] += 1
        self.bad("REUSED_JOIN",compare_update,old,self.b)

    def test_rollback(self):
        self.bad("STALE_RELEASE",compare_update,data("variants/rebuilt.json"),self.b)

    def test_conflicting_release(self):
        self.bad("RELEASE_CONFLICT",compare_update,data("variants/rebuilt.json"),
                 data("variants/blocked.json"))

    def test_executable_or_unrecognized_field(self):
        self.a["script"] = "ignored.js"
        self.rejected("SCHEMA")

    def test_unexpected_path(self):
        self.a["scene"]["path"] = "../bad.glb"
        self.rejected("SCHEMA")

    def test_noncanonical_urls(self):
        for url in ("http://harbor.example/world.json", "https://example.org/world.json#f",
                    "https://user@example.org/world.json","https://example.org/world.json\n"):
            self.a["world"] = url
            self.rejected("SCHEMA")

    def test_duplicate_port(self):
        self.a["ports"].append(deepcopy(self.aa))
        self.rejected("DUPLICATE_PORT")

    def test_duplicate_join(self):
        self.b["ports"][1]["join"] = deepcopy(self.bb["join"])
        self.rejected("DUPLICATE_JOIN")

    def test_strict_json(self):
        self.bad("DUPLICATE_KEY",parse_json,b'{"x":1,"x":2}')
        self.bad("NONFINITE",parse_json,b'[NaN]')
        self.bad("NONFINITE",parse_json,b'[1e400]')

    def test_bad_blob(self):
        self.bad("GLB_HEADER",unpack_scene,b'!'*40)
        raw = (ROOT/"harbor/harbor.glb").read_bytes()
        self.bad("GLB_LAYOUT",unpack_scene,raw.replace(b'"meshes"',b'"extras"',1))

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"world.json"
            path.write_text(json.dumps(self.a))
            (path.parent/"harbor.glb").write_bytes(b"changed")
            self.bad("DIGEST", check_world, path)


if __name__ == "__main__":
    unittest.main()
