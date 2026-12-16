"""Todas as cotas em metros. Os diâmetros passados a barra são externos."""
from math import pi,sin,cos
routes=[]
new_objects=[]
def part(n,p,d,m,t='box'):
    o=parte(c,n,p,d,m,t)
    new_objects.append(o)
    return o

def line(n,a,b,d,m):
    o=barra(c,n,a,b,d,m)
    new_objects.append(o)
    return o

def flange(p,d,direction,m=aco):
    v=Vector(direction).normalized()*.028
    return line('Flange',Vector(p)-v,Vector(p)+v,d*1.44,m)

def path(n,points,d,m,gravity=True):
    sections=[]
    for a,b in zip(points,points[1:]):
        sections.append(line(n,a,b,d,m))
    for i,p in enumerate(points[1:-1],1):
        part('Curva '+n,(p[0],p[1],p[2]-.53*d),(1.06*d,)*3,m,'Z')
        for end in (points[i-1],points[i+1]):
            v=Vector(end)-Vector(p)
            if v.length>2*d: flange(Vector(p)+v.normalized()*d,d,v,m)
    routes.append((n,points,sections,gravity))
    return sections

def column(x,y,h):
    part('Sapata',(x,y,0),(.55,.55,.17),piso)
    part('Placa',(x,y,.17),(.39,.39,.06),aco)
    part('Pilar',(x,y,.23),(.155,.155,h-.23),aco)

def saddle(p,d,offset=0):
    x,y,z=p
    h=z-d/2
    column(x,y+offset,h-.12)
    part('Travessa',(x,y+offset/2,h-.12),(.25,abs(offset)+.48,.12),aco)
    if offset:
        line('Mão francesa',(x,y+offset,h-.93),(x,y+.18,h-.08),.115,aco)
    flange(p,d,(1,0,0),claro)

def lerp(a,b,t):
    return tuple(Vector(a).lerp(Vector(b),t))

c=grupo('05A Caixa de polpa')
sx,sy=-11.84,-.66
discharge=(-13,0,2.35)
level=1.19
part('Laje da caixa',(sx,sy,0),(2.04,2.52,.22),piso)
for side in [-1,1]:
    part('Parede longitudinal',(sx+side*.915,sy,.22),(.13,2.4,1.30),aco)
    part('Parede transversal',(sx,sy+side*1.135,.22),(1.70,.13,1.30),aco)
    part('Borda',(sx+side*.925,sy,1.52),(.165,2.46,.06),claro)
    part('Borda',(sx,sy+side*1.151,1.52),(1.72,.16,.06),claro)
    for t in [-.87,0,.87]:
        part('Enrijecedor',(sx+side*.992,sy+t,.22),(.044,.085,1.3),claro)
part('Nível de polpa',(sx,sy,.22),(1.70,2.14,level-.22),polpa)
# Calha curta em U, do munhão à parte aberta da caixa.
def chute(a,b):
    v=Vector(b)-Vector(a)
    for y,w,h in [(0,.66,.064),(-.307,.046,.35),(.307,.046,.35)]:
        top=Vector(a)+v/2+Vector((0,y,-.21))
        o=part('Calha de descarga',top,(v.length,w,h),ouro if y else aco)
        # O meio da base longitudinal é a origem da peça.
        o.rotation_euler.y=math.atan2(-v.z,v.x)
        if y==0:
            start=top+o.rotation_euler.to_matrix()@Vector((-v.length/2,0,0))
            end=top+o.rotation_euler.to_matrix()@Vector((v.length/2,0,0))
            assert abs(start.x-discharge[0])<.001 and abs(start.z-discharge[2])<.295
            assert start.z>end.z>level and abs(end.x-sx)<.85 and abs(end.y-sy)<1.07
            print('Calha | início e saída do fundo',start[:],end[:])
chute(discharge,(-11.98,0,1.66))
line('Bocal de descarga',discharge,(-12.81,0,2.35),.59,aco)

