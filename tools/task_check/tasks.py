"""Read a task and say what is wrong with it before anything runs. docs/task-format.md has the format."""
import json
import re
from pathlib import Path

from . import verdict

SCHEMA = 'film-task/1'
PHASES = ('layout', 'look', 'motion_light', 'final')
KINDS = ('correction', 'bug_fix', 'feature', 'change', 'whole_film')
SCRIPT_SECONDS = 600


def script_seconds(task):
    """How long the solver's script may run. 600 unless the task sets "script_seconds" (a whole film takes longer)."""
    try:
        return max(60, int(task.get('script_seconds') or SCRIPT_SECONDS))
    except (TypeError, ValueError):
        return SCRIPT_SECONDS


def inputs(task):
    """Files besides the start scene that the solver is given (a whole-film task's reference pictures): paths inside
    the task folder, listed under "inputs". Each reaches the solver as reference/<file name>."""
    d = task.get('_dir')
    return [d / p for p in (task.get('inputs') or [])] if d else []


def given(task):
    """The pictures this run hands to the solver: the task's inputs, or none in a run made without them (to see
    whether the task can still be done from the words alone)."""
    return [] if task.get('_without_pictures') else inputs(task)


def unfinished_siblings(task):
    """For a whole-film task: the film's other tasks that have no bundle yet. A whole-film task reuses their checks
    and pass marks, so it is not started while one of them is still being written."""
    d = task.get('_dir')
    out = []
    for other in sorted(d.parent.iterdir()) if d else []:
        f = other / 'task.json'
        if other == d or not f.is_file():
            continue
        try:
            kind = json.loads(f.read_text(encoding='utf-8')).get('kind')
        except ValueError:
            kind = None
        if kind != 'whole_film' and not (d.parent / f'{other.name}.bundle.zip').is_file():
            out.append(other.name)
    return out
DIMENSIONS = ('completeness', 'requirement_alignment', 'staging', 'modelling', 'materials', 'lighting', 'motion',
              'render_quality', 'engineering')
PROBES = ('object', 'material', 'light', 'world', 'render', 'shots', 'framing', 'motion', 'contact', 'file', 'screen', 'picture', 'lighting', 'change', 'script')
AGGS = ('first', 'last', 'count', 'any', 'all', 'share', 'distinct', 'min', 'max', 'sum', 'mean', 'median', 'range', 'delta')
SELECTOR_KEYS = ('select', 'a', 'b')
# a picture judge answers a plain fact; these words ask for taste, which is measured or left to a person
TASTE = re.compile(r'\b(good|better|best|nice|nicer|appealing|beautiful|pleasing|balanced|intentional|deliberate|well[- ]\w+|'
                   r'professional|polished|quality|aesthetic\w*|tasteful|attractive|convincing|believable|natural|right|correct)\b', re.I)


JUDGE_SHARE = 0.2      # the most of a task's score that judge items may carry: positive and negative weights together,
                       # as a share of all positive weight (owner's rule)

def load(path):
    path = Path(path)
    if path.is_dir():
        path = path / 'task.json'
    task = json.loads(path.read_text(encoding='utf-8'))
    task['_dir'] = path.parent.resolve()
    return task


def parts(item):
    """An item's measured parts as items of their own. A check that needs several readings lists them under
    "parts": [{"measure": .., "expect": ..}, ..]; each part is measured and compared alone (ids R05.1, R05.2, ..)
    and the check folds them (verdict.fold). An item without "parts" is its own single part."""
    if 'parts' not in item:
        return [item]
    return [dict(id=f"{item['id']}.{k}", weight=item['weight'], type='binary', criterion_type='Objective',
                 measure=p['measure'], expect=p.get('expect') or {}) for k, p in enumerate(item['parts'], 1)]


def selector_names(item):
    """Object names an item's measure or judge picks by name: the ones the second-solution rule is about."""
    if 'parts' in item:
        return [n for s in parts(item) for n in selector_names(s)]
    names = []
    m = item.get('measure') or {}
    for key in SELECTOR_KEYS:
        sel = m.get(key)
        if isinstance(sel, str):
            names.append(sel)
        elif isinstance(sel, dict) and 'name' in sel:
            names += sel['name'] if isinstance(sel['name'], list) else [sel['name']]
    for holder in [m] + list((item.get('judge') or {}).get('shots') or []):
        if isinstance(holder.get('camera'), str):
            names.append(holder['camera'])
        if isinstance(holder.get('at'), str):
            names.append(holder['at'])
    return names


MANY_PARTS = 3     # more than this in one positive check is asked about, never refused


def measure_name(m):
    """What a part reads, without the shot or the field: the task's own measure file, else the probe."""
    return str(m.get('file') or m.get('probe') or '')


