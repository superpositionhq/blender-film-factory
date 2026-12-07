"""Free disk space on a task that has been handed over, without losing anything that cannot be made again.

  python tools/task-check.py tidy <task>             what would go, by folder, and how much (deletes nothing)
  python tools/task-check.py tidy <task> --delete    delete it, and write what went to <task>/tidy.json and changes.md

Only for a task whose bundle exists (<task folder>.bundle.zip beside it): the bundle is the record that was sent.
What goes is what the bundle already leaves out and a scene can make again: still pictures (.png, .jpg, .jpeg, .exr)
anywhere but ask/ (what the person was shown), each scene's card.png and the sheets viewers were given (sheet*.png,
statements/); Blender's .blend1 backups; Python caches.
Everything else stays: both scenes, every judged scene and solver result, video clips, readings, grades, answers,
records, measures and notes. Nothing outside the task folder is touched."""
import json
import shutil
import time

from . import tasks

STILLS = ('.png', '.jpg', '.jpeg', '.exr')


def goes(p, rel):
    if p.name.endswith(('.blend1', '.pyc')):
        return True
    if p.suffix.lower() in STILLS:
        return not (rel.parts[0] in ('ask', 'inputs') or p.name == 'card.png' or 'statements' in rel.parts
                    or p.name.lower().startswith('sheet'))
    return False


def run(task_dir, delete=False):
    task = tasks.load(task_dir)
    d = task['_dir'].resolve()
    bundle = d.parent / f'{d.name}.bundle.zip'
    if not bundle.is_file():
        raise SystemExit(f'no bundle beside the task ({bundle.name}): tidy is for a task that has been handed over')
    folders, files, total = {}, [], 0
    for p in sorted(d.rglob('*')):
        if p.is_symlink() or not p.is_file():
            continue
        rel = p.relative_to(d)
        if not goes(p, rel):
            continue
        size = p.stat().st_size
        key = '/'.join(rel.parts[:2]) if len(rel.parts) > 2 else (rel.parts[0] if len(rel.parts) > 1 else '.')
        n, s = folders.get(key, (0, 0))
        folders[key] = (n + 1, s + size)
        files.append(p)
        total += size
    for key, (n, s) in sorted(folders.items(), key=lambda x: -x[1][1])[:25]:
        print(f'  {s / 1e6:9.1f} MB  {n:6d} file(s)  {key}')
    if len(folders) > 25:
        print(f'  ... and {len(folders) - 25} more folder(s)')
    print(f"{'DELETING' if delete else 'would delete'} {len(files)} file(s), {total / 1e9:.2f} GB, in {d}")
    if not delete:
        print('nothing was deleted: add --delete')
        return 0
    for p in files:
        p.unlink()
    caches = [c for c in d.rglob('__pycache__') if c.is_dir()]
    for c in caches:
        shutil.rmtree(c, ignore_errors=True)
    emptied = 0
    for sub in sorted((x for x in d.rglob('*') if x.is_dir()), key=lambda x: -len(x.parts)):
        try:
            sub.rmdir()                                  # only succeeds on a folder left empty
            emptied += 1
        except OSError:
            pass
    stamp = time.strftime('%Y-%m-%d %H:%M')
    note = dict(when=stamp, files=len(files), bytes=total, bundle=bundle.name,
                folders={k: dict(files=n, bytes=s) for k, (n, s) in sorted(folders.items())})
    log = d / 'tidy.json'
    earlier = json.loads(log.read_text(encoding='utf-8')) if log.is_file() else []
    log.write_text(json.dumps(earlier + [note], indent=1), encoding='utf-8')
    with (d / 'changes.md').open('a', encoding='utf-8') as f:
        f.write(f"\n- {stamp}: tidy after hand-over. {len(files)} still pictures, backups and caches deleted "
                f"({total / 1e9:.2f} GB); they can be rendered again from the scenes kept. List in tidy.json.\n")
    print(f'deleted. {emptied} empty folder(s) removed. Written to tidy.json and changes.md')
    return 0
