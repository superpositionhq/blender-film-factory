"""Put back, in a start built forwards, objects that no left-out step touched but that the rebuild made differently
(a step that does not give the same result on every run). Their shape is taken from the reference, where it is the
film's own. Never used for anything a left-out step changed.
    blender -b start.blend --python take_from_reference.py -- <reference.blend> <object name> [...]"""
import sys

import bpy

args = sys.argv[sys.argv.index('--') + 1:]
ref, names = args[0], args[1:]
for name in names:
    ob = bpy.data.objects[name]
    old = ob.data
    old_name = old.name
    with bpy.data.libraries.load(ref, link=False) as (src, dst):
        dst.meshes = [n for n in src.meshes if n == old_name or n.split('.')[0] == old_name.split('.')[0]][:1]
    new = dst.meshes[0]
    ob.data = new
    bpy.data.meshes.remove(old)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('TOOK', names)
