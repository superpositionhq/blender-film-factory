"""Whether a task is ready for a real solver run or an export: the rules of the writing skill that rest on saved work.

  the person has answered a ladder for every positive check     selftest/ladders/<check>/answers.json
    in a whole-film task, two kinds of check need no ladder of their own: "mark": "fact" (a fact of the film, which
    must have failed on a broken copy) and "mark_from": "<task>/<check>" (the person's answered ladder in a subject
    task of the film, with carried.json showing the mark still sits where they put it)
    every step of a ladder is read on its own check (grade --only is enough); the steps either side of the pass
    mark are graded in full, and no other check may change its answer between them
  every error check has fired on something made to trip it      selftest/keep/<check>/grade/grade.json, or any judged clip
  every saved result was graded again after the last change     examples/regrade.json, made on the task as it stands,
                                                                with no check disagreeing with the person on its thing

  the weights do not lean on what every attempt gets right       share.py: the checks the brief answers outright,
                                                                the checks every blind build and solver result meets,
                                                                and checks that always answer together, read by regrade

`not_ready(task, base)` gives the lines that are not yet so; an empty list means ready. `base` is the proof of the
task as it stands (check.prove). Nothing here runs Blender."""
import json


def _json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def ladder_answered(folder):
    """A ladder page answered: answers.json (tools/ask-page.py) has a cut-off, or an older row with every step
    marked. "I can't see a difference along this row", "all of them" and "none of them" are not answers: the row has
    to be rebuilt or extended until one step passes and another fails."""
    a = _json(folder / 'answers.json')
    if not isinstance(a, dict):
        return False
    def given(v):
        if not isinstance(v, dict):
            return False
        if v.get('marks'):                                  # the older row: every step marked yes or no
            return all(m in ('yes', 'no') for m in v['marks'])
        ans = v.get('answer')                               # a cut-off is a step's place. "all" and "none" are
        return isinstance(ans, int) and not isinstance(ans, bool) and ans >= 1    # not: the row must be extended
    return any(given(v) for v in a.values())


def ladder_steps(d, check_id):
    """The steps of a check's ladder, in order: selftest/ladders/<check>/steps.json names the examples. Each step
    is {name, own, full}: `own` is this check's reading on it, from its full grade (grade.json) or from a reading
    of this check alone (reading.json, `grade --only`); `full` is the full grade when there is one. None when a
    step has neither."""
    names = _json(d / 'selftest' / 'ladders' / check_id / 'steps.json')
    if not isinstance(names, list):
        return None
    out = []
    for n in names:
        full = _json(d / 'examples' / '_grade' / str(n) / 'grade.json')
        src = full or _json(d / 'examples' / '_grade' / str(n) / 'reading.json')
        own = next((i for i in (src or {}).get('items') or [] if i['id'] == check_id), None)
        if own is None:
            return None
        out.append(dict(name=str(n), own=own, full=full))
    return out


def ladder_faults(task, check_id, steps):
    """A part of the check that reads the same on every step is not reading the thing the ladder changes. Another
    check that is lost on a step this check accepts reads this thing too, or a step changed more than one thing."""
    out = []
    own = [s['own'] for s in steps]
    # Every step is read on its own check. Only the steps either side of the mark are graded in full: that is
    # where a result's score is decided, so that is where no other check may move.
    cross = [k for k in range(len(own) - 1) if bool(own[k].get('passed')) != bool(own[k + 1].get('passed'))]
    for k in cross:
        for s in steps[k:k + 2]:
            if s['full'] is None:
                out.append(f"{check_id}: the step {s['name']} sits beside its pass mark and has no full grade: grade "
                           f"it without --only into examples/_grade/{s['name']}, so the other checks are read on it")
    # Other checks are looked at only on the steps this check accepts. A step it turns down is turned down
    # already: that a second check also leaves it (one honest change often has two visible effects, and a mark
    # set with no margin is easily crossed) costs a result nothing it had. A step this check accepts and another
    # check does not is the fault: a result that is right about this thing loses points for it elsewhere.
    kept = [(s['name'], {i['id']: i for i in s['full'].get('items') or []}) for s, o in zip(steps, own)
            if s['full'] is not None and o.get('passed')]
    parts = [o.get('parts') or [dict(id=check_id, value=o.get('value'))] for o in own]
    for k in range(min(len(p) for p in parts)):
        values = [json.dumps(p[k].get('value'), sort_keys=True) for p in parts]
        if len(set(values)) == 1:
            out.append(f"{parts[0][k].get('id') or check_id}: reads the same on every step of its own ladder: it is not "
                       'reading the thing the ladder changes. Take it out of the check')
    if len({bool(o.get('passed')) for o in own}) == 1:
        out.append(f"{check_id}: gives the same answer on every step of its ladder: the ladder does not cross its mark")
    for i in task['items']:
        if i['id'] == check_id:
            continue
        lost = [name for name, r in kept if i['id'] in r and
                (not r[i['id']].get('passed') if i['weight'] > 0 else (r[i['id']].get('hit') or 0) > 0)]
        if lost:
            out.append(f"{i['id']}: {'not met' if i['weight'] > 0 else 'fires'} on {', '.join(lost)}, which {check_id} accepts: "
                       'the two read one thing between them, the step changed more than one thing, or the mark of '
                       f"{i['id']} sits too close to what that step shows")
    return out


