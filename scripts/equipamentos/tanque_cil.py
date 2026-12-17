"""Tanque CIL com agitador de dois estágios e peneira interestágio."""
from pathlib import Path
import sys
from math import pi, sin, cos, tau
import bpy
from mathutils import Vector as V, Quaternion as Q
sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R

X, Y, Z = R.X, R.Y, R.Z
box, cyl, pipe, flange = R.caixa, R.cilindro, R.tubo, R.flange

def radial(a):
    return V((cos(a), sin(a), 0))

def finish():
    test = R.verificar([('Girante','Ponte'),('Girante','Processo CIL'),('Cesta','Transferência'),('Girante','Cesta')])
    print(test)
    assert not any(test.values())
    assert R.folga('Cesta','Transferência')>.14
    bpy.context.preferences.filepaths.save_version = 0
    R.salvar(here.parents[2] / 'equipamentos' / (here.stem + '.blend'))
    points = [o.matrix_world @ v.co for o in R.objects for v in o.data.vertices]
    print('XYZ', [(round(min(c),3), round(max(c),3)) for c in zip(*points)])
    for o in bpy.context.scene.objects:
        if o.name.startswith('CX_'):
            print(o.name, o.location, o['diametro_m'])

def motor(p, s=1):
    for z, r, h, m in [(.04,.31,.08,R.iron),(.12,.23,.08,R.motor),
                       (.44,.212,.56,R.motor),(.745,.23,.05,R.head),
                       (.84,.248,.14,R.motor),(.92,.213,.02,R.dark)]:
        cyl('Motor | carcaça',p+z*s*Z,r*s,h*s,m,bevel=.009*s)
    for i in range(36):
        a = i*tau/36
        box('Aleta',p+s*(.229*radial(a)+.44*Z),s*V((.043,.009,.51)),R.motor,.002,Q(Z,a))
    box('Caixa de ligação',p+s*(.285*X+.43*Z),s*V((.15,.27,.26)),R.motor,.014)
    box('Tampa',p+s*(.37*X+.43*Z),s*V((.02,.28,.27)),R.head)
    for i in range(1,6):
        R.tube('Grade do ventilador',p+.936*s*Z,.037*i*s,(.037*i+.007)*s,.012*s,R.zinc,axis=Z)
    R.anel_parafusos(p,Z,.274*s,8,.022*s,.08*s)


def sector(name, lo, hi, ri, ro, a, b, material):
    count = max(2, round((b-a)*36))
    v = [radial(a+(b-a)*i/count)*r+Z*z for i in range(count+1)
         for r,z in [(ri,lo),(ro,lo),(ro,hi),(ri,hi)]]
    return R.mesh(name,v,R.strip(4,count+1,False)+[(0,1,2,3),(-4+len(v),len(v)-3,len(v)-2,len(v)-1)],material,b=.002)

def hydrofoil(z, angle):
    # Seções de perfil com torção e recuo da ponta.
    v = []
    for j in range(17):
        t = j/16
        r = .17+1.06*t
        pitch = .91-.56*t
        chord = .24+.25*sin(pi*t*.9)
        for i in range(24):
            a = tau*i/24
            u = .5*chord*cos(a)
            h = .017*sin(a)+.045*sin(a)**2
            v.append((r,u*cos(pitch)-h*sin(pitch)-.29*t*t,
                      u*sin(pitch)+h*cos(pitch)+.07*t*t))
    f = R.strip(24,17,False)+[list(range(24)),list(range(384,408))]
    R.mesh('Pá hidrofoil',v,f,R.steel,z*Z,.002,Q(Z,angle))


def gate(x0,x1,y,z):
    a=V((x0,y,z))
    cyl('Mola de retorno',a+.825*Z,.048,.58,R.head)
    for h in (.55,1.10):
        pipe('Portinhola',a+h*Z,(x1,y,z+h),.042,R.yellow)
    pipe('Batente',(x1,y,z+.55),(x1,y,z+1.10),.042,R.yellow)

def wheel(p,r):
    R.tube('Volante',p,r-.017,r,.024,R.yellow,axis=Z)
    for d in (X,Y):
        pipe('Raio',p-r*d,p+r*d,.014,R.yellow)


