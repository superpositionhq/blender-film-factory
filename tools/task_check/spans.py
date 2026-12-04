"""The raw material for picking a film's tasks after it is finished: every step in order, the direction each one
served, and the runs of steps that served one direction with nothing else in between.

  python tools/task-check.py spans <film>

A span is any stretch of the film between two saved scenes: the scene saved after step a is its start, the scene
saved after step b is its reference. Nothing here picks one. It prints what a session needs to pick them:

  the person's directions and verdicts, in order, with the steps that carried each;
  the runs: neighbouring steps that carry the same direction, with the saved scene before the run and after it;
  for each direction, whether its steps are one run or were spread among other work.

Output: <root>/tasks/<slug>/SPANS.md and spans.json (beside the film, never inside it). The film is only read.
"""
import json
from pathlib import Path


def step_no(row):
    step = str((row.get('params') or {}).get('step') or '')
    return int(step[:4]) if step[:4].isdigit() else None


def run(film):
    film = Path(film).resolve()
    rows = [json.loads(line) for line in (film / 'workflow.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    saved = {int(p.name[:4]) for p in (film / '.local' / 'checkpoints').glob('[0-9][0-9][0-9][0-9]-*.blend')}
    directions = {r['id']: r for r in rows if r.get('op') == 'user.direction'}
    steps = []
    for r in rows:
        n = step_no(r)
        if n is not None:
            steps.append(dict(step=n, op=r.get('op'), target=r.get('target'), direction=r.get('direction'),
                              what=str(r['params']['step'])[5:].replace('-', ' ')))
    steps.sort(key=lambda s: s['step'])
    runs = []
    for s in steps:
        if runs and runs[-1]['direction'] == s['direction'] and runs[-1]['steps'][-1] == s['step'] - 1:
            runs[-1]['steps'].append(s['step'])
            runs[-1]['targets'].append(s['target'])
        else:
            runs.append(dict(direction=s['direction'], steps=[s['step']], targets=[s['target']]))
    for r in runs:
        r['start'] = r['steps'][0] - 1
        r['reference'] = r['steps'][-1]
        r['saved'] = r['start'] in saved and r['reference'] in saved
        r['targets'] = sorted({t for t in r['targets'] if t})
    by_dir = {}
    for r in runs:
        if r['direction']:
            by_dir.setdefault(r['direction'], []).append(r)
    out = film.parent.parent / 'tasks' / film.name
    out.mkdir(parents=True, exist_ok=True)
    L = [f'# Spans: {film.name}', '',
         'Every step in order with the direction it served, then the runs. A span starts at the scene saved after '
         'one step and ends at the scene saved after a later one; pick spans from this, do not take it as a list of '
         'tasks. A row marked "session" is work nobody directed.', '', '## The film in order', '']
    seq = sorted([(r.get('seq', 0), r) for r in rows], key=lambda x: x[0])
    for _, r in seq:
        n = step_no(r)
        if r.get('op') == 'user.direction':
            L.append(f"- **{r['id']}** ({r.get('target')}): {(r.get('params') or {}).get('direction')}")
        elif r.get('op') == 'review.stop':
            L.append(f"\n### Review stop: {r.get('target')}\n")
        elif n is not None:
            L.append(f"- {n:04d} `{r.get('target')}` {str(r['params']['step'])[5:].replace('-', ' ')}"
                     f" [{r.get('direction') or 'session'}]")
    L += ['', '## Runs of steps on one direction', '',
          '| Start (scene saved after) | Reference (scene saved after) | Steps | Direction | What was changed | Both scenes saved |',
          '|---|---|---|---|---|---|']
    for r in runs:
        if r['direction']:
            L.append(f"| {r['start']:04d} | {r['reference']:04d} | {len(r['steps'])} | {r['direction']} | "
                     f"{', '.join(r['targets'])} | {'yes' if r['saved'] else 'NO'} |")
    L += ['', '## Each direction', '', '| Direction | Steps | Runs | Other work between its runs |', '|---|---|---|---|']
    for d, rs in by_dir.items():
        mine = [s for r in rs for s in r['steps']]
        between = [s['step'] for s in steps if mine[0] < s['step'] < mine[-1] and s['step'] not in mine]
        L.append(f"| {d} | {', '.join(f'{s:04d}' for s in mine)} | {len(rs)} | {len(between)} step(s) |")
    quiet = [d for d in directions if d not in by_dir]
    L += ['', f"{len(quiet)} direction(s) no step carried (verdicts, things to keep, notes on the process): "
          + ', '.join(quiet), '']
    (out / 'SPANS.md').write_text('\n'.join(L), encoding='utf-8')
    (out / 'spans.json').write_text(json.dumps(dict(steps=steps, runs=runs), indent=1), encoding='utf-8')
    print(f"{len(steps)} steps, {len(directions)} directions, {sum(1 for r in runs if r['direction'])} run(s) on a direction - {out / 'SPANS.md'}")
    return 0
