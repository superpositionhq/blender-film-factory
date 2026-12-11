"""Measure a scene for a task and score it. The start and the reference are measured to prove the task; a
candidate scene is measured the same way and gets a reward."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import isolation, judge, tasks, verdict

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'machine' / 'lib'))
import bffroot  # noqa: E402

PROBE = REPO / 'tools' / 'blender' / 'task_probe.py'
RESULT_SCHEMA = 'film-task-check/1'
REDUCER_KEYS = ('field', 'agg', 'where', 'abs')


def plan(task, with_shots=True):
    """The probe's work for one scene: a query per measured item, a picture per judge shot."""
    queries, shots = [], []
    for i in task['items']:
        if 'measure' in i or 'parts' in i:
            for s in tasks.parts(i):
                queries.append({'id': s['id'], **{k: v for k, v in s['measure'].items() if k not in REDUCER_KEYS}})
        elif with_shots:
            for n, s in enumerate(i['judge']['shots'], 1):
                shots.append({'id': f"{i['id']}_{n}", **s})
    if with_shots:                              # one picture of the scene for the reviewer's card
        shots.append({'id': 'card', 'width': 960, **(task.get('card') or {})})
    return queries, shots


def _sha(*chunks):
    import hashlib
    h = hashlib.sha1()
    for c in chunks:
        h.update(c if isinstance(c, bytes) else str(c).encode('utf-8'))
        h.update(b'\0')
    return h.hexdigest()


def stamps(task, blend, exclude, queries):
    """One stamp per query: it changes when the scene file, the query, the code that reads it or the start's object
    names change, and only then. A measure of the task's own is stamped with its own file, every file in a
    subfolder of measures/ (shared code, such as measures/lib/) and any other measure file it names."""
    import re
    blend = Path(blend)
    st = blend.stat()
    scene = _sha(blend.resolve(), st.st_size, st.st_mtime_ns, json.dumps(exclude, sort_keys=True))
    probe_code = _sha(PROBE.read_bytes())
    folder = task['_dir'] / 'measures'
    shared = _sha(*[f.read_bytes() for f in sorted(folder.glob('*/**/*.py'))]) if folder.is_dir() else ''
    tops = {f.stem: f for f in folder.glob('*.py')} if folder.is_dir() else {}
    out = {}
    for q in queries:
        code = probe_code
        if q.get('probe') == 'script':
            f = task['_dir'] / (q.get('file') or '')
            text = f.read_text(encoding='utf-8', errors='replace') if f.is_file() else ''
            named = [tops[n].read_bytes() for n in sorted(tops) if tops[n] != f and re.search(rf'\b{re.escape(n)}\b', text)]
            code = _sha(probe_code, text, shared, *named)
        out[q['id']] = _sha(scene, code, json.dumps(q, sort_keys=True))
    return out