def _fired(grade, check_id):
    return any(i['id'] == check_id and (i.get('hit') or 0) > 0 for i in (grade or {}).get('items') or [])


def not_ready(task, base):
    d = task['_dir']
    out = []
    positive = [i['id'] for i in task['items'] if i['weight'] > 0]
    whole = task.get('kind') == 'whole_film'
    for i in task['items']:
        if i['weight'] > 0 and whole and i.get('mark') == 'fact':
            # a fact of the film (five shots, in order): nothing for the person to place a mark on. It still has to
            # be seen to fail: a copy of the reference with that one fact broken.
            own = _json(d / 'selftest' / 'keep' / i['id'] / 'grade' / 'grade.json')
            got = next((x for x in (own or {}).get('items') or [] if x['id'] == i['id']), None)
            if got is None or got.get('passed'):
                out.append(f"{i['id']}: a fact check has never failed on anything: grade a copy of the reference with "
                           f"that one fact broken into selftest/keep/{i['id']}/grade")
            continue
        if i['weight'] > 0 and whole and i.get('mark_from'):
            # the person placed this mark in a subject task of the film, on a check that reads the same thing
            src = str(i['mark_from']).split('/')
            if len(src) != 2 or not ladder_answered(d.parent / src[0] / 'selftest' / 'ladders' / src[1]):
                out.append(f"{i['id']}: mark_from {i['mark_from']!r} is not an answered ladder of a task of this film "
                           '(<task folder>/<check>): make this check its own ladder')
            if not _json(d / 'selftest' / 'ladders' / i['id'] / 'carried.json'):
                out.append(f"{i['id']}: no record that the mark still sits where the person put it "
                           f"(selftest/ladders/{i['id']}/carried.json: this check's reading on the steps either side of "
                           'their cut-off, read here)')
            continue
        if i['weight'] > 0:
            if not ladder_answered(d / 'selftest' / 'ladders' / i['id']):
                out.append(f"{i['id']}: the person has not answered its ladder (selftest/ladders/{i['id']}/answers.json): "
                           'the reference with only this thing changed in steps, each step asked about this thing')
            order = _json(d / 'selftest' / 'ladders' / i['id'] / 'order.json')
            if not (isinstance(order, dict) and order.get('ordered') is True):
                out.append(f"{i['id']}: no record that viewers could put its ladder's steps in order "
                           f"(selftest/ladders/{i['id']}/order.json with \"ordered\": true): a row nobody can order is "
                           'not shown to the person')
            steps = ladder_steps(d, i['id'])
            if steps is None or len(steps) < 3:
                out.append(f"{i['id']}: its ladder is not listed and graded (selftest/ladders/{i['id']}/steps.json: the "
                           'example names in order, each graded under examples/_grade/)')
            else:
                out += ladder_faults(task, i['id'], steps)
            continue
        own = _json(d / 'selftest' / 'keep' / i['id'] / 'grade' / 'grade.json')
        if own is not None:
            if not _fired(own, i['id']):
                out.append(f"{i['id']}: its broken copy (selftest/keep/{i['id']}) does not trip it")
            moved = [x['id'] for x in own.get('items') or [] if x['id'] in positive and not x.get('passed')]
            if moved:
                out.append(f"{i['id']}: its broken copy also fails {', '.join(moved)}: more than one thing was changed, "
                           'or those checks read what this error protects')
            continue
        graded = (d / 'examples' / '_grade').glob('*/grade.json') if (d / 'examples' / '_grade').is_dir() else []
        if not any(_fired(_json(g), i['id']) for g in graded):
            out.append(f"{i['id']}: this error has never fired on anything: grade a copy of the reference with that one "
                       f"thing broken into selftest/keep/{i['id']}/grade")
    if whole:
        from . import otherways
        out += otherways.faults(task, base)
    r = _json(d / 'examples' / 'regrade.json')
    if r is None or r.get('proved') != base.get('proved'):
        out.append('the saved results were not graded again since the last change to a check, a pass mark, a measure or '
                   'a scene: run regrade')
    elif r.get('disagreements'):
        out.append(f"{r['disagreements']} saved result(s) where a check disagrees with the person on its thing "
                   '(examples/REGRADE.md)')
    from . import share
    out += share.faults(task, (r or {}).get('attempts'))
    return out
