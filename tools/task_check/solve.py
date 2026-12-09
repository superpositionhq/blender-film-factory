"""One isolated attempt at a task by a fresh agent, to see whether the task is fair.

  python tools/task-check.py solve <task> [--agent claude|codex] [--answer script|scene] [--limit 7200] [--model <name>]

The answer is a bpy script unless --answer scene is given: the script form is the task that is delivered and tested to
the end. A blind build (--nudge) always saves the scene, since it is only material to look at.

Starts the agent's own command line, headless, in a new empty folder outside the film root that holds only the
start scene. The agent is given the task's instruction word for word, with the lines that say how to hand the answer
in; the session that wrote the task writes none of it. Needs no Docker and no key beyond the agent's own sign-in.

Kept in <task>/solver_runs/<time>-<agent>/:
  prompt.md      exactly what the agent was given
  record.jsonl   everything the agent did, as its command line reports it
  outside.json   every place in the record that names a path under the film root, the task or the film, and every
                 search of the whole disk: the process boundary blocks private files. A run that names these paths in an action is excluded.
  the answer     scene.blend or solution.py as the agent left it
  grade/         the answer scored by the task's checks
  run.json       agent, seconds, exit code, whether the run counts, the reward

This is the early check. The run that decides is made again in the task's container, where the agent cannot reach
anything but the instruction and the start scene.

  python tools/task-check.py solve <task> --nudge "<one line>" [--kind method|reading|unsaid] [--limit 900]

A blind build, not a solver run: the same fresh agent, the same empty folder and the same instruction, with one
line added that pushes it somewhere a solver might go by itself (build it another way, read a loose word another
way, do something unusual where the instruction says nothing). It is told to make one complete pass and stop. It
needs no checks and is not graded: it can run before any check exists. Kept in <task>/builds/<time>-<kind>/ with
prompt.md, record.jsonl, outside.json, scene.blend and run.json (the nudge, the kind). A build is material to
show the person and to try the checks on. It is never evidence that the task is fair or solvable.
"""
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from . import check, harbor, isolation, ready, tasks

SEARCHES = (r'\bfind\s+/(?:\s|$)', r'\bfind\s+~', r'\bfind\s+/Users\b', r'\bfind\s+/home\b', r'\bmdfind\b', r'\blocate\s',
            r'\bfind\s+[A-Za-z]:\\', r'Get-ChildItem\s+-Path\s+[A-Za-z]:\\\s')


def which_agent():
    import os
    if os.environ.get('CLAUDECODE') or os.environ.get('CLAUDE_CODE_ENTRYPOINT'):
        return 'claude'
    if os.environ.get('CODEX_HOME') or os.environ.get('CODEX_SANDBOX') or os.environ.get('CODEX_MANAGED_BY_NPM'):
        return 'codex'
    return 'claude' if shutil.which('claude') else 'codex' if shutil.which('codex') else None


BUILD_TAIL = ('For this attempt only: {nudge}\nMake one complete pass that does everything asked, look at a rendered '
              'frame once to see that it is there, and stop. Do not spend time polishing.')


def prompt_for(task, mode, work, exe, limit):
    scene = work / 'scene.blend'
    if mode == 'scene':
        tail = (f'The scene is `{scene}`. Use the factory_blender tool to run Blender 5.2 headlessly. Its args are Blender command-line arguments. Work in any way '
                f'you like, inside the folder `{work}` only. Save your result to `{scene}`.')
    else:
        tail = (f'The scene is `{scene}`. Use the factory_blender tool to run Blender 5.2 headlessly. Its args are Blender command-line arguments. Work inside the '
                f'folder `{work}` only. Hand in one Python script, `{work / "solution.py"}`. It will be run as '
                f'`blender -b scene.blend --python solution.py` on a fresh copy of the scene, and the scene as your '
                f'script leaves it is what is judged; nothing you save yourself is looked at. The script must finish '
                f'without an error within {tasks.script_seconds(task)} seconds, must not read any file other than the scene it runs in, and '
                f'must leave the same result every time it is run.')
    return f"{task['instruction'].strip()}\n\n{tail}\n"


def command(agent, prompt, work, model, forbidden):
    return isolation.solver_command(agent, prompt, work, model, check.bffroot.blender())


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def actions(record):
    """What the agent itself asked to do: the inputs of its tool calls and the commands it ran (never the prompt it
    was given or the output that came back, which may name any path)."""
    for line in record.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        msg = d.get('message') if isinstance(d.get('message'), dict) else None
        for block in (msg or {}).get('content') or [] if msg and d.get('type') == 'assistant' else []:
            if isinstance(block, dict) and block.get('type') == 'tool_use':
                yield block.get('name'), list(strings(block.get('input')))
        item = d.get('item') if isinstance(d.get('item'), dict) else None                # codex --json
        if item and item.get('type') in ('command_execution', 'file_change', 'mcp_tool_call', 'web_search'):
            keys = {k: v for k, v in item.items() if k in ('command', 'changes', 'path', 'arguments', 'query')}
            yield item.get('type'), list(strings(keys))


