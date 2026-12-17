"""Britagem primária • dimensões em metros • fluxo em +X."""
from pathlib import Path
import sys
from math import pi, sin, cos, atan2, hypot, radians, sqrt
import bpy
from mathutils import Vector as V, Quaternion as Q

sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R

R.reset()
bpy.context.preferences.filepaths.save_version = 0
B, C, T, H, bolt = R.caixa, R.cilindro, R.tubo, R.perfil, R.bolt
X, Y, Z = R.X, R.Y, R.Z
sides = (-1, 1)


def plate(name, points, offset, mat, bevel=.004):
    """Chapa poligonal extrudada pelo vetor offset."""
    n = len(points)
    faces = [list(range(n)), list(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, j, j+n, i+n))
    return R.mesh(name, points+[V(p)+V(offset) for p in points], faces, mat, b=bevel)


def spring(p, height, radius=.11, wire=.022, turns=6):
    # Seção circular varrida pela hélice, com assentos nas extremidades.
    p = V(p)
    for dz in (0, height-.03):
        C('Assento da mola', p+Z*(dz+.015), radius+wire+.025, .03, R.head)
    for dz in (.0675,height-.0675):
        C('Guia da mola',p+dz*Z,radius-wire-.015,.075,R.head)
    v, f = [], []
    count = turns*32
    for i in range(count+1):
        a = 2*pi*turns*i/count
        z = .03+wire+(height-.06-2*wire)*i/count
        for j in range(12):
            b = 2*pi*j/12
            r = radius+wire*cos(b)
            v.append((r*cos(a), r*sin(a), z+wire*sin(b)))
            if i:
                k, l = (i-1)*12+j, (i-1)*12+(j+1)%12
                f.append((k,l,l+12,k+12))
    f.extend([list(range(12)), list(range(count*12,count*12+12))])
    R.mesh('Mola helicoidal', v, f, R.iron, pos=p, b=0)


def foot(x, y, top, width=.62):
    B('Bloco de concreto', (x,y,.145), (width,width,.29), R.con, .022)
    B('Graute', (x,y,.305), (width-.09,width-.09,.03), R.sheet)
    B('Placa de base', (x,y,.345), (width-.13,width-.13,.05), R.dark)
    H('Pilar', (x,y,.37), (x,y,top), 'H', .24,.24,.016,R.dark)
    for i in sides:
        for j in sides:
            bolt((x+i*(width/2-.12), y+j*(width/2-.12), .37), Z,.032,True)


def vibrator(x, y, z, s, pivot, k):
    """Unidade de massa excêntrica transversal com tampa removível."""
    p = V((x,y,z))
    u = s*Y
    B('Flange do excitador',p+.04*u,(.58,.08,.56),R.head,.02)
    for i in sides:
        for j in sides:
            bolt(p+.08*u+X*(i*.233)+Z*(j*.226),u,.026,True)
    T('Motor de vibração',p+.08*u,p+.39*u,.38,R.motor,.138,64)
    for i in range(24):
        a = 2*pi*i/24
        B('Aleta',p+.235*u+Q(Y,a)@(Z*.199),(.012,.24,.02),R.motor,.002,Q(Y,a))
    T('Flange',p+.39*u,p+.424*u,.468,R.bearing,.18,64)
    T('Proteção do excêntrico',p+.424*u,p+.578*u,.386,R.yellow,.018,64)
    C('Tampa',p+.586*u,.193,.016,R.yellow,u)
    R.tube('Nervura da tampa',p+.598*u,.122,.141,.008,R.yellow,.0015,64,u)
    C('Inspeção',p+.599*u,.05,.01,R.yellow,u)
    bolt(p+.604*u,u,.023)
    for i in range(6):
        a = 2*pi*i/6
        bolt(p+.594*u+.165*(X*cos(a)+Z*sin(a)),u,.012)
    B('Caixa de bornes',p+.228*u+.239*Z,(.198,.167,.087),R.motor,.011)
    B('Tampa de bornes',p+.228*u+.29*Z,(.213,.179,.015),R.head)
    for i in sides:
        for j in sides:
            bolt(p+(.228+i*.061)*u+.2975*Z+.078*j*X,Z,.01)
    for i in range(10):
        a = 2*pi*i/10
        bolt(p+.424*u+.214*(X*cos(a)+Z*sin(a)),u,.013)
    rotor = R.vazio('Rotor vibrador '+str((s,k)),p,'Girante')
    rotor['sentido']=k
    rotor.parent = pivot
    rotor.matrix_parent_inverse = pivot.matrix_basis.inverted()
    R.usar('Girante',rotor)
    C('Eixo',p+.29*u,.045,.4,R.steel,u)
    C('Massa excêntrica',p+.5*u-.062*Z,.104,.085,R.iron,u)
    R.usar('Vibrante',pivot)


