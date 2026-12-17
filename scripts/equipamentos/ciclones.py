"""Bateria radial de seis hidrociclones e torre de classificação."""
from pathlib import Path
from math import sin, cos, pi
from mathutils import Vector as V, Quaternion as Q
import sys
sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R

X,Y,Z = R.X,R.Y,R.Z
box, cyl, pipe = R.caixa, R.cilindro, R.tubo
fl, bolt = R.flange, R.parafuso


def bend(name, start, u, v, radius, d, mat, a=0, b=pi/2, steps=24):
    """Cotovelo circular a partir da tangente inicial u, curvando para v."""
    sides = 24
    verts, faces = [], []
    for i in range(steps+1):
        t = a+(b-a)*i/steps
        r = sin(t)*u-cos(t)*v
        center = start+radius*(v+r)
        for j in range(sides):
            s = 2*pi*j/sides
            verts.append(center+d*.5*(cos(s)*r+sin(s)*u.cross(v)))
            if i:
                k = i*sides+j
                l = i*sides+(j+1)%sides
                faces.append((k,l,l-sides,k-sides))
    o = R.mesh(name, verts, faces, mat, b=0)
    for p in o.data.polygons:
        p.use_smooth = True


def gate(name, p, u, up, d):
    """Guilhotina wafer, haste ascendente e volante independente."""
    side = up.cross(u)
    q = u.to_track_quat('X','Z') if up==Z else Q(Y,pi/2)
    fl('Corpo faca',p,u,d,1.94*d,.54*d,R.gearbox)
    for t in (-1,1):
        fl('Contraflange',p+t*.37*d*u,u,d,1.91*d,.20*d,R.head)
    R.anel_parafusos(p-.47*d*u,u,.78*d,8,d*.113,.94*d,.5)
    box('Castelo',p+.92*d*up,(.51*d,1.38*d,1.48*d),R.gearbox,.008,q)
    box('Sobreposta',p+1.65*d*up,(.74*d,1.55*d,.19*d),R.bearing,.004,q)
    box('Lâmina',p+2.08*d*up,(.09*d,1.05*d,.68*d),R.steel,.002,q)
    for t in (-1,1):
        box('Guia',p+d*(2.68*up+.63*t*side),(.37*d,.10*d,1.88*d),R.head,.002,q)
    box('Travessa',p+3.62*d*up,(.44*d,1.44*d,.16*d),R.head,.003,q)
    cyl('Haste',p+3.38*d*up,.084*d,1.92*d,R.steel,up)
    cyl('Bucha',p+3.8*d*up,.19*d,.27*d,R.iron,up)
    h = p+4.04*d*up
    R.usar('Girante',R.vazio(name,h,'Girante',.07))
    cyl('Cubo',h,.19*d,.24*d,R.yellow,up)
    bend('Aro',h+d*side,u,-side,d,.14*d,R.yellow,b=2*pi,steps=48)
    for j in range(3):
        pipe('Raio',h,h+d*(Q(up,j*2*pi/3)@side),.09*d,R.yellow)
    R.usar('Fixo')


def finish(piso=0):
    check = R.verificar(piso=piso)
    print(check)
    assert not any(check.values())
    import bpy
    pts = [o.matrix_world@V(v) for o in bpy.context.scene.objects
           if o.type=='MESH' for v in o.bound_box]
    print('Limites',[(min(c),max(c)) for c in zip(*pts)])
    R.salvar(here.parents[2]/'equipamentos'/here.with_suffix('.blend').name)


R.reset()
deck = 7.08
angles = [pi*(2*i+1)/6 for i in range(6)]
def unit(t):
    return V((cos(t),sin(t),0))


def joint(p,u,d,od,n=8):
    for t in (-1,1):
        fl('Aba',p+t*.013*u,u,d,od,.022,R.head)
    fl('Junta',p,u,d,od-.018,.004,R.rub)
    R.anel_parafusos(p-.024*u,u,(d+od)/4,n,.016,.048,.5)