def surface(name,z,r,m,vortex=False):
    from mathutils.noise import noise
    from math import exp
    n=192
    v=[(0,0,-.09 if vortex else 0)]
    f=[]
    for j in range(1,65):
        u=r*j/64
        for i in range(n):
            p=u*radial(tau*i/n)
            h=.019*noise(p*3)+.005*sin(16*u+noise(p*5))
            h=h-.09*exp(-3*u*u) if vortex else h*(.25+exp(-4*(u-1.65)**2))
            v.append(p+h*Z)
            a=1+n*(j-1)+i
            b=1+n*(j-1)+(i+1)%n
            f.append((0,a,b) if j==1 else (a-n,a,b,b-n))
    R.mesh(name,v,f,m,z*Z,0)

def plate(name,p,w,h,r,t):
    # Contorno retangular e abertura circular coaxial.
    v=[]
    for i in range(128):
        d=radial(i*tau/128)
        outer=min(w/max(abs(d.x),1e-6),h/max(abs(d.y),1e-6))/2
        v.extend([p+d*u+z*Z for u,z in [(r,-t),(outer,-t),(outer,0),(r,0)]])
    R.mesh(name,v,R.strip(4,128),R.iron,b=.002)

def process(prefix):
    R.usar('Processo CIL')
    for x in (-2.85,2.84):
        # Guias rentes às laterais, acionamento sob a plataforma a jusante.
        for s in (-1,1):
            box('Guia de isolamento',(x,s*.273,7.16),(.072,.04,.69),R.head)
        box('Comporta',(x,0,7.243),(.025,.516,.45),R.iron)
        box('Pórtico de isolamento',(x,0,7.51),(.079,.58,.044),R.head)
        h=8.14 if x>0 else 7.85
        pipe('Fuso de comporta',(x,0,7.46),(x,0,h),.033,R.steel)
        wheel(V((x,0,h)),.124)
    a=-2.36*X
    pipe('Downcomer',a+2.40*Z,a+6.82*Z,.42,R.head,.012)
    plate('Caixa receptora',a+6.85*Z,.54,.54,.193,.03)
    for s in (-1,1):
        box('Receptor',a+s*.255*Y+7.09*Z,(.54,.03,.48),R.paint)
    box('Testa',a+.255*X+7.09*Z,(.03,.48,.48),R.paint)
    for h in (3,4.8,6.4):
        R.tube('Cinta de descida',a+h*Z,.21,.226,.086,R.zinc,axis=Z)
        R.perfil('Console de descida',a+h*Z-.22*X,-2.99*X+h*Z,'U',.11,.11,.009,R.head)
    d=radial(1.99)
    a=2.67*d
    pipe('Lança de ar',a+.68*Z,a+8.11*Z,.076,R.zinc)
    pipe('Alimentação de ar',a+8.11*Z,3.36*d+8.11*Z,.076,R.zinc)
    pipe('Adutora',3.36*d+8.11*Z,3.36*d+.68*Z,.076,R.zinc)
    R.conexao(prefix+'ar',3.36*d+.68*Z,-Z,.065,'ar')
    for z in (1.4,3.8,6.8):
        pipe('Braçadeira de ar',a+z*Z,3.36*d+z*Z,.048,R.head)
    cyl('Registro de ar',a+7.83*Z,.078,.144,R.head)
    cyl('Manômetro de ar',a+8.12*Z,.085,.069,R.iron,X)
    cyl('Dial',a+8.12*Z+.04*X,.07,.012,R.white,X)
    pipe('Ramificação de fundo',a+.68*Z,.588*d+.68*Z,.076,R.zinc)
    R.tube('Sparger',.68*Z,.55,.626,.07,R.zinc,axis=Z)
    for i in range(36):
        cyl('Bico de aeração',.59*radial(i*tau/36)+.721*Z,.014,.014,R.dark)
    for i in range(3):
        a=.59*radial(i*tau/3)
        pipe('Pé do anel',a+.34*Z,a+.645*Z,.04,R.head)
    p=V((-1.75,1.08,0))
    R.perfil('Console da bomba',(-.81,1.08,7.53),(-1.98,1.08,7.53),'I',.16,.18,.011,R.dark)
    pipe('Coluna de carvão',p+2.2*Z,p+7.64*Z,.18,R.gearbox)
    cyl('Rotor recuado',p+2.29*Z,.16,.18,R.motor)
    flange('Assento',p+7.65*Z,Z,.18,.38,.062,R.iron,8,.018)
    cyl('Cabeçote',p+7.82*Z,.139,.28,R.paint)
    motor(p+7.96*Z,.48)
    a=p+7.83*Z
    pipe('Avanço de carvão',a,a-1.8*X,.14,R.paint,.009)
    cyl('Mangote de isolamento',a-.61*X,.119,.25,R.head,X)
    for x in (.46,.76,1.78):
        flange('Junta',a-x*X,X,.14,.25,.04,R.iron,8,.016)
    pipe('Escora da linha',(-2.78,1.08,7.32),(-2.78,1.08,7.77),.065,R.dark)
    R.conexao(prefix+'carvao',a-1.8*X,-X,.122)
    R.usar('Costado sul')
    d=radial(-pi/3)
    t=radial(pi/6)
    a=3*d+1.12*Z
    sector('Reforço da visita',.59,1.65,3,3.026,-pi/3-.18,-pi/3+.18,R.head)
    pipe('Boca de visita',a,a+.24*d,.76,R.head,.021)
    flange('Aro da visita',a+.216*d,d,.76,.92,.048,R.iron)
    cyl('Tampa da visita',a+.265*d,.46,.05,R.paint,d)
    R.anel_parafusos(a+.29*d,-d,.421,20,.024,.098)
    b=a+.49*t+.16*d
    pipe('Dobradiça',b-.32*Z,b+.58*Z,.052,R.head)
    for j in (-1,1):
        pipe('Apoio do braço',b+j*.23*Z,a+.405*t+.22*d+j*.20*Z,.064,R.iron)
    pipe('Braço giratório',b+.58*Z,a+.29*d+.58*Z,.055,R.head)
    pipe('Suspensão',a+.29*d+.58*Z,a+.29*d+.4*Z,.04,R.iron)