def measure(blend, task, work, exclude, with_shots=True, fresh=False, isolated=False, grader_graphics=False, only=None):
    """Run the probe on one .blend. Returns its output with 'values': one reduced value per measured item.

    Readings are kept in <work>/readings.json with a stamp each (see stamps). A reading whose stamp has not changed
    is not read again, so after one measure is added or rewritten Blender reads that measure only, and when nothing
    changed Blender is not started. A reading that ended in an error is always read again. `fresh` reads everything.

    `only` (check ids) reads those checks' parts and nothing else: no other measure runs and no picture is made.
    Readings already saved for the other checks stay saved, so a full measure later reads only what is missing."""
    exe = bffroot.blender()
    if not exe:
        raise SystemExit('Blender not found (machine/bootstrap.py)')
    work = Path(work)
    queries, shots = plan(task, with_shots)
    now = stamps(task, blend, exclude, queries + [dict(s, probe='shot') for s in shots])
    every_query, every_shot = queries, shots
    if only is not None:
        wanted = {s['id'] for i in task['items'] if i['id'] in only and ('measure' in i or 'parts' in i) for s in tasks.parts(i)}
        queries, shots = [q for q in queries if q['id'] in wanted], []
    kept = {}
    saved = work / 'readings.json'
    if saved.is_file() and not fresh:
        try:
            kept = json.loads(saved.read_text(encoding='utf-8'))
        except ValueError:
            kept = {}
    have = kept.get('stamps') or {}
    q_todo = [q for q in queries if have.get(q['id']) != now[q['id']] or q['id'] not in (kept.get('rows') or {})]
    s_todo = [s for s in shots if have.get(s['id']) != now[s['id']] or not (work / (kept.get('shots') or {}).get(s['id'], '?')).is_file()]
    if not kept:
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
    out = dict(blender=kept.get('blender'), objects=kept.get('objects'), rows={}, errors={}, shots={})
    for q in queries:
        if q not in q_todo:
            out['rows'][q['id']] = kept['rows'][q['id']]
    for s in shots:
        if s not in s_todo:
            out['shots'][s['id']] = kept['shots'][s['id']]
    out['read_again'] = [q['id'] for q in q_todo]
    if q_todo or s_todo or out['objects'] is None:
        (work / 'queries.json').write_text(json.dumps({'exclude': exclude, 'task_dir': str(task['_dir']), 'queries': q_todo, 'shots': s_todo}, indent=1), encoding='utf-8')
        if (work / 'probe.json').is_file():
            (work / 'probe.json').unlink()
        args = [str(blend), '--python', str(PROBE), '--', str(work / 'queries.json'),
                str(work / 'probe.json'), str(work)]
        if isolated:
            isolation.stage_reviewed_inputs(task['_dir'], Path(blend), work)
            # Only the submitted scene, the trusted probe and measurement code are readable.
            # Grading a new scene has no reason to open the reference or earlier viewing footage.
            r = isolation.run_blender(exe, args, work, [blend, PROBE, task['_dir'] / 'measures'],
                                      timeout=int(os.environ.get('TASK_CHECK_MEASURE_LIMIT', '14400')),
                                      grader_graphics=grader_graphics)
        else:
            r = subprocess.run([exe, '-b', *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
        (work / 'blender.log').write_text((r.stdout or '') + (r.stderr or ''), encoding='utf-8')
        if not (work / 'probe.json').is_file():
            raise SystemExit(f'the probe did not finish on {blend}:\n' + ((r.stdout or '') + (r.stderr or ''))[-1500:])
        got = json.loads((work / 'probe.json').read_text(encoding='utf-8'))
        out.update(blender=got['blender'], objects=got['objects'])
        out['rows'].update(got['rows'])
        out['errors'].update(got['errors'])
        out['shots'].update(got['shots'])
    if only is not None:                        # what was read before for the other checks is kept as it was
        for q in every_query:
            if q['id'] not in out['rows'] and have.get(q['id']) == now[q['id']] and q['id'] in (kept.get('rows') or {}):
                out['rows'][q['id']] = kept['rows'][q['id']]
        for s in every_shot:
            if have.get(s['id']) == now[s['id']] and s['id'] in (kept.get('shots') or {}):
                out['shots'][s['id']] = kept['shots'][s['id']]
    good = {k: v for k, v in now.items() if k in out['rows'] or k in out['shots']}
    saved.write_text(json.dumps(dict(stamps=good, blender=out['blender'], objects=out['objects'], rows=out['rows'],
                                     shots=out['shots']), indent=1), encoding='utf-8')
    out['values'] = {}
    for i in task['items']:
        for s in (tasks.parts(i) if 'measure' in i or 'parts' in i else []):
            if s['id'] not in out['errors'] and (only is None or s['id'] in out['rows']):
                out['values'][s['id']] = verdict.reduce_rows(out['rows'].get(s['id']), s['measure'])
    return out


def saved_readings(blend, task, work, exclude):
    """The readings a grade already saved in <work>/readings.json, as measure() returns them, when every measured
    check's reading there is current (its stamp unchanged and no error); otherwise None. Never starts Blender."""
    try:
        kept = json.loads((Path(work) / 'readings.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    queries, _ = plan(task, False)
    now = stamps(task, blend, exclude, queries)
    have, rows = kept.get('stamps') or {}, kept.get('rows') or {}
    if any(have.get(q['id']) != now[q['id']] or q['id'] not in rows for q in queries):
        return None
    out = dict(blender=kept.get('blender'), objects=kept.get('objects'), rows=rows, errors={}, shots={}, read_again=[])
    out['values'] = {s['id']: verdict.reduce_rows(rows.get(s['id']), s['measure'])
                     for i in task['items'] if 'measure' in i or 'parts' in i for s in tasks.parts(i)}
    return out


def score(task, probe, start_values, ref_values, answers=None):
    scored = {}
    for i in task['items']:
        iid = i['id']
        if 'parts' in i:
            subs = []
            for s in tasks.parts(i):
                if s['id'] in probe['errors']:
                    one = dict(value=None, hit=None, passed=None, threshold=None, problem='probe error: ' + probe['errors'][s['id']])
                else:
                    one = verdict.score_item(s, probe['values'].get(s['id']), start_values.get(s['id']), ref_values.get(s['id']))
                # a part the untouched start already meets has nothing to earn: it is a condition, not progress
                held, _, _ = verdict.compare(start_values.get(s['id']), s['expect'], start_values.get(s['id']), ref_values.get(s['id']))
                subs.append(dict(id=s['id'], start_met=held is True, **one))
            scored[iid] = verdict.fold(i, subs)
            continue
        if iid in probe['errors']:
            scored[iid] = dict(value=None, hit=None, threshold=None, problem='probe error: ' + probe['errors'][iid])
            continue
        scored[iid] = verdict.score_item(i, probe['values'].get(iid), start_values.get(iid), ref_values.get(iid),
                                         (answers or {}).get(iid))
    return scored


def check(task, answers=None, fresh=False):
    """Prove a task on its own two snapshots. Returns the result (also written to <task>/check/result.json)."""
    d = task['_dir']
    start_blend, ref_blend = d / 'start.blend', d / 'reference.blend'
    errors, warnings = tasks.validate(task)
    for p in (start_blend, ref_blend):
        if not p.is_file():
            errors.append(f'{p.name} is missing')
    result = dict(schema=RESULT_SCHEMA, task=task.get('name'), verdict='INVALID', errors=errors, warnings=warnings, items=[])
    if errors:
        return result
    work = d / 'check'
    start = measure(start_blend, task, work / 'start', 'self', fresh=fresh)
    ref = measure(ref_blend, task, work / 'reference', start['objects'], fresh=fresh)
    errors += tasks.second_solution(task, set(start['objects']))
    answers = dict(answers or {})
    reasons = {}
    answers['start'], reasons['start'] = judge.ask(task, work / 'start', start['shots'], answers.get('start'))
    answers['reference'], reasons['reference'] = judge.ask(task, work / 'reference', ref['shots'], answers.get('reference'))
    s_sc = score(task, start, start['values'], ref['values'], answers.get('start'))
    r_sc = score(task, ref, start['values'], ref['values'], answers.get('reference'))
    errors += verdict.validity(task['items'], s_sc, r_sc)
    threshold = float(task.get('pass_threshold', verdict.PASS_THRESHOLD))
    s_reward, _, s_pending = verdict.reward(task['items'], s_sc, threshold)
    r_reward, r_solved, r_pending = verdict.reward(task['items'], r_sc, threshold)
    judged = not (s_pending or r_pending)
    if judged and s_reward != 0.0:
        errors.append(f'the untouched start scores {s_reward}, not 0')
    if judged and not r_solved:
        errors.append('the reference does not solve the task')
    for i in task['items']:
        result['items'].append(dict(id=i['id'], weight=i['weight'], start=s_sc[i['id']], reference=r_sc[i['id']]))
    result.update(blender=ref['blender'], start_reward=s_reward, reference_reward=r_reward, start_objects=start['objects'],
                  start_values=start['values'], reference_values=ref['values'],
                  shots=dict(start=start['shots'], reference=ref['shots']), judge_reasons=reasons,
                  pending_judge=sorted(set(s_pending + r_pending)),
                  verdict='VALID' if not errors and judged else 'NEEDS JUDGE' if not errors else 'INVALID',
                  proved=proof_stamp(task))
    (work / 'result.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    reference_sheet(task, result)
    return result


def proof_stamp(task):
    """Changes when anything the proof rests on changes: a check, a pass mark, a weight, a measure's code or one
    of the two scenes. It does not use paths or file times, so a task copied to another machine keeps its stamp."""
    d = task['_dir']
    queries, _ = plan(task, with_shots=False)
    folder = d / 'measures'
    code = [f.read_bytes() for f in sorted(folder.rglob('*.py'))] if folder.is_dir() else []
    scenes = [(d / n).stat().st_size if (d / n).is_file() else -1 for n in ('start.blend', 'reference.blend')]
    return _sha(json.dumps(task['items'], sort_keys=True), task.get('pass_threshold', verdict.PASS_THRESHOLD),
                json.dumps(queries, sort_keys=True), PROBE.read_bytes(), json.dumps(scenes), *code)


def _op(expect):
    op = (expect or {}).get('op')
    return op if op in ('>=', '<=', '>', '<', '==', '!=') else (op or '')


def reference_sheet(task, result):
    """<task>/check/REFERENCE.md: what every check reads on the reference and on the untouched start, beside its
    pass mark. It is written by every check, so it always says what the task's present checks say of them."""
    from . import card
    L = [f"# The reference and the start, as the checks read them: {task.get('name')}", '',
         f"**{result['verdict']}.** The start scores {result.get('start_reward')}, the reference "
         f"{result.get('reference_reward')}. The reference must meet every check and the untouched start must meet "
         'none. This file is rewritten by every `check`, and `grade` and `regrade` run `check` again by themselves '
         'when a check, a pass mark, a measure or one of the two scenes has changed since.', '']
    if result.get('errors'):
        L += ['## What is wrong', ''] + [f'- {e}' for e in result['errors']] + ['']
    L += ['| Check | Part | Reads on the start | Reads on the reference | Pass mark | Reference | Start |',
          '|---|---|---|---|---|---|---|']
    exp = {s['id']: s.get('expect') for i in task['items'] if 'measure' in i or 'parts' in i for s in tasks.parts(i)}
    for r in result.get('items') or []:
        w = r['weight']
        sides = [(r['id'], '', r['start'], r['reference'])]
        if r['reference'].get('parts'):
            sp = {x['id']: x for x in r['start'].get('parts') or []}
            sides = [(r['id'], x['id'], sp.get(x['id'], {}), x) for x in r['reference']['parts']]
        for cid, pid, st, ref in sides:
            thr = ref.get('threshold')
            L.append(f"| {cid} ({w:+d}) | {pid} | {card.show(st.get('value'))} | {card.show(ref.get('value'))} | "
                     f"{_op(exp.get(pid or cid))} {card.show(thr) if thr is not None else ''} | "
                     f"{card.mark(ref, w) if 'hit' in ref else ''} | {card.mark(st, w) if 'hit' in st else ''} |")
    (task['_dir'] / 'check').mkdir(exist_ok=True)
    (task['_dir'] / 'check' / 'REFERENCE.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def prove(task, quiet=False):
    """The saved proof, made again first when anything it rests on has changed since (a check, a pass mark, a
    measure, a scene). Only what changed is read in Blender. Ends the run when the task no longer proves: nothing
    is graded by checks the reference fails or the untouched start meets."""
    saved = task['_dir'] / 'check' / 'result.json'
    base = None
    if saved.is_file():
        try:
            base = json.loads(saved.read_text(encoding='utf-8'))
        except ValueError:
            base = None
    if base is None:
        raise SystemExit('check the task first: grading uses the start and reference measurements')
    if base.get('proved') != proof_stamp(task):
        if not quiet:
            print('the checks, a measure or a scene changed since the last check: proving the start and the '
                  'reference again first', flush=True)
        judged = {i['id'] for i in task['items'] if 'judge' in i}          # keep the answers a judge already gave
        kept = {side: {r['id']: r[side]['value'] for r in base.get('items') or []
                       if r['id'] in judged and (r.get(side) or {}).get('value') is not None}
                for side in ('start', 'reference')}
        base = check(task, kept)
        if not quiet:
            print(f"  {base['verdict']}: start {base.get('start_reward')}, reference {base.get('reference_reward')} "
                  f"- {task['_dir'] / 'check' / 'REFERENCE.md'}", flush=True)
    if base['verdict'] == 'INVALID':
        raise SystemExit('the task does not prove, so nothing is graded with it. Put this right first:\n  - '
                         + '\n  - '.join(base.get('errors') or ['INVALID']) + f"\n({task['_dir'] / 'check' / 'REFERENCE.md'})")
    return base


RUN_ANSWER = REPO / 'tools' / 'blender' / 'run_answer.py'


def run_script(task, script, out_dir, tag, limit=600, isolated=False):
    """Run a solver's script on a fresh copy of the task's start scene. Returns (result .blend or None, info)."""
    import time
    exe = bffroot.blender()
    work = Path(out_dir) / f'run_{tag}'
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    scene, mine = work / 'scene.blend', work / 'solution.py'
    shutil.copy2(task['_dir'] / 'start.blend', scene)
    shutil.copy2(script, mine)
    result = work / 'result.blend'
    t0 = time.time()
    try:
        if isolated:
            # Submitted code writes only to this disposable room. Import just the regular result.
            import tempfile
            with tempfile.TemporaryDirectory(prefix='task-answer-') as directory:
                room = Path(directory).resolve()
                shutil.copy2(scene, room / scene.name)
                shutil.copy2(mine, room / mine.name)
                args = [str(room / scene.name), '--python-exit-code', '3', '--python', str(RUN_ANSWER),
                        '--', str(room / mine.name), str(room / result.name)]
                r = isolation.run_blender(exe, args, room, [RUN_ANSWER], timeout=limit)
                if r.returncode == 0:
                    isolation.copy_regular(room / result.name, result)
        else:
            r = subprocess.run([exe, '-b', str(scene), '--python-exit-code', '3', '--python', str(RUN_ANSWER),
                                '--', str(mine), str(result)], capture_output=True, text=True,
                               encoding='utf-8', errors='replace', timeout=limit)
        log, code, timed_out = (r.stdout or '') + (r.stderr or ''), r.returncode, False
    except subprocess.TimeoutExpired as e:
        log, code, timed_out = str(e.stdout or '') + str(e.stderr or ''), 124, True
    (work / 'run.log').write_text(log, encoding='utf-8')
    ok = code == 0 and 'RUN_ANSWER_OK' in log and result.is_file()
    info = dict(ran=ok, exit_code=code, timed_out=timed_out, seconds=round(time.time() - t0, 1),
                error_tail=None if ok else log[-1500:])
    return (result if ok else None), info


def same_reading(a, b):
    """Two runs of one script read the same: numbers within 0.004 or 2 %, anything else equal."""
    if verdict.is_num(a) and verdict.is_num(b):
        return abs(a - b) <= max(0.004, 0.02 * max(abs(a), abs(b)))
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return all(same_reading(x, y) for x, y in zip(a, b))
    return a == b


def grade_script(task, script, out_dir, answers=None, limit=600, isolated=False, grader_graphics=False, repeat=False):
    """Score a solver's script: run it once on a fresh copy of the start scene and grade the result. A script that
    does not run earns 0 (the gate). With repeat=True it is run a second time on another fresh copy, and every
    measured check must give the same answer on the second run, or the score is 0; readings that move while every
    check answers the same (render noise, a random number with no seed) are listed and cost nothing. The second
    run is off by default: it doubles the grading time and no recipient asked for it.
    Writes grade.json and reward.json like grade()."""
    out_dir = Path(out_dir).resolve()
    script = Path(script).resolve()                     # Blender is started elsewhere: both paths must be absolute
    out_dir.mkdir(parents=True, exist_ok=True)
    limit = max(limit, tasks.script_seconds(task))
    gates = {}
    a, gates['runs'] = run_script(task, script, out_dir, 'a', limit, isolated)
    detail = None
    if a:
        detail = grade(task, a, out_dir, answers, isolated=isolated, grader_graphics=grader_graphics)
    if a and repeat:
        b, second = run_script(task, script, out_dir, 'b', limit, isolated)
        base = json.loads((task['_dir'] / 'check' / 'result.json').read_text(encoding='utf-8'))
        differ, moved = [], []
        if b:
            again = measure(b, task, out_dir / 'candidate_b', base['start_objects'], with_shots=False, isolated=isolated, grader_graphics=grader_graphics)
            first = {}
            for i in detail['items']:
                for one in (i.get('parts') or [i]):
                    first[one['id']] = one.get('value')
            moved = [k for k, v in again['values'].items() if k in first and not same_reading(first[k], v)]
            sc2 = score(task, again, base['start_values'], base['reference_values'])
            answer1 = {i['id']: i.get('hit') for i in detail['items']}
            differ = [i['id'] for i in task['items'] if ('measure' in i or 'parts' in i)
                      and sc2[i['id']].get('hit') != answer1.get(i['id'])]
        gates['repeats'] = dict(ran=bool(b), same=bool(b) and not differ, items_that_differ=differ,
                                readings_that_moved=moved if b else [], error_tail=second.get('error_tail'))
    passed = bool(a) and gates.get('repeats', {}).get('same', True)
    if detail is None:
        detail = dict(schema='film-task-grade/1', task=task['name'], reward=0.0, solved=False, pending_judge=[], items=[],
                      shots={}, judge_reasons={})
    detail['answer'] = 'script'
    detail['gates'] = gates
    detail['gates_passed'] = passed
    if not passed:
        detail['reward_before_gates'] = detail['reward']
        detail['reward'], detail['solved'] = 0.0, False
    (out_dir / 'grade.json').write_text(json.dumps(detail, indent=1), encoding='utf-8')
    if not detail['pending_judge']:
        (out_dir / 'reward.json').write_text(json.dumps({'reward': detail['reward']}), encoding='utf-8')
    return detail


def grade(task, blend, out_dir, answers=None, fresh=False, isolated=False, grader_graphics=False):
    """Score a candidate scene. Writes grade.json always, and reward.json once nothing waits for a judge."""
    base = prove(task)
    out_dir = Path(out_dir)
    cand = measure(blend, task, out_dir / 'candidate', base['start_objects'], fresh=fresh, isolated=isolated, grader_graphics=grader_graphics)
    answers, reasons = judge.ask(task, out_dir / 'candidate', cand['shots'], answers)
    sc = score(task, cand, base['start_values'], base['reference_values'], answers)
    reward, solved, pending = verdict.reward(task['items'], sc, float(task.get('pass_threshold', verdict.PASS_THRESHOLD)))
    got, of = verdict.points(task['items'], sc)
    detail = dict(schema='film-task-grade/1', task=task['name'], reward=reward, points=got, positive_total=of, solved=solved, pending_judge=pending,
                  items=[dict(id=i['id'], weight=i['weight'], **sc[i['id']]) for i in task['items']], shots=cand['shots'],
                  judge_reasons=reasons, read_again=cand['read_again'])
    (out_dir / 'grade.json').write_text(json.dumps(detail, indent=1), encoding='utf-8')
    if not pending:
        (out_dir / 'reward.json').write_text(json.dumps({'reward': reward}), encoding='utf-8')
    return detail


def read_only(task, blend, out_dir, only, fresh=False):
    """Read a scene on some checks only, for a version of the reference that changes one thing (a step of a
    check's ladder, a broken copy): the other checks' measures do not run, so it costs what those checks cost and
    not the whole grade. Writes <out_dir>/reading.json. It is not a grade: there is no reward, and nothing here
    says what the other checks make of the scene. A full grade of the same scene into the same folder later reads
    only what this left out."""
    base = prove(task)
    ids = [i['id'] for i in task['items']]
    unknown = [x for x in only if x not in ids]
    if unknown:
        raise SystemExit(f"--only names no check of this task: {', '.join(unknown)}")
    part = dict(task, items=[i for i in task['items'] if i['id'] in only])
    judged = [i['id'] for i in part['items'] if 'measure' not in i and 'parts' not in i]
    if judged:
        raise SystemExit(f"--only reads measured checks; these are judged from pictures: {', '.join(judged)}")
    out_dir = Path(out_dir)
    cand = measure(blend, task, out_dir / 'candidate', base['start_objects'], with_shots=False, fresh=fresh, only=set(only))
    sc = score(part, cand, base['start_values'], base['reference_values'])
    detail = dict(schema='film-task-reading/1', task=task['name'], only=list(only), proved=base.get('proved'),
                  items=[dict(id=i['id'], weight=i['weight'], **sc[i['id']]) for i in part['items']],
                  read_again=cand['read_again'])
    (out_dir / 'reading.json').write_text(json.dumps(detail, indent=1), encoding='utf-8')
    return detail