# Pórticos, bases grauteadas e contraventamentos em dois planos.
R.usar('Base')
for s in (-1,1):
    for k in (-1,1):
        p = V((s*1.80,k*1.80,0))
        box('Bloco',p+.14*Z,(.68,.68,.28),R.con,.022)
        box('Graute',p+.30*Z,(.49,.49,.04),R.sheet)
        box('Placa',p+.34*Z,(.46,.46,.04),R.dark)
        for i in (-1,1):
            for j in (-1,1):
                bolt(p+.36*Z+i*.17*X+j*.17*Y,-Z,.033,.22)
        R.perfil('Pilar H',p+.36*Z,p+6.80*Z,'H',.21,.24,.016,R.dark)
        box('Capitel',p+6.82*Z,(.33,.31,.04),R.head)
        for u in (X*s,Y*k):
            R.perfil('Mão francesa',p+5.81*Z,p-u*.97+6.86*Z,'H',.11,.13,.01,R.dark)
    for u,v in ((X,Y*s),(Y,X*s)):
        for z,w in ((3.34,1.72),(6.94,2.18)):
            R.perfil('Longarina',1.8*v-w*u+z*Z,1.8*v+w*u+z*Z,'H',.16,.20,.013,R.dark)
        for i in (-1,1):
            # Duas diagonais defasadas para não cruzarem no mesmo plano.
            a = (1.80+.105*i)*v
            R.perfil('Diagonal',a-i*1.73*u+.53*Z,a+i*1.73*u+3.32*Z,'L',.093,.093,.010,R.head)
            for j,z in ((-1,.53),(1,3.26)):
                p = a+j*i*1.71*u+z*Z
                box('Chapa de nó',p,(.27,.023,.32) if u==X else (.023,.27,.32),R.dark)
                for h in (-.078,.078):
                    bolt(p+h*Z+.018*v,-v,.024,.04)
        R.perfil('Borda',2.14*v-2.14*u+6.96*Z,2.14*v+2.14*u+6.96*Z,'U',.10,.16,.01,R.head)
        for i in (-1,1):
            p = i*1.15*u
            R.perfil('Console',p+1.8*v+6.94*Z,p+2.14*v+6.94*Z,'U',.10,.16,.01,R.dark)

R.usar('Plataforma')
# Painéis internos recortados em torno dos seis berços e dos montantes.
holes = [(0,0,.43)]
for a in angles:
    holes.append((1.10*cos(a),1.10*sin(a),.316))
    holes.append((1.36*cos(a+pi/6),1.36*sin(a+pi/6),.08))
for cross in (True,False):
    n = 28 if cross else 70
    for j in range(n):
        t = 2.84*((j+.5)/n-.5)
        spans = [(-1.42,1.42)]
        for x,y,r in holes:
            if cross:
                x,y = y,x
            if abs(t-y)>=r:
                continue
            dx = (r*r-(t-y)**2)**.5
            spans = [(a,b) for lo,hi in spans for a,b in
                     ((lo,min(hi,x-dx)),(max(lo,x+dx),hi)) if b-a>.02]
        for lo,hi in spans:
            if cross:
                box('Trama',(t,(lo+hi)/2,7.074),(.008,hi-lo,.012),R.zinc,.001)
            else:
                box('Portante',((lo+hi)/2,t,7.057),(hi-lo,.006,.034),R.zinc,.001)
# Vigas entre os cones e anéis de apoio da mesa.
fl('Cinta interna',6.94*Z,Z,.66,.80,.20,R.dark)
fl('Cinta externa',6.94*Z,Z,2.78,2.90,.20,R.dark)
for i in range(6):
    u = unit(i*pi/3)
    R.perfil('Raio H',.39*u+6.94*Z,u*(1.8/max(abs(u.x),abs(u.y)))+6.94*Z,
             'H',.135,.20,.012,R.dark)
