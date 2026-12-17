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
    H('Diagonal',(-1.68,y,1.71),(1.68,y,.59),'I',.106,.14,.012,R.head)

    for x,h in [(-1.68,1.71),(1.68,.59)]:
        B('Chapa de nó',(x,1.774*s,h),(.31,.018,.295),R.head)
        for t in sides:
            for k in sides: bolt((x+t*.105,1.783*s,h+k*.089),s*Y,.02,True)
    H('Pórtico',(1.8*s,-1.53,.525),(1.8*s,1.53,.525),'H',.2,.2,.014)
    H('Cruzeta traseira',(-1.8+.05*s,1.53*s,.55),(-1.8+.05*s,-1.53*s,1.54),'L',.09,.09,.009)
vib = R.vazio('Caixa vibratória',(0,0,2.62),'Vibrante')
R.usar('Vibrante',vib)
for s in sides:
    y = s*1.35
    plate('Costado',[(a,y,z-m*a) for a,z in
          [(-2.5,1.94),(2.5,1.94),(2.5,3.17),(2.21,3.37),(-2.5,3.37)]],Y*s*.036,R.paint)
    run('Dobra superior',-2.49,2.2,1.442*s,3.34,.112,.048,R.head)
    for a,b in [(-2.49,-2.22),(-1.38,1.38),(2.22,2.49)]:
        run('Dobra inferior',a,b,1.442*s,1.97,.112,.048,R.head)
    for x in (-2.31,-1.31,-.57,.57,1.31,2.29):
        B('Tala de reforço',(x,1.401*s,2.65-m*x),(.132,.03,1.24),R.head)
        B('Alma',(x,1.451*s,2.65-m*x),(.022,.07,1.217),R.head)
        for j in range(6):
            for t in sides:
                bolt((x+.044*t,1.416*s,2.111+j*.21-m*x),Y*s,.015)
    for z in decks:
        for j in range(25):
            x = -2.4+.20*j
            if abs(abs(x)-1.80)>.35 and abs(x)>.32 and min(abs(x-r) for r in (-2.31,-1.31,-.57,.57,1.31,2.29))>.085:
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
    u=s*Y
    P=V((0,0,2.55))
    R.tube('Flange do excitador',P+1.42*u,.106,.338,.068,R.head,axis=u)
    for a,x,z in R.circle(12,.301): bolt(P+1.454*u+x*X+z*Z,u,.022,True)
    R.tube('Capô de contrapeso',P+1.569*u,.255,.27,.232,R.yellow,axis=u)
    R.tube('Tampa do excitador',P+1.692*u,.092,.27,.018,R.yellow,axis=u)
    if s>0: C('Fecho do excitador',P+1.71*u,.102,.02,R.head,Y)
    for a,x,z in R.circle(10,.239): bolt(P+1.701*u+x*X+z*Z,u,.014)
R.tube('Tubo de torque',P,.104,.17,2.70,R.head,axis=Y)
shaft=R.vazio('Excitador transversal',P,'Girante')
shaft.parent=vib
shaft.matrix_parent_inverse=vib.matrix_basis.inverted()
R.usar('Girante',shaft)
C('Árvore interna',P,.069,3.396,R.steel,Y)
for s in sides:
    C('Massa excêntrica',P+s*1.566*Y-.084*Z,.146,.129,R.iron,Y)
C('Acoplamento flexível',P-1.78*Y,.072,.182,R.iron,Y)
R.usar('Acionamento')
foot(0,-2.285,2.193,.683)
B('Mesa motriz',(0,-2.285,2.225),(.79,.872,.064),R.dark)
for s in sides:
    B('Sapata motriz',(.17*s,-2.285,2.311),(.142,.515,.108),R.motor)
    for t in sides: bolt((.21*s,-2.285+.17*t,2.365),Z,.02,True)
C('Motor estacionário',P-2.258*Y,.231,.68,R.motor,Y)
for a,x,z in R.circle(28,.238):
    B('Aleta de motor',P-2.258*Y+x*X+z*Z,(.028,.57,.013),R.motor,.002,Q(Y,-a))
