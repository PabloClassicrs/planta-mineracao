s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
w=s.world=bpy.data.worlds.new('Céu')
w.use_nodes=True
sky=w.node_tree.nodes.new('ShaderNodeTexSky')
sky.sun_elevation=math.radians(38)
sky.sun_rotation=math.radians(145)
sky.sun_intensity=0
bg=w.node_tree.nodes.get('Background')
w.node_tree.links.new(sky.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.24
sun=bpy.data.lights.new('Sol','SUN')
sun.energy=4.9
sun.angle=.16
light=bpy.data.objects.new('Sol',sun)
s.collection.objects.link(light)
light.rotation_euler=V((-5,8,-11)).to_track_quat('-Z','Y').to_euler()
shots=[
('01_isometrica_geral',(-100,-260,200),(106,1,1),234),
('02_topo',(106,1,260),(106,1,0),252),
('03_aerea_britagem',(-16,-46,36),(36,0,3),81),
('04_aerea_moagem_ciclones',(127,-32,29),(104,3,3),40),
('05_close_circuito_moagem',(118,-16,10),(105,1,4),0),
('06_cil',(97,-20,19),(138,10,4),59),
('07_espessador_barragem',(224,-47,40),(193,2,2),66),
('08_perspectiva_baixa',(-12,-10.8,1.7),(9,-.5,5.4),0)]
cams=[]
for name,eye,target,size in shots:
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    s.collection.objects.link(cam)
    cam.location=eye
    cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    data.clip_end=900
    if size:data.type='ORTHO';data.ortho_scale=size
    else:data.lens=20 if name.startswith('08') else 38
    cams.append(cam)
s.camera=cams[0]
exec((here/'render4.py').read_text('utf-8-sig'))


