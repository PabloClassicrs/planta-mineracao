"""Blender -b --factory-startup --python scripts/moinho/render.py -- renders/r02"""
import bpy, sys, time, math
from pathlib import Path
from mathutils import Vector
start=time.perf_counter()
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=Path(args[0]).resolve() if args else root/'renders'/'r02'
folder.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'equipamentos'/'moinho.blend'))
s=bpy.context.scene
s.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices: d.use=d.type=='OPTIX'
    if any(d.use for d in prefs.devices): s.cycles.device='GPU'
except TypeError: pass
s.cycles.samples=6 if 'preview' in args else 40
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=40 if 'preview' in args else 100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.65
w=s.world=bpy.data.worlds.new('Céu')
w.use_nodes=True
sky=w.node_tree.nodes.new('ShaderNodeTexSky')
sky.sun_elevation=math.radians(38)
sky.sun_rotation=math.radians(145)
sky.sun_intensity=0
bg=w.node_tree.nodes.get('Background')
w.node_tree.links.new(sky.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.24
bpy.ops.object.light_add(type='SUN',location=(5,-8,11))
light=bpy.context.object
light.rotation_euler=Vector((-5,8,-11)).to_track_quat('-Z','Y').to_euler()
light.data.energy=4.9
light.data.angle=.16
bpy.ops.object.light_add(type='AREA',location=(-5,-6,6))
fill=bpy.context.object
fill.data.energy=1400
fill.data.shape='DISK'
fill.data.size=6
fill.rotation_euler=(-fill.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-2.75))
floor=bpy.data.materials.new('Piso')
floor.use_nodes=True
floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.36,.37,.385,1)
bpy.context.object.data.materials.append(floor)
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.lens=54
for name,target,direction,width,ortho in [
 ('01_geral',(-.38,0,-.93),(.68,-1,.55),16.5,False),
 ('02_frente',(-.45,0,-.32),(0,-1,0),13.6,True),
 ('03_lado',(0,.1,-.34),(1,0,0),10.4,True),
 ('04_topo',(-.45,.05,0),(0,0,1),14.0,True),
 ('05_close_coroa_pinhao',(1.78,-1.84,-1.12),(.54,-1,.52),3.31,False),
 ('06_close_plataforma_mancal',(3.08,1.39,-.38),(.52,1,.72),5.7,False)]:
    if len(args)>1 and 'preview' not in args and name[:2] not in args[1:]: continue
    bpy.data.collections['Guarda'].hide_render=name.startswith('05')
    v=Vector(direction).normalized()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale=width
    cam.location=Vector(target)+v*(25 if ortho else width*cam.data.lens/36)
    cam.rotation_euler=(0,0,0) if name.startswith('04') else (-v).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('RENDER',name,round(time.perf_counter()-start,2),flush=True)
