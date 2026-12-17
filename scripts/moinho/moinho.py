"""Moinho 3 x 5 m. Referência interna no eixo, exportação com piso em Z=0."""
import sys, math, bpy
from math import pi, sin, cos, tan, acos, sqrt, atan2, radians
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lib'))
import realista as lib

scene=lib.reset()
from realista import (X,Y,Z,mesh,box,beam,cyl,rod,tube,lathe,strip,circle,bolt,objects,
                      paint,head,dark,steel,iron,zinc,rub,con,yellow,motor,white,
                      bearing,gearbox,sheet,railpaint,cols)
G=-2.75
rot=lib.vazio('Conjunto_Girante',(0,0,0),'Girante',.65)
lib.usar('Girante',rot)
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


# Evolventes, módulo 22 mm, pressão 20 graus.
M=.022
A=radians(20)
NC,NP=192,24
R,r=NC*M/2,NP*M/2
D=R+r
PZ=-1.46
PY=-sqrt(D*D-PZ*PZ)
phi=atan2(PZ,PY)
GX=1.82

def annulus(n,profile,bore,width,y,z,material,split,b=.001):
    N=len(profile)
    v=[(x,rad*cos(a),rad*sin(a)) for x,inner in
       [(-width/2,True),(-width/2,False),(width/2,False),(width/2,True)]
       for a,h in profile for rad in [bore if inner else h]]
    faces=strip(N,4)
    if split:
        faces=[f for i,f in enumerate(faces) if (i+1)%N]
        faces.extend([[j*N+k for j in range(4)] for k in (0,N-1)])
    return mesh(n,v,faces,material,(GX,y,z),b)

