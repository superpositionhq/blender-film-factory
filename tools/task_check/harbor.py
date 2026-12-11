"""Export a proved task as Harbor tasks: one folder per way of answering, from the same instruction and checks.

  python tools/task-check.py harbor <task> --out <dir> [--answer scene|script|both] [--solution <script.py>] [--no-verify]

  <dir>/<task name>-scene/    the solver saves the changed scene: /app/scene.blend
  <dir>/<task name>-script/   the solver hands in one Python script, /app/out/solution.py, which the verifier runs
                              on a fresh copy of the start scene, once

Each folder holds instruction.md, task.toml, environment/ (the image the solver works in, with the start scene),
data/input_files/, solution/ (hidden: the reference scene, or the film's own step scripts as one script) and tests/
(hidden: test.sh, rubric.json, this checker, the task with its checks, its measuring code and both scenes).

The verifier image runs `check` on the task while it is built, so the task is proved in the environment it is
graded in, and the pass marks' readings of the start and the reference come from that environment.

Who made the task (name, address, organisation, an id prefix) is read from <tasks root>/harbor.json when it is
there; nothing of that kind is stored in this repository.
"""
import base64
import json
import re
import shutil
from pathlib import Path

from . import check, tasks

REPO = check.REPO
BASE = 'debian:bookworm-slim@sha256:ec31d744f83f4a73447ba045aaab9409997efe5cc706eca4890c1be36cc1606a'
BLENDER_SHA256 = '84098912789dc450e95697c4184fb8a90acbe5111c2ba4aede3fecb57806a168'
BLENDER_PATH = 'release/Blender5.2/blender-5.2.2-linux-x64.tar.xz'

IMAGE = f'''# Blender publishes Linux builds for x86-64 only: the base is the linux/amd64 image of debian:bookworm-slim,
# pinned by its manifest digest. Blender 5.2.2 LTS is checked against the release's published SHA-256.
FROM {BASE}

RUN apt-get update \\
    && apt-get install -y --no-install-recommends \\
       ca-certificates curl xz-utils python3 \\
       libx11-6 libxext6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6 libxt6 \\
       libgl1 libegl1 libopengl0 libglib2.0-0 libgomp1 \\
    && rm -rf /var/lib/apt/lists/*

ARG BLENDER_SHA256={BLENDER_SHA256}
ARG BLENDER_PATH={BLENDER_PATH}
RUN ( curl -fsSL -o /tmp/blender.tar.xz https://download.blender.org/${{BLENDER_PATH}} \\
      || curl -fsSL -o /tmp/blender.tar.xz https://mirrors.ocf.berkeley.edu/blender/${{BLENDER_PATH}} ) \\
    && echo "${{BLENDER_SHA256}}  /tmp/blender.tar.xz" | sha256sum -c - \\
    && mkdir -p /opt/blender \\
    && tar -xJf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 \\
    && rm /tmp/blender.tar.xz \\
    && ln -s /opt/blender/blender /usr/local/bin/blender
'''

ENV_TAIL = '''
# The start scene is kept read-only in /app/input; reset-task puts a fresh copy at /app/scene.blend.
COPY input/ /app/input/
COPY reset-task /usr/local/bin/reset-task
RUN chmod 0555 /usr/local/bin/reset-task && chmod -R a-w /app/input && reset-task
WORKDIR /app
'''

RESET = '''#!/bin/bash
# Restores the start state: a fresh copy of the start scene at /app/scene.blend and an empty /app/out.
set -euo pipefail
rm -rf /app/out /app/scene.blend
mkdir -p /app/out
cp /app/input/scene.blend /app/scene.blend
chmod u+w /app/scene.blend
sha256sum /app/input/scene.blend
'''

TESTS_TAIL = '''
# The checker, the task with its checks and measuring code, and both scenes (hidden from the solver).
COPY . /tests/
ENV BLENDER=/usr/local/bin/blender
# Prove the task here, where it is graded: the start must earn 0 and the reference must solve it. The build fails
# otherwise. The readings this leaves in /tests/task/check are the ones every answer is compared with.
RUN chmod +x /tests/*.sh && mkdir -p /app/out /logs/verifier \\
    && python3 /tests/checker/tools/task-check.py check /tests/task
WORKDIR /tests
'''

