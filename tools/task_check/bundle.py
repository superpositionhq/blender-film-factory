"""Everything about one finished task in one zip, to send to whoever builds and runs it.

  python tools/task-check.py bundle <task> [--out <file.zip>]

Needs no Docker. In the zip:
  harbor/<task>-scene/, harbor/<task>-script/   the task as Harbor tasks (`harbor`), ready to build and run
  task/        the task folder as it stands: task.json, both scenes, measures/, checks.md, changes.md, known_gaps.md,
               start_build/, check/, instruction_check/, examples/ (the judged scenes), ask/ (questions and answers),
               solver_runs/ (each run's prompt, record, answer, grade, fairness.md), measures_trial/
  film/        the film's task files: SPANS.md, spans_chosen.md, skipped.jsonl, scoring_cases.jsonl, harbor.json
  session/<id>/  every agent session that worked on the task: what the person and the agent said (messages.jsonl)
               and what the agent did (actions.jsonl) from the film's recording, and the agent's own transcript with
               its sub-agents' where it is still on this machine
  MANIFEST.json

Left out: rendered pictures and video clips, which can be made again from the scenes (the ones the person was shown,
in ask/, and each scene's card picture are kept), caches, and earlier bundles.
A session counts as having worked on the task when a row of the film's recording names the task folder.
"""
import json
import shutil
import tempfile
import time
import zipfile
from pathlib import Path

from . import harbor, tasks

SKIP_SUFFIX = ('.blend1', '.pyc', '.bundle.zip')
RENDERED = ('.png', '.jpg', '.jpeg', '.exr', '.mp4', '.mov', '.webm')
SKIP_DIR = ('__pycache__',)
FILM_FILES = ('SPANS.md', 'spans.json', 'spans_chosen.md', 'skipped.jsonl', 'scoring_cases.jsonl', 'harbor.json')


def wanted(p, rel=None):
    """rel: the path inside the task folder; given, rendered pictures and clips are kept only under ask/ and as a
    scene's card picture."""
    if p.name.endswith(SKIP_SUFFIX) or any(part in SKIP_DIR for part in p.parts) or p.name == '.DS_Store':
        return False
    if rel is not None and p.suffix.lower() in RENDERED:
        return rel.parts[0] in ('ask', 'inputs') or p.name == 'card.png'
    return True


def sessions_of(recording, needle):
    """{session id: {'messages': [lines], 'actions': [lines]}} for the sessions whose rows name the task folder."""
    rows = {'messages': {}, 'actions': {}}
    ids = set()
    for kind in rows:
        f = recording / f'{kind}.jsonl'
        if not f.is_file():
            continue
        for line in f.read_text(encoding='utf-8', errors='replace').splitlines():
            try:
                sid = json.loads(line).get('session_id')
            except ValueError:
                continue
            if not sid:
                continue
            rows[kind].setdefault(sid, []).append(line)
            if needle in line:
                ids.add(sid)
    return {sid: {k: rows[k].get(sid, []) for k in rows} for sid in sorted(ids)}


def transcripts(sid):
    """The agent's own transcript files for one session id, wherever the agent keeps them on this machine."""
    home, found = Path.home(), []
    for proj in sorted((home / '.claude' / 'projects').glob('*')) if (home / '.claude' / 'projects').is_dir() else []:
        f = proj / f'{sid}.jsonl'
        if f.is_file():
            found.append((f, f.name))
            sub = proj / sid / 'subagents'
            found += [(x, f'subagents/{x.relative_to(sub).as_posix()}') for x in sorted(sub.rglob('*')) if x.is_file()] if sub.is_dir() else []
    codex = home / '.codex' / 'sessions'
    found += [(f, f.name) for f in sorted(codex.rglob(f'*{sid}.jsonl'))] if codex.is_dir() else []
    return found


def run(task_dir, out=None):
    task = tasks.load(task_dir)
    d = task['_dir'].resolve()
    film_tasks, root = d.parent, d.parent.parent.parent
    slug = film_tasks.name
    out = Path(out).resolve() if out else film_tasks / f'{d.name}.bundle.zip'
    manifest = dict(schema='film-task-bundle/1', task=task.get('name'), made=time.strftime('%Y-%m-%dT%H:%M:%S'),
                    harbor=[], harbor_problem=None, sessions=[], files=0, left_out='rendered pictures and clips outside ask/, caches, earlier bundles')
    tmp = Path(tempfile.mkdtemp(prefix='task-bundle-'))
    try:
        try:
            code = harbor.run(d, tmp / 'harbor', final=True)
            if code:
                manifest['harbor_problem'] = 'the solution script did not solve the task when run here: see the command output'
        except SystemExit as e:
            manifest['harbor_problem'] = str(e)
        folders = sorted(p for p in (tmp / 'harbor').glob('*') if p.is_dir() and not p.name.startswith('.')) if (tmp / 'harbor').is_dir() else []
        manifest['harbor'] = [p.name for p in folders]
        sess = sessions_of(root / '.recording' / slug, f'{slug}/{d.name}')
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, allowZip64=True) as z:
            def add(src, name):
                z.write(src, name)
                manifest['files'] += 1
            for folder in folders:
                for f in sorted(folder.rglob('*')):
                    if f.is_file() and wanted(f):
                        add(f, f'harbor/{folder.name}/{f.relative_to(folder).as_posix()}')
            for f in sorted(d.rglob('*')):
                if f.is_file() and wanted(f, f.relative_to(d)) and f.resolve() != out:
                    add(f, f'task/{f.relative_to(d).as_posix()}')
            for name in FILM_FILES:
                if (film_tasks / name).is_file():
                    add(film_tasks / name, f'film/{name}')
            for sid, rows in sess.items():
                for kind, lines in rows.items():
                    if lines:
                        z.writestr(f'session/{sid}/{kind}.jsonl', '\n'.join(lines) + '\n')
                        manifest['files'] += 1
                own = transcripts(sid)
                for src, name in own:
                    add(src, f'session/{sid}/transcript/{name}')
                manifest['sessions'].append(dict(id=sid, messages=len(rows['messages']), actions=len(rows['actions']),
                                                 transcript_files=len(own)))
            z.writestr('MANIFEST.json', json.dumps(manifest, indent=1, ensure_ascii=False))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mb = out.stat().st_size / 1e6
    print(f"harbor: {', '.join(manifest['harbor']) or 'none'}" + (f" (problem: {manifest['harbor_problem']})" if manifest['harbor_problem'] else ''))
    print(f"sessions: {len(manifest['sessions'])} ({sum(s['messages'] for s in manifest['sessions'])} messages, "
          f"{sum(s['actions'] for s in manifest['sessions'])} actions, {sum(s['transcript_files'] for s in manifest['sessions'])} transcript file(s))")
    if not manifest['sessions']:
        print('  no session in the film\'s recording names this task: the bundle has no conversation in it')
    print(f"{manifest['files']} file(s), {mb:.0f} MB - {out}")
    return 2 if manifest['harbor_problem'] or not manifest['harbor'] else 0