c=grupo('05B Bomba de polpa')
# Deslocamento transversal para deixar a calha visível entre motor e recalque.
sx+=.625
py=-2.95
pz=.73
part('Fundação da bomba',(sx,-3.65,0),(1.66,2.60,.15),piso)
part('Skid',(sx,-3.65,.15),(1.45,2.48,.10),aco)
part('Berço da bomba',(sx,py,.25),(.68,.44,.29),azul)
# Voluta de raio crescente, eixo da bomba em Y.
v=[]
faces=[]
for y in (-.184,.184):
    for j in range(65):
        a=2*pi*j/64
        r=.307+.192*j/64
        v.append((sx+r*cos(a),py+y,pz+r*sin(a)))
    v.append((sx,py+y,pz))
for j in range(65):
    faces.extend([(j,j+1,66+j+1,66+j),(65,j+1,j),(131,66+j,67+j)])
faces.append((65,0,66,131))
mesh=bpy.data.meshes.new('Voluta horizontal')
mesh.from_pydata(v,[],faces)
mesh.materials.append(azul)
o=bpy.data.objects.new('Voluta horizontal',mesh)
c.objects.link(o)
new_objects.append(o)
for t in [-1,1]:
    line('Tampa da bomba',(sx,py+t*.18,pz),(sx,py+t*.227,pz),.655,azul)
    for j in range(10):
        a=2*pi*j/10
        x,z=sx+.271*cos(a),pz+.271*sin(a)
        line('Parafuso',(x,py+t*.227,z),(x,py+t*.253,z),.047,claro)
path('Sucção afogada',[(sx,-1.83,pz),(sx,py+.21,pz)],.353,aco,False)
for y in [-1.93,-2.36,-2.65]: flange((sx,y,pz),.353,(0,1,0),claro)
part('Pés do motor',(sx,-4.154,.25),(.75,1.072,.18),azul)
line('Eixo',(sx,py-.22,pz),(sx,-3.72,pz),.175,claro)
line('Acoplamento',(sx,-3.309,pz),(sx,-3.536,pz),.348,ouro)
line('Motor elétrico',(sx,-3.65,pz),(sx,-4.75,pz),.724,verde)
for i in range(11):
    flange((sx,-3.727-.089*i,pz),.527,(0,1,0),verde)
line('Ventilação',(sx,-4.75,pz),(sx,-4.84,pz),.644,aco)
part('Caixa de ligação',(sx,-4.18,1.056),(.39,.40,.216),verde)

c=grupo('06 Hidrociclones')
cx=-8
apex=5.50
upper=8.14
top=9.24
node=(cx,0,top)
for i in [-1,1]:
    for j in [-1,1]:
        x,y=cx+1.77*i,1.77*j
        column(x,y,7.04)
        for z in (3.17,6.90):
            part('Viga X',(cx,y,z),(3.54,.137,.14),aco)
            part('Viga Y',(x,0,z),(.137,3.54,.14),aco)
        line('Escora',(x,y,5.75),(x-i*.92,y,6.94),.112,aco)
        line('Escora',(x,y,5.75),(x,y-j*.92,6.94),.112,aco)
        line('Diagonal',(x,y,.42),(cx,y,3.24),.092,aco)
# Vigas interligando os berços dos cones e a coluna central
for a in (-pi/6,pi/6,pi/2):
    reach=1.77/max(abs(cos(a)),abs(sin(a)))
    line('Travessa radial',(cx-reach*cos(a),-reach*sin(a),7.03),
         (cx+reach*cos(a),reach*sin(a),7.03),.169,aco)
