"""How much of the score is earned without the thing the task is about: three tests of the weights.

A task is too easy when a large share of its points goes to things every attempt gets right. Three tests, made
again after every change to a check, a weight or a mark (regrade reads the attempts; ready refuses on a fault):

  stated     the brief gives the answer outright (a frame, a number, a count, a name): meeting the check takes
             copying, not judgement. Each positive check of a whole-film task says which it is ("stated": true or
             false), and the stated checks together may carry at most STATED of the positive points.
  together   positive checks that give the same answer as one another on every attempt, at least two attempts
             meeting them and at least two not, are read as one decision of the builder's counted several times. Three or more of them:
             merge them into one check with parts, or say on each why it is its own thing ("apart": "<why>").
  floor      the positive points every attempt earns may be at most FLOOR of the positive points.

The stated test needs only the task. The other two need attempts, and use the readings each attempt's last grade
saved: they never start Blender, and an attempt graded on older checks is left out until it is graded again.

An attempt is a blind build or a solver result: a folder of <task>/builds/ or <task>/solver_runs/ holding
scene.blend, or the scene a handed-in script left on its first run (<graded folder>/run_a/result.blend). The examples
are not attempts: each was made to have or to lack one thing.

Nothing here asks the person anything: which checks to merge is worked out from the attempts.
"""
import json

from . import check

STATED = 0.15          # share of the positive points that may sit on checks the brief answers outright
FLOOR = 0.25           # share of the positive points that every attempt may earn
ENOUGH = 3             # attempts needed before the floor is read
ENOUGH_TOGETHER = 5    # attempts needed before checks are said to answer together
TOGETHER = 3           # checks answering together that make a fault


def attempt_scenes(d):
    """(name, scene, folder its readings are kept in) for every blind build and solver result of the task."""
    out = []
    for group in ('builds', 'solver_runs'):
        for run in sorted(p for p in (d / group).iterdir() if p.is_dir()) if (d / group).is_dir() else []:
            scene = run / 'scene.blend'
            if scene.is_file():
                out.append((f'{group}/{run.name}', scene, run / 'grade'))
                continue
            first = sorted(run.glob('*/run_a/result.blend'), key=lambda p: p.stat().st_mtime)
            if first:                                   # a script: the scene its first run left, where it was read
                out.append((f'{group}/{run.name}', first[-1], first[-1].parent.parent))
    return out


def read(task, base, **_):
    """Every attempt's answer on every measured check, on the task as it stands, from the readings its last grade
    saved. Never starts Blender: an attempt whose saved readings are missing or were taken on other checks is left
    out and named, and a grade of it on the current checks brings it back."""
    rows = []
    for name, scene, into in attempt_scenes(task['_dir'].resolve()):
        cand = check.saved_readings(scene, task, into / 'candidate', base['start_objects'])
        if cand is None:
            print(f"  attempt {name}: left out, its saved readings are not on the current checks (grade it again to count it)", flush=True)
            continue
        sc = check.score(task, cand, base['start_values'], base['reference_values'])
        rows.append(dict(run=name, met={i['id']: bool(sc[i['id']].get('passed')) for i in task['items']
                                        if i['weight'] > 0 and ('measure' in i or 'parts' in i)},
                         read_again=len(cand.get('read_again') or [])))
        print(f"  attempt {name}: {sum(rows[-1]['met'].values())} of {len(rows[-1]['met'])} positive checks met", flush=True)
    return rows