def outside(record, forbidden, work):
    found = []
    for name, texts in actions(record):
        for t in texts:
            for p in forbidden:
                if str(p) in t:
                    found.append(dict(action=name, why=f'names {p}', text=t[:400]))
                    break
            else:
                if any(re.search(s, t) for s in SEARCHES):
                    found.append(dict(action=name, why='searches the whole disk', text=t[:400]))
    return found


def blender_tool_unavailable(record):
    """Distinguish a controller that cancelled every tool call from an attempted Blender solution."""
    responses = []
    for line in record.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        item = event.get('item') or {}
        if event.get('type') == 'item.completed' and item.get('server') == 'factory_blender' and item.get('tool') == 'blender':
            responses.append(item)
    return bool(responses) and all(row.get('error') and row.get('result') is None for row in responses)


def given_stamp(task, answer):
    """A hash of everything the solver is handed: the instruction, the start scene, the pictures, the form of the
    answer and the script's time limit. A run made early is graded later only if this is unchanged."""
    import hashlib
    h = hashlib.sha256()
    h.update((task.get('instruction') or '').strip().encode('utf-8'))
    h.update(f'|{answer}|{tasks.script_seconds(task)}|'.encode('utf-8'))
    for f in [task['_dir'] / 'start.blend', *tasks.given(task)]:
        h.update(f.name.encode('utf-8'))
        h.update(hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()[:16]


def grade_early(task_dir, run_dir, grader_graphics=False):
    """Grade a run that was made before the task was ready (--early), now that it is. Refused while the task is
    not ready, and when anything the solver was handed has changed since: that run was of another task."""
    task = tasks.load(task_dir)
    out = Path(run_dir).resolve()
    info = json.loads((out / 'run.json').read_text(encoding='utf-8'))
    if not info.get('early'):
        raise SystemExit('this run was not made with --early: it was graded when it was made')
    task['_without_pictures'] = bool(info.get('without_pictures'))
    now = given_stamp(task, info['answer'])
    if now != info.get('given'):
        info.update(counts=False, note='what the solver was handed (instruction, start, pictures, answer form or limit) '
                                       'has changed since this run: it was a run of another task and does not count')
        (out / 'run.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
        raise SystemExit('THIS RUN DOES NOT COUNT: what the solver was handed has changed since it ran. Make the run again.')
    base = check.prove(task)
    if base.get('verdict') != 'VALID':
        raise SystemExit('prove the task first: task-check.py check must say VALID')
    waits = ready.not_ready(task, base)
    if waits:
        raise SystemExit('not ready to grade a solver run (task-check.py ready):\n  ' + '\n  '.join(waits))
    thing = out / ('scene.blend' if info['answer'] == 'scene' else 'solution.py')
    if not info.get('handed_in') or not thing.is_file():
        raise SystemExit('nothing was handed in: there is nothing to grade')
    if info.get('outside'):
        raise SystemExit('this run does not count (outside.json): it is not graded')
    if info['answer'] == 'scene':
        g = check.grade(task, thing, out / 'grade', isolated=True, grader_graphics=grader_graphics)
    else:
        g = check.grade_script(task, thing, out / 'grade', isolated=True, grader_graphics=grader_graphics)
        info['gates_passed'] = g.get('gates_passed')
    info.update(reward=g['reward'], solved=g['solved'], graded=True, counts=True, proved=base.get('proved'))
    (out / 'run.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    print(f"reward {g['reward']}{' SOLVED' if g['solved'] else ''} (a run made early, graded now that the task is ready)")
    print(out)
    return 0


def run(task_dir, agent=None, answer='script', limit=None, model=None, nudge=None, kind=None, grader_graphics=False, without_pictures=False,
        early=False):
    task = tasks.load(task_dir)
    build = bool(nudge and nudge.strip())
    limit = int(limit or (900 if build else 7200))
    if build:
        answer = 'scene'
        if not (task.get('instruction') or '').strip():
            raise SystemExit('a build needs the instruction in task.json')
        if not (task['_dir'] / 'start.blend').is_file():
            raise SystemExit('a build needs start.blend')
    if early and not build:
        if not (task.get('instruction') or '').strip() or not (task['_dir'] / 'start.blend').is_file():
            raise SystemExit('an early run needs the instruction in task.json and start.blend')
    if not build and not early:
        base = check.prove(task)                                   # made again when anything changed since
        if base.get('verdict') != 'VALID':
            raise SystemExit('prove the task first: task-check.py check must say VALID')
        waits = ready.not_ready(task, base)
        if waits:
            raise SystemExit('not ready for a solver run (task-check.py ready):\n  ' + '\n  '.join(waits))
    if answer not in harbor.DELIVER:
        raise SystemExit('--answer is scene or script')
    agent = agent or which_agent()
    if not agent or not shutil.which(agent):
        raise SystemExit(f'no agent command line found ({agent or "claude or codex"}): name one with --agent')
    exe = check.bffroot.blender()
    d = task['_dir'].resolve()                                     # a task named as "." must not make "." a forbidden path
    root = d.parent.parent.parent                                   # <BFF_ROOT>
    film = root / 'films' / d.parent.name
    forbidden = [p for p in (root, d, film, check.REPO.resolve()) if p.is_absolute() and len(p.parts) > 2]
    out = (d / 'builds' / f"{time.strftime('%Y%m%d-%H%M%S')}-{kind or 'nudge'}" if build
           else d / 'solver_runs' / f"{time.strftime('%Y%m%d-%H%M%S')}-{agent}-{answer}{'-without-pictures' if without_pictures else ''}")
    out.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix='task-solve-')).resolve()
    shutil.copy2(d / 'start.blend', work / 'scene.blend')
    task['_without_pictures'] = bool(without_pictures)
    given = tasks.given(task)
    if given:
        (work / 'reference').mkdir()
        for f in given:
            shutil.copy2(f, work / 'reference' / f.name)
    prompt = prompt_for(task, answer, work, exe, limit)
    if given:
        prompt += (f"\nThe reference pictures are in `{work / 'reference'}`: " + ', '.join(f.name for f in given) + '.\n')
    if build:
        prompt += '\n' + BUILD_TAIL.format(nudge=nudge.strip()) + '\n'
    (out / 'prompt.md').write_text(prompt, encoding='utf-8')
    cmd = command(agent, prompt, work, model, forbidden)
    print(f'{agent} is working in {work} (limit {limit} s); its record goes to {out}', flush=True)
    t0 = time.time()
    with open(out / 'record.jsonl', 'w', encoding='utf-8') as rec, open(out / 'stderr.txt', 'w', encoding='utf-8') as err:
        try:
            code = subprocess.run(cmd, cwd=str(work), stdout=rec, stderr=err, stdin=subprocess.DEVNULL, timeout=limit).returncode
            timed_out = False
        except subprocess.TimeoutExpired:
            code, timed_out = 124, True
    seconds = round(time.time() - t0)
    record = (out / 'record.jsonl').read_text(encoding='utf-8', errors='replace')
    found = outside(record, [str(p) for p in forbidden], work)
    (out / 'outside.json').write_text(json.dumps(found, indent=1, ensure_ascii=False), encoding='utf-8')
    thing = work / ('scene.blend' if answer == 'scene' else 'solution.py')
    reward, solved, gates = None, None, None
    handed_in = False
    grade_error = "Blender access failed before any tool result was received." if blender_tool_unavailable(record) else None
    try:
        if thing.is_file() and code == 0 and not timed_out:
            isolation.copy_regular(thing, out / thing.name)
            handed_in = True
        if handed_in and not build and not early and not found and not grade_error:
            if answer == 'scene':
                g = check.grade(task, out / thing.name, out / 'grade', isolated=True, grader_graphics=grader_graphics)
            else:
                g = check.grade_script(task, out / thing.name, out / 'grade', isolated=True, grader_graphics=grader_graphics)
                gates = g.get('gates_passed')
            reward, solved = g['reward'], g['solved']
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired, SystemExit) as exc:
        grade_error = str(exc)
    info = dict(agent=agent, model=model, answer=answer, seconds=seconds, exit_code=code, timed_out=timed_out,
                handed_in=handed_in, counts=handed_in and not found and grade_error is None,
                outside=len(found), reward=reward, solved=solved, grading_error=grade_error,
                gates_passed=gates, work_folder=str(work), isolated=True)
    if early and not build:
        info.update(early=True, graded=False, counts=False, without_pictures=bool(without_pictures), given=given_stamp(task, answer),
                    note='made before the task was ready: not graded yet. Grade it with solve --grade <this folder> '
                         'once ready says READY; it counts only if what the solver was handed is unchanged')
    if build:
        info.update(build=True, nudge=nudge.strip(), kind=kind, counts=False,
                    note='a blind build with a nudge: not a solver run, not graded, no evidence of fairness')
    (out / 'run.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    print(f"finished in {seconds} s (exit {code}{', timed out' if timed_out else ''}); "
          + ('a build, not graded' if build and handed_in else
             'an early run, not graded yet (solve --grade)' if early and handed_in else
             f"reward {reward}{' SOLVED' if solved else ''}" if handed_in else 'nothing handed in'))
    if found:
        print(f'THIS RUN DOES NOT COUNT: the record names {len(found)} place(s) outside the solver\'s folder (outside.json)')
    else:
        print('the record names nothing outside the solver\'s folder')
    print(out)
    if grade_error:
        print("Isolated grading did not finish:", grade_error)
    return 0 if handed_in and not grade_error else 1
