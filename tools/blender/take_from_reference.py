"""Put back, in a start built forwards, objects that no left-out step touched but that the rebuild made differently
(a step that does not give the same result on every run). Their shape is taken from the reference, where it is the
film's own. Never used for anything a left-out step changed.
    blender -b start.blend --python take_from_reference.py -- <reference.blend> <object name> [...]"""
import sys

import bpy

args = sys.argv[sys.argv.index('--') + 1:]
ref, names = args[0], args[1:]
had = {m.name for m in bpy.data.materials}
for name in names:
    ob = bpy.data.objects[name]
    old = ob.data
    old_name = old.name
    with bpy.data.libraries.load(ref, link=False) as (src, dst):
        dst.meshes = [n for n in src.meshes if n == old_name or n.split('.')[0] == old_name.split('.')[0]][:1]
    new = dst.meshes[0]
    ob.data = new
    bpy.data.meshes.remove(old)
import re
for m in list(bpy.data.materials):                 # a material that came along as a copy of one already here
    base = re.sub(r'\.\d{3}$', '', m.name)
    if base != m.name and base in bpy.data.materials and m.name not in had:
        m.user_remap(bpy.data.materials[base])
bpy.data.orphans_purge(do_recursive=True)
for m in bpy.data.materials:                       # a copy whose original went with the old shape takes its name
    base = re.sub(r'\.\d{3}$', '', m.name)
    if base != m.name and base not in bpy.data.materials and m.name not in had:
        m.name = base
bpy.ops.wm.save_mainfile(compress=True)
print('TOOK', names)
