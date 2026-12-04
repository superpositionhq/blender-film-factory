"""What a task's start.blend stores that the solver must not be handed.

A saved .blend keeps data nothing in the scene uses: a material no object wears, an action nothing plays. A start
made by taking the finished scene and putting things back can keep the finished material, mesh or animation this
way, and a solver who lists the file's materials finds part of the answer. This lists, for <task>/start.blend:

  unused      stored but used by nothing in the scene
  from_ref    of those, the ones reference.blend also stores under the same name (part of the answer)
  renamed     names ending .001, .002 ... whose plain name is also stored: a sign that two versions were merged

Exit 0 when there is nothing unused, 2 otherwise. The files are only read.
"""
import json
import re
import subprocess
from pathlib import Path

from . import check

PROBE = check.REPO / 'tools' / 'blender' / 'leftover_probe.py'


def read(blend, out):
    exe = check.bffroot.blender()
    if not exe:
        raise SystemExit('Blender not found (machine/bootstrap.py)')
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([exe, '-b', str(blend), '--python', str(PROBE), '--', str(out)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not out.is_file():
        raise SystemExit(f'could not read {blend}:\n' + ((r.stdout or '') + (r.stderr or ''))[-1200:])
    return json.loads(out.read_text(encoding='utf-8'))


def run(task):
    task = Path(task).resolve()
    work = task / 'start_build'
    start = read(task / 'start.blend', work / 'leftovers_start.json')
    ref = read(task / 'reference.blend', work / 'leftovers_reference.json')
    in_ref = {(k, n) for k, names in ref['stored'].items() for n in names}
    unused = start['unused']
    for u in unused:
        u['from_ref'] = (u['kind'], u['name']) in in_ref
    renamed = []
    for kind, names in start['stored'].items():
        have = set(names)
        renamed += [dict(kind=kind, name=n) for n in names if re.search(r'\.\d{3}$', n) and n[:-4] in have]
    (work / 'leftovers.json').write_text(json.dumps(dict(unused=unused, renamed=renamed), indent=1), encoding='utf-8')
    for u in unused:
        print(f"  unused {u['kind'][:-1] if u['kind'].endswith('s') else u['kind']}: {u['name']}"
              + (' (also in the reference: part of the answer)' if u['from_ref'] else ''))
    for r in renamed:
        print(f"  renamed copy: {r['kind']} {r['name']} beside {r['name'][:-4]}")
    if unused:
        print(f"START NOT CLEAN: {len(unused)} stored block(s) nothing uses, "
              f"{sum(u['from_ref'] for u in unused)} of them from the reference. Remove them and build the start again.")
        return 2
    print('START CLEAN: start.blend stores nothing its scenes do not use' + (f' ({len(renamed)} renamed copies to look at)' if renamed else ''))
    return 0
