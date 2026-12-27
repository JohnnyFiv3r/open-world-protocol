"""Validate the private Coast submission and rehearse one operator approval in memory."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
WALK = HERE.parent / 'Walkable-Boundaries'
DRAFT = HERE / 'Coast-Draft'
sys.path.insert(0, str(WALK))
from check import check_world, compare_update, port, match, Fault

def main():
    with ZipFile(HERE / 'Coast-Draft.zip') as archive:
        if sorted(archive.namelist()) != ['coast.glb','reciprocal.json','world.json']:
            raise ValueError("Unexpected draft members")
        for name in archive.namelist():
            if archive.read(name) != (DRAFT / name).read_bytes():
                raise ValueError("Upload differs from draft")
    coast = check_world(DRAFT / 'world.json')
    runtime = json.loads((HERE / 'coast-runtime.json').read_text())
    if (runtime['world'], runtime['release'], runtime['sha256']) != (
        coast['world'], coast['release'], coast['scene']['sha256']
    ):
        raise ValueError('Stale host bell configuration')
    harbor = check_world(WALK / 'harbor/expanded.json')
    pines = check_world(WALK / 'variants/extended.json')
    ridge = check_world(WALK / 'ridge/world.json')
    if [w['release'] for w in (coast,harbor,pines,ridge)] != [1,8,14,1]:
        raise ValueError('Wrong starting releases')
    print("PASS upload, manifests, digests and geometry")
    try:
        match(harbor, 'south', coast, 'north')
    except Fault as error:
        if str(error) != 'CLOSED':
            raise
        print("PASS Harbor 8 still closed to Coast")
    else:
        raise ValueError('Unexpected acceptance')
    candidate = deepcopy(harbor)
    candidate['release'] = 9
    port(candidate, 'south')['join'] = json.loads((DRAFT/'reciprocal.json').read_text())
    compare_update(harbor, candidate)
    print("PASS rehearsal only", match(candidate,'south',coast,'north'))
    print("PASS original route", match(candidate,'quay',pines,'east'),
          match(pines,'west',ridge,'trailhead'))

if __name__ == '__main__':
    main()