DELIVER = {
    'scene': ('The scene is `/app/scene.blend`. Blender 5.2 is installed as `blender` and runs without a display '
              '(`blender -b`). Work in any way you like. Save your result to `/app/scene.blend`.'),
    'script': ('The scene is `/app/scene.blend`. Blender 5.2 is installed as `blender` and runs without a display '
               '(`blender -b`). Hand in one Python script, `/app/out/solution.py`. It will be run as '
               '`blender -b scene.blend --python solution.py` on a fresh copy of the scene, and the scene as your '
               'script leaves it is what is judged; nothing you save yourself is looked at. The script must finish '
               'without an error within {limit} seconds, must not read any file other than the scene it runs in, '
               'and must leave the same result every time it is run.'),
}


def film_steps(task):
    """The step scripts that turn the start into the reference, from the film the task came from: the steps a built
    start left out, or every step after the start step up to the reference step. [] when they cannot be found."""
    d = task['_dir'].resolve()
    film = d.parent.parent.parent / 'films' / d.parent.name
    left = d / 'start_build' / 'steps_left_out.txt'
    if left.is_file():
        rel = [x.strip() for x in left.read_text(encoding='utf-8').splitlines() if x.strip()]
    else:
        seed = task.get('seed') or {}
        try:
            a, b = int(str(seed.get('start_step'))[:4]), int(str(seed.get('reference_step'))[:4])
        except (TypeError, ValueError):
            return film, []
        rel = []
        order = film / 'build' / 'order.txt'
        for line in (order.read_text(encoding='utf-8').splitlines() if order.is_file() else []):
            m = re.match(r'build/(\d+)_', line.strip())
            if m and a < int(m.group(1)) <= b:
                rel.append(line.strip())
    return film, [r for r in rel if (film / r).is_file()]


def bundle(film, steps):
    """One script that does what the film's steps did: each step's source and the film's build helpers travel inside
    it, are written to a temporary folder and run in order."""
    helpers = {p.name: p.read_text(encoding='utf-8') for p in sorted((film / 'build').glob('*.py')) if not re.match(r'\d', p.name)}
    files = dict(helpers)
    for r in steps:
        files[Path(r).name] = (film / r).read_text(encoding='utf-8')
    packed = base64.b64encode(json.dumps(files).encode('utf-8')).decode('ascii')
    lines = '\n'.join(packed[i:i + 110] for i in range(0, len(packed), 110))
    return ('"""Reference solution: the steps that made the accepted result in the film this task comes from, run in\n'
            'order on the start scene. Each step\'s source is carried below and can be read with\n'
            'json.loads(base64.b64decode(PACKED))."""\n'
            'import base64, json, os, sys, tempfile\n\n'
            f'ORDER = {json.dumps([Path(r).name for r in steps])}\n'
            f'PACKED = """\n{lines}\n"""\n\n'
            'files = json.loads(base64.b64decode(PACKED))\n'
            'work = tempfile.mkdtemp(prefix="solution-")\n'
            'for name, text in files.items():\n'
            '    with open(os.path.join(work, name), "w", encoding="utf-8") as f:\n'
            '        f.write(text)\n'
            'sys.path.insert(0, work)\n'
            'for name in ORDER:\n'
            '    path = os.path.join(work, name)\n'
            '    print("STEP", name, flush=True)\n'
            '    exec(compile(files[name], path, "exec"), {"__name__": "__main__", "__file__": path})\n')


