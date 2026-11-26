#!/usr/bin/env python3
"""The checker's own test on a real Blender: build the test scenes, prove the test task, grade six scenes.

  python tools/task_check/probe_tests/run.py [<work dir>]
  python tools/task_check/probe_tests/run.py --shapes [<shape name> ...]    every reading of the built shapes

Passes when the task is VALID, each scene gets the reward and the solved flag written below, and every built shape
reads what fields.json says it must (build_fields.py). --shapes prints the readings a review note cites as anchors.
Needs Blender.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from task_check import check, tasks  # noqa: E402

# scene: (reward, solved, judge answer). The positive weights add up to 56.
EXPECT = {
    'reference': (1.0, True, 1),
    'start': (0.0, False, 0),
    'half': (0.2455, False, 0.25),        # the cup stands on a saucer (10 + 3) and the judge gives 0.25 of 3: 13.75 / 56
    'broke_lamp': (0.875, False, 1),      # everything right, minus 7 for the lamp: 49 / 56
    'renamed': (1.0, True, 1),            # another camera, light and material name: a second solution earns the same
    'empty': (0.0, False, 0),             # the scene deleted: nothing to measure, and nothing earned for that
}


def built_shapes(exe, work, only=None):
    """Build fields.blend and read every shape with the object, framing, motion, lighting and picture probes: {shape: {probe: row}}."""
    work.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([exe, '-b', '--factory-startup', '--python', str(HERE / 'build_fields.py'), '--', str(work)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    blend = work / 'fields.blend'
    if not blend.is_file():
        sys.exit('fields.blend not built:\n' + (r.stdout + r.stderr)[-1500:])
    names = sorted({c['select'] for c in json.loads((HERE / 'fields.json').read_text(encoding='utf-8'))} | set(only or []))
    if only:
        names = [n for n in names if n in only]
    queries = []
    for n in names:
        queries += [dict(id=f'object|{n}', probe='object', select=n, frame=1),
                    dict(id=f'framing|{n}', probe='framing', select=n, frame=1, camera=f'Cam_{n}'),
                    dict(id=f'motion|{n}', probe='motion', select=n, frames={'from': 1, 'to': 24}, camera=f'Cam_{n}'),
                    dict(id=f'lighting|{n}', probe='lighting', frame=1, camera=f'Cam_{n}'),
                    dict(id=f'picture|{n}', probe='picture', select=n, frame=1, camera=f'Cam_{n}', width=320)]
    (work / 'queries.json').write_text(json.dumps({'queries': queries}), encoding='utf-8')
    r = subprocess.run([exe, '-b', str(blend), '--python', str(check.PROBE), '--', str(work / 'queries.json'),
                        str(work / 'probe.json'), str(work)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not (work / 'probe.json').is_file():
        sys.exit('the probe did not finish on fields.blend:\n' + (r.stdout + r.stderr)[-1500:])
    got = json.loads((work / 'probe.json').read_text(encoding='utf-8'))
    shapes = {n: {} for n in names}
    for qid, rows in got['rows'].items():
        probe, n = qid.split('|', 1)
        shapes[n][probe] = (rows or [{}])[0]
    return shapes, got.get('errors') or {}


def field_cases(exe, work):
    """Every line of fields.json against the built shapes: the failures, in words."""
    shapes, errors = built_shapes(exe, work)
    failures = [f'probe error on a built shape: {k}: {v}' for k, v in errors.items()]
    for c in json.loads((HERE / 'fields.json').read_text(encoding='utf-8')):
        got = shapes.get(c['select'], {}).get(c['probe'], {}).get(c['field'])
        num = isinstance(got, (int, float)) and not isinstance(got, bool)
        if isinstance(got, bool):
            num, got = True, float(got)
        ok = num and ('is' not in c or abs(got - c['is']) <= c.get('within', 0)) and \
            ('min' not in c or got >= c['min']) and ('max' not in c or got <= c['max'])
        want = ' and '.join(x for x in (f"{c['is']} within {c.get('within', 0)}" if 'is' in c else '',
                                         f"at least {c['min']}" if 'min' in c else '', f"at most {c['max']}" if 'max' in c else '') if x)
        print(f"{'ok  ' if ok else 'FAIL'} {c['probe']}.{c['field']} on {c['select']}: {got} (want {want}: {c.get('why', '')})")
        if not ok:
            failures.append(f"{c['probe']}.{c['field']} on {c['select']}: {got}, want {want}")
    return failures


def show_shapes(names):
    work = Path(tempfile.mkdtemp(prefix='task-check-shapes-'))
    shapes, errors = built_shapes(check.bffroot.blender(), work, names or None)
    for n, probes in shapes.items():
        print(f'\n{n}')
        for probe, row in probes.items():
            vals = ', '.join(f'{k}={v}' for k, v in row.items() if isinstance(v, (int, float)) and k not in ('frame',))
            print(f'  {probe}: {vals}')
    for k, v in errors.items():
        print('probe error', k, v)


def main():
    if '--shapes' in sys.argv:
        return show_shapes(sys.argv[sys.argv.index('--shapes') + 1:])
    work = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='task-check-'))
    scenes, task_dir = work / 'scenes', work / 'task'
    if work.exists():
        shutil.rmtree(work)
    task_dir.mkdir(parents=True)
    exe = check.bffroot.blender()
    r = subprocess.run([exe, '-b', '--factory-startup', '--python', str(HERE / 'build_scenes.py'), '--', str(scenes)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    missing = [n for n in EXPECT if not (scenes / f'{n}.blend').is_file()]
    if missing:
        sys.exit(f'scenes not built: {missing}\n' + (r.stdout + r.stderr)[-1500:])
    for n in ('start', 'reference'):
        shutil.copy2(scenes / f'{n}.blend', task_dir / f'{n}.blend')
    shutil.copy2(HERE / 'task.json', task_dir / 'task.json')
    task = tasks.load(task_dir)
    result = check.check(task, json.loads((HERE / 'answers.json').read_text(encoding='utf-8')))
    failures = []
    if result['verdict'] != 'VALID':
        failures.append(f"task verdict {result['verdict']}: {result['errors']}")
    else:
        for name, (want, solved, answer) in EXPECT.items():
            g = check.grade(task, scenes / f'{name}.blend', work / 'grades' / name, {'R10': answer})
            ok = abs(g['reward'] - want) < 0.005 and g['solved'] == solved
            print(f"{'ok  ' if ok else 'FAIL'} {name}: reward {g['reward']} solved {g['solved']} (want {want}, {solved})")
            if not ok:
                failures.append(f"{name}: " + ', '.join(f"{i['id']}={i['hit']}" for i in g['items']))
    failures += field_cases(exe, work / 'fields')
    for f in failures:
        print('FAIL', f)
    print('PROBE TESTS PASS' if not failures else f'PROBE TESTS: {len(failures)} failure(s)', '-', work)
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