for s in (-1,1):
    R.grade((0,s*1.80,deck),4.36,.76)
    R.grade((s*1.80,0,deck),.76,2.84)
    for u,v in ((X,s*Y),(Y,s*X)):
        R.perfil('Aro quadrado',1.42*v-1.42*u+6.97*Z,1.42*v+1.42*u+6.97*Z,
                 'U',.08,.14,.008,R.head)
        a,b = 2.14*v-2.14*u+deck*Z,2.14*v+2.14*u+deck*Z
        R.usar('Proteção')
        if v==-Y:
            R.guarda_corpo(a,(-.33,-2.14,deck))
            R.guarda_corpo((.33,-2.14,deck),b)
        else:
            R.guarda_corpo(a,b)
        R.usar('Plataforma')
R.usar('Escada')
R.marinheiro((0,-2.37,0),deck,.58)
for s in (-1,1):
    for z in (3.34,6.94):
        R.perfil('Fixação da escada',(s*.29,-2.37,z),(s*.29,-1.80,z),'L',.07,.07,.009,R.dark)
    pipe('Pega-mão',(s*.29,-2.37,deck+1.1),(s*.33,-2.14,deck+1.1),.05,R.railpaint)
box('Soleira',(0,-2.25,deck-.02),(.64,.14,.04),R.zinc)

# Calha aberta. Fundo com 7% de queda para -X e janela real de descarga.
R.usar('Calha')
N = 120
def ring(r,z,tilt=False):
    return [r*unit(i*2*pi/N)+(z+(.07*r*cos(i*2*pi/N) if tilt else 0))*Z for i in range(N)]

def shell(name,profile,mat,cut=False):
    verts = sum(profile,[])
    faces = []
    for i in range(N):
        j = (i+1)%N
        for k in range(len(profile)):
            l = (k+1)%len(profile)
            if cut and N//2-3 <= i < N//2+3:
                continue
            faces.append((k*N+i,k*N+j,l*N+j,l*N+i))
    R.mesh(name,verts,faces,mat,b=.002)

shell('Fundo inclinado',[ring(.86,5.00,True),ring(1.34,5.00,True),ring(1.34,5.03,True),ring(.86,5.03,True)],R.head,True)
for r in (.85,1.35):
    shell('Costado',[ring(r-.01,5,True),ring(r+.01,5,True),ring(r+.01,5.36),ring(r-.01,5.36)],R.paint)
    fl('Borda laminada',5.36*Z,Z,2*r-.075,2*r+.075,.032,R.head)
    fl('Forro',5.25*Z,Z,2*r+(.02 if r<1 else -.044),2*r+(.044 if r<1 else -.02),.19,R.rub)
# Transição da abertura trapezoidal ao tubo de retorno.
out = -1.10*X+4.68*Z
lip = ring(1.34,5.02,True)[57:64]+ring(.86,5.02,True)[57:64][::-1]
end = [out+.1625*(V((p.x+1.1,p.y,0)).normalized()) for p in lip]
hopper = R.mesh('Transição de descarga',lip+end,[(i,i+14,(i+1)%14+14,(i+1)%14) for i in range(14)],R.head,b=0)
hopper.modifiers.new('Parede','SOLIDIFY').thickness=.014
pipe('Pescoço',out,out-.13*Z,.35,R.head,.0125)
fl('Saída grossos',out-.115*Z,Z,.325,.44,.03,R.head)
R.conexao('underflow',out-.13*Z,-Z,.325)
for i in range(12):
    u = unit((i+.5)*pi/6)
    p = 1.398*u
    box('Orelha calha',p+5.34*Z,(.16,.12,.038),R.head,.004,u.to_track_quat('X','Z'))
    pipe('Tirante',p+5.29*Z,p+6.89*Z,.034,R.zinc)
    for z in (5.30,5.38,6.82):
        cyl('Porca',p+z*Z,.036,.036,R.iron,faces=6)

R.usar('Fixo')
# Distribuidor suspenso com alimentação inferior.
pipe('Alimentador',6.36*Z,7.65*Z,.206,R.head,.013)
fl('Entrada',6.375*Z,Z,.18,.30,.03,R.head)
R.conexao('alimentacao',6.36*Z,-Z,.18)
joint(7.44*Z,Z,.206,.31)
cyl('Câmara distribuidora',8.40*Z,.369,1.54,R.paint)
joint(7.65*Z,Z,.74,.88,16)
joint(9.175*Z,Z,.74,.88,16)
cyl('Tampa cega',9.205*Z,.38,.07,R.head)
for t in angles:
    u = unit(t)
    R.perfil('Suporte de caixa',u*.36+7.04*Z,u*.36+7.63*Z,'U',.077,.085,.009,R.dark,giro=t)
    box('Pé',u*.36+7.05*Z,(.12,.12,.02),R.head)
    cyl('Nervura',u*.368+8.84*Z,.019,.62,R.head)

