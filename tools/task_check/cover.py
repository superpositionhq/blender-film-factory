"""Can the checker see what a reviewer saw.

A reviewer's report on a released film is split into notes (by a person or an agent session:
tools/task_check/skills/checker-from-review/SKILL.md). Each note names the field that should read the problem. This command measures the
film once with every field and, per note, sets the field's value on what the reviewer flagged beside its value on
everything comparable in the same film (the same probe, the same shot and moment, other things). A field that reads
the flagged thing no differently from the rest does not see the problem, whatever it is called.

Nothing here judges taste and nothing changes the film. Output: <out>/cover.json and <out>/SHEET.md, the page the
owner signs off before a new field is merged.

notes.json (`film-review-notes/1`):
  {"film": "<slug>", "stars": 2, "decision": "send_back",
   "notes": [{"id": "N01", "section": 2, "quote": "<the reviewer's words>",
              "shot": 1, "at": "start|mid|end|span" (both optional),
              "flagged": ["<object name>", ...]   ([] when the note is about a whole shot),
              "right": ["<object name>", ...]     (what the reviewer said gets it right; optional),
              "placement": "existing | new_field | new_probe | open",
              "probe": "<query id>", "field": "<field>", "index": 2 (for a list field), "better": "higher | lower",
              "measures": "<one plain sentence>", "quality": "direct | stand_in",
              "misleads": "<when the number passes but the picture is wrong, or a good film fails>",
              "tried": [{"probe": "...", "field": "...", "dropped": "<why>"}]}]}
"""
import json
import statistics
from pathlib import Path

from . import moved

SCHEMA = 'film-review-notes/1'
PLACEMENTS = ('existing', 'new_field', 'new_probe', 'open')
QUALITIES = ('direct', 'stand_in')


def scene_of(film, step, scene):
    if scene:
        return Path(scene).resolve(), 'scene'
    if step is not None:
        hits = sorted((film / '.local' / 'checkpoints').glob(f'{int(step):04d}-*.blend'))
        if not hits:
            raise SystemExit(f'no checkpoint for step {step} in {film / ".local" / "checkpoints"}')
        return hits[0], f'{int(step):04d}'
    released = film / 'out' / 'scene.blend'
    if not released.is_file():
        raise SystemExit(f'{released} is not there: the film is not released. Name a step (--step) or a file (--scene)')
    return released, 'released'


def value(row, field, index):
    v = row.get(field)
    if isinstance(v, list) and index is not None and 0 <= index < len(v):
        v = v[index]
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    return v if moved.is_num(v) else None


def listing(probe):
    """What a note may name: every query with its fields, and every object with the shots it is seen in."""
    out = ['Fields, by query (the name a note gives as "probe"):', '']
    for qid, rows in (probe.get('rows') or {}).items():
        fields = sorted({k for r in rows or [] for k in r if k not in moved.IDENTITY and k not in moved.IGNORE})
        per = 'per object' if any('name' in r for r in rows or []) else 'per shot' if any('shot' in r for r in rows or []) else 'once'
        out.append(f'{qid} ({len(rows or [])} rows, {per}): {", ".join(fields)}')
    seen = {}
    for r in (probe.get('rows') or {}).get('subject') or []:
        if r.get('in_frame'):
            seen.setdefault(r['name'], set()).add(r['shot'])
    out += ['', 'Objects, and the shots they are seen in:', '']
    names = sorted({r['name'] for r in (probe.get('rows') or {}).get('object') or []})
    out += [f'{n}: {", ".join(str(s) for s in sorted(seen.get(n, []))) or "no shot"}' for n in names]
    return '\n'.join(out)


def problems(note, probe):
    """What stops a note from being measured, in words."""
    out = []
    for k in ('id', 'quote', 'placement'):
        if not note.get(k):
            out.append(f'no "{k}"')
    if note.get('placement') not in PLACEMENTS:
        out.append(f'placement is one of {", ".join(PLACEMENTS)}: a note is never closed as not measurable')
    if note.get('placement') == 'open':
        if not note.get('tried'):
            out.append('an open note lists what was tried')
        return out
    for k in ('probe', 'field', 'measures', 'quality'):
        if not note.get(k):
            out.append(f'no "{k}"')
    if note.get('quality') and note['quality'] not in QUALITIES:
        out.append(f'quality is one of {", ".join(QUALITIES)}')
    rows = (probe.get('rows') or {}).get(note.get('probe'))
    if rows is None:
        out.append(f'no query "{note.get("probe")}" in the measured film: a new probe is added to moved.queries first')
    elif note.get('field') and not any(note['field'] in r for r in rows):
        out.append(f'no row of "{note["probe"]}" has a field "{note["field"]}": write it in tools/blender/task_probe.py first')
    names = {r['name'] for r in (probe.get('rows') or {}).get('object') or []}
    for n in (note.get('flagged') or []) + (note.get('right') or []):
        if n not in names:
            out.append(f'no object "{n}" in the film')
    return out