def validate(task, final=False):
    """(errors, warnings) from the task file alone. The three rules about how the weights balance (two +10 items,
    one negative item, negatives under half the positives) are rules of the delivered rubric. Weights are
    provisional until the task is handed over, so before then (final=False) those three are warnings and do not stop
    a task being proved or a solver being run on it. The export for hand-over passes final=True and they are errors."""
    err, warn = [], []
    balance = err if final else []
    if task.get('schema') != SCHEMA:
        err.append(f'schema must be {SCHEMA!r}')
    for key in ('name', 'title', 'instruction'):
        if not str(task.get(key) or '').strip():
            err.append(f'{key} is missing')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,60}', str(task.get('name') or '')):
        err.append('name: lower-case letters, digits and hyphens, 3 to 61 characters')
    if task.get('phase') not in PHASES:
        err.append(f'phase must be one of {", ".join(PHASES)}')
    if task.get('kind') not in KINDS:
        err.append(f'kind must be one of {", ".join(KINDS)}')
    if task.get('kind') == 'whole_film':
        waiting = unfinished_siblings(task)
        if waiting:
            err.append('a whole-film task is written last: these tasks of the film have no bundle yet: ' + ', '.join(waiting))
    for f in inputs(task):
        if not f.is_file():
            err.append(f'inputs: {f.name} is not in the task folder')
    seed = task.get('seed') or {}
    for key in ('start', 'reference'):
        if not seed.get(key):
            err.append(f'seed.{key} (the step the snapshot was taken at) is missing')
    if task.get('difficulty') not in ('medium', 'hard'):
        err.append('difficulty is medium or hard: a task a strong agent solves in a minute is not a task')
    thread = task.get('thread') or {}
    if not thread.get('directions'):
        err.append('thread.directions (the user.direction rows the thread answers) is missing: a task is a thread a person directed')
    try:
        span = int(seed.get('reference')) - int(seed.get('start'))
        if span < 3:
            warn.append(f'the thread is {span} step(s) from start to reference: under 3 is a single fix, not a thread')
    except (TypeError, ValueError):
        pass
    items = task.get('items') or []
    ids = [i.get('id') for i in items]
    if len(set(ids)) != len(ids):
        err.append('item ids repeat')
    for n, i in enumerate(items, 1):
        tag = i.get('id') or f'item {n}'
        if not re.fullmatch(r'R\d{2,}', str(i.get('id') or '')):
            err.append(f'{tag}: id is R01, R02, ...')
        if len(str(i.get('description') or '')) < 15:
            err.append(f'{tag}: description says in a sentence what is judged')
        if (i.get('weight') or 0) > 0:
            own = i.get('parts') or []
            if len(own) > MANY_PARTS:
                warn.append(f"{tag}: {len(own)} parts in one positive check, and every one must pass. Are they one "
                            'property read in several shots? If they are several properties, make a check for each')
            reads = sorted({measure_name(p.get('measure') or {}) for p in own} - {''})
            if len(reads) > 1:
                warn.append(f"{tag}: its parts read {len(reads)} different measures ({', '.join(reads)}). One check reads "
                            'one property: say in checks.md why these are one, or make a check for each')
        if i.get('dimension') not in DIMENSIONS:
            err.append(f'{tag}: dimension must be one of {", ".join(DIMENSIONS)}')
        if i.get('criterion_type') not in ('Objective', 'Subjective'):
            err.append(f'{tag}: criterion_type is Objective or Subjective')
        if i.get('criterion_necessity') not in ('Explicit', 'Implicit'):
            err.append(f'{tag}: criterion_necessity is Explicit or Implicit')
        if i.get('type') not in ('binary', 'gradient'):
            err.append(f'{tag}: type is binary or gradient')
        if i.get('weight') not in verdict.WEIGHTS:
            err.append(f'{tag}: weight is one of {verdict.WEIGHTS}')
        has_measure, has_judge = 'measure' in i or 'parts' in i, 'judge' in i
        if 'measure' in i and 'parts' in i:
            err.append(f'{tag}: either one measure with expect, or parts, not both')
            continue
        if has_measure == has_judge:
            err.append(f'{tag}: exactly one of measure (with expect) or judge')
            continue
        if has_judge:
            j = i['judge']
            if i.get('criterion_type') != 'Subjective':
                err.append(f'{tag}: a judge item is Subjective')
            if not j.get('shots'):
                err.append(f'{tag}: judge.shots names at least one frame to render')
            if len(str(j.get('question') or '')) < 15:
                err.append(f'{tag}: judge.question is one question a picture can answer')
            for text in [str(j.get('question') or '')] + [str(v) for v in (j.get('levels') or {}).values()]:
                hit = TASTE.search(text)
                if hit:
                    err.append(f'{tag}: a judge is asked a plain fact, never taste ("{hit.group(0)}" in "{text[:60]}"): '
                               'measure it or leave it out')
                    break
            if i.get('type') == 'gradient' and sorted((j.get('levels') or {}).keys()) != ['0', '0.25', '0.5', '0.75', '1']:
                err.append(f'{tag}: a gradient judge item describes the five levels "1", "0.75", "0.5", "0.25", "0"')
            if i.get('weight', 0) >= 10:
                warn.append(f'{tag}: a +10 item decided by a judge; prefer a measurement for what decides the task')
            continue
        if 'parts' in i:
            if i.get('type') != 'binary':
                err.append(f'{tag}: an item with parts is binary')
            for s in parts(i)[1:]:                              # the first part is checked in full below
                if s['measure'].get('probe') not in PROBES:
                    err.append(f"{s['id']}: measure.probe must be one of {', '.join(PROBES)}")
                if s['expect'].get('op') not in verdict.OPS:
                    err.append(f"{s['id']}: expect.op must be one of {', '.join(verdict.OPS)}")
                if s['measure'].get('agg') != 'count' and 'field' not in s['measure']:
                    err.append(f"{s['id']}: measure.field is missing")
        first = parts(i)[0]
        m, e = first['measure'], first.get('expect') or {}
        if i.get('criterion_type') != 'Objective':
            err.append(f'{tag}: a measured item is Objective')
        if m.get('probe') not in PROBES:
            err.append(f'{tag}: measure.probe must be one of {", ".join(PROBES)}')
        if m.get('probe') == 'script':
            f = str(m.get('file') or '')
            if not f.startswith('measures/') or not f.endswith('.py') or '..' in f:
                err.append(f'{tag}: a task measurement names its file: "file": "measures/<name>.py"')
            elif task.get('_dir') and not (task['_dir'] / f).is_file():
                err.append(f'{tag}: {f} is missing from the task folder')
        if m.get('agg', 'first') not in AGGS:
            err.append(f'{tag}: measure.agg must be one of {", ".join(AGGS)}')
        if m.get('agg') != 'count' and 'field' not in m:
            err.append(f'{tag}: measure.field is missing')
        if 'gradient' in e:
            if i.get('type') != 'gradient':
                err.append(f'{tag}: expect.gradient belongs to a gradient item')
        else:
            if i.get('type') == 'gradient':
                err.append(f'{tag}: a gradient item needs expect.gradient')
            if e.get('op') not in verdict.OPS:
                err.append(f'{tag}: expect.op must be one of {", ".join(verdict.OPS)}')
            elif e['op'] not in ('true', 'false', 'changed', 'unchanged') and not any(
                    k in e for k in ('value', 'calibrate', 'start_plus', 'start_times')):
                err.append(f'{tag}: expect needs value, calibrate, start_plus or start_times')
        if m.get('probe') == 'screen' and 'value' in e and e.get('op') not in ('true', 'false'):
            warn.append(f'{tag}: a brightness threshold as a literal; calibrate it or make it relative to the start')
    pos = [i for i in items if isinstance(i.get('weight'), int) and i['weight'] > 0]
    neg = [i for i in items if isinstance(i.get('weight'), int) and i['weight'] < 0]
    if sum(1 for i in pos if i['weight'] == 10) < 2:
        balance.append('at least 2 items of weight +10 (what decides whether the task is done)')
    if not neg:
        balance.append('at least 1 negative item (an error that would spoil the result, such as breaking what was right)')
    if pos and sum(-i['weight'] for i in neg) >= 0.5 * sum(i['weight'] for i in pos):
        balance.append('the negative weights must add up to less than half the positive weights')
    if not final:
        warn += ['before hand-over, when the weights are settled: ' + b for b in balance]
    judged = sum(abs(i['weight']) for i in pos + neg if 'judge' in i)
    if pos and judged > JUDGE_SHARE * sum(i['weight'] for i in pos):
        err.append(f"judge items carry {judged} of {sum(i['weight'] for i in pos)} points: no more than "
                   f"{JUDGE_SHARE:.0%} of a task's score may rest on a judge (owner's rule); measure the rest")
    measured = [i for i in pos if ('measure' in i or 'parts' in i) and i.get('required', True)]
    if len(measured) < 3:
        err.append('at least 3 required positive items that are measured, not judged')
    return err, warn


def second_solution(task, start_objects):
    """Names an item selects must exist in the start scene or be given in the instruction: a check that leans on a
    name only the reference has would fail a different, equally good solution."""
    problems = []
    text = task.get('instruction') or ''
    for i in task.get('items') or []:
        for name in selector_names(i):
            if name not in start_objects and name not in text:
                problems.append(f"{i['id']}: selects {name!r}, which is not in the start scene and not named in the instruction")
    return problems


def public_half(task):
    """What the solving agent is given: no items, no reference."""
    seed = {k: v for k, v in (task.get('seed') or {}).items() if k not in ('reference',)}
    return {k: v for k, v in task.items() if k in ('schema', 'name', 'title', 'instruction', 'phase', 'kind', 'limits')} | {'seed': seed}