C('Defletor',P-2.674*Y,.245,.153,R.head,Y)
C('Grade de admissão',P-2.757*Y,.201,.014,R.rub,Y)
for i in range(-7,8):
    h=sqrt(.20**2-(.025*i)**2)
    T('Tela do motor',(i*.025,-2.77,2.55-h),(i*.025,-2.77,2.55+h),.009,R.iron)
R.tube('Guarda de acoplamento',P-1.829*Y,.107,.139,.209,R.yellow,axis=Y)
B('Bornes',(.17,-2.26,2.747),(.19,.243,.162),R.motor)
R.usar('Vibrante',vib)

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
    for s in sides:
        run('Barra prensora',-2.49,2.49,s*1.294,z+.033,.077,.063,R.rub)
        for a,b in ([(-2.49,-.18),(.18,2.49)] if i==0 else [(-2.49,2.49)]):
            run('Revestimento do costado',a,b,s*1.338,z+.149,.024,.28,R.rub)
        for j in range(10):
            x=-2.25+.5*j
            bolt((x,s*1.297,z+.066-m*x),q@Z,.018)
        B('Régua de arremate',(2.48*s,0,z-.056-m*2.48*s),(.032,2.68,.105),R.head,.003,q)
    for k in range(11):
        x = -2.5+k*.5
        for j in range(7):
            C('Pino de travamento',(x,(j-3)*.44,z-m*x),.019,.014,R.bearing,q@Z,16)

