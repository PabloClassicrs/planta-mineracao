"""Blender --python render_equip.py -- equipamento.blend pasta_saida [--preview]"""
import bpy, sys, time, math
from pathlib import Path
from mathutils import Vector, Quaternion
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import realista as R

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)<2:
    raise SystemExit('Use -- equipamento.blend pasta_saida [--preview]')
source=Path(args[0]).resolve()
folder=Path(args[1]).resolve()
folder.mkdir(parents=True,exist_ok=True)
start=time.perf_counter()
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
s.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences

def devices():
    for backend in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
            for d in prefs.devices: d.use=d.type==backend
            if any(d.use for d in prefs.devices):
                s.cycles.device='GPU'
                yield backend
        except (TypeError,RuntimeError,ValueError) as e:
            print(backend,e)
    s.cycles.device='CPU'
    for d in prefs.devices: d.use=d.type=='CPU'
    yield 'CPU'

available=devices()
backend=next(available)
preview='--preview' in args
s.cycles.samples=5 if preview else 40
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=40 if preview else 100
s.render.image_settings.file_format='PNG'
s.render.use_border=False
s.render.use_compositing=False
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.render.use_file_extension=True
for o in list(s.objects):
    if o.type=='LIGHT': o.hide_render=True
def bounds():
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for o in s.objects:
        if o.type not in ('MESH','CURVE','FONT') or o.hide_render: continue
        if o.users_collection and all(c.hide_render for c in o.users_collection): continue
        ev=o.evaluated_get(graph)
        points.extend(ev.matrix_world@Vector(v) for v in ev.bound_box)
    if not points: raise ValueError('Nenhuma geometria para enquadrar')
    lo,hi=[Vector([fn(axis) for axis in zip(*points)]) for fn in (min,max)]
    return points,(hi+lo)*.5,hi-lo
equipment,center,size=bounds()
span=max(size)
scale=max(.45,span/11.8)
marker=s.objects.get('CAM_escala')
if not any(o.users_collection and o.users_collection[0].name=='Escala humana' for o in s.objects):
    R.figura(marker.location if marker else (center.x+size.x/2+.52,center.y-size.y*.39,0))
points,_,_=bounds()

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
bpy.ops.object.light_add(type='AREA',location=center+Vector((-5,-6,6))*scale)
fill=bpy.context.object
fill.data.energy=1400*scale**2
fill.data.shape='DISK'
fill.data.size=6*scale
fill.rotation_euler=(center-fill.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=max(600,span*40),location=(center.x,center.y,0))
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
def patch(pos):
    d=nodes.new('ShaderNodeVectorMath')
    d.operation='DISTANCE'
    link(geo.outputs['Position'],d.inputs[0])
    d.inputs[1].default_value=(pos.x,pos.y,0)
    return d.outputs['Value']
ports=[o.location for o in s.objects if o.name.startswith('CX_')]
dist=patch(ports[0] if ports else center)
for port in ports[1:]: dist=mathnode('MINIMUM',dist,patch(port))
mask=nodes.new('ShaderNodeMapRange')
link(mathnode('ADD',dist,mathnode('MULTIPLY',noise(13),2.4)),mask.inputs[0])
for i,v in enumerate([1.79,3.72,1.,0.],1): mask.inputs[i].default_value=v
fine=noise(146)
amount=mathnode('MULTIPLY',mask.outputs[0],mathnode('MULTIPLY',fine,.46))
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

bpy.ops.object.light_add(type='AREA')
rim=bpy.context.object
rim.data.shape='DISK'
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.lens=54
cam.data.sensor_width=36
cam.data.clip_start=.005
cam.data.clip_end=max(1000,span*50)
aspect=s.render.resolution_x/s.render.resolution_y

def frame(direction,ortho=False,alvo=None,largura=None):
    u=Vector(direction).normalized()
    q=Quaternion() if abs(u.z-1)<1e-7 else (-u).to_track_quat('-Z','Y')
    cam.rotation_euler=q.to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if alvo is None:
        local=[q.inverted()@p for p in points]
        c=Vector([(max(k)+min(k))/2 for k in zip(*local)])
        alvo=q@c
        # Ajuste por profundidade de cada vértice projetado, inclusive o operador.
        largura=max(2*max(abs(p.x-c.x),aspect*abs(p.y-c.y))*1.115+
                    (0 if ortho else (p.z-c.z)*36/54) for p in local)
    cam.data.ortho_scale=largura
    cam.location=Vector(alvo)+u*(max(25,span*3) if ortho else largura*54/36)

