import bpy, math
from mathutils import Vector
s=bpy.context.scene
base=bpy.data.collections['Blockout']
assert 'Planta v02' not in bpy.data.collections
root=bpy.data.collections.new('Planta v02')
s.collection.children.link(root)
base.hide_viewport=True
base.hide_render=True
def grupo(n):
    c=bpy.data.collections.new(n+' | v02')
    root.children.link(c)
    return c
def mat(n,r,g,b):
    m=bpy.data.materials.new(n)
    m.diffuse_color=(r,g,b,1)
    return m
aco=mat('Aço',.14,.22,.28)
claro=mat('Metal claro',.54,.64,.69)
azul=mat('Azul industrial',.045,.26,.48)
verde=mat('Verde CIL',.035,.39,.34)
ouro=mat('Segurança',1,.49,.035)
piso=mat('Concreto',.59,.59,.55)
terra=mat('Minério',.39,.205,.092)
agua=mat('Água',.05,.34,.46)
preto=mat('Borracha',.036,.048,.06)
def mover(o,c):
    c.objects.link(o)
    for old in list(o.users_collection):
        if old!=c:old.objects.unlink(o)
def parte(c,n,p,d,m,t='box',ang=0):
    if t=='box': bpy.ops.mesh.primitive_cube_add(size=1)
    else:
        f=t if isinstance(t,(float,int)) else 1
        bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=min(.5,.5/max(f,.001)),radius2=min(.5,.5*f),depth=1)
    o=bpy.context.object
    mover(o,c)
    o.name=n
    o.data.materials.append(m)
    for v in o.data.vertices:
        a,b,z=v.co
        if t=='X': a,b,z=z,b,-a
        elif t=='Y': a,b,z=a,z,-b
        v.co=(a*d[0],b*d[1],(z+.5)*d[2])
    o.location=p
    o.rotation_euler.z=ang
    o.data.update()
    return o
def barra(c,n,a,b,r,m):
    v=Vector(b)-Vector(a)
    o=parte(c,n,a,(r,r,v.length),m,'Z')
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o
for nome in ['Terreno','Escala humana']:
    c=grupo(nome)
    for ob in bpy.data.collections[nome].objects:c.objects.link(ob.copy())

def moinho(x=-16,y=0,L=5,D=3):
    c=grupo('05 Moinho de bolas')
    def p(n,a,b,z,l,w,h,m,t='box'):
        return parte(c,n,(x+a,y+b,z),(l,w,h),m,t)
    p('Fundação',0,-.42,0,L+1,5,.32,piso)
    z=D/2+.85
    p('Tambor rotativo',0,0,.85,L,D,D,azul,'X')
    for i in [-1,1]:
        p('Mancal',i*(L/2+.25),0,.32,.48,1.32,z-.32,aco)
        p('Munhão',i*(L/2+.25),0,z-.45,.5,.9,.9,claro,'X')
        p('Flange',i*(L/2-.1),0,.79,.2,D+.12,D+.12,ouro,'X')
        p('Cinta',i*L*.24,0,.81,.13,D+.08,D+.08,claro,'X')
    p('Coroa',1.82,0,.67,.34,D+.36,D+.36,aco,'X')
    p('Base do motor',.85,-2.17,.32,2.5,1,.39,aco)
    p('Motor',.28,-2.17,.71,1.23,.85,.85,verde,'X')
    p('Redutor',1.33,-2.17,.71,.82,.95,.97,ouro)
    p('Eixo de saída',1.8,-2.17,1.12,.32,.32,.32,claro,'X')
moinho()

import bpy
def carregar(path):
    before=set(bpy.context.scene.objects)
    if path.endswith('obj'):
        bpy.ops.wm.obj_import(filepath=path,forward_axis='NEGATIVE_Y',up_axis='Z',use_split_groups=True)
    else:
        bpy.ops.import_scene.fbx(filepath=path,use_image_search=False)
    for o in bpy.context.scene.objects:
        if o not in before:print(o.name,tuple(round(a,3) for a in o.dimensions),len(o.data.polygons) if o.type=='MESH' else o.type)
carregar('D:/Projetos/planta-mineracao/modelos/skillscommons/Generic_Conveyor_Belt_Start_Segment.obj')
carregar('D:/Projetos/planta-mineracao/modelos/rocha/boulder_01.fbx')
def moega(x=-55):
    c=grupo('01 Moega')
    parte(c,'Boca',(x,0,2),(5,5,3),ouro,3)
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Pilar',(x+i*1.46,j*1.46,0),(.24,.24,3.4),aco)
    parte(c,'Descarga',(x,0,1.48),(1.52,1.52,.52),aco)