def rubric(task, mode, limit):
    items = []
    for i in task['items']:
        subs = tasks.parts(i)
        m, e = subs[0].get('measure') or {}, subs[0].get('expect') or {}
        items.append(dict(
            id=i['id'], kind='positive' if i['weight'] > 0 else 'penalty', weight=i['weight'],
            required=i.get('required', True), requirement=i.get('description'),
            measured_by=('measuring code ' + m['file'] if m.get('probe') == 'script' else m.get('probe')),
            reading=m.get('field') if len(subs) == 1 else [s['measure'].get('field') for s in subs],
            pass_mark={k: v for k, v in e.items()} if len(subs) == 1 else [s['expect'] for s in subs],
            parts=len(subs),
            part_credit='none: it passes or it does not',
            **({'tolerance': i['tolerance']} if i.get('tolerance') else {})))
    gates = [] if mode == 'scene' else [
        dict(id='G1', requirement=f'/app/out/solution.py exists and runs on a fresh copy of the start scene without an error within {limit} s'),
        dict(id='G2', requirement='run a second time on another fresh copy, the script leaves a scene that reads the same on every item')]
    return dict(task_id=task['name'] + '-' + mode, format='harbor', answer=mode,
                score_formula=('0 when a gate fails; else ' if gates else '') +
                'max(0, (weight earned by positive items + weight lost to penalties) / all positive weight)',
                pass_threshold=float(task.get('pass_threshold', 0.9)),
                solved='the score is at or above the pass threshold, every item of weight 10 passes, and no penalty of -7 or worse is tripped',
                gates=gates, items=items)


def scoring_text(task, mode):
    """The rubric in words, for whoever receives the task: written to tests/rubric.md, beside rubric.json, when
    every item states its tolerance in words ("tolerance"). It is never put in instruction.md or anywhere the
    solver can read: the solver is told what is wanted, not the numbers its result is measured against."""
    if any(not (i.get('tolerance') or '').strip() for i in task['items']):
        return ''
    pos = sum(i['weight'] for i in task['items'] if i['weight'] > 0)
    L = ['## How the result is scored', '',
         'Every item below is measured on the result by a script and is met or not; there is no part credit. '
         f'The score is the weight of the positive items that are met, less the weight of any error that happened, '
         f'divided by {pos} (all the positive weight), and never below 0.'
         + (' A script that does not run, or whose two runs answer a check differently, scores 0.' if mode == 'script' else ''),
         '', '| Item | Weight | What is asked | Met when |', '|---|---|---|---|']
    for i in task['items']:
        L.append(f"| {i['id']} | {'+' if i['weight'] > 0 else ''}{i['weight']} | {(i.get('description') or '').replace('|', '/')} | {i['tolerance'].replace('|', '/')} |")
    return '\n'.join(L) + '\n\n'


def toml(task, mode, meta, limit):
    q = json.dumps
    name = task['name'] + '-' + mode
    full = (meta.get('namespace') + '/' if meta.get('namespace') else '') + name
    art = '/app/scene.blend' if mode == 'scene' else '/app/out/solution.py'
    L = ['schema_version = "2.0.0"',
         '# The solver\'s deliverable: ' + ('the changed scene' if mode == 'scene' else 'one bpy script, run by the verifier on a fresh copy of the start scene'),
         f'artifacts = [{q(art)}]', '', '[task]', f'name = {q(full)}', '', '[metadata]']
    if meta.get('id_prefix'):
        L.append(f"task_id = {q(meta['id_prefix'] + '-' + name)}")
    L.append('version = "1.0.0"')
    if task.get('expert_time_estimate_hours'):
        L.append(f"expert_time_estimate_hours = {task['expert_time_estimate_hours']}")
    for k in ('author_name', 'author_email', 'author_organization'):
        if meta.get(k):
            L.append(f'{k} = {q(meta[k])}')
    L += [f"category = {q(task.get('category') or '3D scene')}", f"subcategory = {q(task.get('kind') or 'change')}",
          'task_form = ' + q('change an existing Blender scene to meet a written description; answer '
                             + ('as the saved scene' if mode == 'scene' else 'as a bpy script')),
          f"tags = {q(['blender', 'bpy', 'scene-editing', mode + '-answer'] + list(task.get('tags') or []))}", '',
          '[verifier]', 'timeout_sec = 3600.0', 'environment_mode = "separate"', '',
          '[agent]', 'timeout_sec = 7200.0', '',
          '[environment]', 'build_timeout_sec = 3600.0', 'cpus = 2', 'memory_mb = 8192', 'storage_mb = 10240', 'gpus = 0',
          'network_mode = "public"', '']
    return '\n'.join(L)


