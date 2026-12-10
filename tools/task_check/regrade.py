"""Score every clip the person answered about again, and say only where a check and the person disagree.

  python tools/task-check.py regrade <task> [--fresh]

Every example in <task>/examples/examples.jsonl that has a verdict and a .blend is graded into
<task>/examples/_grade/<name>/, and every solver result (<task>/solver_runs/*/scene.blend) into its run's grade/.
Readings are saved with a stamp (check.measure), so after one measure is added or rewritten Blender reads that
measure only on each clip, and when only pass marks or weights changed Blender is not started at all.

A step of a ladder ("end": "step") that has no full grade yet is read on the checks the person answered about
only (check.read_only): the other checks' measures do not run on it.

A disagreement is about one check on one clip: the person said the clip has that check's thing ("things":
{"R02": "has"}) and the check is not met, or said it lacks it and the check is met. For a negative check (an error)
"has" means the error is there. The report also lists, for each check, its readings on the clips the person said
have the thing and on those they said lack it, beside its pass mark.

Older lines with only an overall "verdict" are still graded and listed, and their disagreements are marked as
coming from an overall verdict: a record, never a reason to change a check.

Every blind build and solver result (<task>/builds/, <task>/solver_runs/) is also read on every positive check, for
the three tests of the weights (share.py): how much of the score sits on checks the brief answers outright, on
checks every attempt meets, and on checks that always answer together. T ready refuses on a fault.

Output: <task>/examples/REGRADE.md and regrade.json. Exit code 0 when there is no disagreement, 4 when there is.
"""
import json
from pathlib import Path

from . import check, separate, share, tasks


def check_id(x, ids):
    if isinstance(x, int) or (isinstance(x, str) and x.isdigit()):
        for form in (f'R{int(x):02d}', f'R{int(x)}', str(x)):
            if form in ids:
                return form
    return str(x)


def failing(detail):
    """Ids of the checks a graded scene does not meet (a positive check not fully met, an error that happened)."""
    out = []
    for i in detail['items']:
        hit = i.get('hit')
        if (i['weight'] > 0 and (hit is None or hit < 1.0)) or (i['weight'] < 0 and (hit or 0.0) > 0.0):
            out.append(i['id'])
    return out


def tally(by_one, grade):
    """For each positive check with parts that this result does not meet: count it, and count it again when exactly
    one part is what it missed."""
    for i in grade['items']:
        parts = i.get('parts') or []
        if i['weight'] <= 0 or len(parts) < 2 or i.get('passed'):
            continue
        missed = [p['id'] for p in parts if not p.get('passed')]
        row = by_one.setdefault(i['id'], dict(missed=0, by_one=0, parts={}))
        row['missed'] += 1
        if len(missed) == 1:
            row['by_one'] += 1
            row['parts'][missed[0]] = row['parts'].get(missed[0], 0) + 1