def contrast(note, probe):
    """The field on what was flagged, on what was called right, and on everything else comparable."""
    rows = (probe.get('rows') or {}).get(note['probe']) or []
    f, idx = note['field'], note.get('index')
    per_object = any('name' in r for r in rows)
    flagged, right = set(note.get('flagged') or []), set(note.get('right') or [])
    at = note.get('at')

    def here(r):
        return (note.get('shot') is None or 'shot' not in r or r['shot'] == note['shot']) and \
               (at is None or 'at' not in r or r['at'] == at) and r.get('in_frame', True) is not False

    groups = dict(flagged=[], right=[], rest=[])
    for r in rows:
        v = value(r, f, idx)
        if v is None:
            continue
        label = ' '.join(str(x) for x in (r.get('name'), f"shot {r['shot']}" if 'shot' in r else None, r.get('at')) if x)
        if per_object:
            if not here(r):
                continue
            which = 'flagged' if r.get('name') in flagged else 'right' if r.get('name') in right else 'rest'
        else:                                                    # a whole-shot field: the flagged shot beside the others
            mine = note.get('shot') is None or r.get('shot') == note['shot']
            if at is not None and 'at' in r and r['at'] != at:
                continue
            which = 'flagged' if mine and note.get('shot') is not None else 'rest'
        groups[which].append((label, v))
    res = dict(flagged=groups['flagged'], right=groups['right'], rest_count=len(groups['rest']))
    rest = [v for _, v in groups['rest']]
    if rest:
        res.update(rest_low=min(rest), rest_median=statistics.median(rest), rest_high=max(rest))
    if not groups['flagged']:
        res.update(separates=None, why='nothing flagged was measured here (wrong shot, moment or name, or out of frame)')
        return res
    fl = [v for _, v in groups['flagged']]
    better = note.get('better')
    worst = (min(fl) if better == 'higher' else max(fl)) if better else statistics.median(fl)
    if not rest:
        res.update(separates=None, why='nothing comparable to set it beside')
        return res
    if better in ('higher', 'lower'):
        beat = sum(1 for v in rest if (v > worst if better == 'higher' else v < worst)) / len(rest)
        res['rest_better_share'] = round(beat, 3)
        rv = [v for _, v in groups['right']]
        right_ok = all((v > worst if better == 'higher' else v < worst) for v in rv)
        res['separates'] = bool(beat >= 0.8 and right_ok)
        res['why'] = (f'{beat:.0%} of the {len(rest)} comparable readings are better than the flagged one'
                      + ('' if not rv else '; everything called right reads better' if right_ok
                         else '; something the reviewer called right reads no better than what they flagged'))
    else:
        below = sum(1 for v in rest if v < worst) / len(rest)
        res['rest_below_share'] = round(below, 3)
        res['separates'] = bool(below <= 0.1 or below >= 0.9)
        res['why'] = f'the flagged reading sits above {below:.0%} of the {len(rest)} comparable readings (no "better" direction given)'
    return res


def show(v):
    return moved.show(v) if v is not None else '-'


