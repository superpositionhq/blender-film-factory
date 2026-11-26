"""Runs inside Blender. Builds fields.blend: shapes made so that one field's right reading is known without looking.

  blender -b --factory-startup --python build_fields.py -- <out dir>

Each shape is one object with a name, its own camera (Cam_<name>) four metres in front of it, and whatever it needs
around it (named Stage_...). fields.json lists what each shape must read. A new field gets a shape here that plainly
has what it measures and one that plainly does not; their readings are the anchors a review note can cite
(tools/task_check/skills/checker-from-review/SKILL.md). Shapes glow by themselves, so their pictures do not depend
on the render engine's lighting; only the shapes built for a field that measures light are matt and have lamps.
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

def lamp(name, kind, location, energy, rotation=(0, 0, 0), shadow=True):
    bpy.ops.object.light_add(type=kind, location=location, rotation=rotation)
    ob = bpy.context.object
    ob.name = name
    ob.data.energy, ob.data.use_shadow = energy, shadow
    return ob


def matt(name, value=0.8):
    """A material that only shows what light reaches it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (value, value, value, 1)
    b.inputs['Roughness'].default_value = 1.0
    return m


def turning(name, x, degrees):
    """A cube that turns about the line away from its camera, from frame 1 to 24. The camera looks along +y, so a
    positive turn about y is clockwise in the picture."""
    ob = cube(name, x, 1.0, 0.6)
    ob.keyframe_insert('rotation_euler', frame=1)
    ob.rotation_euler[1] = math.radians(degrees)
    ob.keyframe_insert('rotation_euler', frame=24)
    return ob


# framing.defocus: a card the camera is focused on, and the same card with the focus set three metres short of it
# through a wide-open lens: (50 mm / 1.4) * 50 / (1000 - 50) * (3 / 4) = 1.41 mm on a 36 mm sensor = 0.0392
for name, focus, stop in (('InFocus', 4.0, 4.0), ('BehindFocus', 1.0, 1.4)):
    card(name, place(name), 1.0, 0.6)
    lens = bpy.data.objects[f'Cam_{name}'].data
    lens.lens, lens.sensor_width = 50.0, 36.0
    lens.dof.use_dof, lens.dof.focus_distance, lens.dof.aperture_fstop = True, focus, stop

# motion.turn_ccw_deg and motion.touched: a cube that turns a quarter clockwise in the picture with nothing near it,
# one that turns a quarter counterclockwise, and one that is turned while a moving block stays against it
turning('TurnsClockwise', place('TurnsClockwise'), 90)
turning('TurnsCounterclockwise', place('TurnsCounterclockwise'), -90)
x = place('TurnedByBlock')
turning('TurnedByBlock', x, -90)
block = cube('Stage_TurnedByBlock_Block', x + 0.4, 1.0, 0.3)
block.keyframe_insert('location', frame=1)
block.location.z = 1.3
block.keyframe_insert('location', frame=24)

# picture.sun_share: one sun for the whole scene, coming down at 60 degrees from behind the cameras. A matt card in
# it with a lamp before it that gives about as much again, and the same card under an awning that keeps the sun off, lit by a lamp only.
# Every other shape glows by itself and shows no light, so the sun changes none of their readings.
lamp('Stage_Sun', 'SUN', (0, -6, 8), 2.0, rotation=(math.radians(30), 0, 0))
x = place('InSun')
card('InSun', x, 1.0, 0.0).data.materials[0] = matt('InSun_matt')
lamp('Stage_InSun_Fill', 'POINT', (x, -2, 1), 20.0, shadow=False)
x = place('SunShadedOff')
card('SunShadedOff', x, 1.0, 0.0).data.materials[0] = matt('SunShadedOff_matt')
lamp('Stage_SunShadedOff_Lamp', 'POINT', (x, -2, 1), 20.0, shadow=False)
awning = card('Stage_SunShadedOff_Awning', x, 1.0, 0.0, y=-1.0, z=2.8)
awning.scale = (3.0, 1.6, 1.0)

# lighting.key_spread_deg: a wide wall with a strong lamp 0.6 in front of its middle (the light reaches the edges of
# the picture from quite another side than its middle), and the same wall lit by a narrow spot from 40 metres back
x = place('LampCloseBy')
card('LampCloseBy', x, 4.0, 0.3)
lamp('Stage_LampCloseBy_Lamp', 'POINT', (x, -0.6, 1), 2000.0)
x = place('LampFarOff')
card('LampFarOff', x, 4.0, 0.3)
spot = lamp('Stage_LampFarOff_Spot', 'SPOT', (x, -40, 1), 2.0e6, rotation=(math.radians(90), 0, 0))
spot.data.spot_size = math.radians(10)

# picture.edge_width: the hard-edged PaleOnDark card above, and a glowing card three metres behind the focus of a
# 50 mm lens at f/2.8: a blur circle of 0.0196 of the frame's width, whose edge ramp is pi/4 of that: 0.0154
card('SoftEdge', place('SoftEdge'), 1.0, 0.8)
lens = bpy.data.objects['Cam_SoftEdge'].data
lens.lens, lens.sensor_width = 50.0, 36.0
lens.dof.use_dof, lens.dof.focus_distance, lens.dof.aperture_fstop = True, 1.0, 2.8


bpy.ops.wm.save_as_mainfile(filepath=str(out / 'fields.blend'))
print('built fields.blend')
