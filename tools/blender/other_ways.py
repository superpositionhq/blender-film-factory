"""Blender side of `task-check.py otherways`: the same film, built another way.

  blender -b <reference.blend> --python other_ways.py -- <job.json>

job.json: {"ways": ["names", "root", "modifier"], "keep": ["Kettle", ...], "frames": [96, 121], "width": 480,
           "save": "<copy.blend>" or null, "stills": "<folder>"}

Applies the ways in order to the open scene, renders the frames as small stills into "stills", and saves the copy.
With "ways": [] it only renders (the reference's own stills, to compare the copies against). Writes
<stills>/made.json: what each way changed and what it left alone.

The ways (each must leave the picture the same; the caller compares the stills and drops a way that does not):
  names     every object, mesh, material, collection, node group, action and image gets a neutral name, except the
            names the brief gives
  root      everything is put under one new empty, which is moved and turned a little about the vertical: nothing sits
            where it sat in the world, though every thing sits where it did beside the others
  modifier  each plain mesh object's shape is moved off its base mesh into a modifier: the base mesh is one point,
            and the shape comes from a hidden object through a geometry-nodes modifier put first in the stack
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix


def way_names(keep):
    n = 0
    kept = set(keep)
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.collections,
                 bpy.data.node_groups, bpy.data.actions, bpy.data.images, bpy.data.lights, bpy.data.cameras):
        for idb in list(coll):
            if idb.library or idb.name in kept:
                continue
            n += 1
            idb.name = f'x_{n:04d}'
    return dict(renamed=n, kept=sorted(k for k in kept if k in bpy.data.objects))


def way_root():
    sc = bpy.context.scene
    roots = [o for o in sc.objects if o.parent is None]
    e = bpy.data.objects.new('x_root', None)
    sc.collection.objects.link(e)
    for o in roots:
        o.parent = e
        o.matrix_parent_inverse = Matrix.Identity(4)
    e.location = (3.7, -2.2, 0.0)
    e.rotation_euler = (0.0, 0.0, math.radians(23.0))
    return dict(moved=len(roots), by=[3.7, -2.2, 0.0], turned_degrees=23)


def _plain(o):
    if o.type != 'MESH' or o.library or o.data.library:
        return 'not a mesh of this file'
    if o.data.shape_keys:
        return 'shape keys'
    if o.vertex_groups:
        return 'vertex groups'
    if o.particle_systems:
        return 'particles'
    if o.data.users > 1:
        return 'shares its mesh'
    if len(o.data.vertices) < 3:
        return 'no shape'
    return None


def way_modifier():
    sc = bpy.context.scene
    done, left = [], {}
    for o in list(sc.objects):
        why = _plain(o)
        if why:
            if o.type == 'MESH':
                left[o.name] = why
            continue
        src = o.data
        holder = bpy.data.objects.new(o.name + '_shape', src)
        sc.collection.objects.link(holder)
        holder.hide_render = True
        holder.hide_viewport = True
        holder.parent = o
        point = bpy.data.meshes.new(src.name + '_point')
        point.from_pydata([(0.0, 0.0, 0.0)], [], [])
        for m in src.materials:
            point.materials.append(m)
        o.data = point
        tree = bpy.data.node_groups.new(o.name + '_from', 'GeometryNodeTree')
        tree.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        info = tree.nodes.new('GeometryNodeObjectInfo')
        info.transform_space = 'ORIGINAL'
        info.inputs['Object'].default_value = holder
        if 'As Instance' in info.inputs:
            info.inputs['As Instance'].default_value = False
        out = tree.nodes.new('NodeGroupOutput')
        tree.links.new(info.outputs['Geometry'], out.inputs[0])
        mod = o.modifiers.new('x_shape', 'NODES')
        mod.node_group = tree
        while o.modifiers[0] != mod:
            o.modifiers.move(len(o.modifiers) - 1 if o.modifiers[-1] == mod else list(o.modifiers).index(mod), 0)
        done.append(o.name)
    return dict(rebuilt=len(done), left=left)


WAYS = dict(names=lambda job: way_names(job.get('keep') or []), root=lambda job: way_root(), modifier=lambda job: way_modifier())


def stills(job):
    sc = bpy.context.scene
    out = Path(job['stills'])
    out.mkdir(parents=True, exist_ok=True)
    r = sc.render
    r.resolution_percentage = max(1, round(100 * job.get('width', 480) / max(1, r.resolution_x)))
    r.image_settings.file_format = 'PNG'
    r.use_file_extension = True
    markers = sorted(sc.timeline_markers, key=lambda m: m.frame)
    for f in job['frames']:
        sc.frame_set(int(f))
        cam = [m.camera for m in markers if m.frame <= f and m.camera]
        if cam:
            sc.camera = cam[-1]
        r.filepath = str(out / f'f{int(f):05d}')
        bpy.ops.render.render(write_still=True)


def main():
    job = json.loads(Path(sys.argv[sys.argv.index('--') + 1]).read_text(encoding='utf-8'))
    made = {}
    for w in job.get('ways') or []:
        try:
            made[w] = WAYS[w](job)
        except Exception as e:  # a way that cannot be applied to this scene is reported, not fatal
            made[w] = dict(error=f'{type(e).__name__}: {e}')
    bpy.context.view_layer.update()
    stills(job)
    if job.get('save'):
        bpy.ops.wm.save_as_mainfile(filepath=job['save'], copy=True, compress=True)
    Path(job['stills'], 'made.json').write_text(json.dumps(made, indent=1), encoding='utf-8')


main()
