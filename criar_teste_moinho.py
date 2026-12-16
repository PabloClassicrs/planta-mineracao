import bpy
from math import pi
from mathutils import Vector

ctx = bpy.context
if ctx.mode != 'OBJECT' or 'teste_moinho' in bpy.data.objects:
    raise RuntimeError('Use o modo Objeto e confira se teste_moinho já existe.')
window = ctx.window
area = next((a for a in window.screen.areas if a.type == 'VIEW_3D'), None)
if area is None:
    raise RuntimeError('Abra um viewport 3D nesta janela.')
unit = ctx.scene.unit_settings.scale_length
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=2/unit, depth=6/unit,
    location=(0, 4/unit, 2/unit), rotation=(0, pi/2, 0))
obj = ctx.object
obj.name = 'teste_moinho'
view = area.spaces.active.region_3d
view.view_location = obj.location
view.view_rotation = Vector((-0.65, 1, -0.55)).to_track_quat('-Z', 'Y')
view.view_distance = 13/unit * max(1, 1.6*area.height/area.width)
area.tag_redraw()

def capture():
    with bpy.context.temp_override(window=window, area=area):
        bpy.ops.screen.screenshot_area(filepath=r'D:\Projetos\planta-mineracao\teste_moinho.png')

bpy.app.timers.register(capture, first_interval=1.0)