R.usar('Base')
for s in sides:
    for t in sides:
        x,y = 2.15*s,2.15*t
        foot(x,y,3.94,.74)
        B('Capitel',(x,y,3.97),(.41,.41,.06),R.dark)
        for i in sides:
            for j in sides:
                bolt((x+.152*i,y+.152*j,4),Z,.023)
    H('Travessa',(2.215*s,-2.085,4.15),(2.215*s,2.085,4.15),'H',.26,.30,.018,R.head)
    H('Longarina',(-2.345,2.215*s,4.15),(2.345,2.215*s,4.15),'H',.26,.30,.018,R.head)
    for t in sides:
        # Duas diagonais em V deixam o corredor de descarga livre.
        H('Mão francesa',(2.15*t,2.15*s,1.6),(.46*t,2.15*s,4),'H',.14,.15,.012,R.dark)
        H('Mão francesa',(2.15*s,2.02*t,2.24),(2.15*s,.74*t,4),'H',.14,.15,.012,R.dark)
        B('Chapa de nó',(2.055*t,2.293*s,1.67),(.36,.016,.36),R.head)
        for k in sides: bolt((2.15*t,2.301*s,1.67+.09*k),s*Y,.02)
        for h in (1.6,2.24):
            B('Colar de ligação',(2.15*t,2.15*s,h),(.27,.27,.24),R.head)
    H('Trava inferior',(-2.03,2.15*s,.76),(2.03,2.15*s,.76),'U',.14,.23,.014,R.dark)

R.usar('Funil')
# Coordenadas por face: tangente, normal horizontal e cota.
slope = 1.77/3.4
for side in range(4):
    q = Q(Z,side*pi/2)
    def face(t,z,gap=0):
        return q @ V((.73+slope*(z-1.8)+gap,t,z))
    def panel(name,lo,hi,l,r,gap,th,mat):
        points = []
        for z,k in [(lo,l),(lo,r),(hi,r),(hi,l)]:
            points.append(face(k*(.73+slope*(z-1.8)),z,gap))
        plate(name,points,q@(X*th),mat)
    panel('Parede soldada',1.8,5.2,-1,1,0,.036,R.paint)
    for row in range(4):
        lo = 1.8+row*.85
        for col in range(4):
            l = -.99+col*.495
            panel('Blindagem de desgaste',lo+.006,lo+.844,l,l+.487,-.046,.046,R.iron if (row+col)%2 else R.sheet)
            for z in (lo+.14,lo+.71):
                for k in (l+.092,l+.395):
                    p = face(k*(.73+slope*(z-1.8)),z,-.046)
                    C('Cabeça escareada',p,.029,.012,R.steel,q@(-X+slope*Z),24)
                    bolt(face(k*(.73+slope*(z-1.8)),z,.036),q@(X-slope*Z),.022,True)
    for k in (-.96,-.5,0,.5,.96):
        plate('Nervura radial',[face(k*(.73+slope*(z-1.8)),z,d)
              for z,d in [(1.84,.036),(1.84,.11),(3.95,.198),(4.30,.044),(4.34,.135),(5.15,.14),(5.15,.036)]],
              q@(Y*.026),R.head)
    for z in (1.82,2.65,3.5,4.32,5.17):
        a = .73+slope*(z-1.8)
        B('Cinta perimetral',face(0,z,.092 if z==1.82 else .115),(.128 if z==1.82 else .16,2*a+.23,.045),R.head,.005,q)
    B('Aro superior',q@V((2.58,0,5.22)),(.17,5.33 if side%2==0 else 4.99,.04),R.dark,.005,q)
    if side:
        # Três abas inclinadas. A borda +X permanece livre para a carga.
        plate('Guarda-pedras',[q@V((r,t*r,z)) for r,t,z in
              [(2.61,-1,5.24),(2.61,1,5.24),(2.80,1,6.19),(2.80,-1,6.19)]],q@(.022*X),R.paint)
        B('Arremate da aba',q@V((2.811,0,6.19)),(.08,5.62,.065),R.head,.007,q)
        for i in range(-2,3):
            R.beam('Nervura da aba',q@V((2.65,i*1.21,5.24)),q@V((2.846,i*1.21,6.18)),.062,.065,R.head)
R.usar('Grelha')
for x in (-1.3,0,1.3):
    H('Porta-trilhos',(x,-2.51,5.13),(x,2.51,5.13),'I',.14,.22,.015,R.dark)
for i in range(8):
    y = (i-3.5)*.66
    plate('Barra trapezoidal',[(-2.56,y+dy,z) for dy,z in
          [(-.04,5.24),(.04,5.24),(.07,5.50),(-.07,5.50)]],5.12*X,R.iron,.009)
    B('Capa de desgaste',(0,y,5.51),(5.12,.14,.02),R.steel)
    for s in sides:
        for t in sides:
            B('Grampo de trilho',(s*2.525,y+t*.072,5.274),(.12,.058,.068),R.head)
            bolt((s*2.525,y+t*.101,5.274),Y*t,.019,True)

