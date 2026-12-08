"""A read-only audit of a task by an agent that has seen nothing of how it was made.

  python tools/task-check.py audit <task> [--agent claude|codex] [--prepare]

Copies what the solver gets (the instruction and its pictures) into <task>/audit/1_what_the_builder_gets/ and the
grader (checks.md, task.json, measures/, known_gaps.md) into <task>/audit/2_grader/, and starts one fresh agent in
<task>/audit/ that may only read. It works in two passes: blind on the first folder, then the grader. Its answer is
<task>/audit/REPORT.md. By default the agent is the other one than the session's own (Codex from Claude Code, Claude
from Codex) when it is installed, since another model reads differently; --prepare only makes the folders and
PROMPT.md, for a fresh reader started by hand.

The report is a list of claims read from the files, nothing was run: each is tested on a scene before anything is
changed for it.
"""
import shutil
import subprocess
from pathlib import Path

from . import solve

PROMPT = '''You are auditing the grader of a task before any model attempts it. Read only; change nothing; do not run Blender.

The task: an AI agent gets the brief and the pictures in 1_what_the_builder_gets/ and must produce the result in Blender 5.2, headless, in code. Its scene is then scored by the checks in 2_grader/ (checks.md has each check as a sentence, task.json has the pass marks and weights, measures/ has the code that reads each check from the scene, known_gaps.md lists what is deliberately not scored).

Work in two passes and keep them separate in your answer.

Pass 1, blind. Open ONLY 1_what_the_builder_gets/ (brief.txt, and every picture; look at each one). Write: (a) what you would build, as a list; (b) everything in the brief or pictures that is unclear, or where two honest builders would build different things; (c) which things you would expect to be scored.

Pass 2, the grader. Now open 2_grader/. Report, most serious first, each with the check id and the file and line that shows it:
1. Checks an honest, good result could fail: the measure depends on object names, scene structure, a material or node setup, a kind of object, a size in real units, or a technique the brief does not require; marks tighter than the brief or pictures justify.
2. Checks a lazy or wrong result could pass: a measure that can be met without the thing being visible. Give the cheapest scene that would do it.
3. Things from your pass 1 list (c) that no check scores and known_gaps.md does not mention; and checks that score something the brief and pictures never tell the builder.
4. Measure code that can stop with an error, divide by zero, or give a reading that changes with render noise, on a scene built differently from the reference.
5. Weights: a cheap thing worth too much, or a hard central thing worth too little.
6. Files that disagree with each other (checks.md against task.json, the brief against a check's sentence).

Be specific and brief. No praise. If you could not verify something from the files, say so.
'''


def prepare(task):
    d = task['_dir']
    out = d / 'audit'
    gets, grader = out / '1_what_the_builder_gets', out / '2_grader'
    for p in (gets, grader):
        if p.is_dir():
            shutil.rmtree(p)
        p.mkdir(parents=True)
    (gets / 'brief.txt').write_text((task.get('instruction') or '').strip() + '\n', encoding='utf-8')
    for rel in task.get('inputs') or []:
        src = d / rel
        if src.is_file():
            shutil.copy2(src, gets / src.name)
    for name in ('checks.md', 'task.json', 'known_gaps.md'):
        if (d / name).is_file():
            shutil.copy2(d / name, grader / name)
    if (d / 'measures').is_dir():
        shutil.copytree(d / 'measures', grader / 'measures', ignore=shutil.ignore_patterns('__pycache__', '*.png', '*.blend', '*.npy'))
    (out / 'PROMPT.md').write_text(PROMPT, encoding='utf-8')
    return out


def other_agent():
    mine = solve.which_agent()
    for a in (('codex', 'claude') if mine == 'claude' else ('claude', 'codex')):
        if shutil.which(a):
            return a
    return None


def run(task, agent=None, prepare_only=False, limit=1800):
    out = prepare(task)
    if prepare_only:
        print(f'{out}: start one fresh reader in this folder with PROMPT.md; it writes REPORT.md')
        return 0
    agent = agent or other_agent()
    if not agent:
        raise SystemExit(f'no agent command line found; folders are ready in {out} (--prepare), start a fresh reader by hand')
    report = out / 'REPORT.md'
    if agent == 'codex':
        cmd = ['codex', 'exec', '-s', 'read-only', '--skip-git-repo-check', '-C', str(out), '-o', str(report), PROMPT]
    else:
        cmd = ['claude', '-p', PROMPT, '--allowedTools', 'Read,Glob,Grep', '--permission-mode', 'default']
    try:
        r = subprocess.run(cmd, cwd=str(out), stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=limit)
    except subprocess.TimeoutExpired:
        raise SystemExit(f'the audit did not finish in {limit} s')
    (out / 'run.log').write_text((r.stdout or '') + (r.stderr or ''), encoding='utf-8')
    if agent != 'codex' and r.stdout.strip():
        report.write_text(r.stdout, encoding='utf-8')
    if not report.is_file() or not report.read_text(encoding='utf-8').strip():
        raise SystemExit(f'the {agent} audit wrote no report (see {out / "run.log"}); the folders are ready for a reader started by hand')
    print(f'{report} (by {agent}): claims read from the files, nothing was run. Test each on a scene before changing anything for it.')
    return 0