def test_sh(mode):
    target = '/app/scene.blend' if mode == 'scene' else '/app/out/solution.py'
    return f'''#!/bin/bash
# Verifier entry (tests/Dockerfile image). Grades {target} with the task's own checks.
# Writes /logs/verifier/grade.json (every check: reading, pass or fail, credit) and reward.json (score 0 to 1).
mkdir -p /logs/verifier
if [ -e {target} ]; then
  python3 /tests/checker/tools/task-check.py grade /tests/task {target} --out /logs/verifier/grade > /logs/verifier/grade.log 2>&1
  cp /logs/verifier/grade/grade.json /logs/verifier/grade/reward.json /logs/verifier/ 2>/dev/null || true
else
  echo "{target} is missing" > /logs/verifier/grade.log
fi
[ -f /logs/verifier/reward.json ] || echo '{{"reward": 0.0}}' > /logs/verifier/reward.json
cat /logs/verifier/grade.log
exit 0
'''


def export(task, out, mode, meta, solution=None, limit=None):
    limit = limit or tasks.script_seconds(task)
    d = task['_dir']
    dest = Path(out) / f"{task['name']}-{mode}"
    if dest.exists():
        shutil.rmtree(dest)
    for sub in ('environment/input', 'data/input_files', 'solution', 'tests/task', 'tests/checker/tools/blender',
                'tests/checker/machine/lib'):
        (dest / sub).mkdir(parents=True)
    title = task.get('title') or task['name']
    pics = tasks.given(task)
    seen = ('\n\nThe reference pictures are in `/app/input/reference/`: ' + ', '.join(f.name for f in pics) + '.') if pics else ''
    (dest / 'instruction.md').write_text(f"# {title}\n\n{task['instruction'].strip()}{seen}\n\n{DELIVER[mode].format(limit=limit)}\n",
                                         encoding='utf-8')
    for pic in (d / 'check' / 'reference' / 'card.png', d / 'check' / 'card.png', d / 'card.png'):
        if pic.is_file():
            shutil.copy2(pic, dest / 'preview.png')      # a picture of the accepted result, for whoever lists the tasks
            break
    (dest / 'task.toml').write_text(toml(task, mode, meta, limit), encoding='utf-8')
    (dest / 'environment' / 'Dockerfile').write_text(IMAGE + ENV_TAIL, encoding='utf-8')
    (dest / 'environment' / 'reset-task').write_text(RESET, encoding='utf-8')
    shutil.copy2(d / 'start.blend', dest / 'environment' / 'input' / 'scene.blend')
    shutil.copy2(d / 'start.blend', dest / 'data' / 'input_files' / 'scene.blend')
    for f in tasks.given(task):                         # reference pictures: /app/input/reference/ in the container
        for where in ('environment/input', 'data/input_files'):
            (dest / where / 'reference').mkdir(exist_ok=True)
            shutil.copy2(f, dest / where / 'reference' / f.name)
    # the hidden solution
    note = None
    if mode == 'scene':
        shutil.copy2(d / 'reference.blend', dest / 'solution' / 'scene.blend')
        solve = '#!/bin/bash\n# Reference solution: the accepted scene.\nset -e\ncp /solution/scene.blend /app/scene.blend\n'
    else:
        if solution:
            text = Path(solution).read_text(encoding='utf-8')
        else:
            film, steps = film_steps(task)
            if not steps:
                raise SystemExit("no step scripts found for this task's span: give the reference as a script with --solution <file.py>")
            text = bundle(film, steps)
            note = f'{len(steps)} step script(s) of the film'
        (dest / 'solution' / 'solution.py').write_text(text, encoding='utf-8')
        solve = '#!/bin/bash\n# Reference solution: the script that turns the start scene into the accepted result.\nset -e\nmkdir -p /app/out\ncp /solution/solution.py /app/out/solution.py\n'
    (dest / 'solution' / 'solve.sh').write_text(solve, encoding='utf-8')
    # the hidden tests: the checker, the task and its scenes
    t = dest / 'tests'
    full = {k: v for k, v in task.items() if not k.startswith('_')}
    (t / 'task' / 'task.json').write_text(json.dumps(full, indent=1, ensure_ascii=False), encoding='utf-8')
    words = scoring_text(task, mode)
    if words:
        (t / 'rubric.md').write_text(words, encoding='utf-8')          # hidden with the rest of tests/
    for f in ('start.blend', 'reference.blend'):
        shutil.copy2(d / f, t / 'task' / f)
    if (d / 'measures').is_dir():
        shutil.copytree(d / 'measures', t / 'task' / 'measures', ignore=shutil.ignore_patterns('__pycache__'))
    for f in tasks.inputs(task):                    # the reference pictures: `check` in the verifier image needs them
        (t / 'task' / f.relative_to(d)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, t / 'task' / f.relative_to(d))
    shutil.copy2(REPO / 'tools' / 'task-check.py', t / 'checker' / 'tools' / 'task-check.py')
    shutil.copytree(REPO / 'tools' / 'task_check', t / 'checker' / 'tools' / 'task_check',
                    ignore=shutil.ignore_patterns('__pycache__', 'probe_tests', 'skills'))
    for f in ('task_probe.py', 'run_answer.py', 'leftover_probe.py'):
        shutil.copy2(REPO / 'tools' / 'blender' / f, t / 'checker' / 'tools' / 'blender' / f)
    shutil.copy2(REPO / 'machine' / 'lib' / 'bffroot.py', t / 'checker' / 'machine' / 'lib' / 'bffroot.py')
    (t / 'Dockerfile').write_text('# Verifier image: the solver image\'s base and Blender build, plus the checks.\n' + IMAGE + TESTS_TAIL, encoding='utf-8')
    (t / 'test.sh').write_text(test_sh(mode), encoding='utf-8')
    (t / 'rubric.json').write_text(json.dumps(rubric(task, mode, limit), indent=1, ensure_ascii=False), encoding='utf-8')
    return dest, note


