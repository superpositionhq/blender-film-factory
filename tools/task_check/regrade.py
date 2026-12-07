"""Score every clip the person judged again, and say only where the task and the person disagree.

  python tools/task-check.py regrade <task> [--fresh]

Every example in <task>/examples/examples.jsonl that has a verdict and a .blend is graded into
<task>/examples/_grade/<name>/, and every solver result (<task>/solver_runs/*/scene.blend) into its run's grade/.
Readings are saved with a stamp (check.measure), so after one measure is added or rewritten Blender reads that
measure only on each clip, and when only pass marks or weights changed Blender is not started at all.

A disagreement is one of:
  - a clip the person accepted that is not solved, or that fails a check;
  - a clip the person turned down that is solved;
  - a clip the person turned down for reasons that name checks ("fails"), where a named check passes.

Output: <task>/examples/REGRADE.md and regrade.json. Exit code 0 when there is no disagreement, 4 when there is.
"""
import json
from pathlib import Path

from . import check, separate, tasks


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


def run(task_dir, fresh=False, isolated=False, grader_graphics=False):
    task = tasks.load(task_dir)
    d = task['_dir'].resolve()
    ids = {i['id'] for i in task['items']}
    base = check.prove(task)                    # the start and the reference first: ends here when they fail
    print(f"  start {base.get('start_reward')}, reference {base.get('reference_reward')} ({base['verdict']})", flush=True)
    rows, skipped = separate.examples(d)
    rows = [r for r in rows if r['name'] not in ('start', 'reference')]
    table, again = [], 0
    for r in rows:
        g = check.grade(task, r['blend'], d / 'examples' / '_grade' / r['name'], fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
        again += len(g.get('read_again') or [])
        fails = failing(g)
        named = None if r['fails'] is None else [check_id(x, ids) for x in r['fails']]
        why = []
        if r['accepted']:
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
        table.append(dict(name=r['name'], accepted=r['accepted'], words=r['words'], named=named, reward=g['reward'],
                          solved=g['solved'], fails=fails, read_again=g.get('read_again') or [], disagrees=why))
        print(f"  {r['name']}: {g['reward']}{' SOLVED' if g['solved'] else ''}" + (f" - {'; '.join(why)}" if why else ''), flush=True)
    runs = []
    for scene in sorted((d / 'solver_runs').glob('*/scene.blend')) if (d / 'solver_runs').is_dir() else []:
        g = check.grade(task, scene, scene.parent / 'grade', fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
        again += len(g.get('read_again') or [])
        runs.append(dict(run=scene.parent.name, reward=g['reward'], solved=g['solved'], fails=failing(g)))
        print(f"  solver run {scene.parent.name}: {g['reward']}{' SOLVED' if g['solved'] else ''}", flush=True)
    bad = [t for t in table if t['disagrees']]
    out = d / 'examples'
    out.mkdir(exist_ok=True)
    (out / 'regrade.json').write_text(json.dumps(dict(schema='film-task-regrade/1', clips=table, solver_runs=runs,
                                                      skipped=skipped, readings_read_again=again), indent=1, ensure_ascii=False), encoding='utf-8')
    L = [f'# Regrade: {d.name}', '',
         f'{len(table)} judged clip(s), {len(runs)} solver result(s). {again} reading(s) read again in Blender; the rest '
         'came from the saved readings.', '',
         f"The untouched start scores {base.get('start_reward')} and the reference {base.get('reference_reward')} "
         f"({base['verdict']}, check/REFERENCE.md).", '',
         f'## Where the task and the person disagree ({len(bad)})', '']
    if bad:
        L += ['| Clip | The person | Score | What disagrees | The person said |', '|---|---|---|---|---|']
        L += [f"| {t['name']} | {'accepted' if t['accepted'] else 'turned down'} | {t['reward']}{' solved' if t['solved'] else ''} | "
              f"{'; '.join(t['disagrees'])} | {t['words']} |" for t in bad]
    else:
        L.append('Nowhere.')
    L += ['', '## Every clip', '', '| Clip | The person | Score | Checks not met |', '|---|---|---|---|']
    L += [f"| {t['name']} | {'accepted' if t['accepted'] else 'turned down'} | {t['reward']}{' solved' if t['solved'] else ''} | "
          f"{', '.join(t['fails']) or 'none'} |" for t in table]
    if runs:
        L += ['', '## Solver results', '', '| Run | Score | Checks not met |', '|---|---|---|']
        L += [f"| {r['run']} | {r['reward']}{' solved' if r['solved'] else ''} | {', '.join(r['fails']) or 'none'} |" for r in runs]
    (out / 'REGRADE.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f"{len(bad)} disagreement(s); {again} reading(s) read again - {out / 'REGRADE.md'}")
    return 4 if bad else 0
