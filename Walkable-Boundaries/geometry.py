"""Conservative offline validator for the walk/0.1 Lab export format."""
from __future__ import annotations

from itertools import combinations
import json
from math import isfinite
import struct


class Fault(ValueError):
    pass


def need(ok, reason):
    if not ok:
        raise Fault(reason)


def parse_json(data):
    def unique(pairs):
        out = dict(pairs)
        need(len(out) == len(pairs), "DUPLICATE_KEY")
        return out

    def number(s):
        v = float(s)
        need(isfinite(v), "NONFINITE")
        return v

    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=number, parse_float=number)
    except Fault:
        raise
    except (UnicodeError, RecursionError, ValueError) as exc:
        raise Fault("JSON") from exc


def keys(obj, *expected):
    need(type(obj) is dict and obj.keys() == set(expected), "GLB_LAYOUT")


def color(v):
    return type(v) in (float, int) and 0 <= v <= 1


def unpack_scene(data):
    """Decode the single-mesh, unindexed, position-only fixture subset."""
    need(28 <= len(data) <= 4194304, "GLB_SIZE")
    need(struct.unpack_from("<4sII", data) == (b"glTF", 2, len(data)), "GLB_HEADER")
    n, tag = struct.unpack_from("<I4s", data, 12)
    need(tag == b"JSON" and n % 4 == 0 and n <= 65536 and 28+n <= len(data), "GLB_JSON")
    doc = parse_json(data[20:20+n])
    body = data[28+n:]
    need(struct.unpack_from("<I4s", data, 20+n) == (len(body), b"BIN\x00"), "GLB_BIN")
    keys(doc, "asset", "scene", "scenes", "nodes", "meshes", "buffers",
         "bufferViews", "accessors", "materials")
    need(doc["asset"] == {"version":"2.0"} and doc["scene"] == 0 and
         doc["scenes"] == [{"nodes":[0]}] and doc["nodes"] == [{"mesh":0}]
         and doc["buffers"] == [{"byteLength":len(body)}], "GLB_LAYOUT")
    # Python treats False as 0 and True as 1. Do not accept boolean indices.
    def types(value):
        if type(value) is list:
            for v in value:
                types(v)
        if type(value) is dict:
            for k,v in value.items():
                if k != "doubleSided":
                    types(v)
        need(type(value) is not bool, "GLB_LAYOUT")
    types(doc)
    need(type(doc["meshes"]) is list and len(doc["meshes"]) == 1, "GLB_LAYOUT")
    keys(doc["meshes"][0], "primitives")
    primitives = doc["meshes"][0]["primitives"]
    views, acc, materials = doc["bufferViews"], doc["accessors"], doc["materials"]
    need(all(type(arr) is list for arr in (primitives, views, acc, materials)), "GLB_LAYOUT")
    need(1 <= len(primitives) == len(views) == len(acc) == len(materials) <= 32, "GLB_LAYOUT")
    offset, triangles = 0, []
    for i, prim in enumerate(primitives):
        need(prim == {"attributes":{"POSITION":i}, "material":i, "mode":4}, "GLB_LAYOUT")
        m = materials[i]
        keys(m, "pbrMetallicRoughness", "doubleSided")
        pbr = m["pbrMetallicRoughness"]
        keys(pbr, "baseColorFactor", "metallicFactor", "roughnessFactor")
        rgba = pbr["baseColorFactor"]
        need(m["doubleSided"] is True and pbr["metallicFactor"] == 0 and pbr["roughnessFactor"] == 1
             and type(rgba) is list and len(rgba) == 4 and all(map(color, rgba)) and rgba[3] == 1, "GLB_MATERIAL")
        a = acc[i]
        keys(a, "bufferView", "componentType", "count", "type", "min", "max")
        count = a["count"]
        need(type(count) is int and 0 < count <= 150000 and count % 3 == 0 and
             (a["bufferView"], a["componentType"], a["type"]) == (i, 5126, "VEC3"), "GLB_ACCESSOR")
        end = offset + 12*count
        need(views[i] == {"buffer":0, "byteOffset":offset, "byteLength":12*count, "target":34962}
             and end <= len(body) and end <= 150000*12, "GLB_VIEW")
        verts = list(struct.iter_unpack("<fff", body[offset:end]))
        need(all(-1000 <= v <= 1000 for point in verts for v in point), "GLB_RANGE")
        for label, fn in [("min",min), ("max",max)]:
            ext = a[label]
            need(type(ext) is list and len(ext) == 3 and all(type(v) in (int,float) and
                 abs(fn(axis)-v) <= 0.0001 for axis,v in zip(zip(*verts), ext)), "GLB_BOUNDS")
        triangles.extend(verts[j:j+3] for j in range(0, count, 3))
        offset = end
    need(offset == len(body), "GLB_LAYOUT")
    return triangles


NORMAL = {"+z":(0,1), "-z":(0,-1), "+x":(1,0), "-x":(-1,0)}
EPS = 0.0005


def local(edge, p):
    nx,nz = NORMAL[edge["outward"]]
    dx,dy,dz = (p[i] - v/1000 for i,v in enumerate(edge["origin_mm"]))
    return (dx*nz - dz*nx, dy, dx*nx + dz*nz)


def footprint(edge):
    nx,nz = NORMAL[edge["outward"]]
    x,y,z = (v/1000 for v in edge["origin_mm"])
    return [(x + nz*l + nx*d, y, z - nx*l + nz*d) for l in (-2,2) for d in (-4,0)]


def check_geometry(edges, triangles):
    for a,b in combinations(edges, 2):
        for v,w in ((a,b),(b,a)):
            need(all(local(w, p)[2] <= EPS for p in footprint(v)), "CROSSED_PLANE")
        aa, bb = list(zip(*footprint(a))), list(zip(*footprint(b)))
        need(any(min(max(aa[i]),max(bb[i])) - max(min(aa[i]),min(bb[i])) <= EPS
                 for i in (0,2)), "OVERLAP")
    for e in edges:
        pads = []
        for tri in triangles:
            points = [local(e, p) for p in tri]
            xs,ys,zs = zip(*points)
            need(max(zs) <= EPS, "CROSSED_PLANE")
            if (min(xs) >= 2-EPS or max(xs) <= -2+EPS or max(zs) <= -4+EPS or
                    min(ys) >= 3-EPS or max(ys) < -0.05):
                continue
            # Only the two designated landing triangles may overlap this volume.
            def corner(x,y,z):
                need(abs(abs(x)-2) <= EPS and abs(y) <= EPS
                     and min(abs(z+2),abs(z+4)) <= EPS, "OBSTRUCTED")
                return (2 if x > 0 else -2, -2 if z > -3 else -4)
            a,b,c = [corner(*p) for p in points]
            need((b[1]-a[1])*(c[0]-a[0]) - (b[0]-a[0])*(c[1]-a[1]) > 0, "LANDING")
            pads.append({a,b,c})
        need(len(pads) == 2, "LANDING")
        common = pads[0] & pads[1]
        need(len(common) == 2 and len({x for x,z in common}) == 2
             and len({z for x,z in common}) == 2, "LANDING")
