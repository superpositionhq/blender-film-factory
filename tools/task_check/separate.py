"""Which measurements tell the examples a person accepted from the ones they rejected.

Every example in <task>/examples/examples.jsonl that carries a verdict is measured with every probe that needs no
task (the same sweep `moved` uses), as are start.blend (rejected) and reference.blend (accepted). For each
measurement the table gives the range over the accepted examples and which rejected examples fall outside it. A
measurement is a candidate for a scoring point when the accepted examples on it come from at least two bases (two
solutions built different ways) and at least one rejected example falls outside their range.

The base named in <task>/examples/kept_out.json is never read: it is graded once, at the end.

Nothing here judges and nothing is changed: a candidate is where to look, never proof that the measurement reads
what the person saw. Output: <task>/examples/separate.json and <task>/examples/SEPARATE.md.
"""
import json
from pathlib import Path

from . import moved

SCHEMA = 'film-task-separate/1'
YES, NO = ('yes', 'accept', 'accepted', True), ('no', 'reject', 'rejected', False)


def examples(task):
    """[{name, blend, accepted, base, quality, words}] with the start and the reference added, the kept-out base left out."""
    d = Path(task)
    ex = d / 'examples'
    kept = []
    if (ex / 'kept_out.json').is_file():
        k = json.loads((ex / 'kept_out.json').read_text(encoding='utf-8'))
        kept = [k.get('name')] if isinstance(k, dict) else list(k)
    rows = [dict(name='start', blend=d / 'start.blend', accepted=False, base='start', quality='the start', words='', fails=None),
            dict(name='reference', blend=d / 'reference.blend', accepted=True, base='reference', quality='the reference', words='', fails=None)]
    skipped = []
    listing = ex / 'examples.jsonl'
    for line in (listing.read_text(encoding='utf-8').splitlines() if listing.is_file() else []):
        if not line.strip():
            continue
        e = json.loads(line)
        v = e.get('verdict')
        v = v.strip().lower() if isinstance(v, str) else v
        base = e.get('base') or e['name']
        if e['name'] in kept or base in kept:
            skipped.append((e['name'], 'kept out'))
        elif v not in YES + NO and not e.get('things'):
            skipped.append((e['name'], 'no answer yet'))
        elif not (ex / f"{e['name']}.blend").is_file():
            skipped.append((e['name'], 'no .blend'))
        else:
            fails = e.get('fails')
            # a clip turned down only for reasons that score nothing is, for the checks, an accepted clip
            accepted = v in YES or (isinstance(fails, list) and not fails)
            things = {str(k): str(x).strip().lower() for k, x in (e.get('things') or {}).items()}
            rows.append(dict(name=e['name'], blend=ex / f"{e['name']}.blend", accepted=accepted if v in YES + NO else None,
                             base=base, quality=e.get('quality') or '', words=e.get('words') or e.get('comment') or '',
                             fails=fails if v in NO else None, things=things, close=e.get('close') or {}, end=e.get('end')))
    return rows, skipped


def outside(v, acc, tol):
    """Whether a rejected example's value lies outside what the accepted examples read."""
    nums = [a for a in acc if moved.is_num(a)]
    if moved.is_num(v) and nums and len(nums) == len(acc):
        lo, hi = min(nums), max(nums)
        pad = max(tol, 0.02 * max(abs(lo), abs(hi)))
        return v < lo - pad or v > hi + pad
    return not any(v == a for a in acc)


def table(rows, flats, tol=0.004):
    rows = [r for r in rows if r['accepted'] is not None]      # overall verdicts only; answers per thing are regrade's
    acc = [r for r in rows if r['accepted']]
    rej = [r for r in rows if not r['accepted']]
    keys = {}
    for r in rows:
        for key, fields in flats[r['name']].items():
            for f in fields:
                keys.setdefault((key, f), set()).add(r['name'])
    out = []
    for (key, f), have in keys.items():
        a = [r for r in acc if r['name'] in have and flats[r['name']][key][f] is not None]
        b = [r for r in rej if r['name'] in have and flats[r['name']][key][f] is not None]
        if not a or not b or isinstance(flats[a[0]['name']][key][f], (list, dict)):
            continue
        av = [flats[r['name']][key][f] for r in a]
        caught = [r['name'] for r in b if outside(flats[r['name']][key][f], av, tol)]
        if not caught:
            continue
        bases = sorted({r['base'] for r in a})
        nums = all(moved.is_num(x) for x in av)
        out.append(dict(where=moved.where(key), probe=key[0], field=f,
                        accepted=[min(av), max(av)] if nums else sorted({str(x) for x in av}),
                        accepted_examples=len(a), accepted_missing=len(acc) - len(a), bases=bases,
                        rejected_outside=caught, rejected_inside=[r['name'] for r in b if r['name'] not in caught],
                        values={r['name']: flats[r['name']][key][f] for r in a + b},
                        candidate=len(bases) >= 2 and len(a) == len(acc)))
    out.sort(key=lambda m: (not m['candidate'], -len(m['rejected_outside']), len(m['rejected_inside']), m['where'], m['field']))
    return out