def sheet(film, source, notes, results):
    counts = {p: sum(1 for n in notes['notes'] if n.get('placement') == p) for p in PLACEMENTS}
    sees = sum(1 for r in results if r.get('contrast', {}).get('separates') is True)
    out = [f'# Verifier changes proposed from a review: {film.name}', '',
           f"Scene measured: {source}. Reviewer: {notes.get('stars', '?')} star(s), {notes.get('decision', '?')}.", '',
           f"{len(notes['notes'])} note(s): {counts['existing']} read by a field the checker already has, "
           f"{counts['new_field']} by a new field, {counts['new_probe']} by a new probe, {counts['open']} still open. "
           f"On {sees} the field reads the flagged thing apart from the rest of the film.", '',
           'Each note: the reviewer\'s words, the measurement, and its reading on what was flagged beside everything '
           'comparable in the same film. Mark each one accept, change or reject.', '']
    for n, r in zip(notes['notes'], results):
        out += [f"## {n.get('id', '?')} (section {n.get('section', '?')})", '', f"> {n.get('quote', '')}", '']
        if r['problems']:
            out += ['**Not measured yet:** ' + '; '.join(r['problems']), '']
        if n.get('placement') == 'open':
            out += ['**Open.** No measurement holds yet. Tried:', '']
        else:
            kind = {'existing': 'A field the checker already has', 'new_field': 'A new field on an existing probe',
                    'new_probe': 'A new probe'}.get(n.get('placement'), '?')
            out += [f"**{kind}:** `{n.get('probe')}.{n.get('field')}`"
                    + (f"[{n['index']}]" if n.get('index') is not None else '')
                    + (f", {n['better']} is better" if n.get('better') else '') + f". {'Direct' if n.get('quality') == 'direct' else 'Stand-in'}.", '',
                    f"What it measures: {n.get('measures', '')}", '']
        c = r.get('contrast')
        if c:
            out += ['| | Reading |', '|---|---|']
            out += [f'| **flagged:** {lab} | {show(v)} |' for lab, v in c['flagged']]
            out += [f'| called right: {lab} | {show(v)} |' for lab, v in c['right']]
            if c['rest_count']:
                out.append(f"| the other {c['rest_count']} comparable readings | {show(c['rest_low'])} to {show(c['rest_high'])}, middle {show(c['rest_median'])} |")
            verdict = {True: 'The field sees it', False: 'The field does not see it', None: 'Not shown'}[c['separates']]
            out += ['', f"**{verdict}:** {c['why']}.", '']
        if n.get('misleads'):
            out += [f"Where it would mislead: {n['misleads']}", '']
        for t in n.get('tried') or []:
            out.append(f"- tried `{t.get('probe')}.{t.get('field')}`: {t.get('dropped', '')}")
        out += ['' if n.get('tried') else None, 'Decision: accept / change / reject', '']
    return '\n'.join(x for x in out if x is not None) + '\n'


def run(film, notes_path=None, out=None, step=None, scene=None, width=320, fresh=False, list_only=False):
    film = Path(film).resolve()
    out = Path(out).resolve() if out else film.parent.parent / 'tasks' / film.name / 'review'    # never inside the film
    out.mkdir(parents=True, exist_ok=True)
    blend, tag = scene_of(film, step, scene)
    print(f'measuring {blend.name} ({tag})', flush=True)
    probe = moved.measure_scene(blend, out / 'measured' / tag, width, film, fresh)
    if probe.get('errors'):
        print('probe errors: ' + ', '.join(probe['errors']))
    if list_only or not notes_path:
        print(listing(probe))
        return 0
    notes = json.loads(Path(notes_path).read_text(encoding='utf-8'))
    results = []
    for n in notes.get('notes') or []:
        bad = problems(n, probe)
        r = dict(id=n.get('id'), problems=bad)
        if not bad and n.get('placement') != 'open':
            r['contrast'] = contrast(n, probe)
        results.append(r)
    (out / 'cover.json').write_text(json.dumps(dict(schema=SCHEMA, film=film.name, scene=tag, width=width, results=results),
                                               indent=1, ensure_ascii=False), encoding='utf-8')
    (out / 'SHEET.md').write_text(sheet(film, f'{blend.name} ({tag})', notes, results), encoding='utf-8')
    unfinished = 0
    for n, r in zip(notes['notes'], results):
        c = r.get('contrast') or {}
        state = 'OPEN' if n.get('placement') == 'open' else 'NOT MEASURED: ' + '; '.join(r['problems']) if r['problems'] else \
            {True: 'sees it', False: 'does NOT see it', None: 'not shown'}[c.get('separates')] + f" ({c.get('why')})"
        unfinished += n.get('placement') == 'open' or bool(r['problems']) or c.get('separates') is not True
        print(f"{n.get('id')}: {n.get('probe', '-')}.{n.get('field', '-')}: {state}")
    print(out / 'SHEET.md')
    return 3 if unfinished else 0