line('Coluna central',(cx,0,5.14),(cx,0,8.66),.31,aco)
part('Distribuidor de alimentação',(cx,0,8.17),(.945,.945,1.07),feed,'Z')
for z in [8.17,9.15]: part('Aro do distribuidor',(cx,0,z),(1.014,1.014,.09),aco,'Z')
part('Coletor de grossos',(cx,0,4.98),(.967,.967,.341),uf,'Z')
part('Fundo do coletor',(cx,0,4.82),(.96,.96,.16),uf,1.76)
overflow=[]
for i in range(6):
    a=i*pi/3-pi/6
    x,y=cx+1.23*cos(a),1.23*sin(a)
    part('Cone',(x,y,apex),(.895,.895,1.68),azul,4.3)
    part('Corpo de ciclone',(x,y,7.18),(.895,.895,.857),azul,'Z')
    part('Tampa',(x,y,8.037),(.955,.955,.103),ouro,'Z')
    part('Anel de apoio',(x,y,7.036),(.98,.98,.129),claro,'Z')
    path('Ramal tangencial',[(cx,0,8.568),(x-.32*sin(a),y+.32*cos(a),7.838)],.176,feed,False)
    path('Ápice UF',[(x,y,apex),(x,y,5.345),(cx,0,5.018)],.198,uf)
    flange((x,y,apex),.198,(0,0,1))
    outlet=(cx+1.94*cos(a),1.94*sin(a),8.41+min(i,6-i)*.09)
    overflow.append(outlet)
    path('Saída de finos',[(x,y,upper),(x,y,8.85),outlet],.188,of,False)
for i in range(6):
    a,b=sorted([overflow[i],overflow[(i+1)%6]],key=lambda p:-p[2])
    path('Coletor de finos',[a,b],.262,of)

c=grupo('Circuito de moagem')
# Tangência da voluta, subida escorada e entrada vertical no topo.
rx=sx+.394
pressure=[(rx,py,pz),(rx,py,9.81),(cx,0,9.81),node]
path('Recalque • RC',pressure,.25,feed,False)
for z in [1.32,3.56,6.46,9.31]:
    flange((rx,py,z),.25,(0,0,1),claro)
column(-9.915,py,9.82)
for z in (2.52,5.67,9.33):
    part('Suporte do recalque',((rx-9.915)/2,py,z),(-9.915-rx,.13,.114),aco)
    line('Mão francesa',(-9.915,py,z-.62),(rx+.16,py,z),.082,aco)
line('Amarração',(-9.915,py,6.96),(-9.77,-1.77,6.96),.125,aco)
mid=lerp(pressure[1],pressure[2],.45)
line('Travessa alta',(-9.915,py,9.656),(mid[0],mid[1],9.656),.16,aco)
line('Escora alta',(-9.915,py,8.85),(mid[0],mid[1],9.656),.119,aco)
flange(mid,.25,Vector(pressure[2])-Vector(pressure[1]),claro)
# Retorno em declive contínuo, acima do tambor. Entra no chute da correia 4.
arrival=(-19.12,0,2.81)
ret=[(cx,0,4.998),(-10.47,.74,4.87),(-18.74,.74,4.39),
     (-19.12,.46,4.04),arrival]
path('Retorno • UF',ret,.325,uf)
saddle(ret[1],.325)
for x in [-13.54,-17.15]:
    saddle(lerp(ret[1],ret[2],(x-ret[1][0])/(ret[2][0]-ret[1][0])),.325,1.78)
part('Chute misto • correia + UF',(-19.12,0,2.35),(.69,1.034,.46),aco,1.57)
line('Bico do chute',(-19.12,0,2.35),(-18.95,0,2.35),.446,claro)
flange(arrival,.325,(0,0,1),claro)
# O coletor segue o alinhamento em planta do traçado original ao CIL 01.
cil=(-.972,-3.905,6.30)
fines=[overflow[0],(-.972,-3.905,7.064),cil]
path('Finos • OF',fines,.301,of)
for f in [.34,.76]: saddle(lerp(fines[0],fines[1],f),.301)
flange(cil,.301,(0,0,1))