def faults(task, rows):
    """The lines that say the weights lean on things every attempt gets right. `rows` is read() as regrade saved it."""
    out = []
    positive = [i for i in task['items'] if i['weight'] > 0]
    total = sum(i['weight'] for i in positive) or 1
    whole = task.get('kind') == 'whole_film'
    if whole:
        unsaid = [i['id'] for i in positive if not isinstance(i.get('stated'), bool)]
        if unsaid:
            out.append(f"{', '.join(unsaid)}: no \"stated\": true or false. true when the brief gives the answer outright "
                       '(a frame, a number, a count, a name) so that meeting the check takes copying; false when the '
                       'builder has to judge how much is enough')
    stated = [i for i in positive if i.get('stated') is True]
    share = sum(i['weight'] for i in stated) / total
    if share > STATED:
        out.append(f"{share:.0%} of the positive points sit on checks the brief answers outright "
                   f"({', '.join(i['id'] for i in stated)}); at most {STATED:.0%}. Merge the ones about one subject into one "
                   'check with every part required, so that following the brief is scored once')
    rows = rows or []
    if whole and len(rows) < ENOUGH:
        out.append(f'{len(rows)} blind build(s) and solver result(s) read; the share of points every attempt earns needs '
                   f'{ENOUGH} (builds/ and solver_runs/ graded on the current checks, then regrade)')
    ids = [i['id'] for i in positive if all(i['id'] in r['met'] for r in rows)]
    weight = {i['id']: i['weight'] for i in positive}
    if len(rows) >= ENOUGH:
        every = [k for k in ids if all(r['met'][k] for r in rows)]
        got = sum(weight[k] for k in every) / total
        if got > FLOOR:
            out.append(f"every one of the {len(rows)} attempts meets {', '.join(every)}: {got:.0%} of the positive points, "
                       f"at most {FLOOR:.0%}. These points tell no attempt from another. Merge the ones that are one "
                       'decision or one subject into one check with every part required')
    if len(rows) >= ENOUGH_TOGETHER:
        groups = {}
        for k in ids:
            groups.setdefault(tuple(r['met'][k] for r in rows), []).append(k)
        by_id = {i['id']: i for i in positive}
        for answers, group in groups.items():
            open_ = [k for k in group if not str(by_id[k].get('apart') or '').strip()]
            if min(sum(answers), len(answers) - sum(answers)) >= 2 and len(group) >= TOGETHER and open_:
                out.append(f"{', '.join(group)} answer the same as one another on every one of the {len(rows)} attempts "
                           f"({sum(answers)} met, {len(answers) - sum(answers)} not): one decision counted {len(group)} times? "
                           'Merge them into one check with parts, or say on each why it is its own thing '
                           f"(\"apart\": \"<why>\"; missing on {', '.join(open_)})")
    return out


def report(task, rows):
    """A few lines for regrade's report: the stated share, the floor and the checks no attempt meets."""
    positive = [i for i in task['items'] if i['weight'] > 0]
    total = sum(i['weight'] for i in positive) or 1
    L = ['## The share of points earned without skill', '']
    stated = [i for i in positive if i.get('stated') is True]
    L.append(f"- Checks the brief answers outright: {len(stated)}, {sum(i['weight'] for i in stated) / total:.0%} of the "
             f"positive points (at most {STATED:.0%}).")
    if rows:
        ids = [i for i in positive if all(i['id'] in r['met'] for r in rows)]
        every = [i for i in ids if all(r['met'][i['id']] for r in rows)]
        none = [i for i in ids if not any(r['met'][i['id']] for r in rows)]
        L.append(f"- Met by every one of the {len(rows)} attempts: {', '.join(i['id'] for i in every) or 'none'}, "
                 f"{sum(i['weight'] for i in every) / total:.0%} of the positive points (at most {FLOOR:.0%}).")
        L.append(f"- Met by no attempt: {', '.join(i['id'] for i in none) or 'none'}, "
                 f"{sum(i['weight'] for i in none) / total:.0%} of the positive points. A check nobody meets is hard or "
                 'is wrong: look at its readings on the attempts before trusting it.')
    else:
        L.append('- No blind build or solver result read yet.')
    for line in faults(task, rows):
        L.append(f'- NOT YET: {line}')
    return L + ['']


def saved(task):
    """The attempts as the last regrade read them, or None when there is no regrade."""
    try:
        return json.loads((task['_dir'] / 'examples' / 'regrade.json').read_text(encoding='utf-8')).get('attempts')
    except (OSError, ValueError):
        return None