def gear(n,y,z,N,bore,width,phase):
    rp=N*M/2
    base=rp*cos(A)
    root=rp-1.25*M
    start=max(root,base)
    def half(rad):
        t=acos(base/rad)
        return (pi/2-.035)/N+(tan(A)-A)-(tan(t)-t)
    # Curvas quadráticas tangentes no pé e no topo do dente
    def arc(a,b,c):
        return [tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c))
                for t in [0,.2,.4,.6,.8,1]]
    tip=rp+M
    flank=arc((-half(start)-.004/rp,root),(-half(start),root),
              (-half(start+.003),start+.003))
    flank.extend((-half(x),x) for j in range(1,11)
                 for x in [start+.003+(tip-start-.005)*j/11])
    flank.extend(arc((-half(tip-.002),tip-.002),(-half(tip),tip),
                     (-half(tip)+.0016/rp,tip)))
    tooth=[(-pi/N,root)]+flank+[(-a,h) for a,h in reversed(flank)]
    parts=[]
    for side in range(2 if N==NC else 1):
        profile=[(phase+side*pi+2*pi*j/N+a,h)
                 for j in range(N//2 if N==NC else N) for a,h in tooth]
        if N==NC: profile.append(((side+1)*pi,root))
        part=annulus(n,profile,bore,width,y,z,steel,N==NC,.00075)
        bevel=part.modifiers[0]
        bevel.segments=3
        bevel.angle_limit=.68
        # Suavização dos flancos preservando o limite da face axial.
        for edge in part.data.edges:
            if abs(part.data.vertices[edge.vertices[0]].co.x-
                   part.data.vertices[edge.vertices[1]].co.x)>width*.9:
                edge.use_edge_sharp=False
        parts.append(part)
    return parts

# Faixa dentada com 2,5 módulos de aço maciço até o rebaixo do aro.
seat=R-1.25*M-2.5*M
rings=gear('Coroa | Z192',0,0,NC,seat,.296,pi/NC)
tube('Flange de apoio da coroa',(1.645,0,0),1.555,1.81,.09,head)
for side in (0,1):
    rim=annulus('Ombro do aro',[(pi*(side+j/256),seat) for j in range(257)],
                1.932,.267,0,0,iron,True,.004)
    web=annulus('Alma bipartida',[(pi*(side+j/128),1.932) for j in range(129)],
                1.58,.16,0,0,iron,True,.004)
    web.location.x=1.77
    t=1-2*side
    for j in (-1,1):
        box('Tala da junta',(2.006,t*1.92,j*.042),(.076,.28,.084),iron)
        box('Encosto da tala',(1.96075,t*1.98,j*.042),(.0145,.094,.084),iron)
        box('Rebaixo',(1.909,t*1.82,j*.042),(.118,.08,.084),iron)
    for k in [1.83,1.92,2.01]:
        bolt((2.006,t*k,.084),Z,.031)
        bolt((2.006,t*k,-.084),-Z,.031,True)
for a,y,z in circle(20,1.845):
    if abs(z)<.10: continue
    q=Quaternion(X,a)
    box('Nervura de fundição',(1.892,y,z),(.084,.174,.045),iron,.008,q)
    box('Pé de nervura',(1.862,y,z),(.024,.173,.069),iron,.005,q)
tube('Ressalto da fixação',(1.865,0,0),1.614,1.756,.03,iron)
for a,y,z in circle(40,1.69,.5):
    bolt((1.60,y,z),-X,.041)
    bolt((1.88,y,z),X,.041,True)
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
lib.usar('Base')
def block(n,x,y,l,w,z1,z2,m,b=.01):
    return box(n,(x,y,(z1+z2)/2),(l,w,z2-z1),m,b)
for s in (-1,1):
    x=s*3.5
    lib.usar('Base')
    block('Sapata',x,0,1.64,2.44,G,G+.28,con,.035)
    block('Pedestal',x,0,1.018,2.04,G+.28,-.91,con,.026)
    block('Graute',x,0,.96,1.91,-.91,-.86,iron)
    block('Placa de assentamento',x,0,.94,1.90,-.86,-.765,dark)
    lib.usar('Fixo')
    block('Pé da caixa',x,0,.79,1.63,-.765,-.6,head)
    for t in (-1,1):
        for j in (-1,1):
            bolt((x+j*.30,t*.727,-.6),Z,.059,True)
        block('Berço',x,t*.523,.68,.188,-.6,-.347,head)
        for j in (-1,1):
            block('Orelha bipartida',x,t*.718,.7,.282,min(0,j*.126),max(0,j*.126),bearing)
            bolt((x+j*.238,t*.752,.126),Z,.052,True)
    tube('Bronzina',(x,0,0),.497,.54,.748,iron)
    tube('Caixa do mancal',(x,0,0),.54,.659,.684,bearing,.013)
    for t in (-1,1):
        tube('Retentor',(x+t*.358,0,0),.54,.627,.032,head)
        for a,y,z in circle(16,.582):
            bolt((x+t*.374,y,z),t*X,.023)
    for j in [-1,0,1]:
        tube('Reforço da tampa',(x+j*.228,0,0),.659,.685,.048,head)
    cyl('Respiro',(x,0,.723),.042,.082,steel,Z)
    cyl('Filtro',(x,0,.78),.065,.038,dark,Z)

# Alimentação fixa com selo radial e colar de labirinto
lib.usar('Alimentação')
tube('Bica de alimentação',(-4.13,0,0),.292,.336,.84,iron)
tube('Anel labirinto',(-3.983,0,0),.336,.365,.204,rub)
tube('Selo estacionário',(-4.068,0,0),.365,.511,.046,bearing)
for a,y,z in circle(16,.456):
    bolt((-4.091,y,z),-X,.027,True)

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
    y=t*.62
    block('Viga de apoio da moega',-5.05,y,1.31,.143,.43,.565,dark)
    block('Console da moega',-5.05,t*.46,.292,.376,.459,.5265,iron)
    for j in (-1,1):
        x=-5.05+j*.515
        block('Chapa de base',x,y,.296,.287,G+.20,G+.236,dark)
        block('Perna da moega',x,y,.126,.126,G+.236,.43,dark)
        for k in (-1,1): bolt((x+k*.102,y,G+.236),Z,.023,True)
        beam('Diagonal lateral',(x,y,-2.27),(x-j*.515,y,-.81),.066,.066,iron)
    beam('Travessa baixa',(-5.565,y,-.81),(-4.535,y,-.81),.085,.085,dark)
    x=-5.05+t*.515
    beam('Travessa superior',(x,-.62,.495),(x,.62,.495),.105,.113,dark)
    beam('Travessa inferior',(x,-.62,-.81),(x,.62,-.81),.085,.085,dark)
    beam('Diagonal',(x,-.62,-2.26),(x,.62,-.81),.067,.067,iron)
block('Bloco da moega',-5.05,0,1.442,1.69,G,G+.20,con,.022)

def door(p,w,h,axis,m):
    # Painel sobreposto, dobradiças e fecho
    p=Vector(p)
    q=Quaternion(X,axis)
    def place(t,d,e):
        return p+q@Vector((t,d,e))
    box('Gaxeta',place(0,.008,0),(w+.025,.016,h+.025),rub,.005,q)
    box('Porta de inspeção',place(0,.031,0),(w,.031,h),m,.008,q)
    for j in (-1,1):
        box('Dobradiça',place(-w*.49,.048,j*h*.30),(.082,.047,.077),iron,.006,q)
        rod('Pivô',place(-w*.51,.071,j*h*.30-.057),place(-w*.51,.071,j*h*.30+.057),.014,steel)
        rod('Puxador',place(w*.31,.046,j*.08),place(w*.31,.105,j*.08),.012,dark)
        bolt(place(w*.427,.047,j*h*.394),q@Y,.021)
    rod('Puxador',place(w*.31,.105,-.08),place(w*.31,.105,.08),.013,dark)

lib.usar('Descarga')
# Carenagem do trommel: faces quadradas com passagem circular no centro.
def throat(x,r):
    v=[]
    for dx,k in [(-.012,0),(-.012,1),(.012,1),(.012,0)]:
        for a,y,z in circle(128,1):
            rad=.787/max(abs(y),abs(z)) if k else r
            v.append((x+dx,rad*y,rad*z))
    mesh('Espelho da caixa',v,strip(128,4),sheet)
throat(4.144,.61)
throat(5.34,.416)
for t in (-1,1):
    y=t*.775
    box('Lateral do capô',(4.742,y,0),(1.172,.024,1.574),sheet)
    for x in [4.218,5.255]:
        box('Reforço de borda',(x,t*.817,0),(.072,.06,1.626),dark)
    for x in [4.54,5.148]:
        block('Fundação do capô',x,t*.86,.39,.406,G,G+.176,con)
        block('Soleira',x,t*.86,.295,.292,G+.176,G+.212,dark)
        block('Perna do capô',x,t*.86,.135,.135,G+.212,-.76,dark)
        for j in (-1,1): bolt((x+j*.105,t*.86,G+.212),Z,.024,True)
    block('Travessa do capô',4.742,t*.826,1.22,.148,-.76,-.674,dark)
    door((4.742,t*.787,0),.73,.86,0 if t>0 else pi,gearbox)
    for j in range(7):
        bolt((4.233+j*.17,y,.831),Z,.023)
box('Teto removível',(4.742,0,.809),(1.29,1.652,.044),gearbox)
tube('Bocal frontal de seixos',(5.506,0,0),.416,.445,.308,iron)
tube('Flange de seixos',(5.63,0,0),.445,.504,.06,head)
for a,y,z in circle(20,.472): bolt((5.66,y,z),X,.018)
v=[]
for h,inside in [(-.787,0),(-1.46,0),(-1.46,1),(-.787,1)]:
    for a,x,y in circle(96,1):
        length=1/max(abs(x)/.61,abs(y)/.787) if h> -1 else .217
        v.append((4.742+x*(length-inside*.019),y*(length-inside*.019),h))
mesh('Funil de polpa',v,strip(96,4),sheet)
tube('Saída de finos',(4.742,0,-1.57),.198,.217,.22,iron,axis=Z)
tube('Flange inferior',(4.742,0,-1.708),.198,.297,.056,head,axis=Z)
for a,x,y in circle(12,.258):
    bolt((4.742+x,y,-1.68),Z,.022)

# Unidade motriz
lib.usar('Acionamento')
pin=gear('Pinhão | Z24',PY,PZ,NP,.129,.338,phi+pi+(phi*NC-2*pi)/NP)[0]
MY=PY-.59
BZ=-2.06
lib.usar('Base')
block('Radier da transmissão',-.31,-2.23,6.36,2.04,G,-2.4,con,.035)
for y in [-3.02,-2.28,-1.48]:
    for z in [-2.38,-2.15]:
        block('Mesa do perfil',-.31,y,6.10,.19,z-.02,z+.02,dark)
    block('Alma do perfil',-.31,y,6.10,.028,-2.36,-2.17,dark)
for x in [-3.29,-2.7,-1.78,-.97,-.24,.53,1.31,2.32,2.67]:
    block('Travessa do skid',x,-2.24,.16,1.73,-2.13,BZ,iron)
    for y in [-3.036,-1.46]:
        bolt((x,y,BZ),Z,.033,True)
lib.usar('Acionamento')
cyl('Eixo do pinhão',(1.67,PY,PZ),.129,1.74,steel)
for x in [1.31,2.32]:
    block('Calço do mancal',x,PY,.404,.746,BZ,-1.81,head)
    block('Soleira',x,PY,.42,.761,-1.81,-1.724,iron)
    tube('Mancal do pinhão',(x,PY,PZ),.13,.266,.34,bearing,.013)
    for t in (-1,1):
        tube('Vedação',(x+t*.182,PY,PZ),.13,.21,.024,dark)
        block('Pé',x,PY+t*.207,.29,.09,-1.724,-1.58,bearing)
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
block('Cárter',-.27,ry,1.10,1.258,-1.949,-1.435,gearbox,.056)
block('Tampa do redutor',-.27,ry,1.10,1.258,-1.367,-.928,gearbox,.077)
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


lib.usar('Guarda')
# Contorno comum da coroa e do pinhão com ombros tangentes.
def guard_radius(a):
    d=abs(a-phi)
    if d<=.132:
        return D*cos(d)+sqrt(.365**2-(D*sin(d))**2)
    if d<.26:
        p=guard_radius(phi+.1319)
        return p*2.218*sin(.26-.1319)/(2.218*sin(.26-d)+p*sin(d-.1319))
    return 2.218

def bore_plate(o):
    # Aplicado para que os testes de malha incluam o furo do eixo.
    cutter=cyl('Ferramenta',(o.location.x,PY,PZ),.151,1.7,iron,X,96,0)
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Abertura do eixo','BOOLEAN')
    mod.object=cutter
    mod.solver='EXACT'
    o.modifiers.move(len(o.modifiers)-1,0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    objects.remove(cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)

def panel(n,x,width,side,kind):
    v=[]
    for i in range(241):
        a=side*pi*i/240
        ra=guard_radius(a)
        ri,ro={'skin':(ra-.018,ra),'wall':(1.621,ra-.018),'seal':(1.58,1.621)}[kind]
        v.extend([(dx*width/2,r*cos(a),r*sin(a)) for dx,r in [(-1,ri),(-1,ro),(1,ro),(1,ri)]])
    o=mesh(n,v,strip(4,241,False)+[(0,1,2,3),(960,961,962,963)],
           rub if kind=='seal' else yellow,(x,0,0),.003)
    if side<0 and kind=='wall': bore_plate(o)

for side in (-1,1):
    panel('Carenagem bipartida',1.805,.57,side,'skin')
    for x,t in [(1.53,-1),(2.08,1)]:
        panel('Face da guarda',x,.02,side,'wall')
        panel('Selo radial',x,.039,side,'seal')
        for j in range(27):
            a=pi*(j+.5)*side/27
            rr=guard_radius(a)-.062
            if abs(a-phi)<.275: continue
            bolt((x+.01*t,rr*cos(a),rr*sin(a)),t*X,.021)
    for t in (-1,1):
        box('Junta horizontal',(1.805,t*2.275,side*.016),(.65,.114,.032),yellow)
        for x in [1.57,1.724,1.88,2.038]:
            bolt((x,t*2.272,side*.032),side*Z,.025,side==1)
        for x in [1.482,2.128]:
            box('Mesa bipartida',(x,t*1.94,side*.016),(.076,.556,.032),yellow)
            for j in range(5):
                bolt((x,t*(1.71+.117*j),side*.032),side*Z,.022,side==1)
for x in (1.53,2.08):
    tube('Selo de eixo',(x,PY,PZ),.143,.151,.036,rub)
for a in (pi-.32,pi+.278,.37):
    door((1.805,2.214*cos(a),2.214*sin(a)),.426,.5,a,yellow)
for y in [-.716,.716]:
    block('Pedestal da guarda',1.805,y,.815,.513,G,G+.158,con)
    block('Pé da guarda',1.805,y,.707,.425,G+.158,G+.19,dark)
    for x in (1.541,2.069):
        block('Montante da guarda',x,y,.127,.142,G+.19,-2.118,dark)
        for j in (-1,1): bolt((x,y+j*.153,G+.19),Z,.03,True)
    block('Berço da guarda',1.805,y,.69,.15,-2.118,-2.082,iron)

lib.usar('Plataforma')
deck=-1.046
def rail(a,b):
    rod('Corrimão',a,b,.023,railpaint)
def post(x,y,z):
    rod('Montante',(x,y,z-.093),(x,y,z+1.10),.025,railpaint)

for y in [2.55,3.55]:
    block('Viga longitudinal',0,y,7.6,.104,deck-.23,deck-.039,dark)
    for x in [-3.58,-1.79,0,1.79,3.58]:
        block('Bloco',x,y,.399,.39,G,G+.145,con)
        block('Chapa',x,y,.28,.266,G+.145,G+.172,iron)
        block('Coluna',x,y,.115,.115,G+.172,deck-.23,dark)
        for t in (-1,1):
            bolt((x+t*.098,y,G+.172),Z,.022,True)
            if abs(x+t*.61)<3.8:
                beam('Contraventamento',(x,y,deck-.913),(x+t*.61,y,deck-.23),.058,.066,iron)
    length=7.50 if y>3 else 6.06
    for j in (range(8) if y>3 else range(1,7)): post(-length/2+j*length/7,y,deck)
    for h in [.55,1.10]: rail((-length/2,y,deck+h),(length/2,y,deck+h))
    block('Rodapé',0,y,length,.024,deck,deck+.15,railpaint,.003)
# Patamares sobre a borda das sapatas. Pontos de graxa prolongados.
for t in (-1,1):
    for x in [3.03*t,3.75*t]:
        block('Longarina do patamar',x,1.858,.09,1.292,deck-.188,deck-.039,dark)
        block('Coluna curta',x,1.45,.096,.096,G+.28,deck-.188,dark)
        block('Bloco auxiliar',x,1.45,.20,.14,G,G+.28,con)
        for y in (1.235,2.55): post(x,y,deck)
        for h in [.55,1.10]: rail((x,1.235,deck+h),(x,2.55,deck+h))
        block('Rodapé lateral',x,1.89,.024,1.315,deck,deck+.15,railpaint)
    for j in range(33):
        block('Grade do patamar',3.39*t,1.225+j*.0398,.798,.006,deck-.039,deck,zinc)
    for j in range(12):
        block('Travessa do patamar',t*(3.03+j*.0655),1.86,.009,1.28,deck-.012,deck,zinc)
    for h in [.55,1.10]: rail((3.03*t,1.235,deck+h),(3.75*t,1.235,deck+h))
    block('Rodapé frontal',3.39*t,1.235,.72,.024,deck,deck+.15,railpaint)
    # Aba dobrada sobre o topo de cada chapa de rodapé.
    for x in [3.03*t,3.75*t]:
        block('Dobra da chapa',x,1.89,.044,1.315,deck+.14,deck+.15,railpaint)
    block('Dobra frontal',3.39*t,1.235,.72,.044,deck+.14,deck+.15,railpaint)
    rod('Linha de graxa',(3.5*t,.40,.503),(3.5*t,.933,.503),.015,steel)
    cyl('Engraxadeira',(3.5*t,.951,.503),.031,.036,iron,Y,6)
for i in range(11):
    block('Barrote',-3.76+.752*i,3.05,.078,.896,deck-.19,deck-.039,iron)
for j in range(28):
    block('Grade portante',0,2.51+j*.04,7.6,.006,deck-.039,deck,zinc)
for j in range(77):
    block('Travessa da grade',-3.795+j*.099875,3.05,.009,1.09,deck-.012,deck,zinc)
for h in [.55,1.10]: rail((3.75,2.55,deck+h),(3.75,3.55,deck+h))
block('Rodapé final',3.75,3.05,.024,.982,deck,deck+.15,railpaint)
step=(deck-G)/10
for j in range(1,10):
    x=-3.8-(j-.5)*.268
    z=deck-j*step
    for k in range(8):
        block('Degrau vazado',x-.119+k*.034,3.05,.013,.947,z-.042,z,zinc)
    block('Nariz antiderrapante',x-.126,3.05,.016,.947,z-.055,z,iron)
for y in [2.55,3.55]:
    block('Fecho no patamar da escada',-3.775,y,.05,.024,deck,deck+.15,railpaint)
    beam('Rodapé inclinado',(-3.75,y,deck+.075),(-6.21,y,G+.215),.017,.15,railpaint)
    beam('Longarina',(-3.78,y,deck-.112),(-6.244,y,G+.090),.067,.174,dark)
    block('Pé da escada',-6.24,y,.28,.205,G,G+.035,iron)
    for j in [3,6,9]:
        post(-3.75-j*.268,y,deck-j*step)
    for h in [.55,1.10]:
        rail((-3.75,y,deck+h),(-3.75-9*.268,y,deck+h-9*step))
    rail((-6.162,y,G+step+.55),(-6.162,y,G+step+1.10))

# Identificação e ligação à entrada de cabos na fundação.
lib.usar('Acionamento')
def nameplate(x,y,z):
    box('Plaqueta de identificação',(x,y,z),(.272,.012,.127),steel,.003)
    box('Campo gravado',(x,y-.0066,z),(.224,.0013,.094),dark,.0003)
    for j,w in enumerate([.162,.194,.181,.112]):
        box('Gravação',(x-.095+w/2,y-.0075,z+.029-.019*j),(w,.0006,.005),zinc,.0001)
    for t in [-1,1]:
        cyl('Rebite',(x+t*.122,y-.008,z),.006,.004,iron,Y,16,.0007)
nameplate(-2.02,MY-.201,PZ+.547)
nameplate(-.27,ry-.677,-1.167)

def hose(start,control1,control2,end,r):
    knots=list(map(Vector,(start,control1,control2,end)))
    points=[]
    for i in range(45):
        t=i/44
        p,q,u,w=knots
        points.append(p*(1-t)**3+3*q*t*(1-t)**2+3*u*t*t*(1-t)+w*t**3)
    v=[]
    for i,p in enumerate(points):
        tangent=(points[min(i+1,44)]-points[max(i-1,0)]).normalized()
        b=tangent.cross(X).normalized()
        v.extend([p+y*X+z*b for a,y,z in circle(20,r)])
        if i%2==0: cyl('Anel do eletroduto',p,r*1.09,.009,dark,tangent,20,.001)
    mesh('Eletroduto flexível',v,strip(20,len(points),False),rub,b=.001)
x=-1.907
hose((x,MY-.285,PZ+.491),(x,-3.18,-.969),(x,-3.178,-1.38),(x,-3.178,-2.294),.027)
cyl('Bucha de piso',(x,-3.178,-2.347),.048,.106,iron,Z,8)
cyl('Vedação de entrada',(x,-3.178,-2.396),.065,.008,rub,Z)

# Central de lubrificação junto à alimentação.
lib.usar('Lubrificação')
lx,ly=-4.59,-2.14
block('Base do grupo de óleo',lx,ly,1.49,.976,G,G+.138,con,.018)
block('Skid de óleo',lx,ly,1.37,.848,G+.138,G+.226,dark)
for t in (-1,1):
    for j in (-1,1):
        bolt((lx+t*.606,ly+j*.349,G+.226),Z,.029,True)
block('Reservatório de óleo',lx,ly,1.089,.716,G+.226,-1.984,sheet,.029)
block('Tampa do tanque',lx,ly,1.134,.746,-1.984,-1.948,head)
for i in range(6):
    for t in (-1,1):
        bolt((lx-.50+.2*i,ly+t*.321,-1.948),Z,.018)
box('Visor de nível',(lx-.33,ly-.369,-2.255),(.09,.022,.32),iron)
box('Coluna de óleo',(lx-.33,ly-.382,-2.28),(.039,.005,.217),yellow)
cyl('Filtro de retorno',(lx-.407,ly,-1.837),.083,.222,steel,Z)
cyl('Tampa do filtro',(lx-.407,ly,-1.716),.094,.02,head,Z)
block('Base da motobomba',lx+.06,ly,.606,.257,-1.948,-1.86,iron)
cyl('Motor auxiliar',(lx-.053,ly,-1.733),.136,.428,motor)
for a,y,z in circle(14,.139):
    box('Aleta',(lx-.053,ly+y,-1.733+z),(.352,.021,.012),motor,.002,Quaternion(X,a))
cyl('Bomba de óleo',(lx+.276,ly,-1.733),.129,.23,bearing)
cyl('Sucção do tanque',(lx+.34,ly,-1.872),.03,.152,iron,Z)
cyl('Manômetro',(lx+.27,ly,-1.491),.077,.067,iron,Y)
cyl('Face',(lx+.27,ly-.035,-1.491),.068,.005,white,Y)
rod('Ponteiro',(lx+.27,ly-.039,-1.491),(lx+.239,ly-.039,-1.448),.003,dark)
cyl('Tomada de pressão',(lx+.27,ly,-1.595),.015,.084,steel,Z)

def oil(n,pts,r=.016):
    for a,b in zip(pts,pts[1:]):
        rod(n,a,b,r,steel)
    for p in pts[1:-1]:
        cyl('União de óleo',p,r*1.56,r*2.94,iron,Z,8)

# Canaleta de piso baixa com tampas de bordas inclinadas e ramais verticais
# abraçados ao lado externo das bases. Não há postes no corredor.
trunk=-3.33
tz=G+.030
tap=lx+.276
def canal(a,b):
    start,end=Vector(a),Vector(b)
    delta=end-start
    length=delta.length
    section=[(-.101,0),(-.046,.061),(.046,.061),(.101,0),
             (.090,0),(.041,.052),(-.041,.052),(-.090,0)]
    v=[(x,y,z) for x in (-length/2,length/2) for y,z in section]
    mesh('Canaleta de óleo',v,strip(8,2,False)+[list(range(8)),list(range(8,16))],
         iron,(start+end)/2,.0016,Quaternion(Z,atan2(delta.y,delta.x)))
    for j in range(max(1,math.ceil(length/.95))):
        p=start.lerp(end,(j+.5)/math.ceil(length/.95))
        box('Berço da tubulação',p+Z*.008,(.056,.056,.016),rub,.002)
oil('Saída pressurizada',[(tap,ly-.125,-1.733),(tap,-2.704,-1.733),
                         (tap,-2.704,tz),(tap,trunk,tz),(3.5,trunk,tz)],.019)
canal((tap,-2.704,G),(tap,trunk+.064,G))
canal((tap,trunk,G),(3.5,trunk,G))
for x in (-3.73,3.5):
    tx=math.copysign(3.5,x)
    oil('Lubrificação de munhão',[(x,trunk,tz),(x,-1.266,tz),(x,-1.266,G+.35),
                                   (x,-1.128,G+.35),(x,-1.128,.49),
                                   (tx,-.94,.49),(tx,-.443,.49)])
    canal((x,trunk+.071,G),(x,-1.306,G))
    box('Abraçadeira na sapata',(x,-1.247,G+.15),(.058,.079,.055),iron)
    for z in [-1.972,-1.08]:
        box('Presilha de pedestal',(x,-1.075,z),(.064,.124,.065),iron)
    box('Presilha da caixa',(x,-.986,.016),(.055,.336,.06),iron)
    cyl('Conexão de óleo',(tx,-.511,.49),.032,.125,iron,Y,6)
for x in (1.31,2.32):
    tx=x+(.136 if x>GX else -.136)
    oil('Lubrificação do pinhão',[(tx,trunk,tz),(tx,trunk,BZ+.058),
                                  (tx,-2.347,BZ+.058),(tx,-2.347,-1.067),
                                  (tx,PY,-1.067),(x,PY,-1.067),(x,PY,PZ+.30)],.014)
    box('Presilha na base',(tx,-3.276,G+.21),(.063,.147,.048),iron)
    for y in [-3.02,-2.42]:
        block('Presilha sobre o skid',tx,y,.049,.064,-2.13,BZ+.077,iron)
    box('Abraçadeira do mancal',(tx,-2.282,-1.798),(.058,.162,.053),iron)
    cyl('União roscada',(x,PY,PZ+.318),.026,.045,iron,Z,6)

def check_platform():
    graph=bpy.context.evaluated_depsgraph_get()
    def group(k):
        for o in cols[k].objects:
            if o.type=='MESH':
                pts=[o.matrix_world@Vector(v) for v in o.bound_box]
                yield o,[(min(a),max(a)) for a in zip(*pts)]
    platform=list(group('Plataforma'))
    assert lib.folga('Plataforma','Guarda')>=.05
    assert lib.folga('Plataforma','Girante')>=.1

    # Prova conservadora para uma volta: rotação em X preserva a abscissa e
    # a distância ao eixo. Recorta a cabeça cônica nas duas cotas críticas.
    def radial_limit(lo,hi):
        result=0.
        for o,b in group('Girante'):
            if b[0][1]<lo or b[0][0]>hi: continue
            ev=o.evaluated_get(graph)
            coords=[ev.matrix_world@p.co for p in ev.data.vertices]
            for p in coords:
                if lo<=p.x<=hi: result=max(result,math.hypot(p.y,p.z))
            if b[0][0]<lo or b[0][1]>hi:
                for edge in ev.data.edges:
                    p,q=[coords[i] for i in edge.vertices]
                    for x in (lo,hi):
                        if min(p.x,q.x)<x<max(p.x,q.x):
                            v=p.lerp(q,(x-p.x)/(q.x-p.x))
                            result=max(result,math.hypot(v.y,v.z))
        return result
    sections=[(-6,-3.9),(-3.9,-3.14),(-3.14,-2.875),(-2.875,2.875),(2.875,3.14),(3.14,3.9),(3.9,6)]
    safe=10
    for lo,hi in sections:
        radius=radial_limit(lo,hi)
        for o,((a,b),(y0,y1),(z0,z1)) in platform:
            radial=math.hypot(max(y0,-y1,0),max(z0,-z1,0))
            safe=min(safe,math.hypot(max(lo-b,a-hi,0),max(radial-radius,0)))
    print('Plataforma x girante | limite inferior em 360 graus (mm)',round(safe*1000,3))
    assert safe>=.10

def verify():
    check_platform()
    bpy.context.view_layer.update()
    result=lib.verificar(piso=G)
    assert not result['sem_apoio'] and not result['abaixo']
    bounds=[]
    for o in objects:
        pts=[o.matrix_world@Vector(c) for c in o.bound_box]
        bounds.append(tuple((min(k),max(k)) for k in zip(*pts)))
    assert abs(sqrt(PY**2+PZ**2)-D)<1e-7
    def bvh(o,a):
        q=Quaternion(X,a)
        return BVHTree.FromPolygons([q@v.co+o.location for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    hits=[]
    clearance=1.
    # Perfis extrudados: distância segmento-segmento mínima obtida pelos
    # vértices de ambos os contornos projetados sobre a seção x=GX.
    def profile_points(o):
        n=len(o.data.vertices)//4
        return [Vector((0,v.co.y,v.co.z)) for v in o.data.vertices[n:2*n]]
    edges=profile_points(rings[1])
    pinpoints=profile_points(pin)
    for j in range(49):
        a=j*2*pi/(NC*48)
        pa=-a*NC/NP
        pb=bvh(pin,pa)
        rb=bvh(rings[1],a)
        if rb.overlap(pb): hits.append(j)
        for pts,ang,loc,other in [(edges,a,rings[1].location,pb),(pinpoints,pa,pin.location,rb)]:
            q=Quaternion(X,ang)
            for v in pts:
                p=q@v+loc
                if (p-pin.location).length>.30 or (p-rings[1].location).length>2.15: continue
                d=other.find_nearest(p,clearance)[-1]
                if d is not None: clearance=min(clearance,d)
    print('BVH coroa x pinhão | 49 poses | colisões',hits,'| centros',D,'m | mínima',round(clearance*1000,4),'mm')
    assert 0<clearance<.002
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
    # Distância entre as superfícies das interfaces girantes e fixas.
    def gap(col):
        best=.12
        pair=None
        for j in fixed:
            if objects[j].users_collection[0]!=cols[col]: continue
            for i,o in enumerate(objects):
                if not o.parent: continue
                if any(u>w+best or t>v+best for (u,v),(t,w) in zip(bounds[i],bounds[j])): continue
                for a,b in [(i,j),(j,i)]:
                    target=tree(b)
                    mat=objects[a].matrix_world.copy()
                    for vert in objects[a].data.vertices:
                        d=target.find_nearest(mat@vert.co,best)[-1]
                        if d is not None:
                            best=d
                            pair=(o.name,objects[j].name)
        print(col,'| mínimo amostrado vértice-superfície',round(1000*best,3),'mm',pair)
        assert pair and best>.015
    for c in ['Guarda','Descarga','Alimentação']: gap(c)
    obstacles=[]
    for j in range(1,10):
        x=-3.8-(j-.5)*.268
        z=deck-j*step
        for i,((a,b),(c,d),(e,f)) in enumerate(bounds):
            if b>x-.13 and a<x+.13 and c<3.495 and d>2.605 and f>z+.003 and e<z+2.10:
                obstacles.append(objects[i].name)
    print('Escada | obstáculos nos 2,10 m livres',obstacles)
    assert not errors and not obstacles
    print('Hierarquia OK | filhos',len(rot.children))
verify()

# O deslocamento final só é aplicado às raízes, preservando o pivô do tambor.
for o in scene.objects:
    if not o.parent: o.location.z-=G
lib.conexao('alimentacao',(-5.205,0,1.46-G),Z,.86,'sólidos')
lib.conexao('underflow',(-4.58,0,1.46-G),Z,.325)
lib.conexao('descarga_polpa',(4.742,0,-1.736-G),-Z,.396)
lib.conexao('rejeito',(5.66,0,-G),X,.832,'sólidos')
view=lib.close('a',(1.78,-1.84,-1.12-G),(.54,-1,.52),3.31,['Guarda'])
view['luz']=(3.68,-3.16,.24-G)
lib.close('b',(3.08,1.39,-.38-G),(.52,1,.72),5.7)
lib.vazio('CAM_escala',(4.02,-3.12,0),'Referências')
bpy.context.view_layer.update()
assert abs(rot.matrix_world.translation.z+G)<1e-5
lib.salvar(Path(__file__).resolve().parents[2]/'equipamentos'/'moinho.blend')
