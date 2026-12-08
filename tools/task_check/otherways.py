"""The same film, built another way: does any check care how a thing was made?

Two parts, both about the measures and never about the person:

  lint(task)   reads the task's measure code for lines that depend on how a thing was built (the base mesh's own
               points, a material's or an object's name the brief never gave, one kind of object only, one kind of
               shader node). Text only, no Blender.
  run(task)    makes copies of reference.blend that show the same picture and are built differently
               (tools/blender/other_ways.py), keeps the ways whose stills match the reference's, stacks them into
               <task>/otherways/another_way.blend and grades it. Every check must answer as it does on the
               reference.

Writes <task>/otherways/OTHERWAYS.md and result.json.
"""
import json
import re
import subprocess
from pathlib import Path

from . import check

SCRIPT = check.REPO / 'tools' / 'blender' / 'other_ways.py'
WAYS = ('names', 'root', 'modifier')
ALLOW = 'built-any-way:'          # a comment with this and a reason on the line answers a lint line
SAME = 0.012                      # mean difference of two stills, 0..1, under which they are the same picture
SAME_TILE = 0.06                  # and no 1/8-of-the-picture tile may differ by more than this

LINT = (
    (re.compile(r'\.data\.(vertices|polygons|edges|loops|splines)\b'),
     'reads the base shape as stored, not as built: a thing made by a modifier, a curve or geometry nodes has no points '
     'there (read the evaluated object: obj.evaluated_get(depsgraph).to_mesh(), or read the picture)',
     re.compile(r'evaluated_get|to_mesh|new_from_object|evaluated_depsgraph')),
    (re.compile(r"\.type\s*(==|!=|in|not in)\s*[\(\[\{]?\s*['\"](MESH|CURVE|VOLUME|POINTCLOUD|META|SURFACE)"),
     'takes or skips objects by kind: the same visible thing can be a mesh, a curve, a volume or points', None),
    (re.compile(r"\.type\s*(==|!=|in|not in)\s*[\(\[\{]?\s*['\"](BSDF_\w+|EMISSION|PRINCIPLED\w*|VOLUME_\w+|TEX_\w+|MIX\w*)|node_tree\.nodes\s*(\[|\.get)"),
     'depends on which shader nodes a material is made of: the same look can be made with others (read the picture)', None),
    (re.compile(r"\b(use_nodes|blend_method|metallic|roughness|alpha)\b\s*(==|<|>|!=)"),
     'reads a material setting rather than how the thing looks: the same look can come from other settings', None),
)
NAME = re.compile(r"""(?:['"]([A-Za-z][\w .-]*)['"]\s+(?:not\s+)?in\s+[\w.\[\]()]*\.name\b(?:\.lower\(\))?"""
                  r"""|\.name(?:\.lower\(\))?\s*(?:==|!=)\s*['"]([A-Za-z][\w .-]*)['"]"""
                  r"""|\.name(?:\.lower\(\))?\.(?:startswith|endswith)\(\s*['"]([A-Za-z][\w .-]*)['"]"""
                  r"""|bpy\.data\.(?:objects|materials|collections)(?:\.get\(|\[)\s*['"]([A-Za-z][\w .-]*)['"])""")


def brief_names(task):
    """The names the brief gives: every `Name` in backticks in the instruction."""
    return sorted(set(re.findall(r'`([A-Za-z][\w.]*)`', task.get('instruction') or '')))


def measure_files(task):
    d = task['_dir'] / 'measures'
    return sorted(p for p in d.rglob('*.py') if '__pycache__' not in p.parts) if d.is_dir() else []


def lint(task):
    names = brief_names(task)
    low = {n.lower() for n in names}
    out = []
    for p in measure_files(task):
        lines = p.read_text(encoding='utf-8', errors='replace').splitlines()
        rel = p.relative_to(task['_dir']).as_posix()
        for n, line in enumerate(lines, 1):
            code = line.split('#', 1)[0]
            if not code.strip() or ALLOW in line:
                continue
            for rx, why, unless in LINT:
                if rx.search(code) and not (unless and unless.search('\n'.join(lines[max(0, n - 8):n]))):
                    out.append(dict(file=rel, line=n, why=why, text=line.strip()[:160]))
            for m in NAME.finditer(code):
                lit = next(g for g in m.groups() if g)
                if lit.lower() not in low and not any(lit.lower().startswith(x) or x.startswith(lit.lower()) for x in low):
                    out.append(dict(file=rel, line=n, text=line.strip()[:160],
                                    why=f'looks for the name {lit!r}, which the brief does not give: a film that names '
                                        'or builds it otherwise is not found'))
    return out