def run(task_dir, out, answer='both', solution=None, verify=True, final=False, without_pictures=False):
    """final=True is the export for hand-over (the bundle): the rules on how the weights balance count there.
    Before hand-over the export is a working one, for trying the script form or a container run, and they only warn."""
    task = tasks.load(task_dir)
    task['_without_pictures'] = bool(without_pictures)     # a second export of the same task, to run it from the words alone
    out = Path(out).resolve()                                   # a relative --out must not depend on where Blender is started
    errors, _ = tasks.validate(task, final=final)
    if errors:
        raise SystemExit('the task file has errors (task-check.py validate): ' + '; '.join(errors[:3]))
    base = check.prove(task)                                    # made again when anything changed since
    if base.get('verdict') != 'VALID':
        raise SystemExit('prove the task first: task-check.py check must say VALID')
    from . import ready
    waits = ready.not_ready(task, base)
    if waits:
        raise SystemExit('not ready for an export (task-check.py ready):\n  ' + '\n  '.join(waits))
    if any('judge' in i for i in task['items']):
        raise SystemExit('this export does not carry judge items yet: every item must be measured')
    modes = [m.strip() for m in (task.get('answer') or ['scene', 'script'])] if answer == 'both' else [answer]
    root = task['_dir'].parent.parent                                # <root>/tasks
    meta = json.loads((root / 'harbor.json').read_text(encoding='utf-8')) if (root / 'harbor.json').is_file() else {}
    for mode in modes:
        if mode not in DELIVER:
            raise SystemExit(f'unknown way of answering {mode!r}: scene or script')
        dest, note = export(task, out, mode, meta, solution)
        print(f'{mode}: {dest}' + (f' (solution: {note})' if note else ''))
        if verify and mode == 'script':
            g = check.grade_script(task, dest / 'solution' / 'solution.py', dest.parent / f'.verify-{dest.name}')
            ok = g['gates_passed'] and g['solved']
            print(f"  the solution script, run here: reward {g['reward']}" + (' SOLVED' if ok else ' NOT SOLVED: do not deliver this folder'))
            if not ok:
                for name, gate in g['gates'].items():
                    print(f'    gate {name}: {gate}')
                return 2
    return 0
