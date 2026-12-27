"""Offline walk/0.1 checks. Reads local fixtures only. Never resolves a world URL."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from geometry import Fault, need, parse_json, unpack_scene, check_geometry

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "world.schema.json").read_text())
Draft202012Validator.check_schema(SCHEMA)
validator = Draft202012Validator(SCHEMA)


def validate(doc):
    need(validator.is_valid(doc), "SCHEMA")
    # Regex end anchors are not equally strict in all schema engines.
    need(all(32 <= ord(c) <= 126 for c in strings(doc)), "SCHEMA")
    ports, joins = set(), set()
    for record in doc["ports"]:
        edge, join = record["edge"], record["join"]
        need(edge["id"] not in ports, "DUPLICATE_PORT")
        ports.add(edge["id"])
        if join is not None:
            need(join["world"] != doc["world"], "SELF_JOIN")
            need(join["id"] not in joins, "DUPLICATE_JOIN")
            joins.add(join["id"])


def strings(tree):
    if isinstance(tree, str):
        yield from tree
    elif isinstance(tree, (list, dict)):
        for child in tree.values() if isinstance(tree, dict) else tree:
            yield from strings(child)


def port(doc, name):
    for record in doc["ports"]:
        if record["edge"]["id"] == name:
            return record
    raise Fault("UNKNOWN_PORT")


def match(a, a_id, b, b_id):
    """Structural consent only. Call check_world on both before using this result."""
    validate(a)
    validate(b)
    left, right = port(a, a_id), port(b, b_id)
    x, y = left["join"], right["join"]
    need(x is not None and y is not None, "CLOSED")
    need(x["id"] == y["id"], "JOIN_MISMATCH")
    need(x["world"] == b["world"] and y["world"] == a["world"], "WRONG_WORLD")
    need(x["edge"] == right["edge"] and y["edge"] == left["edge"], "EDGE_MISMATCH")
    return x["id"]


def compare_update(old, new):
    """Two-snapshot check, not a durable release or retirement log."""
    validate(old)
    validate(new)
    need(new["world"] == old["world"], "WRONG_WORLD")
    need(new["release"] >= old["release"], "STALE_RELEASE")
    need(new["release"] > old["release"] or new == old, "RELEASE_CONFLICT")
    old_edges = {x["edge"]["id"]: x["edge"] for x in old["ports"]}
    old_joins = {x["join"]["id"]: x for x in old["ports"] if x["join"]}
    for entry in new["ports"]:
        edge, join = entry["edge"], entry["join"]
        prev = old_edges.get(edge["id"])
        if prev:
            need(prev == edge or edge["revision"] > prev["revision"], "STALE_EDGE")
        if join and join["id"] in old_joins:
            need(old_joins[join["id"]] == entry, "REUSED_JOIN")


def read_bounded(path, size):
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    need(len(data) <= size, "SIZE")
    return data


def check_world(path):
    path = Path(path)
    doc = parse_json(read_bounded(path, 65536))
    validate(doc)
    asset = path.parent / doc["scene"]["path"]
    need(not asset.is_symlink(), "BAD_PATH")
    blob = read_bounded(asset, 4 * 1024 * 1024)
    need(sha256(blob).hexdigest() == doc["scene"]["sha256"], "DIGEST")
    triangles = unpack_scene(blob)
    check_geometry([item["edge"] for item in doc["ports"]], triangles)
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", metavar="ARG",
                        help="A.json [A-port B.json B-port]. No args uses Harbor and Pines.")
    args = parser.parse_args().files or [ROOT/"harbor/world.json", "quay", ROOT/"pines/world.json", "east"]
    if len(args) not in (1, 4):
        parser.error("expected one manifest or two manifest and port pairs")
    try:
        first = check_world(args[0])
        if len(args) == 1:
            print("PASS world geometry and manifest", first["world"], "release", first["release"])
        else:
            second = check_world(args[2])
            print("PASS offline pair", match(first, args[1], second, args[3]))
    except (Fault, OSError) as exc:
        print("FAIL", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
