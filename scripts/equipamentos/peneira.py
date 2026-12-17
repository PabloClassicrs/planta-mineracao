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


# As cotas dos decks são medidas em x=0, inclinação de 30%.
m = .30
q = Q(Y,atan2(m,1))
scale = hypot(1,m)
decks = (2.29,2.95)


def run(name, a, b, y, z, width, depth, mat, bevel=.004):
    x = (a+b)/2
    B(name,(x,y,z-m*x),((b-a)*scale,width,depth),mat,bevel,q)


def screen(name, x,y,z,n,material):
    """Painel modular vazado, nervuras com seção retangular."""
    w,d = .5*scale-.006,.444
    v,f = [],[]
    def rib(x,y,l,b):
        k = len(v)
        v.extend([(x+i*l/2,y+j*b/2,h) for h in (-.045,0)
                  for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for face in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            f.append(tuple(k+i for i in face))
    for j in range(n+1):
        rib(0,(d-.019)*(j/n-.5),w,.019 if j in (0,n) else .011)
    for j in range(n+2):
        rib((w-.019)*(j/(n+1)-.5),0,.019 if j in (0,n+1) else .011,d)
    R.mesh(name,v,f,material,pos=(x,y,z-m*x),b=.0017,q=q,key=('tela',n))


R.usar('Base')
for s in sides:
    y = s*1.65
    for x in (-1.8,1.8):
        h = 1.38-m*x
        foot(x,y,h-.065,.61)
        B('Mesa fixa',(x,y,h-.0325),(.82,.48,.065),R.dark)
        for dx in (-.211,.211):
            spring((x+dx,y,h),.48,.129,.026,7)
        for i in sides:
            for j in sides:
                bolt((x+i*.357,y+j*.18,h),Z,.023,True)
    H('Travessa de base',(-1.68,y,.525),(1.68,y,.525),'U',.14,.2,.013,R.dark)
    H('Diagonal',(-1.68,y,1.71),(.6,y,.625),'I',.106,.14,.012,R.head)

vib = R.vazio('Caixa vibratória',(0,0,2.62),'Vibrante')
R.usar('Vibrante',vib)
for s in sides:
    y = s*1.35
    plate('Costado',[(a,y,z-m*a) for a,z in
          [(-2.5,1.94),(2.5,1.94),(2.5,3.17),(2.21,3.37),(-2.5,3.37)]],Y*s*.036,R.paint)
    for z,end in ((1.97,2.49),(3.34,2.2)):
        run('Dobra de bordo',-2.49,end,1.442*s,z,.112,.048,R.head)
    for x in (-2.31,-1.31,-.57,.57,1.31,2.14):
        B('Tala de reforço',(x,1.401*s,2.65-m*x),(.132,.03,1.24),R.head)
        B('Alma',(x,1.451*s,2.65-m*x),(.022,.07,1.217),R.head)
        for j in range(6):
            for t in sides:
                bolt((x+.044*t,1.416*s,2.111+j*.21-m*x),Y*s,.015)
    for z in decks:
        for j in range(25):
            x = -2.4+.20*j
            if min(abs(x-r) for r in (-2.31,-1.31,-.57,.57,1.31,2.14))>.085:
                bolt((x,1.386*s,z-.113-m*x),Y*s,.023,True)
    for x in (-1.8,1.8):
        h = 1.86-m*x
        B('Suporte suspenso',(x,1.623*s,h+.031),(.81,.474,.062),R.head)
        B('Espelho',(x,1.422*s,h+.38),(.645,.072,.637),R.head)
        for dx in (-.261,.261):
            plate('Nervura do console',[(x+dx,s*y,h+z) for y,z in
                  [(1.458,.062),(1.849,.062),(1.849,.132),(1.458,.672)]],.023*X,R.head)
        for dx in (-.181,0,.181):
            for dz in (.28,.61):
                bolt((x+dx,1.458*s,h+dz),s*Y,.024,True)
    vibrator(0,1.386*s,2.62,s,vib)

for i,z in enumerate(decks):
    for j in range(10):
        x = -2.25+j*.5
        C('Viga tubular',(x,0,z-.165-m*x),.075,2.70,R.dark,Y)
        for s in sides:
            C('Flange da viga',(x,1.333*s,z-.165-m*x),.129,.034,R.head,Y)
        for k in range(6):
            screen('Módulo PU',x,(k-2.5)*.45,z,6 if i else 10,R.pu if i else R.rub)
    for j in range(7):
        run('Trilho de encaixe',-2.49,2.49,(j-3)*.44,z-.071,.055,.044,R.iron)
    for k in range(1,10):
        x = -2.5+k*.5
        for j in range(7):
            C('Pino de travamento',(x,(j-3)*.44,z-m*x),.019,.014,R.bearing,q@Z,16)

# Espelho e mesa de impacto na alimentação.
run('Mesa de impacto',-3.15,-2.5,0,2.95,2.7,.076,R.head)
B('Fechamento de entrada',(-3.17,0,4.197),(.055,2.78,.66),R.paint)
B('Espelho traseiro',(-2.526,0,3.18),(.052,2.70,1.035),R.head)
for s in sides:
    plate('Saia de entrada',[(x,1.35*s,h) for x,h in
          [(-3.15,3.86),(-2.5,3.66),(-2.5,4.12),(-3.15,4.525)]],Y*s*.036,R.paint)
    H('Reforço da calha',(-3.15,1.377*s,4.525),(-2.5,1.377*s,4.12),'U',.1,.09,.009,R.head)
    for j in range(5):
        x = -3.08+j*.126
        bolt((x,1.386*s,3.054-m*x),s*Y,.021)

# Os dois retidos convergem na bica comum acima do coletor de finos.
run('Bica de retidos',2.5,3.18,0,2.26,2.7,.063,R.head)
for s in sides:
    plate('Guia lateral',[(x,s*1.35,h-m*x) for x,h in
          [(2.5,2.23),(3.18,2.23),(3.18,2.59),(2.5,3.17)]],s*.036*Y,R.paint)
    for j in range(5):
        x = 2.56+j*.134
        bolt((x,1.386*s,2.33-m*x),s*Y,.018)
run('Coletor de passante',-2.5,2.65,0,1.613,2.70,.065,R.sheet)
for s in sides:
    plate('Avental de finos',[(x,1.31*s,z-m*x) for x,z in
          [(-2.49,1.646),(2.65,1.646),(2.65,1.872),(2.49,1.977),(-2.49,1.977)]],
          .04*s*Y,R.head)
    run('Cantoneira',-2.5,2.65,1.289*s,1.56,.116,.05,R.dark)
B('Fecho inferior',(-2.48,0,2.54),(.04,2.62,.32),R.sheet)

R.usar('Plataforma')
for x in (-1.8,1.8):
    for y in (2.23,2.97):
        foot(x,y,1.69,.48)
    H('Travessa',(x,2.12,1.75),(x,3.08,1.75),'I',.12,.12,.01,R.dark)
for y in (2.2,3):
    H('Longarina',(-2.27,y,1.886),(2.27,y,1.886),'U',.1,.152,.012,R.head)
R.grade((0,2.6,2),4.54,.96)
R.guarda_corpo((-2.24,3.05,2),(2.24,3.05,2))
R.guarda_corpo((-2.24,2.15,2),(-2.24,3.0,2))
R.guarda_corpo((-2.19,2.15,2),(2.24,2.15,2))
R.escada((3.86,2.60,0),(2.27,2.60,2),.90,10)

R.conexao('entrada',(-2.825,0,4.525),Z,2*sqrt(.65*2.7/pi),'sólidos')
R.conexao('oversize',(3.18,0,1.519),X,2*sqrt(2.7*.30/pi),'sólidos')
R.conexao('undersize',(2.65,0,.939),X,2*sqrt(2.62*.18/pi),'sólidos')
R.close('a',(-.96,-1.54,2.63),(.49,-1,.31),3.86)
R.close('b',(1.79,-.49,2.21),(1,-.34,.76),3.15)
R.vazio('CAM_escala',(3.19,-1.87,0),'Referências')

test = R.verificar([('Vibrante','Plataforma'),('Girante','Base'),
                   ('Girante','Plataforma'),('Girante','Vibrante')])
assert not any(test.values()), test
bounds = [o.matrix_world @ V(c) for o in R.objects if o.type == 'MESH' for c in o.bound_box]
print('Limites XYZ', [(round(min(p[k] for p in bounds),4),round(max(p[k] for p in bounds),4)) for k in range(3)])
R.salvar(here.parents[2] / 'equipamentos' / (here.stem+'.blend'))