R.usar('Fixo')
pitch = radians(6)
drop = sin(pitch)/cos(pitch)
for s in sides:
    plate('Saia flexível',[(x,s*.745,z) for x,z in
          [(-.76,1.325),(.76,1.183),(.76,1.54),(-.76,1.54)]],s*.026*Y,R.rub)
    B('Barra prensora',(0,s*.785,1.51),(1.51,.028,.064),R.iron)
    for i in range(7): bolt((-.69+i*.23,s*.799,1.51),s*Y,.016)
    H('Guia da comporta',(.814,s*.717,1.259),(.814,s*.717,1.807),'U',.076,.089,.009,R.iron)
B('Saia traseira',(-.751,0,1.436),(.026,1.491,.225),R.rub)
B('Prensor traseiro',(-.78,0,1.51),(.035,1.51,.069),R.iron)
for i in range(7): bolt((-.7975,-.69+i*.23,1.51),-X,.016)
B('Comporta de garganta',(.812,0,1.536),(.036,1.42,.422),R.gearbox)
B('Faca de desgaste',(.841,0,1.342),(.026,1.34,.074),R.iron)
for s in sides:
    for j in range(4): bolt((.859,.717*s,1.32+j*.122),X,.019,True)

for s in sides:
    B('Saia da boca',(0,.749*s,1.64),(1.46,.038,.32),R.head)
    B('Aba da boca',(s*.749,0,1.64),(.038,1.536,.32),R.head)
    for x in (-.96,2.15):
        y = 1.18*s
        dz = -x*drop
        foot(x,y,.69+dz,.53)
        B('Berço de mola',(x,y,.72+dz),(.39,.4,.06),R.dark)
        spring((x,y,.75+dz),.44,.122,.026)

tray = R.vazio('Alimentador vibratório',(.95,0,1.15),'Vibrante')
R.usar('Vibrante',tray)
B('Fundo do cocho',(.94,0,1.075),(4.32,1.78,.09),R.paint)
B('Blindagem do cocho',(.94,0,1.14),(4.32,1.76,.04),R.iron)
B('Espelho traseiro',(-1.195,0,1.415),(.05,1.76,.51),R.paint)
for s in sides:
    plate('Lateral do alimentador',[(x,.89*s,z) for x,z in
          [(-1.22,1.03),(3.1,1.03),(3.1,1.36),(2.5,1.67),(-1.22,1.67)]],s*Y*.046,R.paint)
    B('Borda',(.64,.963*s,1.69),(3.72,.078,.04),R.head)
    B('Longarina do cocho',(.94,.94*s,1.015),(4.32,.108,.045),R.head)
    for i in range(15):
        bolt((-1.12+i*.29,.936*s,1.11),Y*s,.02,True)
    # Consoles horizontais, independentemente do ângulo do cocho.
    for x in (-.96,2.15):
        dz = -x*drop
        R.usar('Consoles',tray)
        B('Mesa superior',(x,1.169*s,1.22+dz),(.42,.466,.06),R.head)
        for dx in (-.165,.165):
            plate('Orelha de apoio',[(x+dx,s*y,z+dz) for y,z in [(.936,1.25),(1.378,1.25),(.936,1.609)]],X*.025,R.head)
    R.usar('Vibrante',tray)
    # Dois eixos por lado, linha de centros inclinada 40° no referencial do piso.
    for k in sides:
        x=.53+k*.39*cos(radians(34))
        z=1.29-k*.39*sin(radians(34))
        vibrator(x,.936*s,z,s,tray,k)
B('Travessa de excitação',(.53,0,.956),(.96,1.91,.149),R.head)
# Rotação rígida do conjunto, mantendo as mesas horizontais.
tilt=Q(Y,pitch)
origin=V((0,0,1.16))
for o in list(tray.children):
    if o.users_collection[0].name=='Consoles': continue
    o.location=origin+tilt@(o.location-origin)
    rotation=o.matrix_basis.to_quaternion()
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=tilt@rotation


R.conexao('entrada',(0,0,5.52),Z,10/sqrt(pi),'sólidos')
R.conexao('saida',(3.1*cos(pitch),0,1.26-3.1*sin(pitch)),tilt@X,2*sqrt(1.78*.20/pi),'sólidos')
R.close('a',(.86,-1.05,1.29),(.48,-1,.32),3.62)
R.close('b',(1.52,-1.52,4.44),(.75,-1,1.25),3.85)
R.vazio('CAM_escala',(3.33,-2.24,0),'Referências')

test = R.verificar([('Vibrante','Funil'),('Vibrante','Base'),
                   ('Vibrante','Fixo'),('Girante','Base'),('Girante','Fixo'),('Girante','Vibrante')])
assert not any(test.values()), test
bounds = [o.matrix_world @ V(c) for o in R.objects if o.type == 'MESH' for c in o.bound_box]
print('Limites XYZ', [(round(min(p[k] for p in bounds),4),round(max(p[k] for p in bounds),4)) for k in range(3)])
R.salvar(here.parents[2] / 'equipamentos' / (here.stem+'.blend'))

