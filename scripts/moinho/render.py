"""Blender -b --factory-startup --python scripts/moinho/render.py -- renders/r03"""
import bpy, sys, time, math
from pathlib import Path
from mathutils import Vector
start=time.perf_counter()
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=Path(args[0]).resolve() if args else root/'renders'/'r03'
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
# Resíduo seco perto da descarga e da alimentação, em coordenadas de mundo.
nodes=floor.node_tree.nodes
link=floor.node_tree.links.new
geo=nodes.new('ShaderNodeNewGeometry')
p=nodes.get('Principled BSDF')
def noise(scale):
    n=nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=6
    n.inputs['Roughness'].default_value=.69
    link(geo.outputs['Position'],n.inputs[0])
    return n.outputs[0]
def mathnode(op,a,b):
    n=nodes.new('ShaderNodeMath')
    n.operation=op
    for i,v in enumerate((a,b)):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: link(v,n.inputs[i])
    return n.outputs[0]
def patch(x):
    d=nodes.new('ShaderNodeVectorMath')
    d.operation='DISTANCE'
    link(geo.outputs['Position'],d.inputs[0])
    d.inputs[1].default_value=(x,0,-2.75)
    return d.outputs['Value']
dist=mathnode('MINIMUM',patch(-5.05),patch(4.742))
mask=nodes.new('ShaderNodeMapRange')
link(mathnode('ADD',dist,mathnode('MULTIPLY',noise(2.6),2.4)),mask.inputs[0])
for i,v in enumerate([1.79,3.72,1.,0.],1): mask.inputs[i].default_value=v
fine=noise(57)
amount=mathnode('MULTIPLY',mask.outputs[0],mathnode('MULTIPLY',fine,1.22))
mix=nodes.new('ShaderNodeMixRGB')
link(amount,mix.inputs[0])
mix.inputs[1].default_value=(.36,.37,.385,1)
mix.inputs[2].default_value=(.13,.081,.043,1)
link(mix.outputs[0],p.inputs['Base Color'])
p.inputs['Roughness'].default_value=.86
bump=nodes.new('ShaderNodeBump')
bump.inputs['Distance'].default_value=.002
bump.inputs['Strength'].default_value=.45
link(fine,bump.inputs['Height'])
link(bump.outputs[0],p.inputs['Normal'])
bpy.context.object.data.materials.append(floor)
# Luz rasante para destacar o rebaixo usinado na vista sem a guarda.
bpy.ops.object.light_add(type='AREA',location=(3.68,-3.16,.24))
rimlight=bpy.context.object
rimlight.data.energy=138
rimlight.data.shape='DISK'
rimlight.data.size=1.35
rimlight.rotation_euler=(Vector((1.82,-1.80,-1.12))-rimlight.location).to_track_quat('-Z','Y').to_euler()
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
    rimlight.hide_render=not name.startswith('05')
    v=Vector(direction).normalized()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale=width
    cam.location=Vector(target)+v*(25 if ortho else width*cam.data.lens/36)
    cam.rotation_euler=(0,0,0) if name.startswith('04') else (-v).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('RENDER',name,round(time.perf_counter()-start,2),flush=True)
