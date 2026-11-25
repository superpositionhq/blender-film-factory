"""Can the checker see what a reviewer saw.

A reviewer's report on a released film is split into notes (by a person or an agent session:
tools/task_check/skills/checker-from-review/SKILL.md). Each note names the field that should read the problem. This command measures the
film once with every field and, per note, sets the field's value on what the reviewer flagged beside its value on
everything comparable in the same film (the same probe, the same shot and moment, other things). A field that reads
the flagged thing no differently from the rest does not see the problem, whatever it is called.

Nothing here judges taste and nothing changes the film. Output: <out>/cover.json, <out>/SHEET.md and <out>/SHEET.html (the same rows with the frames, the
flagged thing boxed and enlarged): the page the owner signs off before a new field is merged.

notes.json (`film-review-notes/1`):
  {"film": "<slug>", "stars": 2, "decision": "send_back",
   "notes": [{"id": "N01", "section": 2, "quote": "<the reviewer's words>",
              "shot": 1, "at": "start|mid|end|span" (both optional),
              "flagged": ["<object name>", ...]   ([] when the note is about a whole shot),
              "right": ["<object name>", ...]     (what the reviewer said gets it right; optional),
              "placement": "existing | new_field | new_probe | open",
              "probe": "<query id>", "field": "<field>", "index": 2 (for a list field), "better": "higher | lower",
              "beside": "others" (the default: other things in the same shot and moment) | "itself" (the same
                        thing in the film's other shots and moments: for a note about one moment or one shot),
              "among": ["<object name>", ...]     (optional: the only things worth setting it beside),
              "anchors": {"bad": {"what": "<a built shape that has the problem>", "value": 0.01},
                          "good": {"what": "<a built shape that does not>", "value": 0.4}}
                         (optional: the field's readings on the built scene of the probe tests. With anchors the
                          flagged thing is placed between them instead of beside the rest of the film: for a fault
                          the whole film shares, or one that falls short of the script and not of anything in it),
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
        per = 'per object' if any('name' in r for r in rows or []) else 'per shot' if any('shot' in r for r in rows or []) else 'once per film'
        ats = sorted({str(r['at']) for r in rows or [] if 'at' in r})
        per += f', in every shot at {"/".join(ats)}' if ats else ', not per shot' if per == 'per object' else ''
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
    """The field on what was flagged, on what was called right, and on what it is fair to set it beside."""
    rows = (probe.get('rows') or {}).get(note['probe']) or []
    f, idx = note['field'], note.get('index')
    per_object = any('name' in r for r in rows)
    placed = any('shot' in r for r in rows)
    flagged, right, among = set(note.get('flagged') or []), set(note.get('right') or []), set(note.get('among') or [])
    at, shot, itself = note.get('at'), note.get('shot'), note.get('beside') == 'itself'

    def here(r):
        return (shot is None or 'shot' not in r or r['shot'] == shot) and (at is None or 'at' not in r or r['at'] == at)

    parent = {r['name']: r.get('parent') for r in (probe.get('rows') or {}).get('object') or []}

    def family(a, b):                                            # the same thing, a part of it, or what it is part of
        for x, y in ((a, b), (b, a)):
            while x:
                if x == y:
                    return True
                x = parent.get(x)
        return False

    has_parts = {p for p in parent.values() if p}
    groups = dict(flagged=[], right=[], rest=[])
    for r in rows:
        v = value(r, f, idx)
        if v is None or r.get('in_frame', True) is False:
            continue
        if per_object and not itself and r.get('name') not in flagged | right | among and \
                (r.get('name') in has_parts or any(family(r.get('name'), n) for n in flagged | right)):
            continue                                             # a thing and its parts are one reading, not several
        label = ' '.join(str(x) for x in (r.get('name'), f"shot {r['shot']}" if 'shot' in r else None, r.get('at')) if x)
        name = r.get('name')
        if per_object and not itself:                            # this thing beside the other things, same shot and moment
            if not here(r) or (among and name not in flagged | right | among):
                continue
            which = 'flagged' if name in flagged else 'right' if name in right else 'rest'
        elif per_object:                                         # this thing here beside itself everywhere else
            if name not in flagged:
                continue
            which = 'flagged' if here(r) and (shot is not None or at is not None) else 'rest'
        else:                                                    # a whole-shot field: this shot or moment beside the others
            which = 'flagged' if here(r) and (shot is not None or at is not None) else 'rest'
        groups[which].append((label, v))
    res = dict(flagged=groups['flagged'], right=groups['right'], rest_count=len(groups['rest']),
               beside='itself, in the other shots and moments' if itself and per_object else
                      'the other things in the same shot and moment' if per_object else 'the other shots and moments')
    rest = [v for _, v in groups['rest']]
    if rest:
        res.update(rest_low=min(rest), rest_median=statistics.median(rest), rest_high=max(rest))
        if note.get('better') in ('higher', 'lower'):            # who else reads badly, who reads best: is it who the sentence predicts
            ranked = sorted(groups['rest'], key=lambda lv: lv[1], reverse=note['better'] == 'lower')
            res['near_worst'], res['best'] = ranked[:5], ranked[-3:][::-1]
    read = {lab.split(' shot ')[0] for lab, _ in groups['flagged'] + groups['right']}
    res['unread'] = sorted(n for n in flagged | right if per_object and n not in read)
    anchors = note.get('anchors') or {}
    if groups['flagged'] and moved.is_num((anchors.get('bad') or {}).get('value')) and moved.is_num((anchors.get('good') or {}).get('value')):
        bad, good = anchors['bad']['value'], anchors['good']['value']
        res['anchors'] = anchors

        def along(v):                                            # 0 at the good shape, 1 at the bad one
            return (v - good) / (bad - good) if bad != good else 0.0

        def side(v):
            return 'bad' if along(v) >= 0.5 else 'good'
        fl = [along(v) for _, v in groups['flagged']]
        right_good = all(side(v) == 'good' for _, v in groups['right'])
        res['along'] = [round(x, 3) for x in fl]
        if rest:
            res['rest_bad_share'] = round(sum(1 for v in rest if side(v) == 'bad') / len(rest), 3)
        tail = ('' if not groups['right'] else '; everything called right lies nearer the good one' if right_good
                else '; something the reviewer called right lies nearer the bad one')
        if rest:
            tail += (f". {res['rest_bad_share']:.0%} of the {len(rest)} other readings in the film also lie nearer the bad one"
                     + (': either the whole film has the fault or the good shape is set too far away' if res['rest_bad_share'] > 0.5 else ''))
        if bad == good or not right_good or min(fl) < 0.15:
            res['separates'] = False
            res['why'] = ('the two built shapes read the same' if bad == good else
                          'a flagged reading lies at the built shape that does not have the problem' if min(fl) < 0.15 else
                          'the flagged readings are no nearer the bad shape than what was called right') + tail
        elif min(fl) >= 0.5:
            res['separates'] = True
            res['why'] = 'every flagged reading lies nearer the built shape that has the problem' + tail
        else:                                                    # the field reads it; the pass mark is not ours to set
            res['separates'] = None
            res['why'] = (f'the flagged reading lies {min(fl):.0%} of the way from the good shape to the bad one: the field '
                          'reads the fault, and where the pass mark sits is the reviewer\'s to say' + tail)
        return res
    if not groups['flagged']:
        res.update(separates=None, why='nothing flagged was measured here (wrong shot, moment or name, out of frame, or a '
                                       'note with no shot or moment set beside itself)')
        return res
    if not rest:
        res.update(separates=None, why='nothing comparable in this film to set it beside' if placed or per_object else
                                       'the field is read once per film, so one film cannot show it: only a built scene can')
        return res
    if len(set(rest)) < 5:
        res.update(separates=None, why=f'only {len(set(rest))} different comparable reading(s): too few for one film to show it. '
                                       'Give anchors from a built scene')
        return res
    fl = [v for _, v in groups['flagged']]
    better = note.get('better')
    if better in ('higher', 'lower'):
        mildest = max(fl) if better == 'higher' else min(fl)     # every flagged reading has to stand apart, not just one
        beat = sum(1 for v in rest if (v > mildest if better == 'higher' else v < mildest)) / len(rest)
        res['rest_better_share'] = round(beat, 3)
        rv = [v for _, v in groups['right']]
        right_ok = all((v > mildest if better == 'higher' else v < mildest) for v in rv)
        res['separates'] = bool(beat >= 0.8 and right_ok)
        res['why'] = (f'{beat:.0%} of the {len(rest)} comparable readings are better than '
                      + ('the flagged one' if len(fl) == 1 else f'every one of the {len(fl)} flagged readings')
                      + ('' if not rv else '; everything called right reads better' if right_ok
                         else '; something the reviewer called right reads no better than what they flagged'))
    else:
        mid = statistics.median(fl)
        below = sum(1 for v in rest if v < mid) / len(rest)
        res['rest_below_share'] = round(below, 3)
        res['separates'] = bool(below <= 0.1 or below >= 0.9)
        res['why'] = f'the flagged reading sits above {below:.0%} of the {len(rest)} comparable readings (no "better" direction given)'
    return res


def views(note, probe, pics):
    """The frames a note is about: [{file, frame, shot, at, boxes: [{name, box, role}]}], at most three."""
    flagged, right = set(note.get('flagged') or []), set(note.get('right') or [])
    shot, at = note.get('shot'), note.get('at')
    frames = {}
    rows = (probe.get('rows') or {})
    for r in rows.get('subject') or []:
        if r.get('name') in flagged | right and r.get('in_frame') and r.get('box') and \
                (shot is None or r.get('shot') == shot) and (at is None or r.get('at') == at):
            v = frames.setdefault(r['frame'], dict(frame=r['frame'], shot=r.get('shot'), at=r.get('at'), boxes=[]))
            v['boxes'].append(dict(name=r['name'], box=r['box'], role='flagged' if r['name'] in flagged else 'right'))
    if not flagged:
        for r in rows.get('picture') or []:
            if (shot is None or r.get('shot') == shot) and (at is None or r.get('at') == at):
                frames.setdefault(r['frame'], dict(frame=r['frame'], shot=r.get('shot'), at=r.get('at'), boxes=[]))
    out = []
    for f in sorted(frames, key=lambda f: (-sum(b['role'] == 'flagged' for b in frames[f]['boxes']), f)):
        hit = sorted(pics.glob(f'picture_*_{f}.png'), key=lambda p: len(p.name))
        if hit:
            out.append(dict(frames[f], file=hit[0].name))
    return out[:3]


def page(film, source, notes, results, pics):
    """SHEET.html: the same rows as SHEET.md with the frames, the flagged thing boxed and enlarged. The pictures are
    inside the file, so it opens anywhere."""
    import base64
    import html
    e = html.escape
    files = sorted({v['file'] for r in results for v in r.get('views') or []})
    pic = {f: f'p{k}' for k, f in enumerate(files)}
    embedded = ''.join(f".{pic[f]}{{background-image:url(data:image/png;base64,{base64.b64encode((pics / f).read_bytes()).decode()})}}"
                       for f in files)
    css = ('body{font:15px/1.5 system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:24px 16px;background:#1f1f1f;color:#eee}'
           'h1{font-size:22px}h2{font-size:17px;margin:40px 0 6px;border-top:1px solid #444;padding-top:18px}'
           'blockquote{margin:6px 0 12px;padding:8px 14px;border-left:3px solid #999;background:#2a2a2a;font-size:17px}'
           'table{border-collapse:collapse;margin:10px 0}td{padding:3px 12px 3px 0;border-bottom:1px solid #3a3a3a}'
           '.views{display:flex;flex-wrap:wrap;gap:12px;margin:10px 0}.v{position:relative;width:520px;max-width:100%}'
           '.v{aspect-ratio:16/9;background-size:100% 100%}.b{position:absolute;border:2px solid #ffb000;box-sizing:border-box}'
           '.b.right{border-color:#5ad;border-style:dashed}.cap{font-size:12px;color:#aaa}'
           '.z{width:200px;height:200px;background-repeat:no-repeat;border:2px solid #ffb000;image-rendering:pixelated}'
           '.yes{color:#8d8}.no{color:#f88}.maybe{color:#fc6}code{background:#333;padding:1px 5px;border-radius:3px}'
           '.d{margin-top:10px;color:#aaa}')
    out = [f'<!doctype html><meta charset="utf-8"><title>Review sheet: {e(film.name)}</title><style>{css}{embedded}</style>',
           f'<h1>Verifier changes proposed from a review: {e(film.name)}</h1>',
           f"<p>Scene measured: {e(source)}. Reviewer: {e(str(notes.get('stars', '?')))} star(s), {e(str(notes.get('decision', '?')))}. "
           'Orange box: what the reviewer flagged. Dashed blue: what they called right.</p>']
    for n, r in zip(notes['notes'], results):
        out.append(f"<h2>{e(str(n.get('id', '?')))} (section {e(str(n.get('section', '?')))})</h2><blockquote>{e(n.get('quote', ''))}</blockquote>")
        vs = r.get('views') or []
        if vs:
            out.append('<div class="views">')
            for v in vs:
                boxes = ''.join(f'<div class="b {b["role"]}" title="{e(b["name"])}" style="left:{b["box"][0]:.2%};top:{b["box"][1]:.2%};'
                                f'width:{b["box"][2] - b["box"][0]:.2%};height:{b["box"][3] - b["box"][1]:.2%}"></div>' for b in v['boxes'])
                out.append(f'<div><div class="v {pic[v["file"]]}">{boxes}</div>'
                           f'<div class="cap">shot {v.get("shot")} {v.get("at") or ""}, frame {v["frame"]}</div></div>')
                for b in [b for b in v['boxes'] if b['role'] == 'flagged'][:1]:      # the flagged thing, enlarged
                    x0, y0, x1, y1 = b['box']
                    w, h = max(x1 - x0, 0.02) * 1.6, max(y1 - y0, 0.02) * 1.6
                    side = max(w * 16 / 9, h)                                          # a square of the frame, in frame heights
                    zw, zh = 200 / (side * 9 / 16), 200 / side
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    out.append(f'<div><div class="z {pic[v["file"]]}" style="background-size:{zw:.0f}px {zh:.0f}px;'
                               f'background-position:{100 - cx * zw:.0f}px {100 - cy * zh:.0f}px"></div><div class="cap">{e(b["name"])}, enlarged</div></div>')
            out.append('</div>')
        if r['problems']:
            out.append('<p class="no">Not measured yet: ' + e('; '.join(r['problems'])) + '</p>')
        if n.get('placement') == 'open':
            out.append('<p class="maybe"><b>Open.</b> No measurement holds yet.</p>')
        else:
            kind = {'existing': 'A field the checker already has', 'new_field': 'A new field on an existing probe',
                    'new_probe': 'A new probe'}.get(n.get('placement'), '?')
            out.append(f"<p><b>{kind}:</b> <code>{e(str(n.get('probe')))}.{e(str(n.get('field')))}</code>"
                       + (f", {e(n['better'])} is better" if n.get('better') else '')
                       + f". <b>{'Direct' if n.get('quality') == 'direct' else 'Stand-in'}.</b><br>{e(n.get('measures', ''))}</p>")
        c = r.get('contrast')
        if c:
            out.append('<table>')
            for word, group in (('flagged', c['flagged']), ('called right', c['right'])):
                out += [f'<tr><td><b>{word}:</b> {e(lab)}</td><td>{show(v)}</td></tr>' for lab, v in group[:6]]
                if len(group) > 6:
                    vals = [v for _, v in group[6:]]
                    out.append(f'<tr><td>{word}: {len(vals)} more</td><td>{show(min(vals))} to {show(max(vals))}</td></tr>')
            if c.get('anchors'):
                out += [f"<tr><td>built to have the problem: {e(c['anchors']['bad'].get('what', ''))}</td><td>{show(c['anchors']['bad']['value'])}</td></tr>",
                        f"<tr><td>built not to have it: {e(c['anchors']['good'].get('what', ''))}</td><td>{show(c['anchors']['good']['value'])}</td></tr>"]
            if c['rest_count']:
                out.append(f"<tr><td>{c['rest_count']} readings of {e(c['beside'])}</td><td>{show(c['rest_low'])} to {show(c['rest_high'])}, middle {show(c['rest_median'])}</td></tr>")
            out.append('</table>')
            if c.get('near_worst'):
                out.append('<p>Reads nearly as badly: ' + e(', '.join(f'{lab} ({show(v)})' for lab, v in c['near_worst']))
                           + '.<br>Reads best: ' + e(', '.join(f'{lab} ({show(v)})' for lab, v in c['best'])) + '.</p>')
            cls, verdict = {True: ('yes', 'The field sees it'), False: ('no', 'The field does not see it'),
                            None: ('maybe', 'Not settled by this film')}[c['separates']]
            out.append(f'<p class="{cls}"><b>{verdict}:</b> {e(c["why"])}.</p>')
        if n.get('misleads'):
            out.append(f"<p>Where it would mislead: {e(n['misleads'])}</p>")
        if n.get('tried'):
            out.append('<ul>' + ''.join(f"<li>tried <code>{e(str(t.get('probe')))}.{e(str(t.get('field')))}</code>: {e(t.get('dropped', ''))}</li>"
                                         for t in n['tried']) + '</ul>')
        out.append('<p class="d">Decision: accept / change / reject</p>')
    return '\n'.join(out) + '\n'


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
            for word, group in (('**flagged:**', c['flagged']), ('called right:', c['right'])):
                out += [f'| {word} {lab} | {show(v)} |' for lab, v in group[:6]]
                if len(group) > 6:
                    vals = [v for _, v in group[6:]]
                    out.append(f'| {word} {len(vals)} more | {show(min(vals))} to {show(max(vals))} |')
            if c.get('anchors'):
                out += [f"| built to have the problem: {c['anchors']['bad'].get('what', '')} | {show(c['anchors']['bad']['value'])} |",
                        f"| built not to have it: {c['anchors']['good'].get('what', '')} | {show(c['anchors']['good']['value'])} |"]
            if c['rest_count']:
                out.append(f"| {c['rest_count']} readings of {c['beside']} | {show(c['rest_low'])} to {show(c['rest_high'])}, middle {show(c['rest_median'])} |")
            if c.get('unread'):
                out += ['', f"No reading here for: {', '.join(c['unread'])} (an object with no shape of its own: name its parts)."]
            if c.get('near_worst'):
                out += ['', 'Reads nearly as badly: ' + ', '.join(f'{lab} ({show(v)})' for lab, v in c['near_worst']) + '.',
                        'Reads best: ' + ', '.join(f'{lab} ({show(v)})' for lab, v in c['best']) + '.']
            verdict = {True: 'The field sees it', False: 'The field does not see it', None: 'Not settled by this film'}[c['separates']]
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
    probe = moved.measure_scene(blend, out / 'measured' / tag, width, film, fresh, keep=True)   # the stills stay, to be looked at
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
        r['views'] = views(n, probe, out / 'measured' / tag)
        results.append(r)
    (out / 'cover.json').write_text(json.dumps(dict(schema=SCHEMA, film=film.name, scene=tag, width=width, results=results),
                                               indent=1, ensure_ascii=False), encoding='utf-8')
    (out / 'SHEET.md').write_text(sheet(film, f'{blend.name} ({tag})', notes, results), encoding='utf-8')
    (out / 'SHEET.html').write_text(page(film, f'{blend.name} ({tag})', notes, results, out / 'measured' / tag), encoding='utf-8')
    unfinished = 0
    for n, r in zip(notes['notes'], results):
        c = r.get('contrast') or {}
        state = 'OPEN' if n.get('placement') == 'open' else 'NOT MEASURED: ' + '; '.join(r['problems']) if r['problems'] else \
            {True: 'sees it', False: 'does NOT see it', None: 'not shown'}[c.get('separates')] + f" ({c.get('why')})"
        unfinished += n.get('placement') == 'open' or bool(r['problems']) or c.get('separates') is not True
        print(f"{n.get('id')}: {n.get('probe', '-')}.{n.get('field', '-')}: {state}"
              + (f" [no reading for {', '.join(c['unread'])}: name its parts]" if c.get('unread') else ''))
    print(out / 'SHEET.html')
    print(out / 'SHEET.md')
    return 3 if unfinished else 0


def decide(out, answers):
    """Record the owner's yes or no per note (<out>/decisions.json) and say which fields stay and which go."""
    out = Path(out).resolve()
    notes = {n['id']: n for n in json.loads((out / 'notes.json').read_text(encoding='utf-8'))['notes']}
    saved = out / 'decisions.json'
    decisions = json.loads(saved.read_text(encoding='utf-8')) if saved.is_file() else {}
    for a in answers:
        nid, _, rest = a.partition('=')
        word, _, comment = rest.partition(':')
        if nid not in notes or word not in ('yes', 'no'):
            raise SystemExit(f'{a}: write <note id>=yes or <note id>=no, optionally followed by :<a comment>; notes: {", ".join(notes)}')
        decisions[nid] = dict(decision=word, comment=comment, probe=notes[nid].get('probe'), field=notes[nid].get('field'),
                              placement=notes[nid].get('placement'), quote=notes[nid].get('quote'))
    saved.write_text(json.dumps(decisions, indent=1, ensure_ascii=False), encoding='utf-8')
    new = ('new_field', 'new_probe')
    keep = sorted({f"{d['probe']}.{d['field']}" for d in decisions.values() if d['decision'] == 'yes' and d['placement'] in new})
    drop = sorted({f"{d['probe']}.{d['field']}" for d in decisions.values() if d['decision'] == 'no' and d['placement'] in new} - set(keep))
    waiting = [i for i in notes if i not in decisions]
    print(f"approved, new: {', '.join(keep) or 'none'}")
    print(f"approved, already in the checker: {', '.join(sorted(i for i, d in decisions.items() if d['decision'] == 'yes' and d['placement'] == 'existing')) or 'none'}")
    print(f"refused, take the code out: {', '.join(drop) or 'none'}")
    print(f"no answer yet: {', '.join(waiting) or 'none'}")
    return 3 if waiting else 0