def report(task, rows, skipped, fields, limit):
    rows = [r for r in rows if r['accepted'] is not None]      # overall verdicts only; answers per thing are regrade's
    acc = [r for r in rows if r['accepted']]
    rej = [r for r in rows if not r['accepted']]
    bases = sorted({r['base'] for r in acc})
    cand = [m for m in fields if m['candidate']]
    out = [f'# Which measurements separate the verdicts: {Path(task).name}', '',
           f'{len(acc)} accepted example(s) from {len(bases)} base(s) ({", ".join(bases)}), {len(rej)} rejected. '
           'A measurement is a candidate when every accepted example has it, they come from at least two bases, and '
           'at least one rejected example reads outside their range. A candidate is where to look, not proof that it '
           'measures what the person saw. Every measurement is in separate.json.', '']
    if len(bases) < 2:
        out += ['**No candidates can be named yet: the accepted examples come from one base.** A pass mark set from '
                'one base fits that way of building it. Phase A needs another accepted solution first.', '']
    if skipped:
        out += ['Left out: ' + ', '.join(f'{n} ({why})' for n, why in skipped) + '.', '']
    out += [f'## Candidates ({len(cand)})', '', '| Where | Field | Accepted range | Rejected outside it | Rejected inside it |',
            '|---|---|---|---|---|']
    for m in cand[:limit]:
        a = m['accepted']
        rng = f'{moved.show(a[0])} to {moved.show(a[1])}' if moved.is_num(a[0]) else ', '.join(a)
        out.append(f"| {m['where']} | `{m['field']}` | {rng} | {len(m['rejected_outside'])}: {', '.join(m['rejected_outside'][:6])}"
                   f"{' ...' if len(m['rejected_outside']) > 6 else ''} | {len(m['rejected_inside'])} |")
    if len(cand) > limit:
        out.append(f'| ... | {len(cand) - limit} more | | | |')
    out += ['', '## Each rejected example', '',
            'The candidates that read it outside the accepted range. A rejected example with none is one nothing '
            'measures yet: a new measurement, or a `cannot_measure` line.', '',
            'A rejection counts only against the checks its reasons name ("fails" in examples.jsonl): for any other '
            'check, read that example as accepted, whatever this table says of it.', '',
            '| Example | Quality | The person said | Checks its reasons name | Candidates that catch it |', '|---|---|---|---|---|']
    for r in rej:
        hits = [f"{m['where']} `{m['field']}`" for m in cand if r['name'] in m['rejected_outside']]
        named = 'not recorded' if r.get('fails') is None else ', '.join(str(x) for x in r['fails'])
        out.append(f"| {r['name']} | {r['quality']} | {r['words']} | {named if r['name'] != 'start' else 'all'} | "
                   f"{'**none**' if not hits else str(len(hits)) + ': ' + '; '.join(hits[:3]) + (' ...' if len(hits) > 3 else '')} |")
    one = [m for m in fields if not m['candidate']]
    if one:
        out += ['', f'## Not candidates ({len(one)})', '',
                'These separate some rejected examples, but the accepted examples on them come from one base or some '
                'accepted example has no such reading (an object only one way of building it has). They are in separate.json.']
    return '\n'.join(out) + '\n'


def run(task, width=320, fresh=False, limit=60, shared=False):
    task = Path(task).resolve()
    rows, skipped = examples(task)
    work = task / 'examples' / 'separate'
    flats = {}
    own = sorted((task / 'measures').glob('*.py')) if (task / 'measures').is_dir() else []
    extra = [{'id': f'own_{p.stem}', 'probe': 'script', 'file': f'measures/{p.name}'} for p in own]
    stamp = {p.name: p.stat().st_mtime_ns for p in own}               # a changed measurement is read again
    for q in extra:
        q['version'] = stamp[q['file'].split('/')[1]]
    print(f"  {len(own)} measurement(s) of the task's own" + (' and the shared readings' if shared or not extra else ''), flush=True)
    # the start is measured first: its object names are what "new since the start" means for every other scene,
    # exactly as `check` and `grade` pass them
    rows.sort(key=lambda r: r['name'] != 'start')
    start_objects = None
    for r in rows:
        if not r['blend'].is_file():
            raise SystemExit(f"{r['blend']} is missing")
        print(f"  measuring {r['name']}", flush=True)
        probe = moved.measure_scene(r['blend'], work / r['name'], width, task, fresh, extra=extra, task_dir=task,
                                    shared=shared or not extra,
                                    exclude='self' if r['name'] == 'start' else start_objects)
        if r['name'] == 'start':
            start_objects = probe['objects']
        flats[r['name']] = moved.flatten(probe)
    fields = table(rows, flats)
    listing = [dict(name=r['name'], accepted=r['accepted'], base=r['base'], quality=r['quality']) for r in rows]
    out = task / 'examples'
    out.mkdir(exist_ok=True)
    (out / 'separate.json').write_text(json.dumps(dict(schema=SCHEMA, examples=listing, skipped=skipped, fields=fields),
                                                  indent=1, ensure_ascii=False), encoding='utf-8')
    (out / 'SEPARATE.md').write_text(report(task, rows, skipped, fields, limit), encoding='utf-8')
    cand = sum(1 for m in fields if m['candidate'])
    print(f"{cand} candidate measurement(s), {len(fields) - cand} more that separate but are not candidates - {out / 'SEPARATE.md'}")
    return 0