moega()
def britador(x=-47):
    c=grupo('02 Britador de mandíbulas')
    parte(c,'Fundação',(x,0,0),(4,4,.6),piso)
    parte(c,'Corpo',(x,0,.6),(3.7,2.5,2.7),azul)
    for i in [-1,1]:
        parte(c,'Volante',(x+.35,i*1.54,1.05),(2.5,.5,2.5),ouro,'Y')
        parte(c,'Cubo',(x+.35,i*1.84,1.92),(.76,.15,.76),aco,'Y')
        parte(c,'Mandíbula móvel' if i>0 else 'Mandíbula fixa',(x+i*1.1,0,3.3),(.55,2.45,.7),aco)
    parte(c,'Abertura',(x,0,3.3),(1.65,2.4,.03),preto)
britador()
def peneira(x=-39):
    c=grupo('03 Peneira vibratória')
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Apoio',(x+i*1.9,j*1.15,0),(.3,.3,1.55-i*.33),aco)
    for z in [1.54,2.18]:
        o=parte(c,'Deck vibratório',(x,0,z),(4.96,2.9,.29),ouro)
        o.rotation_euler.y=.16
        for i in [-1,1]:
            o=parte(c,'Longarina',(x,i*1.35,z+.28),(4.96,.17,.25),azul)
            o.rotation_euler.y=.16
peneira()
def pilha(x=-28):
    c=grupo('04 Pilha pulmão')
    parte(c,'Pilha',(x,0,0),(10,10,4.5),terra,0)
    for i in range(3):bpy.data.objects.remove(bpy.data.objects['boulder_01_LOD'+str(i)],do_unlink=True)
    r=bpy.data.objects['boulder_01_LOD3']
    mover(r,c)
    r.data.materials.clear()
    r.data.materials.append(terra)
    for v in r.data.vertices:v.co.z+=.07168
    for j in range(38):
        o=r if j==0 else r.copy()
        if j:c.objects.link(o)
        a=j*2.39996
        rad=4.2*math.sqrt((j+.5)/38)
        o.location=(x+rad*math.cos(a),rad*math.sin(a),4.5-.9*rad-.36)
        o.rotation_euler.z=a
        o.scale=(.46+.16*math.sin(j),)*3
pilha()
def ciclones(x=-8):
    c=grupo('06 Hidrociclones')
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Pilar',(x+i*1.65,j*1.65,0),(.17,.17,3.8),aco)
    parte(c,'Plataforma',(x,0,3.65),(4,4,.18),claro)
    for i in range(6):
        a=i*math.pi/3
        u=x+1.24*math.cos(a)
        v=1.24*math.sin(a)
        parte(c,'Cone',(u,v,1.1),(.94,.94,2.55),azul,5)
        parte(c,'Ciclone',(u,v,3.83),(.94,.94,1.17),azul,'Z')
        parte(c,'Topo',(u,v,5),(.98,.98,.16),ouro,'Z')
        barra(c,'Coletor',(u,v,5.12),(x,0,5.85),.18,aco)
    parte(c,'Distribuidor',(x,0,0),(.6,.6,6),aco,'Z')
ciclones()

pts=[(1,-5),(1,5),(11,5),(11,-5),(21,-5),(21,5)]
def tanque(i,x,y,d=6,h=7):
    c=grupo('07 CIL %02d'%i)
    for z,r,t,m in [(0,d,.3,piso),(.3,d-.1,h-1.2,verde),(h-.9,d,.15,ouro),(h-.75,d-.2,.05,aco),(h-.58,.78,.58,azul)]:
        parte(c,'Tanque %02d'%i,(x,y,z),(r,r,t),m,'Z')
    parte(c,'Ponte',(x,y,h-.7),(d,.84,.12),claro)
    parte(c,'Eixo agitador',(x,y,.6),(.16,.16,h-1.18),aco,'Z')
for i,(x,y) in enumerate(pts):tanque(i+1,x,y)
def espessador(x=36,y=5,d=17):
    c=grupo('08 Espessador')
    parte(c,'Base',(x,y,0),(d,d,.45),piso,'Z')
    parte(c,'Cuba',(x,y,.45),(d,d,2.1),azul,'Z')
    parte(c,'Superfície',(x,y,2.55),(d-.48,d-.48,.05),agua,'Z')
    parte(c,'Ponte',(x,y,2.6),(d-.1,1,.22),ouro)
    parte(c,'Raspador',(x,y,.6),(d-.6,.24,.25),aco)
    parte(c,'Acionamento',(x,y,2.82),(1.65,1.65,.72),claro,'Z')
espessador()
def barragem(x=54,y=5):
    c=grupo('09 Barragem')
    parte(c,'Dique',(x,y,0),(12,24,2),terra)
    parte(c,'Bacia',(x,y,2),(10,22,.03),agua)
    for i in [-1,1]:
        parte(c,'Crista',(x+5.5*i,y,2),(1,24,.55),piso)
        parte(c,'Crista',(x,y+11.5*i,2),(10,1,.55),piso)