def _blender(blend, job, job_file):
    job_file.parent.mkdir(parents=True, exist_ok=True)
    job_file.write_text(json.dumps(job), encoding='utf-8')
    r = subprocess.run([check.bffroot.blender(), '-b', str(blend), '--python-exit-code', '1', '--python', str(SCRIPT), '--', str(job_file)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    made = Path(job['stills']) / 'made.json'
    if r.returncode or not made.is_file():
        return dict(error=(r.stdout + r.stderr)[-1200:])
    return json.loads(made.read_text(encoding='utf-8'))


def _pixels(png):
    """A PNG as rows of grey 0..1, by ffmpeg (standard library has no PNG reader worth trusting for 16 bit)."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(png), '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True)
    return r.stdout if len(r.stdout) == 160 * 90 else None


def differ(a_dir, b_dir, frames):
    """Mean and worst-tile difference between two sets of stills, 0..1; None when a still is missing."""
    mean, worst = 0.0, 0.0
    for f in frames:
        a, b = _pixels(Path(a_dir) / f'f{int(f):05d}.png'), _pixels(Path(b_dir) / f'f{int(f):05d}.png')
        if a is None or b is None:
            return None
        d = [abs(x - y) / 255 for x, y in zip(a, b)]
        mean = max(mean, sum(d) / len(d))
        for ty in range(0, 90, 30):
            for tx in range(0, 160, 40):
                t = [d[y * 160 + x] for y in range(ty, ty + 30) for x in range(tx, tx + 40)]
                worst = max(worst, sum(t) / len(t))
    return dict(mean=round(mean, 4), worst_tile=round(worst, 4), same=mean <= SAME and worst <= SAME_TILE)


def frames_of(task):
    got = [int(m.group(1)) for p in task.get('inputs') or [] for m in [re.search(r'frame0*(\d+)', str(p))] if m]
    return sorted(set(got)) or [1]


def run(task, grade=True, width=480):
    d = task['_dir']
    out = d / 'otherways'
    out.mkdir(exist_ok=True)
    frames, keep = frames_of(task), brief_names(task)
    ref = d / 'reference.blend'
    result = dict(schema='film-task-otherways/1', task=task['name'], frames=frames, names_kept=keep, lint=lint(task), ways={})
    base = _blender(ref, dict(ways=[], frames=frames, width=width, stills=str(out / 'stills_reference')), out / 'job_reference.json')
    if 'error' in base:
        raise SystemExit('could not render the reference stills:\n' + base['error'])
    good = []
    for w in WAYS:
        made = _blender(ref, dict(ways=[w], keep=keep, frames=frames, width=width, stills=str(out / f'stills_{w}')), out / f'job_{w}.json')
        info = made.get(w) if 'error' not in made else made
        diff = None if 'error' in (info or {}) else differ(out / 'stills_reference', out / f'stills_{w}', frames)
        result['ways'][w] = dict(made=info, picture=diff, used=bool(diff and diff['same']))
        if diff and diff['same']:
            good.append(w)
    result['stacked'] = good
    if good:
        copy = out / 'another_way.blend'
        made = _blender(ref, dict(ways=good, keep=keep, frames=frames, width=width, stills=str(out / 'stills_another_way'), save=str(copy)),
                        out / 'job_another_way.json')
        diff = None if 'error' in made else differ(out / 'stills_reference', out / 'stills_another_way', frames)
        result['copy'] = dict(file='otherways/another_way.blend', picture=diff, error=made.get('error'))
        if grade and diff and diff['same']:
            g = check.grade(task, copy, out / 'grade')
            refv = check.prove(task)['reference_values']
            rows = []
            for i in g['items']:
                want = i['weight'] > 0
                ok = bool(i.get('passed')) if want else not (i.get('hit') or 0) > 0
                rows.append(dict(id=i['id'], weight=i['weight'], same_answer=ok, value=i.get('value'), on_reference=refv.get(i['id'])))
            result['grade'] = dict(reward=g['reward'], differ=[r['id'] for r in rows if not r['same_answer']], items=rows)
    result['proved'] = check.prove(task, quiet=True).get('proved')
    (out / 'result.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    (out / 'OTHERWAYS.md').write_text(render(result), encoding='utf-8')
    return result


def render(r):
    L = [f"# The same film, built another way: {r['task']}", '',
         'A check that answers differently here than on the reference depends on how a thing was made, not on what is seen.', '']
    L += ['## Measure code that depends on how a thing was built', '']
    if r['lint']:
        L += [f"- `{x['file']}:{x['line']}` {x['why']}\n  `{x['text']}`" for x in r['lint']]
        L += ['', f'Fix the line, or answer it on the line with a comment `# {ALLOW} <why it cannot matter>`.']
    else:
        L.append('None found.')
    L += ['', '## The ways tried', '', '| Way | What it did | Same picture as the reference | Used |', '|---|---|---|---|']
    for w, v in r['ways'].items():
        p = v['picture']
        pic = 'not made' if not p else ('yes' if p['same'] else 'no') + f" (mean {p['mean']}, worst tile {p['worst_tile']})"
        L.append(f"| {w} | {json.dumps(v['made'])[:160]} | {pic} | {'yes' if v['used'] else 'no'} |")
    L += ['', 'A way whose picture differs is left out: the copy must be the same film to the eye. A thing only a real '
          'rebuild can test (a flame as a volume where the film used surfaces) is for the blind builds.', '']
    g = r.get('grade')
    if g:
        L += [f"## The copy graded: reward {g['reward']}", '']
        if g['differ']:
            L += ['These checks answer differently on the copy than on the reference:', '']
            L += [f"- {x['id']} ({x['weight']:+d}): reads {x['value']} here, {x['on_reference']} on the reference" for x in g['items'] if not x['same_answer']]
        else:
            L.append('Every check answers as it does on the reference.')
    elif r.get('stacked'):
        L.append('The copy was made and not graded.')
    else:
        L.append('No way kept the picture the same, so there is no copy to grade.')
    return '\n'.join(L) + '\n'


def faults(task, base):
    """For `ready`: what this still waits for."""
    r = None
    p = task['_dir'] / 'otherways' / 'result.json'
    if p.is_file():
        r = json.loads(p.read_text(encoding='utf-8'))
    out = [f"{x['file']}:{x['line']}: {x['why']}" for x in lint(task)]
    if r is None or r.get('proved') != base.get('proved'):
        out.append('the copy of the reference built another way was not made and graded since the last change: run otherways')
    elif (r.get('grade') or {}).get('differ'):
        out.append(f"checks that answer differently on the copy built another way: {', '.join(r['grade']['differ'])} (otherways/OTHERWAYS.md)")
    return out
