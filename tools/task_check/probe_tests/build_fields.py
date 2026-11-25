"""Runs inside Blender. Builds fields.blend: shapes made so that one field's right reading is known without looking.

  blender -b --factory-startup --python build_fields.py -- <out dir>

Each shape is one object with a name, its own camera (Cam_<name>) four metres in front of it, and whatever it needs
around it (named Stage_...). fields.json lists what each shape must read. A new field gets a shape here that plainly
has what it measures and one that plainly does not; their readings are the anchors a review note can cite
(tools/task_check/skills/checker-from-review/SKILL.md). Everything glows by itself, so no light or world is needed
and the pictures do not depend on the render engine's lighting.
"""
import math
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index('--') + 1])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, 24, 24
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'
SPACING, count = 12.0, [0]


def glow(name, value):
    """A material that shows as one flat grey of this brightness (0 black to 1 white), whatever the light."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    e, o = nodes.new('ShaderNodeEmission'), nodes.new('ShaderNodeOutputMaterial')
    e.inputs['Color'].default_value = (value, value, value, 1)
    links.new(e.outputs['Emission'], o.inputs['Surface'])
    return m


def place(name):
    """The next free spot: its x, with a camera looking at (x, 0, 1) from four metres in front."""
    x = SPACING * count[0]
    count[0] += 1
    bpy.ops.object.camera_add(location=(x, -4, 1), rotation=(math.radians(90), 0, 0))
    cam = bpy.context.object
    cam.name = f'Cam_{name}'
    sc.camera = sc.camera or cam
    return x


def cube(name, x, z, size, value=0.5, y=0.0):
    bpy.ops.mesh.primitive_cube_add(size=size, location=(x, y, z))
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(glow(f'{name}_glow', value))
    return ob


def card(name, x, size, value, y=0.0, z=1.0):
    """A flat square facing the camera."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(x, y, z), rotation=(math.radians(90), 0, 0))
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(glow(f'{name}_glow', value))
    return ob


bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
bpy.context.object.name = 'Stage_Floor'
bpy.context.object.data.materials.append(glow('Stage_Floor_glow', 0.0))

# object.gap_below: a cube whose underside is 0.8 above the floor, and one that stands on it
cube('Hovering', place('Hovering'), 1.0, 0.4)
cube('Standing', place('Standing'), 0.2, 0.4)

# picture.separation: a pale card before a dark wall, and a grey card before the same grey
x = place('PaleOnDark')
card('PaleOnDark', x, 1.0, 0.8)
card('Stage_PaleOnDark_Wall', x, 8.0, 0.02, y=1.0)
x = place('GreyOnGrey')
card('GreyOnGrey', x, 1.0, 0.2)
card('Stage_GreyOnGrey_Wall', x, 8.0, 0.2, y=1.0)

# picture.visible_share: a card whose left half is covered by a block that has a keyed hide_render (shown).
# Setting the frame puts a keyed value back, so the block must still be hidden when the card is rendered alone.
x = place('HalfCovered')
card('HalfCovered', x, 1.0, 0.6)
block = card('Stage_HalfCovered_Block', x - 0.5, 1.0, 0.1, y=-0.5)
block.hide_render = False
block.keyframe_insert('hide_render', frame=1)
block.keyframe_insert('hide_render', frame=24)

bpy.ops.wm.save_as_mainfile(filepath=str(out / 'fields.blend'))
print('built fields.blend')