# Furar ambos os costados para a árvore de sincronização.
R.usar('Fixo')
tool=C('Mandril',P,.104,3.4,R.iron,Y,80,0)
for obj in list(R.cols['Vibrante'].objects):
    if not obj.name.startswith('Costado'): continue
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Passagem da árvore','BOOLEAN')
    mod.object=tool
    obj.modifiers.move(len(obj.modifiers)-1,0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
R.objects.remove(tool)
bpy.data.objects.remove(tool,do_unlink=True)
R.usar('Vibrante',vib)
# Espelho e mesa de impacto na alimentação.
run('Mesa de impacto',-3.15,-2.5,0,2.95,2.7,.076,R.head)
for i in range(6):
    run('Placa de impacto',-3.14,-2.51,(i-2.5)*.45,3.018,.441,.06,R.rub)
    for x in (-3.045,-2.605): bolt((x,(i-2.5)*.45,3.049-m*x),q@Z,.017)
B('Fechamento de entrada',(-3.17,0,4.197),(.055,2.78,.66),R.paint)
B('Espelho traseiro',(-2.526,0,3.18),(.052,2.70,1.035),R.head)
for s in sides:
    plate('Saia de entrada',[(x,1.35*s,h) for x,h in
          [(-3.15,3.86),(-2.5,3.66),(-2.5,4.12),(-3.15,4.525)]],Y*s*.036,R.paint)
    H('Reforço da calha',(-3.15,1.377*s,4.525),(-2.5,1.377*s,4.12),'U',.1,.09,.009,R.head)
    for j in range(5):
        x = -3.08+j*.126
        bolt((x,1.386*s,3.054-m*x),s*Y,.021)

# Lábios escalonados e independentes para os dois cortes.
for name,z,end in [('middlings',2.29,2.87),('oversize',2.95,3.46)]:
    run('Bica '+name,2.50,end,0,z-.056,2.70,.064,R.head)
    run('Desgaste '+name,2.50,end,0,z-.012,2.70,.024,R.iron)
    for s in sides:
        run('Guia '+name,2.50,end,s*1.366,z+.112,.032,.368,R.paint)
        for j in range(4):
            x=2.55+j*(end-2.60)/3
            bolt((x,1.382*s,z+.075-m*x),s*Y,.017)
    R.conexao(name,(end,0,z-m*end+.15),X,2*sqrt(2.70*.30/pi),'sólidos')

# Funil fixo com flange de saída horizontal e boca paralela aos decks.
R.usar('Coletor fixo')
def ring(a,b,h,slope):
    return [V((x,y,h-slope*x)) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
def transition(name,top,bottom,mat,t):
    for i in range(4):
        j=(i+1)%4
        plate(name,[top[i],top[j],bottom[j],bottom[i]],(Y*-1,X,Y,-X)[i]*t,mat)
rim=ring(2.45,1.304,1.73,m)
transition('Coletor de finos',rim,ring(.475,.65,.739,0),R.sheet,.018)
transition('Bocal de finos',ring(.475,.65,.739,0),ring(.475,.65,.65,0),R.head,.037)
for s in sides:
    run('Longarina do funil',-2.49,2.49,s*1.352,1.69,.072,.08,R.head)
    for x in (-1.8,1.8):
        H('Console fixo',(x,1.64*s,1.18-m*x),(x,1.355*s,1.18-m*x),'H',.093,.105,.009)
        B('Apoio do funil',(x,1.353*s,1.434-m*x),(.101,.068,.445),R.head)
R.usar('Vedação')
transition('Saia de borracha',ring(2.45,1.35,1.955,m),rim,R.rub,.014)
for s in sides:
    run('Prensor da saia',-2.45,2.45,1.327*s,1.752,.024,.039,R.iron)

# Acessos em dois níveis nos dois costados, com patamar livre junto ao motor.
R.usar('Plataforma')
for y in (2.85,-3.38):
    for a,b,z in [(-2.55,-.57,2.72),(.55,2.27,2.)]:
        for x in (a+.27,b-.27):
            for k in sides: foot(x,y+k*.371,z-.31,.457)
            H('Travessa',(x,y-.48,z-.25),(x,y+.48,z-.25),'I',.12,.12,.01)
        for k in sides:
            H('Longarina',(a,y+k*.40,z-.114),(b,y+k*.40,z-.114),'U',.10,.152,.012)
            R.guarda_corpo((a,y+k*.45,z),(b,y+k*.45,z))
        R.grade(((a+b)/2,y,z),b-a,.96)
    R.guarda_corpo((-2.55,y-.45,2.72),(-2.55,y+.45,2.72))
    R.escada((.55,y,2.),(-.57,y,2.72),.9,4)
    R.escada((5.15,y,.138),(2.27,y,2.),.9,11)
    B('Sapata da escada',(5.12,y,.057),(.43,1.18,.114),R.con)
    for k in sides:
        B('Chapa de pé',(5.1,y+k*.45,.126),(.219,.173,.024),R.dark)
        for t in sides: bolt((5.1+t*.076,y+k*.45,.138),Z,.016,True)
R.conexao('entrada',(-2.825,0,4.525),Z,2*sqrt(.65*2.7/pi),'sólidos')
R.conexao('undersize',(0,0,.65),-Z,2*sqrt(.95*1.30/pi),'sólidos')
R.close('a',(-.96,-1.54,2.63),(.21,-1,.47),3.86,ocultar=["Plataforma"])
R.close('b',(1.79,-.49,2.21),(1,-.34,.76),3.15)
R.vazio('CAM_escala',(3.19,-1.87,0),'Referências')

# A dobra e os consoles pertencem ao mesmo conjunto vibrante.
for name,prefix in [('Bordos',('Dobra inferior',)),('Consoles',('Espelho','Nervura do console','Suporte suspenso'))]:
    group=R.colecao(name)
    for o in R.cols['Vibrante'].objects:
        if o.name.startswith(prefix): group.objects.link(o)
assert R.folga('Bordos','Consoles')>.005
for name in ('Bordos','Consoles'):
    bpy.data.collections.remove(R.cols.pop(name))
assert R.folga('Acionamento','Vibrante')>.009
test = R.verificar([('Vibrante','Acionamento'),('Girante','Acionamento'),('Coletor fixo','Vibrante'),
                   ('Acionamento','Plataforma'),('Coletor fixo','Plataforma'),('Vibrante','Plataforma'),('Girante','Base'),
                   ('Girante','Plataforma'),('Girante','Vibrante')])
assert not any(test.values()), test
bounds = [o.matrix_world @ V(c) for o in R.objects if o.type == 'MESH' for c in o.bound_box]
print('Limites XYZ', [(round(min(p[k] for p in bounds),4),round(max(p[k] for p in bounds),4)) for k in range(3)])
R.salvar(here.parents[2] / 'equipamentos' / (here.stem+'.blend'))