def run(task_dir, fresh=False, isolated=False, grader_graphics=False):
    task = tasks.load(task_dir)
    d = task['_dir'].resolve()
    ids = {i['id'] for i in task['items']}
    base = check.prove(task)                    # the start and the reference first: ends here when they fail
    print(f"  start {base.get('start_reward')}, reference {base.get('reference_reward')} ({base['verdict']})", flush=True)
    rows, skipped = separate.examples(d)
    rows = [r for r in rows if r['name'] not in ('start', 'reference')]
    table, again, by_one = [], 0, {}
    measured = {i['id'] for i in task['items'] if 'measure' in i or 'parts' in i}
    for r in rows:
        things = {check_id(k, ids): v for k, v in (r.get('things') or {}).items()}
        into = d / 'examples' / '_grade' / r['name']
        asked = sorted(k for k in things if k in ids)
        if r.get('end') == 'step' and asked and set(asked) <= measured and not (into / 'grade.json').is_file():
            # a step of a ladder that was never graded in full: the person answered about its own thing only, so
            # only that check is read. The steps either side of their cut-off are graded in full (T ready).
            one = check.read_only(task, r['blend'], into, asked, fresh=fresh)
            g = dict(items=one['items'], reward=None, solved=False, read_again=one['read_again'])
        else:
            g = check.grade(task, r['blend'], into, fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
        again += len(g.get('read_again') or [])
        fails = failing(g)
        named = None if r['fails'] is None else [check_id(x, ids) for x in r['fails']]
        why = []
        byid = {i['id']: i for i in g['items']}
        for cid, said in sorted(things.items()):
            it = byid.get(cid)
            if it is None or said not in ('has', 'lacks'):
                continue
            met = cid not in fails if it['weight'] > 0 else (it.get('hit') or 0) > 0
            if (said == 'has') != met:
                why.append(f"{cid}: the person said it {'has' if said == 'has' else 'lacks'} the thing; the check says "
                           f"{'met' if met else 'not met'}" if it['weight'] > 0 else
                           f"{cid}: the person said the error is {'there' if said == 'has' else 'not there'}; the check "
                           f"says {'there' if met else 'not there'}")
        if things or r['accepted'] is None:
            pass
        elif r['accepted']:
            if not g['solved']:
                why.append('accepted, not solved')
            if fails:
                why.append('accepted, fails ' + ', '.join(fails))
        else:
            if g['solved']:
                why.append('turned down, solved')
            passed = [x for x in (named or []) if x in ids and x not in fails]
            if passed:
                why.append('turned down for ' + ', '.join(passed) + ', which pass' + ('es' if len(passed) == 1 else ''))
        if why and not things:
            why = ['(overall verdict, a record only) ' + w for w in why]
        tally(by_one, g)
        table.append(dict(name=r['name'], accepted=r['accepted'], words=r['words'], named=named, reward=g['reward'],
                          points=g.get('points'), positive_total=g.get('positive_total'),
                          solved=g['solved'], fails=fails, read_again=g.get('read_again') or [], disagrees=why,
                          things=things, values={i['id']: i.get('value') for i in g['items']}))
        print(f"  {r['name']}: {'its own check only' if g['reward'] is None else g['reward']}" + (f" - {'; '.join(why)}" if why else ''), flush=True)
    runs = []
    for scene in sorted((d / 'solver_runs').glob('*/scene.blend')) if (d / 'solver_runs').is_dir() else []:
        g = check.grade(task, scene, scene.parent / 'grade', fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
        again += len(g.get('read_again') or [])
        tally(by_one, g)
        runs.append(dict(run=scene.parent.name, reward=g['reward'], points=g.get('points'),
                         positive_total=g.get('positive_total'), solved=g['solved'], fails=failing(g)))
        print(f"  solver run {scene.parent.name}: {g['reward']}", flush=True)
    attempts = share.read(task, base, fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
    again += sum(a['read_again'] for a in attempts)
    bad = [t for t in table if t['disagrees'] and not all(w.startswith('(overall verdict') for w in t['disagrees'])]
    record = [t for t in table if t['disagrees'] and t not in bad]
    out = d / 'examples'
    out.mkdir(exist_ok=True)
    (out / 'regrade.json').write_text(json.dumps(dict(schema='film-task-regrade/1', clips=table, solver_runs=runs, attempts=attempts,
                                                      skipped=skipped, readings_read_again=again,
                                                      proved=base.get('proved'), disagreements=len(bad), lost_by_one_part=by_one), indent=1, ensure_ascii=False), encoding='utf-8')
    L = [f'# Regrade: {d.name}', '',
         f'{len(table)} judged clip(s), {len(runs)} solver result(s). {again} reading(s) read again in Blender; the rest '
         'came from the saved readings.', '',
         f"The untouched start scores {base.get('start_reward')} and the reference {base.get('reference_reward')} "
         f"({base['verdict']}, check/REFERENCE.md).", '',
         f'## Where a check and the person disagree on its thing ({len(bad)})', '']
    if bad:
        L += ['| Clip | What disagrees | The person said |', '|---|---|---|']
        L += [f"| {t['name']} | {'; '.join(w for w in t['disagrees'] if not w.startswith('(overall'))} | {t['words']} |" for t in bad]
    else:
        L.append('Nowhere.')
    if record:
        L += ['', f'## From overall verdicts only, a record ({len(record)})', '',
              'These clips were judged as a whole, not thing by thing. What follows is not a reason to change a check: '
              'ask about the one thing first.', '']
        L += [f"- {t['name']}: {'; '.join(t['disagrees'])}" for t in record]
    from . import card
    marks = {r['id']: r.get('reference', {}).get('threshold') for r in (base.get('items') or [])}
    per = []
    for i in task['items']:
        has = [(t['name'], t['values'].get(i['id'])) for t in table if t['things'].get(i['id']) == 'has']
        lacks = [(t['name'], t['values'].get(i['id'])) for t in table if t['things'].get(i['id']) == 'lacks']
        if has or lacks:
            per.append(f"| {i['id']} | {card.show(marks.get(i['id']))} | "
                       f"{', '.join(f'{n} {card.show(v)}' for n, v in has) or ''} | "
                       f"{', '.join(f'{n} {card.show(v)}' for n, v in lacks) or ''} |")
    if per:
        L += ['', '## Each check against the person\'s answers on its thing', '',
              'The pass mark sits at the worst reading among the clips said to have the thing (skill, part 4).', '',
              '| Check | Pass mark | Said to have it | Said to lack it |', '|---|---|---|---|'] + per
    close = [(c, r) for c, r in sorted(by_one.items()) if r['by_one'] >= 2 and r['by_one'] * 2 >= r['missed']]
    if close:
        L += ['', '## Checks often lost by one part', '',
              'Every part of a check must pass. A check that results keep missing by a single part may be reading more '
              'than one property, or that part\'s pass mark may be too tight: look at the part named.', '',
              '| Check | Results that missed it | Missed by exactly one part | Which part |', '|---|---|---|---|']
        L += [f"| {c} | {r['missed']} | {r['by_one']} | {', '.join(f'{p} ({n})' for p, n in sorted(r['parts'].items(), key=lambda x: -x[1]))} |"
              for c, r in close]
    pts = lambda t: '' if t.get('points') is None else f" ({t['points']:g} of {t['positive_total']:g} points)"
    L += ['', '## Every clip', '', 'Points are before the score is floored at 0.', '',
          '| Clip | Answers | Score | Checks not met |', '|---|---|---|---|']
    L += [f"| {t['name']} | {', '.join(f'{k} {v}' for k, v in sorted(t['things'].items())) or ('overall: ' + ('yes' if t['accepted'] else 'no') if t['accepted'] is not None else '')} | "
          f"{'its own check only' if t['reward'] is None else t['reward']}{pts(t)} | {', '.join(t['fails']) or 'none'} |" for t in table]
    if runs:
        L += ['', '## Solver results', '', '| Run | Score | Checks not met |', '|---|---|---|']
        L += [f"| {r['run']} | {r['reward']}{pts(r)}{' solved' if r['solved'] else ''} | {', '.join(r['fails']) or 'none'} |" for r in runs]
    L += [''] + share.report(task, attempts)
    (out / 'REGRADE.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f"{len(bad)} disagreement(s); {again} reading(s) read again - {out / 'REGRADE.md'}")
    return 4 if bad else 0
