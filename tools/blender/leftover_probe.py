"""Runs inside Blender, started by tools/task_check. Read-only: lists what a saved file stores that its scenes do
not use (a material no object wears, an action nothing plays, a mesh no object has).

  blender -b <file.blend> --python leftover_probe.py -- <out.json>

out.json: {"stored": {kind: [names]}, "unused": [{"kind", "name", "users", "fake_user"}]}
"""
import json
import sys

import bpy

KINDS = ('objects', 'meshes', 'curves', 'metaballs', 'volumes', 'pointclouds', 'hair_curves', 'lattices', 'armatures',
         'materials', 'node_groups', 'textures', 'images', 'actions', 'collections', 'lights', 'cameras', 'worlds',
         'grease_pencils', 'shape_keys', 'fonts', 'sounds', 'movieclips', 'texts')
out_path = sys.argv[sys.argv.index('--') + 1]
users = bpy.data.user_map()
reach = set(bpy.data.scenes)
grew = True
while grew:                                    # what the scenes use, and what that uses, and so on
    grew = False
    for block, by in users.items():
        if block not in reach and by & reach:
            reach.add(block)
            grew = True
stored, unused = {}, []
for kind in KINDS:
    coll = getattr(bpy.data, kind, None)
    if coll is None:
        continue
    stored[kind] = sorted(b.name for b in coll)
    for b in coll:
        if b not in reach and not (kind == 'images' and b.name in ('Render Result', 'Viewer Node')) \
                and not (kind == 'fonts' and b.name == 'Bfont Regular'):
            unused.append(dict(kind=kind, name=b.name, users=b.users, fake_user=bool(b.use_fake_user)))
json.dump(dict(stored=stored, unused=unused), open(out_path, 'w', encoding='utf-8'), indent=1)