# Coletor de finos soldado e bocais de overflow.
bend('Anel de finos',1.60*X+8.86*Z,Y,-X,1.60,.226,R.paint,b=2*pi,steps=144)
pipe('Descarga finos',(1.63,0,8.86),(2.24,0,8.86),.226,R.paint,.013)
fl('Saída finos',(2.225,0,8.86),X,.2,.336,.03,R.head)
R.conexao('overflow',(2.24,0,8.86),X,.20)
for i,t in enumerate(angles):
    u,v = unit(t),unit(t+pi/2)
    center = 1.10*u
    def at(z):
        return center+Z*z
    for s in (-1,1):
        p = at(6.96)+s*.235*v
        R.perfil('Berço',p-.32*u,p+.31*u,'U',.087,.16,.01,R.dark)
        box('Sapata do cone',p+.113*Z,(.17,.13,.066),R.head,.005,Q(Z,t))
        bolt(p+.146*Z,-Z,.022,.106)
    # Abraçadeira e segmentos revestidos.
    fl('Colar',at(7.17),Z,.325,.49,.05,R.head)
    for z0,z1,r0,r1 in ((5.66,6.31,.056,.104),(6.31,7.17,.104,.166),(7.17,7.62,.166,.198)):
        R.cone('Cone revestido',at((z0+z1)/2),r0,r1,z1-z0,R.pu if z0<7 else R.paint)
        joint(at(z0),Z,r0*2,r0*2+.084)
    pipe('Spigot',at(5.50),at(5.66),.112,R.rub,.022)
    fl('Abraçadeira',at(5.578),Z,.112,.13,.029,R.zinc)
    joint(at(7.62),Z,.396,.492,10)
    cyl('Corpo',at(7.84),.198,.44,R.paint)
    joint(at(8.06),Z,.396,.492,10)
    cyl('Cabeçote',at(8.235),.20,.35,R.gearbox)
    joint(at(8.41),Z,.40,.495,10)
    cyl('Tampa',at(8.438),.201,.028,R.paint)
    # Entrada excêntrica tangente ao cilindro interno.
    root = .136*v+8.23*Z
    pipe('Ramal',root+.32*u,root+1.065*u,.109,R.head)
    gate('Volante HC%02d'%(i+1),root+.657*u,u,Z,.095)
    box('Entrada tangencial',root+.955*u,(.285,.124,.15),R.head,.018,Q(Z,t))
    pipe('Vortex finder',at(8.45),at(8.69),.126,R.paint)
    joint(at(8.54),Z,.126,.207,6)
    bend('Curva de finos',at(8.69),Z,u,.17,.126,R.paint)
    pipe('Tê de finos',at(8.86)+.17*u,at(8.86)+.46*u,.126,R.paint)
    joint(at(8.86)+.294*u,u,.126,.21,6)
    a = t+pi/6
    w = unit(a)
    # Colunas de suporte do anel entre os ciclones.
    R.perfil('Suporte do anel',1.36*w+7.04*Z,1.36*w+8.68*Z,'U',.078,.09,.009,R.dark,giro=a)
    R.perfil('Sela',1.32*w+8.70*Z,1.70*w+8.70*Z,'H',.125,.098,.01,R.head)

R.vazio('CAM_escala',(2.58,-1.25,0),'Referências')
R.close('a',(0,-.24,8.19),(.53,-1,1.12),4.85,['Proteção','Escada'])['luz']=(1,-1,9.6)
R.close('b',(0,-.18,5.94),(.13,-1,.18),3.85,['Escada'])['luz']=(0,-1.96,6.52)
finish()
