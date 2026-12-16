"""Moinho 3 x 5 m. Origem no eixo. X positivo aponta para a descarga."""
import bpy, bmesh, math
from math import pi, sin, cos, tan, acos, sqrt, atan2, radians
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
G=-2.75
cols={}
for key in ['Girante','Fixo','Acionamento','Base','Plataforma']:
    cols[key]=bpy.data.collections.new(key)
    scene.collection.children.link(cols[key])
rot=bpy.data.objects.new('Conjunto_Girante',None)
cols['Girante'].objects.link(rot)
rot.empty_display_size=.65

def mat(name,color,metal=.4,rough=.44,grain=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    c=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))
    m.diffuse_color=(*c,1)
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    p=nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough)]:
        p.inputs[k].default_value=v
    if grain:
        tex=nodes.new('ShaderNodeTexCoord')
        noise=nodes.new('ShaderNodeTexNoise')
        link(tex.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=6
        ramp=nodes.new('ShaderNodeValToRGB')
        for e,f in zip(ramp.color_ramp.elements,[.44,1.52] if grain==6 else [.76,1.25]):
            e.color=(*(a*f for a in c),1)
        link(noise.outputs['Fac'],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.014 if grain==6 else .00045
        bump.inputs['Strength'].default_value=.55
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
    return m

paint=mat('Esmalte | azul petróleo','306578',.34,.43,3)
head=mat('Fundido | azul ardósia','24495C',.48,.47,4)
dark=mat('Estrutura | grafite','313E4A',.54,.46,4)
steel=mat('Aço torneado','A9B1B5',.88,.28,22)
iron=mat('Aço carbono','626E76',.78,.36,12)
zinc=mat('Galvanizado','ADB6B9',.74,.44,36)
rub=mat('Elastômero','23292F',.04,.68)
con=mat('Concreto aparente','A6A399',0,.83,6)
yellow=mat('Segurança','E9A21A',.24,.43,8)
motor=mat('Motor | verde mineral','28766F',.37,.43,6)
white=mat('Marfim','E1E3DA',.15,.47)
cache={}
objects=[]
def mesh(n,v,f,m,pos=(0,0,0),b=.004,q=None,key=None):
    k=(key,m.name)
    if key and k in cache:
        d=cache[k]
    else:
        d=bpy.data.meshes.new(n)
        d.from_pydata(v,[],f)
        d.materials.append(m)
        bm=bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        for face in bm.faces: face.smooth=True
        for e in bm.edges: e.smooth=e.is_manifold and e.calc_face_angle()<.42
        bm.to_mesh(d)
        bm.free()
        d.update()
        if key: cache[k]=d
    o=bpy.data.objects.new(n,d)
    cols[C].objects.link(o)
    objects.append(o)
    if C=='Girante': o.parent=rot
    o.location=pos
    if q:
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=q
    if b:
        mod=o.modifiers.new('Raio de borda','BEVEL')
        mod.width=b
        mod.segments=3 if b>=.006 else 2
        mod.limit_method='ANGLE'
        mod.angle_limit=.42
        mod.harden_normals=True
    return o

X=Vector((1,0,0))
Z=Vector((0,0,1))
Y=Vector((0,1,0))
def box(n,p,d,m,b=.006,q=None):
    x,y,z=[i/2 for i in d]
    v=[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f=[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    return mesh(n,v,f,m,p,min(b,min(d)*.23),q,('box',*d))

def beam(n,a,b,w,h,m):
    u=Vector(b)-Vector(a)
    return box(n,(Vector(a)+Vector(b))/2,(u.length,w,h),m,.004,X.rotation_difference(u.normalized()))

def strip(N,K,loop=True):
    return [(j*N+i,j*N+(i+1)%N,((j+1)%K)*N+(i+1)%N,((j+1)%K)*N+i)
            for j in range(K if loop else K-1) for i in range(N)]

def lathe(n,p,profile,m,b=.004,N=128,axis=X,closed=True):
    v=[(x,r*cos(i*2*pi/N),r*sin(i*2*pi/N)) for x,r in profile for i in range(N)]
    f=strip(N,len(profile),closed)
    if not closed: f.extend([list(range(N)),list(range(len(v)-N,len(v)))])
    return mesh(n,v,f,m,p,b,X.rotation_difference(Vector(axis).normalized()),('rev',tuple(profile),N,closed))

def cyl(n,p,r,l,m=steel,axis=X,N=48,b=.003):
    return lathe(n,p,[(-l/2,r),(l/2,r)],m,min(b,l*.18,r*.25),N,axis,False)

def tube(n,p,ri,ro,l,m,b=.004,N=128,axis=X):
    t=l/2
    return lathe(n,p,[(-t,ri),(-t,ro),(t,ro),(t,ri)],m,min(b,l*.22,(ro-ri)*.22),N,axis)

def rod(n,a,b,r,m):
    u=Vector(b)-Vector(a)
    return cyl(n,(Vector(a)+Vector(b))/2,r,u.length,m,u,20,.001)

def bolt(p,axis=X,r=.034,nut=False):
    u=Vector(axis).normalized()
    p=Vector(p)
    cyl('Arruela',p+u*r*.1,r*1.24,r*.2,iron,u,24,.0008)
    cyl('Porca' if nut else 'Cabeça sextavada',p+u*r*.56,r,r*.72,steel,u,6,.0016)
    if nut: cyl('Ponta de prisioneiro',p+u*r*1.09,r*.54,r*.34,iron,u,16,.001)

def circle(N,r,phase=0):
    for i in range(N):
        a=(i+phase)*2*pi/N
        yield a,r*cos(a),r*sin(a)

C='Girante'
tube('Casco | chapa 55 mm',(0,0,0),1.5,1.555,5,paint,.006,192)
for s in (-1,1):
    tube('Flange do casco',(2.44*s,0,0),1.555,1.735,.12,head)
    lathe('Cabeça cônica', (0,0,0),[(x*s,r) for x,r in
        [(2.5,1.50),(2.5,1.735),(2.61,1.735),(2.61,1.505),(2.96,.656),(2.96,.39),(2.85,.39),(2.85,.60)]],paint,.012)
    for a,y,z in circle(44,1.646):
        bolt((s*2.38,y,z),-s*X,.04)
        bolt((s*2.61,y,z),s*X,.04,True)
    tube('Munhão oco',(s*3.49,0,0),.39,.496,1.06,steel)
    tube('Colo fundido',(s*3.00,0,0),.496,.656,.08,head,.012)
    for a,y,z in circle(20,.583):
        bolt((s*3.04,y,z),s*X,.033,True)
    for a,y,z in circle(16,1.08):
        # Nervuras triangulares radiais acompanhando a geratriz da cabeça
        v=[(s*x,t,r) for t in (-.028,.028) for x,r in [(2.626,1.463),(2.96,.649),(2.96,.856)]]
        mesh('Nervura radial',v,[(0,1,2),(3,4,5)]+strip(3,2,False),head,b=.008,q=Quaternion(X,a-pi/2))
    tube('Lábio de saída',(s*3.975,0,0),.496,.55,.09,head)
# Fixações do revestimento e juntas soldadas
for x in [-1.34,.56]:
    tube('Solda circunferencial',(x,0,0),1.555,1.565,.024,paint)
for x in [-2.11,-1.55,-1.1,-.1,.34,.84,1.25]:
    for a,y,z in circle(18,1.555,.5):
        bolt((x,y,z),(0,y,z),.027,True)
u=Vector((0,-cos(.51),sin(.51)))
p=Vector((-.6,0,0))
cyl('Pescoço da boca de visita',p+1.57*u,.36,.13,head,u,80)
cyl('Junta da visita',p+1.641*u,.37,.012,rub,u,80)
cyl('Tampa de inspeção',p+1.676*u,.375,.058,paint,u,80,.009)
for a,y,z in circle(16,.316):
    bolt(p+1.705*u+y*X+z*u.cross(X),u,.026,True)
for t in (-.13,.13):
    h=p+1.705*u+t*u.cross(X)
    for a,b in [((- .11,0),(-.11,.073)),((-.11,.073),(.11,.073)),((.11,.073),(.11,0))]:
        rod('Alça',h+a[0]*X+a[1]*u,h+b[0]*X+b[1]*u,.014,steel)


# Engrenagens cilíndricas, módulo 34 mm, ângulo de pressão 20 graus.
M=.034
A=radians(20)
R=60*M
r=10*M
D=R+r
PZ=-1.46
PY=-sqrt(D*D-PZ*PZ)
phi=atan2(PZ,PY)
GX=1.82
def gear(n,y,z,N,bore,width,phase):
    rp=N*M/2
    base=rp*cos(A)
    root=rp-1.25*M
    start=max(root,base)
    def half(rad):
        t=acos(base/rad)
        return (pi/2-.035)/N+(tan(A)-A)-(tan(t)-t)
    profile=[]
    for j in range(N):
        a=phase+2*pi*j/N
        radii=[start+(rp+M-start)*i/9 for i in range(10)]
        profile.append((a-pi/N,root))
        if start>root: profile.append((a-half(start),root))
        profile.extend((a-half(x),x) for x in radii)
        profile.extend((a+half(x),x) for x in reversed(radii))
        if start>root: profile.append((a+half(start),root))
    v=[(x,rad*cos(a),rad*sin(a)) for x,inner in
       [(-width/2,True),(-width/2,False),(width/2,False),(width/2,True)]
       for a,h in profile for rad in [bore if inner else h]]
    return mesh(n,v,strip(len(profile),4),steel,(GX,y,z),.0014)

ring=gear('Coroa | Z120',0,0,120,1.87,.32,phi)
tube('Flange de apoio da coroa',(1.63,0,0),1.555,1.81,.12,head)
tube('Alma da coroa',(1.77,0,0),1.58,1.87,.16,iron)
for a,y,z in circle(40,1.69):
    bolt((1.57,y,z),-X,.044)
    bolt((1.85,y,z),X,.044,True)
# Trommel rotativo
tube('Adaptador trommel',(4.065,0,0),.39,.55,.09,head)
for a,y,z in circle(24,.513):
    rod('Longarina do trommel',(4.11,y,z),(5.19,y,z),.018,iron)
for j in range(25):
    tube('Peneira anular',(4.135+j*.0425,0,0),.531,.544,.014,zinc,.002,80)
for x in [4.41,4.89]:
    tube('Cinta do trommel',(x,0,0),.544,.582,.075,head)
tube('Borda de descarga',(5.235,0,0),.47,.582,.09,paint)
for a,y,z in circle(16,.453):
    bolt((4.11,y,z),X,.028)
C='Base'
def block(n,x,y,l,w,z1,z2,m,b=.01):
    return box(n,(x,y,(z1+z2)/2),(l,w,z2-z1),m,b)
for s in (-1,1):
    x=s*3.5
    C='Base'
    block('Sapata',x,0,1.64,2.44,G,G+.28,con,.035)
    block('Pedestal',x,0,1.018,2.04,G+.28,-.91,con,.026)
    block('Graute',x,0,.96,1.91,-.91,-.86,iron)
    block('Placa de assentamento',x,0,.94,1.90,-.86,-.765,dark)
    C='Fixo'
    block('Pé da caixa',x,0,.79,1.63,-.765,-.6,head)
    for t in (-1,1):
        for j in (-1,1):
            bolt((x+j*.30,t*.727,-.6),Z,.059,True)
        block('Berço',x,t*.523,.68,.188,-.6,-.347,head)
        for j in (-1,1):
            block('Orelha bipartida',x,t*.718,.7,.282,min(0,j*.126),max(0,j*.126),paint)
            bolt((x+j*.238,t*.752,.126),Z,.052,True)
    tube('Bronzina',(x,0,0),.497,.54,.748,iron)
    tube('Caixa do mancal',(x,0,0),.54,.659,.684,paint,.013)
    for t in (-1,1):
        tube('Retentor',(x+t*.358,0,0),.54,.627,.032,head)
        for a,y,z in circle(16,.582):
            bolt((x+t*.374,y,z),t*X,.023)
    for j in [-1,0,1]:
        tube('Reforço da tampa',(x+j*.228,0,0),.659,.685,.048,head)
    cyl('Respiro',(x,0,.723),.042,.082,steel,Z)
    cyl('Filtro',(x,0,.78),.065,.038,dark,Z)

# Alimentação fixa. Cotovelo com seção circular e moega aberta
C='Fixo'
tube('Bica de alimentação',(-4.13,0,0),.292,.336,.84,iron)
def bend():
    v=[]
    for i in range(25):
        a=i*pi/48
        for t,y,z in circle(64,.336):
            v.append(( -4.55-(.5+z)*sin(a),y,.5-(.5+z)*cos(a)))
    o=mesh('Curva de alimentação',v,strip(64,25,False),paint,b=0)
    solid=o.modifiers.new('Parede','SOLIDIFY')
    solid.thickness=.044
    solid.offset=-1 if o.data.polygons[0].normal.y>0 else 1
    o.modifiers.new('Bordas','BEVEL').width=.003
bend()
lathe('Moega',(-5.05,0,0),[(.5,.336),(.62,.336),(1.25,.722),(1.46,.722),(1.46,.691),(1.25,.691),(.62,.292),(.5,.292)],paint,.008,96,Z)
for z,ri,ro in [(.56,.336,.43),(1.42,.722,.784)]:
    tube('Aro da moega',(-5.05,0,z),ri,ro,.067,head,axis=Z)
for t in (-1,1):
    y=t*.51
    block('Sapata da moega',-5.05,y,.58,.46,G,G+.18,con)
    block('Chapa de base',-5.05,y,.4,.3,G+.18,G+.216,dark)
    block('Coluna da moega',-5.05,y,.152,.152,G+.216,.5265,dark)
    block('Console',-5.05,t*.47,.212,.26,.4665,.5265,iron)
    for j in (-1,1): bolt((-5.05+j*.14,y,G+.216),Z,.027,True)
    beam('Mão francesa',(-5.05,y,-1.23),(-5.05,0,-.40),.075,.075,dark)
beam('Travessa da moega',(-5.05,-.51,-.4),(-5.05,.51,-.4),.12,.1,dark)

# Unidade motriz
C='Acionamento'
pin=gear('Pinhão | Z20',PY,PZ,20,.129,.36,phi+pi+pi/20)
MY=PY-.59
BZ=-2.06
C='Base'
block('Radier da transmissão',-.31,-2.23,6.36,2.04,G,-2.4,con,.035)
for y in [-3.02,-2.28,-1.48]:
    for z in [-2.38,-2.15]:
        block('Mesa do perfil',-.31,y,6.10,.19,z-.02,z+.02,dark)
    block('Alma do perfil',-.31,y,6.10,.028,-2.36,-2.17,dark)
for x in [-3.29,-2.7,-1.78,-.97,-.24,.53,1.31,2.32,2.67]:
    block('Travessa do skid',x,-2.24,.16,1.73,-2.13,BZ,iron)
    for y in [-3.036,-1.46]:
        bolt((x,y,BZ),Z,.033,True)
C='Acionamento'
cyl('Eixo do pinhão',(1.67,PY,PZ),.129,1.74,steel)
for x in [1.31,2.32]:
    block('Calço do mancal',x,PY,.404,.746,BZ,-1.81,head)
    block('Soleira',x,PY,.42,.761,-1.81,-1.724,iron)
    tube('Mancal do pinhão',(x,PY,PZ),.13,.266,.34,paint,.013)
    for t in (-1,1):
        tube('Vedação',(x+t*.182,PY,PZ),.13,.21,.024,dark)
        block('Pé',x,PY+t*.207,.29,.09,-1.724,-1.58,paint)
        block('União da caixa',x,PY+t*.265,.34,.126,PZ-.066,PZ+.066,head)
        for j in (-1,1):
            bolt((x+j*.122,PY+t*.281,PZ+.066),Z,.027,True)
            bolt((x+j*.127,PY+t*.317,-1.724),Z,.028,True)
    cyl('Graxeira',(x,PY,PZ+.283),.023,.034,steel,Z)
def coupling(x,y,rad):
    for t in (-1,1):
        cyl('Cubo elástico',(x+t*.101,y,PZ),rad*.75,.098,iron)
        cyl('Flange do acoplamento',(x+t*.035,y,PZ),rad,.034,steel)
        for a,dy,dz in circle(10,.853*rad):
            bolt((x+t*.052,y+dy,PZ+dz),t*X,.019)
    cyl('Elemento flexível',(x,y,PZ),rad*.94,.036,rub)
coupling(.65,PY,.251)
coupling(-1.14,MY,.19)
cyl('Saída lenta',(.39,PY,PZ),.134,.22,steel)
cyl('Entrada rápida',(-.905,MY,PZ),.09,.17,steel)
ry=(MY+PY)/2
block('Base redutor',-.27,ry,1.32,1.44,BZ,-1.949,head)
block('Cárter',-.27,ry,1.10,1.258,-1.949,-1.435,paint,.056)
block('Tampa do redutor',-.27,ry,1.10,1.258,-1.367,-.928,paint,.077)
block('Junta aparafusada',-.27,ry,1.18,1.383,-1.435,-1.367,head)
for t in (-1,1):
    for j in range(8):
        x=-.74+.134*j
        for z,h in [(-1.692,.507),(-1.18,.37)]:
            box('Aleta de fundição',(x,ry+t*.644,z),(.04,.055,h),head)
        bolt((x,ry+t*.66,-1.367),Z,.023)
    for j in (-1,1):
        bolt((-.27+t*.603,ry+j*.588,-1.949),Z,.037,True)
        cyl('Porta-rolamento',(-.27+t*.587,ry+j*.295,PZ),.224,.074,head)
        for a,y,z in circle(10,.19):
            bolt((-.27+t*.624,ry+j*.295+y,PZ+z),t*X,.021)
block('Inspeção do redutor',-.28,ry,.62,.57,-.928,-.89,head)
for t in (-1,1):
    for j in (-1,1): bolt((-.28+t*.266,ry+j*.24,-.89),Z,.026)
cyl('Respiro do óleo',(.124,ry,-.87),.055,.116,iron,Z)
cyl('Eixo motor',(-1.385,MY,PZ),.082,.19)
cyl('Estator',(-2.155,MY,PZ),.394,1.35,motor,X,96,.022)
for a,y,z in circle(48,.421):
    if abs(y)<.193 and z>0: continue
    box('Aleta longitudinal',(-2.155,MY+y,PZ+z),(1.233,.064,.018),motor,.004,Quaternion(X,a))
for x in [-2.819,-1.501]:
    cyl('Escudo', (x,MY,PZ),.433,.082,motor,X,96,.014)
cyl('Defletor do ventilador',(-3.033,MY,PZ),.451,.344,head,X,96,.041)
cyl('Tela do ventilador',(-3.21,MY,PZ),.367,.01,rub)
for i in range(-10,11):
    y=.032*i
    h=sqrt(.36**2-y*y)
    rod('Grade do ventilador',(-3.222,MY+y,PZ-h),(-3.222,MY+y,PZ+h),.009,iron)
tube('Aro do ventilador',(-3.218,MY,PZ),.352,.376,.026,iron)
block('Caixa de ligação',-2.02,MY,.49,.39,PZ+.34,PZ+.624,motor,.024)
block('Tampa de bornes',-2.02,MY,.508,.41,PZ+.624,PZ+.669,head)
for t in (-1,1):
    cyl('Prensa-cabo',(-2.02+t*.113,MY-.24,PZ+.491),.05,.09,iron,Y,6)
    for j in (-1,1):
        bolt((-2.02+t*.206,MY+j*.164,PZ+.669),Z,.023)
        x=-2.24+t*.46
        y=MY+j*.347
        block('Pé motor',x,y,.338,.325,BZ,-1.974,head)
        beam('Suporte motor',(x,y,-1.974),(x,MY+j*.193,-1.748),.145,.156,motor)
        for k in (-1,1): bolt((x+k*.106,y+j*.096,-1.974),Z,.031,True)


C='Fixo'
# Guarda no lado da passarela. Lado de inspeção aberto.
def sector(n,x,w,ri,ro,m):
    v=[]
    for i in range(81):
        a=radians(-62+141*i/80)
        v.extend([(x+t*w/2,r*cos(a),r*sin(a)) for t,r in [(-1,ri),(-1,ro),(1,ro),(1,ri)]])
    mesh(n,v,strip(4,81,False)+[(0,1,2,3),(320,321,322,323)],m,b=.004)
sector('Guarda de chapa',GX,.522,2.133,2.155,yellow)
for t in (-1,1):
    sector('Saia da guarda',GX+t*.25,.022,1.849,2.133,yellow)
    for i in range(15):
        a=radians(-58+9.52*i)
        bolt((GX+t*.261,2.073*cos(a),2.073*sin(a)),t*X,.021)
for a in [-60,-27,8,44,77]:
    a=radians(a)
    box('Reforço da guarda',(GX,2.17*cos(a),2.17*sin(a)),(.522,.036,.058),yellow,.005,Quaternion(X,a))
block('Sapata da guarda',GX,1.14,.92,.62,G,G+.18,con)
for t in (-1,1):
    x=GX+t*.319
    block('Base da guarda',x,1.14,.212,.295,G+.18,G+.214,dark)
    block('Montante da guarda',x,1.14,.118,.127,G+.214,-1.596,dark)
    for j in (-1,1): bolt((x,1.14+j*.109,G+.214),Z,.023,True)

C='Plataforma'
deck=-1.046
def rail(a,b):
    rod('Corrimão',a,b,.023,yellow)
def post(x,y,z):
    rod('Montante',(x,y,z-.093),(x,y,z+1.10),.025,yellow)

for y in [2.39,3.39]:
    block('Viga longitudinal',0,y,7.6,.104,deck-.23,deck-.039,dark)
    for x in [-3.58,-1.79,0,1.79,3.58]:
        block('Bloco',x,y,.399,.39,G,G+.145,con)
        block('Chapa',x,y,.28,.266,G+.145,G+.172,iron)
        block('Coluna',x,y,.115,.115,G+.172,deck-.23,dark)
        for t in (-1,1):
            bolt((x+t*.098,y,G+.172),Z,.022,True)
            if abs(x+t*.61)<3.8:
                beam('Contraventamento',(x,y,deck-.913),(x+t*.61,y,deck-.23),.058,.066,iron)
    for j in range(8): post(-3.75+j*7.5/7,y,deck)
    for h in [.55,1.10]: rail((-3.75,y,deck+h),(3.75,y,deck+h))
    block('Rodapé',0,y,7.6,.015,deck,deck+.146,yellow,.003)
for i in range(11):
    block('Barrote',-3.76+.752*i,2.89,.078,.896,deck-.19,deck-.039,iron)
for j in range(28):
    block('Grade portante',0,2.35+j*.04,7.6,.006,deck-.039,deck,zinc)
for j in range(77):
    block('Travessa da grade',-3.795+j*.099875,2.89,.009,1.09,deck-.012,deck,zinc)
for h in [.55,1.10]: rail((3.75,2.39,deck+h),(3.75,3.39,deck+h))
block('Rodapé final',3.75,2.89,.015,.982,deck,deck+.146,yellow)
step=(deck-G)/10
for j in range(1,10):
    x=-3.8-(j-.5)*.268
    z=deck-j*step
    for k in range(8):
        block('Degrau vazado',x-.119+k*.034,2.89,.013,.947,z-.042,z,zinc)
    block('Nariz antiderrapante',x-.127,2.89,.016,.947,z-.055,z,iron)
for y in [2.39,3.39]:
    beam('Longarina',(-3.78,y,deck-.112),(-6.244,y,G+.090),.067,.174,dark)
    block('Pé da escada',-6.24,y,.28,.205,G,G+.035,iron)
    for j in [3,6,9]:
        post(-3.75-j*.268,y,deck-j*step)
    for h in [.55,1.10]:
        rail((-3.75,y,deck+h),(-3.75-9*.268,y,deck+h-9*step))
    rail((-6.162,y,G+step+.55),(-6.162,y,G+step+1.10))

# Operador em EPI, 1,75 m incluindo capacete
C='Fixo'
orange=mat('Alta visibilidade','D66224',.04,.64)
cloth=mat('Sarja','223449',.02,.77)
skin=mat('Pele','935F4A',0,.62)
H=Vector((3.77,-2.49,G))
def person(n,p,rows,m):
    v=[(dx+rx*cos(t*pi/12),dy+ry*sin(t*pi/12),z) for z,rx,ry,dx,dy in rows for t in range(24)]
    mesh(n,v,strip(24,len(rows),False)+[list(range(24)),list(range(len(v)-24,len(v)))],m,H+Vector(p),.003)
def section(n,p,rows,m):
    person(n,p,[(z,a,b,0,0) for z,a,b in rows],m)
section('Jaqueta',(0,0,0),[(.855,.15,.114),(.95,.17,.128),(1.05,.16,.115),(1.31,.202,.137),(1.394,.212,.103),(1.46,.084,.077)],orange)
for h,w,d in [(1.024,.171,.123),(1.237,.20,.139)]:
    section('Refletivo',(0,0,0),[(h,w,d),(h+.04,w+.004,d+.003)],zinc)
for s in (-1,1):
    x=.114*s
    y=.062*s
    person('Calça',(0,0,0),[(.12,.078,.083,x,y),(.29,.069,.074,x,y),(.48,.078,.09,x*.94,y-.018),(.52,.082,.095,x*.91,y),(.76,.093,.101,x*.77,y*.5),(.932,.084,.11,x*.69,0)],cloth)
    box('Botina',H+Vector((x,y-.038,.068)),(.158,.274,.136),rub,.03)
    person('Manga',(0,0,0),[(.863,.05,.054,.282*s,-.085),(.94,.065,.063,.275*s,-.058),(1.106,.071,.07,.25*s,.017),(1.324,.081,.089,.196*s,0),(1.392,.043,.061,.17*s,0)],orange)
    section('Luva',(.282*s,-.094,0),[(.719,.027,.044),(.79,.051,.064),(.873,.046,.047)],dark)
cyl('Pescoço',H+1.477*Z,.067,.115,skin,Z)
section('Rosto',(0,0,0),[(1.494,.055,.078),(1.564,.088,.109),(1.644,.092,.106),(1.69,.057,.079)],skin)
section('Óculos',(0,-.022,0),[(1.571,.091,.101),(1.616,.097,.099)],dark)
section('Capacete',(0,0,0),[(1.636,.121,.146),(1.654,.123,.148),(1.661,.112,.123),(1.713,.093,.105),(1.744,.056,.067),(1.75,.036,.038)],white)

def verify():
    bpy.context.view_layer.update()
    # Grafo de contato conservador, incluindo encaixes com folga pequena
    bounds=[]
    for o in objects:
        pts=[o.matrix_world@Vector(c) for c in o.bound_box]
        bounds.append(tuple((min(k),max(k)) for k in zip(*pts)))
    seen={i for i,b in enumerate(bounds) if abs(b[2][0]-G)<.008}
    todo=list(seen)
    left=set(range(len(objects)))-seen
    while todo:
        a=bounds[todo.pop()]
        match=[j for j in left if all(u<=w+.006 and v>=t-.006 for (u,v),(t,w) in zip(a,bounds[j]))]
        todo.extend(match)
        left.difference_update(match)
    print('CONTATO AABB 6 mm | objetos',len(objects),'| sem caminho ao solo',len(left),[objects[j].name for j in left][:30])
    print('Abaixo do piso (>2 mm)',[objects[i].name for i,b in enumerate(bounds) if b[2][0]<G-.002][:20])
    assert abs(sqrt(PY**2+PZ**2)-D)<1e-7
    def bvh(o,a):
        q=Quaternion(X,a)
        return BVHTree.FromPolygons([q@v.co+o.location for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    hits=[]
    for j in range(49):
        a=j*2*pi/(120*48)
        if bvh(ring,a).overlap(bvh(pin,-6*a)): hits.append(j)
    print('BVH coroa x pinhão | 49 poses | colisões',hits,'| centros',D,'m')
    assert not hits
    for o in objects:
        assert (o.parent==rot)==(o.users_collection[0]==cols['Girante'])
    # Triângulos das interfaces móveis e estacionárias (exceto pinhão já testado).
    trees={}
    def tree(i):
        if i not in trees:
            o=objects[i]
            trees[i]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
        return trees[i]
    fixed=[i for i,o in enumerate(objects) if not o.parent and o!=pin]
    errors=[]
    for i,o in enumerate(objects):
        if not o.parent: continue
        for j in fixed:
            if all(u<w and t<v for (u,v),(t,w) in zip(bounds[i],bounds[j])) and tree(i).overlap(tree(j)):
                errors.append((o.name,objects[j].name))
    print('BVH girante x estacionário | pares em interseção',len(errors),errors[:20])
    assert not errors and not left
    print('Hierarquia OK | filhos',len(rot.children))
verify()
out=Path(__file__).resolve().parents[2]/'equipamentos'/'moinho.blend'
out.parent.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)