views=[('01_geral',(.68,-1,.55)),('02_frente',(0,-1,0)),('03_lado',(1,0,0)),
       ('04_topo',(0,0,1)),('05_close_a',(.54,-1,.52)),('06_close_b',(.52,1,.72))]
# Vista adicional exclusivamente em memória. O arquivo fonte permanece inteiro.
if '--corte-cil' in args:
    if source.stem!='tanque_cil':
        raise ValueError('O corte requer tanque_cil.blend')
    import bmesh
    for key in ('Costado sul','Acesso','Chicanas frontais','Escala humana'):
        col=bpy.data.collections.get(key)
        if col: col.hide_render=True
    # Recorte da lâmina no plano vertical central e seção translúcida da polpa.
    skin=s.objects['Polpa em lixiviação']
    bm=bmesh.new()
    bm.from_mesh(skin.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                          plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True,dist=.00001)
    bm.to_mesh(skin.data)
    bm.free()
    tint=skin.data.materials[0].copy()
    nodes=tint.node_tree.nodes
    link=tint.node_tree.links.new
    mix=nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.28
    link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    link(nodes.get('Principled BSDF').outputs[0],mix.inputs[2])
    link(mix.outputs[0],nodes.get('Material Output').inputs['Surface'])
    section=bpy.data.meshes.new('Polpa em seção')
    section.from_pydata([(x,0,z) for x,z in [(-2.974,.34),(2.974,.34),(2.974,6.982),(-2.974,6.982)]],[],[(0,1,2,3)])
    section.materials.append(tint)
    s.collection.objects.link(bpy.data.objects.new('Polpa em seção',section))
    graph=bpy.context.evaluated_depsgraph_get()
    def heights(prefix):
        for o in s.objects:
            if o.type=='MESH' and o.name.split('.')[0]==prefix:
                obj=o.evaluated_get(graph)
                for v in obj.data.vertices: yield (obj.matrix_world@v.co).z
    floor_top=max(heights('Fundo'))
    for part in ('Pá hidrofoil','Anel estabilizador','Árvore'):
        bottom=min(heights(part))
        print('CIL',part,'z mínimo',bottom,'fundo',floor_top,'folga (m)',bottom-floor_top)
        assert bottom>floor_top
    views=[('07_corte',(.10,-1,.155))]
for name,direction in views:
    hidden={}
    rim.hide_render=True
    if name=='07_corte':
        frame(direction,True,Vector((0,0,4.94)),19.7)
    elif 'close' in name:
        marker=s.objects.get('CAM_'+name[3:])
        target=marker.matrix_world.translation if marker else center.copy()
        width=marker.get('largura_m',span*.65) if marker else span*.65
        if marker:
            direction=marker.get('direcao',direction)
            for key in marker.get('ocultar','').split('|'):
                if not key: continue
                col=bpy.data.collections[key]
                hidden[col]=col.hide_render
                col.hide_render=True
        else:
            # Sem marcadores, focar em duas zonas realmente ocupadas.
            axis=max(range(3),key=lambda k:size[k])
            target[axis]+=size[axis]*(-.23 if name.endswith('a') else .23)
            target=min(equipment,key=lambda p:(p-target).length).lerp(target,.65)
        frame(direction,alvo=target,largura=width)
        if marker and 'luz' in marker:
            rim.hide_render=False
            rim.location=marker['luz']
            rim.data.energy=138
            rim.data.size=1.35
            rim.rotation_euler=(target-rim.location).to_track_quat('-Z','Y').to_euler()
    else:
        frame(direction,ortho=name!='01_geral')
    s.render.filepath=str(folder/(name+'.png'))
    while True:
        try:
            result=bpy.ops.render.render(write_still=True)
            if 'FINISHED' not in result: raise RuntimeError(str(result))
            break
        except RuntimeError as exc:
            if backend=='CPU': raise
            print('Falha de render',backend,exc)
            backend=next(available)
    for col,state in hidden.items(): col.hide_render=state
    print('RENDER',backend,name,round(time.perf_counter()-start,2),flush=True)
