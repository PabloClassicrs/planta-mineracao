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


def vibrator(x, y, z, s, pivot):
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
    rotor = R.vazio('Rotor vibrador '+str(s),p,'Girante')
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
        H('Mão francesa',(2.02*t,2.15*s,1.6),(.46*t,2.15*s,4),'H',.14,.15,.012,R.dark)
        H('Mão francesa',(2.15*s,2.02*t,2.24),(2.15*s,.74*t,4),'H',.14,.15,.012,R.dark)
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
        B('Cinta perimetral',face(0,z,.115),(.16,2*a+.23,.045),R.head,.005,q)
    B('Aro superior',q@V((2.58,0,5.22)),(.17,5.16,.04),R.dark,.005,q)
    for i in range(-7,8):
        bolt(q@V((2.622,.33*i,5.24)),Z,.026,True)

R.usar('Grelha')
for x in (-1.3,0,1.3):
    H('Porta-trilhos',(x,-2.51,5.13),(x,2.51,5.13),'I',.14,.22,.015,R.dark)
for i in range(-10,11):
    y = i*.233
    H('Trilho grizzly',(-2.56,y,5.307),(2.56,y,5.307),'I',.105,.134,.018,R.iron)
    B('Cabeça de trilho',(0,y,5.387),(5.12,.08,.026),R.steel,.008)
    for s in sides:
        bolt((s*2.524,y,5.4),Z,.019)
R.usar('Fixo')
for s in sides:
    B('Saia da boca',(0,.749*s,1.64),(1.46,.038,.32),R.head)
    B('Aba da boca',(s*.749,0,1.64),(.038,1.536,.32),R.head)
    for x in (-.96,2.15):
        y = 1.103*s
        foot(x,y,.69,.53)
        B('Berço de mola',(x,y,.72),(.39,.4,.06),R.dark)
        spring((x,y,.75),.44,.122,.026)

tray = R.vazio('Alimentador vibratório',(.95,0,1.15),'Vibrante')
R.usar('Vibrante',tray)
B('Fundo do cocho',(.94,0,1.075),(4.32,1.78,.09),R.paint)
B('Blindagem do cocho',(.94,0,1.14),(4.32,1.76,.04),R.iron)
B('Espelho traseiro',(-1.195,0,1.415),(.05,1.76,.51),R.paint)
for s in sides:
    plate('Lateral do alimentador',[(x,.89*s,z) for x,z in
          [(-1.22,1.03),(3.1,1.03),(3.1,1.36),(2.5,1.67),(-1.22,1.67)]],s*Y*.046,R.paint)
    B('Borda',(.64,.945*s,1.69),(3.72,.115,.04),R.head)
    B('Longarina do cocho',(.94,.94*s,1.015),(4.32,.108,.045),R.head)
    for i in range(15):
        bolt((-1.12+i*.29,.936*s,1.11),Y*s,.02,True)
    for x in (-.96,2.15):
        B('Mesa superior',(x,1.125*s,1.22),(.42,.378,.06),R.head)
        for dx in (-.165,.165):
            plate('Orelha de apoio',[(x+dx,s*y,z) for y,z in [(.936,1.25),(1.299,1.25),(.936,1.609)]],X*.025,R.head)
    vibrator(.57,.936*s,1.35,s,tray)

R.conexao('entrada',(0,0,5.4),Z,10/sqrt(pi),'sólidos')
R.conexao('saida',(3.1,0,1.26),X,2*sqrt(1.78*.20/pi),'sólidos')
R.close('a',(.86,-1.05,1.29),(.48,-1,.32),3.62)
R.close('b',(1.52,-1.52,4.44),(.75,-1,1.25),3.85)
R.vazio('CAM_escala',(3.33,-2.24,0),'Referências')

test = R.verificar([('Vibrante','Funil'),('Vibrante','Base'),
                   ('Girante','Fixo'),('Girante','Vibrante')])
assert not any(test.values()), test
bounds = [o.matrix_world @ V(c) for o in R.objects if o.type == 'MESH' for c in o.bound_box]
print('Limites XYZ', [(round(min(p[k] for p in bounds),4),round(max(p[k] for p in bounds),4)) for k in range(3)])
R.salvar(here.parents[2] / 'equipamentos' / (here.stem+'.blend'))