barragem()
def correias():
    c=grupo('Correias')
    for nome,m,w,h in [('CC_ConveyorSupport Generic_Conveyor_Belt_Start',aco,1.5,1.1),('Generic_Conveyor_Belt_Start CC_Belt',preto,1,.17)]:
        original=bpy.data.objects[nome]
        mover(original,c)
        original.data.materials.clear()
        original.data.materials.append(m)
        lo=Vector(original.bound_box[0])
        hi=Vector(original.bound_box[6])
        for v in original.data.vertices:
            v.co=tuple((v.co[k]-lo[k])/(hi[k]-lo[k])-(.5 if k<2 else 0) for k in range(3))
        original.data.update()
        for i,(a,b,z1,z2) in enumerate([(-54.25,-49,1.48,2.3),(-45,-41.5,1.45,2.4),(-36.5,-31.8,1.23,1.1),(-24.4,-19,1.1,2.35)]):
            o=original if i==0 else original.copy()
            if i:c.objects.link(o)
            o.name=('Estrutura ' if m==aco else 'Correia móvel ')+str(i+1)
            ang=math.atan2(z2-z1,b-a)
            dz=-h if m==aco else 0
            o.rotation_euler=(0,-ang,0)
            o.scale=(math.hypot(b-a,z2-z1),w,h)
            o.location=((a+b)/2-dz*math.sin(ang),0,(z1+z2)/2+dz*math.cos(ang))
correias()
def tubos():
    c=grupo('Tubulações')
    def tubo(a,b):barra(c,'Polpa',a,b,.32,ouro)
    tubo((-13,0,2.35),(-8,0,1.2))
    tubo((-8,0,5.95),(1,-5,5.95))
    for a,b in zip(pts,pts[1:]):tubo((*a,5.6),(*b,5.6))
    tubo((21,5,4.6),(26,5,4.6))
    tubo((26,5,4.6),(26,5,1.5))
    tubo((26,5,1.5),(27.5,5,1.5))
    tubo((44.5,5,1.8),(46,5,1.8))
    tubo((46,5,1.8),(46,5,3))
    tubo((46,5,3),(50,5,3))
    tubo((50,5,3),(50,5,2.3))
tubos()

def acabamentos():
    c=bpy.data.collections['05 Moinho de bolas | v02']
    parte(c,'Pinhão do moinho',(-14.08,-2.17,.588),(.34,1.384,1.384),aco,'X')
    bpy.context.view_layer.update()
    c=bpy.data.collections['Correias | v02']
    for i in range(1,5):
        o=bpy.data.objects['Estrutura '+str(i)]
        for f in [-.26,.26]:
            p=o.matrix_world@Vector((f,0,.06))
            for k in [-1,1]:
                parte(c,'Apoio da correia',(p.x,k*.51,0),(.14,.14,p.z),aco)
            parte(c,'Travessa',(p.x,0,p.z-.1),(.16,1.44,.15),aco)
acabamentos()

import bpy,math
from mathutils import Vector
s=bpy.context.scene
root=bpy.data.collections['Planta v02']
bpy.context.view_layer.update()
boxes=[]
for c in root.children:
    if c.name[0].isdigit():
        pts=[o.matrix_world@Vector(v) for o in c.objects for v in o.bound_box]
        bounds=[(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
        boxes.append((c.name,bounds))
        print(c.name,[round(b-a,3) for a,b in bounds],round(bounds[2][0],3))
print(min((math.hypot(*[max(0,a[i][0]-b[i][1],b[i][0]-a[i][1]) for i in range(2)]),n,m) for j,(n,a) in enumerate(boxes) for m,b in boxes[:j]))
print(max((len(o.data.loop_triangles),o.name) for o in root.all_objects))
bpy.ops.object.select_all(action='DESELECT')
s.display.shading.show_object_outline=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.shadow_intensity=.22
s.render.resolution_x=2600
s.view_settings.exposure=.55
cam=s.camera
for name,loc,scale,h in [('topo',(0,0,160),125,1768),('moinho',(-8,-16,10),15,1550),('isometrica',(100,-100,100),149,1534)]:
    cam.location=loc
    alvo=Vector((-16,0,2)) if name=='moinho' else Vector((0,0,0))
    cam.rotation_euler=(alvo-Vector(loc)).to_track_quat('-Z','Y').to_euler() if name!='topo' else (0,0,0)
    cam.data.ortho_scale=scale
    s.render.resolution_y=h
    s.render.filepath='D:/Projetos/planta-mineracao/'+name+'_v02.png'
    print(bpy.ops.render.render(write_still=True))

print(bpy.ops.wm.save_as_mainfile(filepath='D:/Projetos/planta-mineracao/planta.blend/planta_v02.blend'))
