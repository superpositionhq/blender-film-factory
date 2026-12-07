"""Whether a task is ready for a real solver run or an export: the rules of the writing skill that rest on saved work.

  the person has answered a ladder for every positive check     selftest/ladders/<check>/answers.json
  every error check has fired on something made to trip it      selftest/keep/<check>/grade/grade.json, or any judged clip
  every saved result was graded again after the last change     examples/regrade.json, made on the task as it stands,
                                                                with no check disagreeing with the person on its thing

`not_ready(task, base)` gives the lines that are not yet so; an empty list means ready. `base` is the proof of the
task as it stands (check.prove). Nothing here runs Blender."""
import json


def _json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def ladder_answered(folder):
    """A ladder page answered: answers.json (tools/ask-page.py) has a ladder with every step marked."""
    a = _json(folder / 'answers.json')
    if not isinstance(a, dict):
        return False
    return any(isinstance(v, dict) and v.get('marks') and all(m in ('yes', 'no') for m in v['marks']) for v in a.values())


def _fired(grade, check_id):
    return any(i['id'] == check_id and (i.get('hit') or 0) > 0 for i in (grade or {}).get('items') or [])


def not_ready(task, base):
    d = task['_dir']
    out = []
    positive = [i['id'] for i in task['items'] if i['weight'] > 0]
    for i in task['items']:
        if i['weight'] > 0:
            if not ladder_answered(d / 'selftest' / 'ladders' / i['id']):
                out.append(f"{i['id']}: the person has not answered its ladder (selftest/ladders/{i['id']}/answers.json): "
                           'the reference with only this thing changed in steps, each step asked about this thing')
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
    r = _json(d / 'examples' / 'regrade.json')
    if r is None or r.get('proved') != base.get('proved'):
        out.append('the saved results were not graded again since the last change to a check, a pass mark, a measure or '
                   'a scene: run regrade')
    elif r.get('disagreements'):
        out.append(f"{r['disagreements']} saved result(s) where a check disagrees with the person on its thing "
                   '(examples/REGRADE.md)')
    return out
