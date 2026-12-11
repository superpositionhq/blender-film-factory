"""Command line of the task checker.

  python tools/task-check.py validate <task>                 read the task file and list what is wrong with it
  python tools/task-check.py check <task> [--answers f.json] [--fresh]
                                                             measure start.blend and reference.blend, prove the task,
                                                             write <task>/check/result.json and <task>/CARD.md
  python tools/task-check.py regrade <task> [--fresh] [--isolated] [--grader-graphics]        score every judged clip and solver result again and say
                                                             only where the task and the person disagree (REGRADE.md)
  python tools/task-check.py card <task>                     write CARD.md again from the last result
  python tools/task-check.py grade <task> <scene.blend | script.py> --out <dir> [--answers f.json] [--fresh] [--isolated] [--grader-graphics] [--repeat]
                                                             score another scene, or a script (run once on a fresh
                                                             copy of the start; it must run; --repeat runs it a second
                                                             time and requires the same answers): <dir>/grade.json and, once every
                                                             judge item is answered, <dir>/reward.json {"reward": 0..1}
  python tools/task-check.py grade <task> <scene.blend> --out <dir> --only R05[,R06]   read those checks only (a ladder step, a
                                                             broken copy): <dir>/reading.json, no reward; the other
                                                             checks' measures do not run
  python tools/task-check.py spans <film>                    every step in order with the direction it served, and the
                                                             runs of steps on one direction between two saved scenes
                                                             (SPANS.md): the material tasks are picked from
  python tools/task-check.py threads <film>                  the film's task threads from workflow.jsonl: directions,
                                                             steps, outcomes, whether the person closed them
  python tools/task-check.py moved <film> [--thread <name>] [--before <step> --after <step>] [--out <dir>] [--width 320]
                                                             for each direction a person gave: which measurements read
                                                             differently before and after the work (MOVED.md)
  python tools/task-check.py solve <task> [--agent claude|codex] [--answer scene|script] [--limit 7200] [--model m] [--grader-graphics] [--without-pictures]
                                                             one isolated attempt by a fresh headless agent in an empty
                                                             folder, given the instruction word for word: its record,
                                                             what it reached outside its folder, and its score
  python tools/task-check.py solve <task> --early [same options]
                                                             the same attempt, started before the task is ready: it is
                                                             kept and not graded. Only what the solver is handed has to
                                                             be settled (the instruction, the start, the pictures)
  python tools/task-check.py solve <task> --grade <solver_runs/run>
                                                             grade an early run once ready says READY; refused if what
                                                             the solver was handed has changed since (that run does not
                                                             count)
  python tools/task-check.py solve <task> --nudge "<one line>" [--kind method|reading|unsaid] [--limit 900]
                                                             a blind build: the same fresh agent with one line added,
                                                             one pass, not graded, kept in <task>/builds/. Needs no
                                                             checks. Material to show the person, never a solver run
  python tools/task-check.py harbor <task> --out <dir> [--answer scene|script|both] [--solution f.py] [--no-verify] [--without-pictures]
                                                             the proved task as Harbor tasks: one folder where the solver
                                                             saves the scene, one where it hands in a bpy script
  python tools/task-check.py bundle <task> [--out <file.zip>] one zip to send: the Harbor folders, the whole task folder,
                                                             the film's task files, and the conversation and actions
                                                             of every session that worked on the task. No Docker
  python tools/task-check.py leftovers <task>                what start.blend stores that nothing in its scene uses
                                                             (a finished material or animation left in the file)
  python tools/task-check.py separate <task> [--width 320] [--fresh] [--shared]
                                                             every measurement read on every example the person judged
                                                             (examples/examples.jsonl), the start and the reference:
                                                             which ones tell accepted from rejected (SEPARATE.md)
  python tools/task-check.py cover <film> [<notes.json>] [--step <n> | --scene <file>] [--out <dir>] [--width 320]
                                                             a reviewer's notes against the checker: each note's field
                                                             read on what was flagged beside the rest of the film
                                                             (SHEET.md); without notes, the fields and objects to name
  python tools/task-check.py decide <dir> N01=yes N02=no:<comment> ...
                                                             the owner's yes or no on each note of a sheet
                                                             (decisions.json): which new fields stay, which go
  python tools/task-check.py snapshot <film> <task name> --reference <step> --leave-out 85-88,109-110
                                                             the same reference, and a start built forwards: the
                                                             film's step scripts up to the reference step, run in
                                                             order without the steps left out
  python tools/task-check.py snapshot <film> <task name> --start <step> --reference <step>
                                                             copy the two step checkpoints into
                                                             <root>/tasks/<film slug>/<name>/ (beside films/, never in
                                                             the film) as self-contained start.blend and reference.blend
  python tools/task-check.py split <task> --out <dir>        the solver's half (task.json without items, start.blend)
  python tools/task-check.py tidy <task> [--delete]          after hand-over: the still pictures, backups and caches a
                                                             scene can make again, by folder; --delete removes them
  python tools/task-check.py audit <task> [--agent claude|codex] [--prepare]
                                                             one fresh read-only agent (the other one than the session's
                                                             own, when installed) reads what the solver gets, blind, then
                                                             the checks and measure code: <task>/audit/REPORT.md, claims
                                                             to test on a scene. --prepare: only make the folders
  python tools/task-check.py otherways <task> [--lint] [--no-grade]
                                                             the same film built another way: measure code that depends
                                                             on how a thing was made (--lint: only this, no Blender),
                                                             then copies of the reference that show the same picture
                                                             with other names, another place in the world and shapes
                                                             that come from modifiers, stacked and graded: every check
                                                             must answer as on the reference (otherways/OTHERWAYS.md)
  python tools/task-check.py ready <task>                    what a real solver run and an export still wait for: a
                                                             ladder the person answered for every positive check, every
                                                             error check seen to fire, and a regrade made since the
                                                             last change with no disagreement

<task> is a folder holding task.json, start.blend and reference.blend. A judge item is answered by a file:
check takes {"start": {"R05": 0}, "reference": {"R05": 1}}, grade takes {"R05": 0.75}.
Exit code 0 for VALID / graded, 2 for INVALID, 3 when a judge still has to answer.
check, grade and regrade save each reading with a stamp and read again only what changed (the scene, the query or
the code that reads it); --fresh reads everything again.
Python 3.9+ standard library only; needs Blender. docs/task-check.md.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from . import audit, bundle, card, check, cover, harbor, leftovers, moved, otherways, ready, regrade, separate, solve, spans, tasks, tidy


def opt(args, name):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8')) if path else None


def write_card(task, result):
    (task['_dir'] / 'CARD.md').write_text(card.render(task, result), encoding='utf-8')


def steps_of(text):
    """'85-88,109,133-134' -> {85, 86, 87, 88, 109, 133, 134}"""
    out = set()
    for part in str(text).split(','):
        a, _, b = part.strip().partition('-')
        out.update(range(int(a), int(b or a) + 1))
    return out


def built_start(film, out, reference, leave_out):
    """start.blend built forwards: the film's step scripts run in order from an empty file up to the reference step,
    without the steps left out. The film is copied first and only the copy is used."""
    import re
    import tempfile
    exe = check.bffroot.blender()
    skip = steps_of(leave_out)
    with tempfile.TemporaryDirectory(prefix='task-start-') as tmp:
        copy = Path(tmp) / film.name
        shutil.copytree(film, copy, ignore=shutil.ignore_patterns('.git', '.local', 'out', 'steps', '*.blend', '*.blend1'))
        kept, left = [], []
        for line in (film / 'build' / 'order.txt').read_text(encoding='utf-8').splitlines():
            m = re.match(r'build/(\d+)_', line.strip())
            if not m or int(m.group(1)) > int(reference):
                continue
            (left if int(m.group(1)) in skip else kept).append(line.strip())
        (copy / 'build' / 'order.txt').write_text('\n'.join(kept) + '\n', encoding='utf-8')
        raw = Path(tmp) / 'start_raw.blend'
        r = subprocess.run([exe, '-b', '--factory-startup', '--python-exit-code', '1', '--python',
                            str(check.REPO / 'tools' / 'blender' / 'replay.py'), '--', str(copy), str(raw)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode or not raw.is_file():
            sys.exit('the film does not build without those steps (a later step needs one of them):\n' + (r.stdout + r.stderr)[-1500:])
        dest = out / 'start.blend'
        expr = ('import bpy\n'
                'try:\n bpy.ops.file.pack_all()\nexcept Exception as e:\n print("pack:", e)\n'
                f'bpy.ops.wm.save_as_mainfile(filepath={str(dest)!r}, copy=True, compress=True, relative_remap=True)\n')
        r = subprocess.run([exe, '-b', str(raw), '--python-expr', expr], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if not dest.is_file():
            sys.exit(f'could not write {dest}:\n' + (r.stdout + r.stderr)[-800:])
    build = out / 'start_build'
    build.mkdir(exist_ok=True)
    (build / 'steps_run.txt').write_text('\n'.join(kept) + '\n', encoding='utf-8')
    (build / 'steps_left_out.txt').write_text('\n'.join(left) + '\n', encoding='utf-8')
    print(f'start: built forwards from {len(kept)} step scripts, {len(left)} left out -> {dest}')


def snapshot(film, name, start, reference, leave_out=None):
    film = Path(film).resolve()
    exe = check.bffroot.blender()
    out = film.parent.parent / 'tasks' / film.name / name          # <root>/tasks/<slug>/<name>: never inside the film
    out.mkdir(parents=True, exist_ok=True)
    if leave_out:
        built_start(film, out, reference, leave_out)
        start = None
    for label, step in ([] if start is None else [('start', start)]) + [('reference', reference)]:
        hits = sorted((film / '.local' / 'checkpoints').glob(f'{int(step):04d}-*.blend'))
        if not hits:
            sys.exit(f'no checkpoint for step {step} in {film / ".local" / "checkpoints"} (tools/replay.py --keep rebuilds them)')
        dest = out / f'{label}.blend'
        expr = ('import bpy\n'
                'try:\n bpy.ops.file.pack_all()\nexcept Exception as e:\n print("pack:", e)\n'
                f'bpy.ops.wm.save_as_mainfile(filepath={str(dest)!r}, copy=True, compress=True, relative_remap=True)\n')
        r = subprocess.run([exe, '-b', str(hits[0]), '--python-expr', expr], capture_output=True, text=True, encoding='utf-8',
                           errors='replace', cwd=str(film))
        if not dest.is_file():
            sys.exit(f'could not write {dest}:\n' + (r.stdout + r.stderr)[-800:])
        print(f'{label}: step {int(step):04d} -> {dest}')


def step_no(row):
    step = str((row.get('params') or {}).get('step') or '')
    return int(step[:4]) if step[:4].isdigit() else None


def threads(film):
    """Print the film's task threads: task.open / task.close rows, their directions and the steps that carry them."""
    film = Path(film).resolve()
    rows = [json.loads(line) for line in (film / 'workflow.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    by_id = {r['id']: r for r in rows}
    closes = {r['target']: r for r in rows if r.get('op') == 'task.close'}
    opens = [r for r in rows if r.get('op') == 'task.open']
    directions = [r for r in rows if r.get('op') == 'user.direction']
    print(f'{film.name}: {len(directions)} direction(s), {len(opens)} thread(s) opened, {len(closes)} closed')
    tracked = set()
    for o in opens:
        p = o.get('params') or {}
        ids = p.get('directions') or []
        ids = ids if isinstance(ids, list) else [ids]
        tracked.update(ids)
        # later directions given while the thread was open belong to it when a step of the thread carries them
        steps = sorted({step_no(r) for r in rows if r.get('direction') in ids and step_no(r) is not None})
        close = closes.get(o['target'])
        cp = (close or {}).get('params') or {}
        state = 'OPEN (no verdict: not a task)' if not close else f"closed, verdict {cp.get('verdict')}, reference step {cp.get('reference_step')}"
        print(f"\n{o['target']}  [{p.get('phase')}]  {state}")
        print(f"  start step {p.get('start_step')}; {len(steps)} step(s) acted on it: {steps}")
        print(f"  ask:  {p.get('ask')}")
        print(f"  outcomes: {p.get('outcomes') or p.get('plan')}")
        if p.get('instruction'):
            print(f"  instruction: {p.get('instruction')}")
        for i in ids:
            d = by_id.get(i) or {}
            print(f"  {i} ({d.get('target')}): {(d.get('params') or {}).get('direction') or d.get('reason')}")
    loose = [d for d in directions if d['id'] not in tracked]
    if loose:
        print(f'\n{len(loose)} direction(s) outside any thread (a run of them on one subject may still be a thread):')
        for d in loose:
            steps = sorted({step_no(r) for r in rows if r.get('direction') == d['id'] and step_no(r) is not None})
            print(f"  {d['id']} ({d.get('target')}), steps {steps}: {(d.get('params') or {}).get('direction') or d.get('reason')}")
    return 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) < 2:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == 'spans':
        return spans.run(args[1])
    if cmd == 'threads':
        return threads(args[1])
    if cmd == 'decide':
        return cover.decide(args[1], args[2:])
    if cmd == 'cover':
        notes = args[2] if len(args) > 2 and not args[2].startswith('--') else None
        return cover.run(args[1], notes, out=opt(args, '--out'), step=opt(args, '--step'), scene=opt(args, '--scene'),
                         width=int(opt(args, '--width') or 320), fresh='--fresh' in args)
    if cmd == 'moved':
        return moved.run(args[1], out=opt(args, '--out'), thread=opt(args, '--thread'), before=opt(args, '--before'),
                         after=opt(args, '--after'), width=int(opt(args, '--width') or 320), fresh='--fresh' in args)
    if cmd == 'solve' and opt(args, '--grade'):
        return solve.grade_early(args[1], opt(args, '--grade'), grader_graphics='--grader-graphics' in args)
    if cmd == 'solve':
        return solve.run(args[1], agent=opt(args, '--agent'), answer=opt(args, '--answer') or 'script',
                         limit=opt(args, '--limit'), model=opt(args, '--model'), nudge=opt(args, '--nudge'),
                         kind=opt(args, '--kind'), grader_graphics='--grader-graphics' in args,
                         without_pictures='--without-pictures' in args, early='--early' in args)
    if cmd == 'harbor':
        return harbor.run(args[1], opt(args, '--out'), answer=opt(args, '--answer') or 'both', solution=opt(args, '--solution'),
                          verify='--no-verify' not in args, without_pictures='--without-pictures' in args)
    if cmd == 'bundle':
        return bundle.run(args[1], out=opt(args, '--out'))
    if cmd == 'regrade':
        if '--grader-graphics' in args and '--isolated' not in args:
            raise SystemExit('--grader-graphics requires --isolated')
        return regrade.run(args[1], fresh='--fresh' in args, isolated='--isolated' in args,
                           grader_graphics='--grader-graphics' in args)
    if cmd == 'tidy':
        return tidy.run(args[1], delete='--delete' in args)
    if cmd == 'leftovers':
        return leftovers.run(args[1])
    if cmd == 'separate':
        return separate.run(args[1], width=int(opt(args, '--width') or 320), fresh='--fresh' in args, shared='--shared' in args)
    if cmd == 'snapshot':
        snapshot(args[1], args[2], opt(args, '--start'), opt(args, '--reference'), opt(args, '--leave-out'))
        return 0
    task = tasks.load(args[1])
    if cmd == 'validate':
        err, warn = tasks.validate(task)
        for w in warn:
            print('warning:', w)
        for e in err:
            print('error:', e)
        print('TASK FILE OK' if not err else f'TASK FILE: {len(err)} error(s)')
        return 2 if err else 0
    if cmd == 'check':
        result = check.check(task, read_json(opt(args, '--answers')), fresh='--fresh' in args)
        write_card(task, result)
        for w in result['warnings']:
            print('warning:', w)
        for e in result['errors']:
            print('problem:', e)
        for r in result['items']:
            print(f"  {r['id']} ({r['weight']:+d}): start {card.show(r['start']['value'])} ({card.mark(r['start'], r['weight'])}), "
                  f"reference {card.show(r['reference']['value'])} ({card.mark(r['reference'], r['weight'])})")
        if result.get('pending_judge'):
            print('waiting for a judge:', ', '.join(result['pending_judge']), '(pictures in check/start and check/reference)')
        print(result['verdict'], f"- card: {task['_dir'] / 'CARD.md'}")
        if result['verdict'] == 'VALID':
            for w in ready.not_ready(task, result):
                print('not yet ready for a solver run or an export:', w)
        return {'VALID': 0, 'NEEDS JUDGE': 3}.get(result['verdict'], 2)
    if cmd == 'audit':
        return audit.run(task, agent=opt(args, '--agent'), prepare_only='--prepare' in args)
    if cmd == 'otherways':
        if '--lint' in args:
            found = otherways.lint(task)
            for x in found:
                print(f"{x['file']}:{x['line']}: {x['why']}\n    {x['text']}")
            print(f'{len(found)} line(s) that depend on how a thing was built')
            return 4 if found else 0
        r = otherways.run(task, grade='--no-grade' not in args)
        for w, v in r['ways'].items():
            print(f"  {w}: {'same picture, used' if v['used'] else 'left out'} {v['picture'] or v['made']}")
        g = r.get('grade')
        if g:
            print(f"copy graded: reward {g['reward']}; " + (f"answer differently: {', '.join(g['differ'])}" if g['differ'] else 'every check answers as on the reference'))
        print(f"{len(r['lint'])} line(s) of measure code depend on how a thing was built")
        print(task['_dir'] / 'otherways' / 'OTHERWAYS.md')
        return 4 if r['lint'] or (g or {}).get('differ') else 0
    if cmd == 'ready':
        waits = ready.not_ready(task, check.prove(task))
        for w in waits:
            print('not yet:', w)
        print('READY' if not waits else f'NOT READY: {len(waits)} thing(s)')
        return 4 if waits else 0
    if cmd == 'card':
        saved = task['_dir'] / 'check' / 'result.json'
        write_card(task, read_json(saved) if saved.is_file() else None)
        print(task['_dir'] / 'CARD.md')
        return 0
    if cmd == 'grade':
        out = opt(args, '--out')
        if not out or len(args) < 3:
            sys.exit(__doc__)
        target = Path(args[2]).resolve()
        if opt(args, '--only'):
            if target.suffix == '.py':
                raise SystemExit('--only reads a scene, not a script')
            r = check.read_only(task, target, Path(out).resolve(), [x for x in opt(args, '--only').split(',') if x], fresh='--fresh' in args)
            for i in r['items']:
                print(f"  {i['id']} ({i['weight']:+d}): {card.show(i['value'])} ({card.mark(i, i['weight'])})")
            print(f"read {', '.join(r['only'])} only: no reward (reading.json)")
            return 0
        grader = check.grade_script if target.suffix == '.py' else check.grade
        extra = {'repeat': '--repeat' in args} if target.suffix == '.py' else {'fresh': '--fresh' in args}
        if '--grader-graphics' in args and '--isolated' not in args:
            raise SystemExit('--grader-graphics requires --isolated')
        extra.update(isolated='--isolated' in args, grader_graphics='--grader-graphics' in args)
        g = grader(task, target, Path(out).resolve(), read_json(opt(args, '--answers')), **extra)
        for name, gate in (g.get('gates') or {}).items():
            ok = gate.get('ran') and gate.get('same', True)
            print(f"  gate {name}: {'ok' if ok else 'FAILED'}" + ('' if ok else f" {gate.get('items_that_differ') or (gate.get('error_tail') or '')[-300:]}"))
            if ok and gate.get('readings_that_moved'):
                print(f"    readings that moved between the two runs, every check answering the same: {', '.join(gate['readings_that_moved'])}")
        for i in g['items']:
            print(f"  {i['id']} ({i['weight']:+d}): {card.show(i['value'])} ({card.mark(i, i['weight'])})")
        print(f"reward {g['reward']}" + (' SOLVED' if g['solved'] else '') +
              (f" (points {g['points']:g} of {g['positive_total']:g} before the floor at 0)" if 'points' in g else '') +
              (f" (provisional: waiting for a judge on {', '.join(g['pending_judge'])})" if g['pending_judge'] else ''))
        return 3 if g['pending_judge'] else 0
    if cmd == 'split':
        out = Path(opt(args, '--out')).resolve()
        out.mkdir(parents=True, exist_ok=True)
        (out / 'task.json').write_text(json.dumps(tasks.public_half(task), indent=1, ensure_ascii=False), encoding='utf-8')
        shutil.copy2(task['_dir'] / 'start.blend', out / 'start.blend')
        print(out)
        return 0
    sys.exit(__doc__)