def tanque_cil(nome, x, y):
    first = set(bpy.data.objects)
    prefix = '' if not bpy.data.objects.get('CX_entrada') else nome+'_'
    R.usar('Base')
    R.tube('Anel de fundação',.15*Z,2.51,3.24,.30,R.con,axis=Z)
    cyl('Radier',.15*Z,2.51,.3,R.con,faces=128)
    cyl('Fundo',.32*Z,3.14,.04,R.head,faces=192)
    R.anel_parafusos(.26*Z,Z,3.085,32,.038,.08)
    enamel = R.mat('CIL | verde oceano','27605F',.32,.43,3)
    weld = R.mat('Cordão pintado','39716C',.42,.44,4)
    for half, col in enumerate(['Costado norte','Costado sul']):
        R.usar(col)
        a,b = half*pi,(half+1)*pi
        for j in range(5):
            lo = .34+1.4*j
            if j==4:
                sector('Virola superior',lo,6.79,2.976,3,a,b,enamel)
                sector('Virola | entalhes',6.79,7.34,2.976,3,a+.089,b-.089,enamel)
            else:
                sector('Virola',lo,lo+1.4,2.976,3,a,b,enamel)
            if j:
                sector('Solda circunferencial',lo-.009,lo+.009,2.999,3.007,a,b,weld)
            for k in range(3):
                p = 3*radial(a+(k+.32+.43*(j%2))*pi/3)
                pipe('Solda vertical',p+lo*Z,p+(lo+1.4)*Z,.014,weld)
        sector('Cantoneira de boca',7.29,7.34,2.965,3.1,a+.09,b-.09,R.head)
        sector('Cinta de rigidez',5.87,5.93,3,3.072,a,b,R.head)
    R.usar('Polpa')
    surface('Polpa em lixiviação',6.986,2.976,R.slurry,True)
    for i in range(4):
        a = pi/4+i*pi/2
        R.usar('Chicanas frontais' if i>1 else 'Chicanas')
        box('Chicana',2.65*radial(a)+3.92*Z,(.48,.025,6.4),R.gearbox,.006,Q(Z,a))
        for z in [1,3.9,6.84]:
            box('Suporte de chicana',2.93*radial(a)+z*Z,(.1,.10,.12),R.iron,.004,Q(Z,a))
    R.usar('Ponte')
    top = 7.658
    for s in [-1,1]:
        R.perfil('Longarina',(s*.81,-3.3,7.48),(s*.81,3.12,7.48),'I',.16,.28,.014,R.dark)
        edge=-1.46 if s<0 else 3.08
        for t,end0 in [(-1,-3.28),(1,3.1)]:
            R.guarda_corpo((s*.86,end0,top),(s*.86,t*1.38,top))
            R.guarda_corpo((s*.86,t*1.38,top),(edge,t*1.38,top))
            R.perfil('Console de manutenção',(s*.81,t*1.32,7.53),(edge,t*1.32,7.53),'I',.135,.18,.013,R.dark)
            R.perfil('Mísula',(s*.81,t*2.87,6.47),(s*.81,t*3.13,7.34),'U',.165,.16,.014,R.head)
            box('Gusset',(s*.81,t*3,7.317),(.26,.4,.046),R.head)
        R.guarda_corpo((edge,-1.38,top),(edge,1.38,top))
        R.perfil('Borda lateral',(edge,-1.38,7.54),(edge,1.38,7.54),'I',.10,.16,.012,R.dark)
        R.grade((s*.659,-.09,top),6.42,.46,giro=pi/2)
        end = 3.12 if s>0 else 3.3
        R.grade((0,s*(end+.47)/2,top),end-.47,.86,giro=pi/2)
        for yy in [1.76,end-.075]:
            R.perfil('Travessa',(-.73,s*yy,7.55),(.73,s*yy,7.55),'I',.092,.14,.01,R.dark)
        for t in [-1,1]:
            box('Chapa de apoio',(s*.81,t*2.89,7.355),(.27,.26,.03),R.iron)
        R.perfil('Travessa',(-.8,s*.47,7.52),(.8,s*.47,7.52),'I',.10,.2,.011,R.dark)
    R.guarda_corpo((-.86,3.1,top),(.86,3.1,top))
    for y0 in (-.294,.294):
        R.perfil('Apoio do piso MPS',(.89,y0,7.571),(3.08,y0,7.571),'U',.055,.098,.008,R.head)
    R.grade((-1.175,0,top),.57,2.76)
    for t in (-1,1):
        R.grade((1.985,t*.85,top),2.19,1.06)
    R.grade((1.305,0,top),.83,.64)
    R.grade((2.72,0,top),.72,.64)
    plate('Fecho MPS',2.04*X+top*Z,.64,.64,.193,.038)
    plate('Fecho anular',top*Z,.86,.94,.132,.038)
    R.usar('Acesso')
    mid=3.95
    R.grade((0,-3.63,mid),1.78,1.08)
    box('Sapata de acesso',(-.46,-4.24,.10),(.99,.62,.20),R.con)
    R.marinheiro((-.46,-4.24,.24),mid-.24,.60)
    R.marinheiro((.46,-3.41,mid),top-mid,.60)
    for s in (-1,1):
        x0=-.46+.3*s
        box('Platina de escada',(x0,-4.24,.22),(.19,.22,.04),R.head)
        for t in (-1,1):
            R.parafuso((x0,-4.24+.074*t,.24),-Z,.018,.04)
        R.perfil('Console de patamar',(s*.77,-2.87,3.832),(s*.77,-4.17,3.832),'I',.12,.16,.012,R.dark)
        R.perfil('Escora',(s*.77,-2.86,2.68),(s*.77,-4.1,3.76),'U',.1,.12,.01,R.head)
        R.guarda_corpo((s*.86,-3.09,mid),(s*.86,-4.16,mid))
        for z in (1.05,2.64):
            R.perfil('Afastador',(x0,-4.24,z),(x0,-2.88,z),'U',.06,.085,.008,R.dark)
        for z in (4.8,6.73):
            x0=.46+.30*s
            R.perfil('Afastador',(x0,-3.41,z),(x0,-2.88,z),'U',.06,.085,.008,R.dark)
    R.guarda_corpo((-.86,-3.09,mid),(.86,-3.09,mid))
    R.guarda_corpo((-.08,-4.16,mid),(.86,-4.16,mid))
    R.guarda_corpo((-.86,-3.28,top),(.08,-3.28,top))
    gate(-.86,-.08,-4.16,mid)
    gate(.08,.86,-3.28,top)
    R.usar('Acionamento')
    flange('Base anular',(0,0,7.66),Z,.29,1.04,.08,R.iron,16,.026)
    for i in range(32):
        a=i*tau/32
        pipe('Guarda da lanterna',.288*radial(a)+7.70*Z,.288*radial(a)+8.08*Z,.037 if i%8==0 else .012,R.yellow)
    for h in (7.74,7.88,8.04):
        R.tube('Cinta da lanterna',h*Z,.29,.299,.023,R.head,axis=Z)
    for z,r,h,m in [(7.81,.33,.22,R.head),(8.07,.415,.30,R.gearbox),(8.25,.36,.06,R.head)]:
        cyl('Redutor planetário',Z*(z+.38),r,h,m,bevel=.014)
    flange('União',8.46*Z,Z,.82,.96,.064,R.dark,16)
    motor(8.66*Z)
    R.usar('Girante',R.vazio(nome+'_Agitador',7.70*Z,'Girante'))
    cyl('Árvore',4.47*Z,.088,7.22,R.steel)
    flange('Acoplamento',7.87*Z,Z,.175,.41,.10,R.iron,8)
    for j,z in enumerate([1.18,4.37]):
        cyl('Cubo',z*Z,.195,.36,R.head)
        flange('Retentor',(z+.18)*Z,Z,.175,.414,.04,R.iron,8)
        for i in range(3):
            hydrofoil(z,i*tau/3+j*pi/3)
            a=i*tau/3+j*pi/3
            d=radial(a)
            box('Orelha de pá',.222*d+z*Z,(.115,.235,.275),R.head,.007,Q(Z,a))
            for t in (-1,1):
                for u in (-1,1):
                    R.parafuso(.28*d+(z+.103*t)*Z+.091*u*radial(a+pi/2),-d,.02,.11)
    R.tube('Anel estabilizador',.90*Z,.22,.26,.135,R.head,axis=Z)
    for i in range(3):
        pipe('Nervura',1.04*Z+.16*radial(i*tau/3),.91*Z+.24*radial(i*tau/3),.044,R.head)
    R.usar('Transferência')
    for s, name in [(-1,'entrada'),(1,'saida')]:
        x0,x1 = (2.47,3.35) if s<0 else (2.66,3.65)
        p = s*(x0+x1)/2*X
        length = x1-x0
        pitch = .045
        z = 6.83-.045*(2.66-2.43)/2 if s>0 else 6.92
        for y0 in [-.25,.25]:
            box('Calha | lateral',p+y0*Y+7.08*Z,(length,.03,.58),R.paint)
            box('Vedação lateral',(s*2.982,y0,7.07),(.052,.036,.54),R.head)
            box('Aba',p+y0*Y+7.38*Z,(length,.08,.024),R.iron)
        box('Calha | soleira',p+z*Z,(length,.48,.034),R.head,.004,Q(Y,pitch))
        box('Chapa de fechamento',(s*2.982,0,(6.79+z-s*pitch*(2.982-(x0+x1)/2))/2),(.026,.48,z-s*pitch*(2.982-(x0+x1)/2)-6.79),R.head)
        box('Fluxo',p+(z+.072)*Z,(length,.47,.11),R.slurry,.004,Q(Y,pitch))
        R.conexao(prefix+name,(s*x1,0,z+.19-s*pitch*length/2),s*X,.44)
    R.usar('Cesta')
    p = 2.04*X
    for i in range(144):
        a = i*tau/144
        d = p+.45*radial(a)
        box('Tela MPS | barra',d+5.93*Z,(.024,.012,1.64),R.steel,.002,Q(Z,a))
    for z in [5.12,5.56,6.02,6.46,6.735]:
        flange('Tela | cinta',p+z*Z,Z,.84,.95,.042,R.dark)
    cyl('Fundo de tela',p+5.1*Z,.46,.042,R.iron)
    R.usar('Caixa MPS')
    plate('Transição de tela',p+6.79*Z,1.0,1.0,.423,.04)
    for s in (-1,1):
        box('Caixa de transbordo',p+s*.485*Y+7*Z,(1,.03,.42),R.paint)
        box('Bochecha de saída',(2.60,s*.253,7.01),(.12,.036,.44),R.paint)
        box('Frente vazada',(2.525,s*.36,7),(.03,.22,.42),R.paint)
        R.perfil('Berço da peneira',(.81,s*.35,7.51),(3.08,s*.35,7.51),'U',.085,.16,.008,R.dark)
        for t in (-1,1):
            a=p+s*.35*Y+t*.30*X
            pipe('Tirante',a+7.23*Z,a+7.608*Z,.04,R.zinc)
            cyl('Porca',a+7.595*Z,.04,.028,R.iron,faces=6)
    box('Fundo de caixa',(1.555,0,7),(.03,.94,.42),R.paint)
    box('Soleira MPS',(2.60,0,6.85),(.12,.48,.032),R.head)
    box('Cobertura MPS',p+7.22*Z,(1,1,.04),R.head)
    cyl('MPS | tampa',p+7.26*Z,.48,.04,R.gearbox)
    R.anel_parafusos(p+7.24*Z,Z,.433,12,.021,.04)
    cyl('Pedestal MPS',p+7.476*Z,.155,.392,R.head)
    cyl('Redutor MPS',p+7.802*Z,.177,.26,R.gearbox)
    flange('Flange de montagem',p+7.697*Z,Z,.33,.46,.042,R.iron,8,.018)
    motor(p+7.932*Z,.55)
    a=V((2.96,1.26,top))
    pipe('Davit',a,a+2.24*Z,.127,R.head)
    flange('Base do davit',a+.026*Z,Z,.127,.25,.052,R.iron,8,.016)
    b=p+9.898*Z
    pipe('Lança',a+2.24*Z,b,.11,R.head)
    pipe('Tirante de lança',a+1.66*Z,b+.32*Y+.24*X,.066,R.head)
    R.tube('Olhal',b-.09*Z,.054,.084,.042,R.yellow,axis=Y)
    process(prefix)
    R.usar('Dreno')
    p = .74*Z
    pipe('Bocal',p+2.985*X,p+3.77*X,.19,R.iron,.015)
    for r in [3.03,3.31,3.46,3.75]:
        flange('Flange DN160',p+r*X,X,.19,.34,.04,R.steel,8,.019)
    cyl('Válvula gaveta',p+3.385*X,.146,.11,R.head,X)
    box('Castelo',(3.385,0,.915),(.105,.232,.27),R.head,.017)
    pipe('Haste',(3.385,0,1.05),(3.385,0,1.32),.03,R.steel)
    w = V((3.385,0,1.32))
    R.tube('Volante',w,.17,.19,.023,R.railpaint,axis=Z)
    for a in [0,pi/2]:
        pipe('Raio',w-.18*radial(a),w+.18*radial(a),.016,R.railpaint)
    cyl('Reforço',p+3*X,.212,.028,R.head,X)
    box('Sapata do dreno',(3.6,0,.06),(.34,.43,.12),R.con)
    R.perfil('Suporte do dreno',(3.6,0,.12),(3.6,0,.62),'U',.10,.12,.009,R.dark)
    box('Sela do dreno',(3.6,0,.63),(.11,.29,.025),R.head)
    R.tube('Abraçadeira',p+3.6*X,.095,.105,.043,R.zinc,axis=X)
    R.conexao(prefix+'dreno',p+3.77*X,X,.16)
    if not prefix:
        R.vazio('CAM_escala',(2.8,-2.74,0),'Referências')
        R.close('a',(1.05,0,8.23),(.97,-.44,.91),8.55)
        R.close('b',(0,0,2.83),(.16,-1,.26),9.35,
                ['Acesso','Costado sul','Polpa','Chicanas frontais'])
    for o in set(bpy.data.objects)-first:
        if not o.parent:
            o.location += V((x,y,0))

if __name__ == '__main__':
    R.reset()
    tanque_cil('CIL',0,0)
    finish()
