"""Espessador de ponte integral. Eixo e rastelos em conjunto girante."""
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
    test = R.verificar([('Girante','Parede'),('Girante','Ponte'),('Girante','Poço'),('Underflow','Fundações'),('Underflow','Girante'),('Underflow','Base')])
    print(test)
    assert not any(test.values())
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


def water():
    m = R.mat('Gradiente de clarificação','466C73',.09,.23,10)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    dist = nodes.new('ShaderNodeVectorMath')
    dist.operation = 'LENGTH'
    link(nodes.get('Texture Coordinate').outputs['Object'],dist.inputs[0])
    scale = nodes.new('ShaderNodeMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = .125
    link(dist.outputs['Value'],scale.inputs[0])
    ramp = nodes.new('ShaderNodeValToRGB')
    link(scale.outputs[0],ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (.205,.133,.078,1)
    ramp.color_ramp.elements.new(.26).color = (.17,.125,.085,1)
    ramp.color_ramp.elements.new(.53).color = (.073,.127,.114,1)
    ramp.color_ramp.elements[3].color = (.062,.193,.212,1)
    link(ramp.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    return m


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


LIFT=1.50

def foundations():
    R.usar('Fundações')
    for i in range(16):
        a=tau*(i+.5)/16
        p=radial(a)*7.86
        q=Q(Z,a)
        b=radial(a+tau/16)*7.86
        R.perfil('Cinta estrutural',p+1.85*Z,b+1.85*Z,'I',.14,.16,.012,R.dark)
        if i%4==1:
            for d in (-1,1):
                pipe('Cruzeta',p+.4*Z+d*.12*radial(a),b+3.28*Z+d*.12*radial(a),.089,R.head)
                p,b=b,p

    R.usar('Base')
    for i in range(16):
        a = tau*(i+.5)/16
        p = radial(a)*7.86
        q = Q(Z,a)
        box('Sapata',p+.14*Z,(.86,.75,.28),R.con,.025,q)
        box('Placa de pé',p+.305*Z,(.54,.51,.05),R.iron,.005,q)
        R.anel_parafusos(p+.28*Z,Z,.226,6,.035,.05)
        R.perfil('Pilar',p+.33*Z,p+(1.9+LIFT)*Z,'H',.28,.34,.023,R.dark,a)

    for x in (-8.95,8.95):
        offset=1.18 if x>0 else .77
        for y in (-offset,offset):
            p=V((x,y,0))
            box('Bloco da ponte',p+.14*Z,(.78,.76,.28),R.con)
            box('Platina',p+.30*Z,(.54,.5,.04),R.head)
            R.anel_parafusos(p+.28*Z,Z,.224,4,.03,.04,.5)
            R.perfil('Contraforte',p+.32*Z,p+6.08*Z,'H',.32,.36,.024,R.dark)
            box('Aparelho de apoio',p+6.105*Z,(.55,.45,.05),R.iron)
            R.anel_parafusos(p+6.08*Z,Z,.235,4,.03,.05,.5)
            pipe('Mísula de encontro',p+4.24*Z,p-.87*y*Y+5.3*Z,.116,R.head)
        R.perfil('Travessa de encontro',(x,-offset,5.3),(x,offset,5.3),'I',.17,.22,.013,R.dark)
        if x>0:
            R.perfil('Viga de coroamento',(x,-1.18,6.02),(x,1.18,6.02),'H',.22,.22,.019,R.head)
    R.usar('Acesso')
    box('Sapata da escada',(-9.61,-1.03,.14),(.99,.74,.28),R.con)
    R.marinheiro((-9.62,-.92,.34),6.0,.58)
    for x in (-9.91,-9.33):
        box('Pé da escada',(x,-.92,.31),(.17,.21,.06),R.head)
        for y in (-.99,-.85):
            R.parafuso((x,y,.34),-Z,.02,.06)
    for z in (1.6,3.5,5.6):
        pipe('Apoio da escada',(-9.91,-.92,z),(-8.95,-.92,z),.064,R.dark)

def basin():
    R.usar('Base')
    for i in range(16):
        a=tau*(i+.5)/16
        p=radial(a)*7.86
        q=Q(Z,a)
        box('Cabeçote',p+1.93*Z,(.51,.51,.06),R.iron,.005,q)
        if i not in (7,15):
            p2 = radial(a+tau/16)*7.86
            pipe('Mão francesa',p+.68*Z,.68*p+.32*p2+1.96*Z,.102,R.sheet)
            pipe('Mão francesa',p2+.68*Z,.32*p+.68*p2+1.96*Z,.102,R.sheet)
        R.perfil('Viga radial',radial(a)*.68+.91*Z,radial(a)*7.60+1.909*Z,'I',.17,.17,.014,R.dark)
    R.tube('Viga de transição',2.01*Z,7.55,8.13,.10,R.head,axis=Z,N=256)
    R.lathe('Fundo cônico',(0,0,0),[(.98,.6),(2.06,8.075),(2.13,8.04),(1.05,.6)],R.paint,N=256,axis=Z)
    R.lathe('Funil de lodo',(0,0,0),[(.66,.14),(.98,.6),(1.05,.6),(.66,.11)],R.iron,axis=Z)
    R.usar('Parede')
    R.tube('Costado',3.035*Z,8.04,8.075,1.95,R.paint,N=256,axis=Z)
    for z in (2.1,2.99,3.60):
        R.tube('Nervura anular',z*Z,8.074,8.153,.048,R.head,N=256,axis=Z)
    for i in range(48):
        a = i*tau/48
        d = radial(a)
        for z,h in [(2.545,.84),(3.295,.56)]:
            box('Montante de chapa',8.109*d+z*Z,(.076,.033,h),R.gearbox,.004,Q(Z,a))
        R.beam('Suporte da calha',d*8.10+3.18*Z,d*8.45+3.67*Z,.055,.064,R.iron)
    R.tube('Canal de clarificado',3.694*Z,8.075,8.50,.052,R.gearbox,N=256,axis=Z)
    R.tube('Borda externa',3.95*Z,8.467,8.50,.46,R.paint,N=256,axis=Z)
    R.tube('Aba externa',4.19*Z,8.425,8.55,.025,R.iron,N=256,axis=Z)
    v = []
    for i in range(512):
        d = radial(tau*i/512)
        z = 4.09 if i%2 else 4.012
        v += [r*d+h*Z for r,h in [(8.045,4.01),(8.07,4.01),(8.07,z),(8.045,z)]]
    R.mesh('Vertedouro serrilhado',v,R.strip(4,512),R.zinc,b=.001)
    p = radial(-pi/4)
    box('Caixa de overflow',p*8.284+3.436*Z,(.45,.72,.464),R.paint,.018,Q(Z,-pi/4))
    pipe('Descarga de água',p*8.50+3.443*Z,p*9.13+3.443*Z,.32,R.iron,.016)
    for r in [8.525,9.105]:
        flange('Flange de água',p*r+3.443*Z,p,.32,.482,.05,R.zinc,12)
    R.conexao('overflow',p*9.13+3.443*Z,p,.288,'água')
    R.tube('Defletor de espuma',3.955*Z,7.815,7.832,.35,R.head,axis=Z,N=256)
    for i in range(32):
        d=radial(i*tau/32)
        pipe('Fixação',7.82*d+4.06*Z,8.05*d+3.98*Z,.039,R.head)
    pipe('Escora da descarga',8.08*p+2.67*Z,8.91*p+3.29*Z,.094,R.dark)
    R.usar('Água')
    m = water()
    surface('Decantação',4.029,8.04,m)
    R.tube('Calha cheia',3.939*Z,8.075,8.467,.024,m,axis=Z,N=256)

def rakes():
    R.usar('Girante',R.vazio('Eixo dos raspadores',4.8*Z,'Girante'))
    cyl('Tubulão central',3.06*Z,.19,3.68,R.iron)
    for z in [1.48,1.98,3.33,4.43]:
        flange('Colar de torque',z*Z,Z,.38,.65,.09,R.head,12)
    for k in range(2):
        q = Q(Z,.26+k*pi)
        def point(r,y=0,h=0):
            return q @ V((r,y,1.05+.1445*(r-.6)+h))
        for s in (-1,1):
            pipe('Banzo inferior',point(.2,s*.18,.4),point(7.80,s*.18,.4),.086,R.gearbox)
            for i in range(10):
                x = .2+.76*i
                for j in (0,1):
                    pipe('Diagonal',point(x+.76*j,s*.18,.4),point(x+.38,0,.92-.04*x),.061,R.gearbox)
            pipe('Fecho da lança',point(7.42,0,.64),point(7.8,s*.18,.4),.07,R.gearbox)
        pipe('Banzo superior',point(.19,0,.936),point(7.42,0,.646),.10,R.head)
        for i in range(10):
            x = .58+.76*i
            pipe('Travessa',point(x,-.18,.4),point(x,.18,.4),.07,R.head)
            pipe('Tirante',point(x,0,.25),point(x,0,.4),.065,R.iron)
            box('Lâmina inclinada',point(x,0,.173),(.868,.043,.282),R.dark,.006,
                q @ Q(Y,-.1435) @ Q(Z,-.44))
            box('Rodo',point(x,0,.043),(.87,.054,.057),R.rub,.004,q @ Q(Y,-.1435) @ Q(Z,-.44))


        for j in range(8):
            a=point(1.9+.56*j,0,.94-.038*(1.9+.56*j))
            pipe('Picket',a,a+.85*Z,.059,R.head)
        pipe('Raspador de cone',point(.17,0,.28),point(.17,0,-.12),.062,R.head)
        R.beam('Rodo de cone',point(.17,0,-.21),point(.61,0,.065),.045,.095,R.dark)
        q=Q(Z,.26+pi/2+k*pi)
        pipe('Braço auxiliar',point(.17,0,.62),point(3.45,0,.62),.13,R.head)
        for j in range(4):
            r=.73+.77*j
            pipe('Tirante curto',point(r,0,.2),point(r,0,.62),.055,R.iron)
            box('Lâmina curta',point(r,0,.18),(.82,.04,.27),R.dark,.005,q @ Q(Y,-.1435) @ Q(Z,-.35))


def plate(name,p,w,h,r,t):
    # Contorno retangular e abertura circular coaxial.
    v=[]
    for i in range(128):
        d=radial(i*tau/128)
        outer=min(w/max(abs(d.x),1e-6),h/max(abs(d.y),1e-6))/2
        v.extend([p+d*u+z*Z for u,z in [(r,-t),(outer,-t),(outer,0),(r,0)]])
    R.mesh(name,v,R.strip(4,128),R.iron,b=.002)

def bridge():
    R.usar('Ponte')
    top = 4.84
    for s in [-1,1]:
        y=s*.77
        R.perfil('Banzo inferior',(-10,y,4.715),(9.2,y,4.715),'H',.17,.17,.013,R.dark)
        # A treliça frontal contorna a plataforma de manutenção central.
        spans=[(-9.2,-1.65,6),(1.65,9.2,6)] if s<0 else [(-10,9.2,14)]
        for a,b,n in spans:
            R.perfil('Banzo superior',(a,y,6.04),(b,y,6.04),'H',.15,.155,.012,R.dark)
            R.guarda_corpo((a,y,top),(b,y,top),1.10)
            for i in range(n+1):
                x=a+(b-a)*i/n
                R.perfil('Montante',(x,y,4.8),(x,y,5.963),'H',.096,.096,.009,R.head)
                if i<n:
                    R.perfil('Diagonal',(x,y,4.8 if i%2 else 5.96),(x+(b-a)/n,y,5.96 if i%2 else 4.8),'U',.085,.095,.008,R.gearbox)
        end=9.2 if s>0 else 10
        R.grade((s*(end+.85)/2,0,top),end-.85,1.62)
        R.perfil('Travesseiro',(s*.79,-.77,4.68),(s*.79,.77,4.68),'I',.16,.24,.015,R.head)
        R.guarda_corpo((s*1.65,-.77,top),(s*1.65,-2.17,top))
        R.perfil('Retorno de banzo',(s*1.65,-.77,6.04),(s*1.65,-2.17,6.04),'H',.15,.155,.012,R.dark)
    for x in range(-9,10):
        if x:
            R.perfil('Transversina',(x,-.685,4.735),(x,.685,4.735),'I',.087,.13,.01,R.dark)
    R.grade((0,-1.50,top),3.3,1.38)
    R.guarda_corpo((-1.65,-2.17,top),(1.65,-2.17,top))
    for x in (-1.59,0,1.59):
        R.perfil('Console',(x,-.77,4.714),(x,-2.2,4.714),'I',.155,.17,.014,R.dark)
        R.perfil('Pórtico',(x,-2.17,4.8),(x,-2.17,5.96),'H',.10,.11,.01,R.head)
        if x:
            R.perfil('Diagonal central',(x,-2.17,4.8),(0,-2.17,5.96),'U',.09,.10,.009,R.head)
    R.perfil('Banzo central',(-1.65,-2.17,6.04),(1.65,-2.17,6.04),'H',.15,.155,.012,R.dark)
    for x in (-9.98,9.17):
        R.guarda_corpo((x,-.77,top),(x,.77,top))
    gate(-9.98,-9.2,-.77,top)
    plate('Placa da coroa',4.84*Z,1.7,1.62,.21,.04)
    R.usar('Poço')
    R.tube('Poço de alimentação',3.73*Z,1.56,1.60,1.1,R.gearbox,axis=Z)
    for z in [3.20,4.28]:
        flange('Flange do poço',z*Z,Z,3.08,3.34,.048,R.head,24,.027)
    for x in [-1.37,1.37]:
        for y in [-.77,.77]:
            pipe('Estai',(x,y,4.18),(x,y,4.67),.074,R.iron)
    p = 1.13*Y+5.21*Z
    pipe('Polpa bruta',p-9*X,p-2.85*X,.34,R.paint,.018)
    for x in (-8.97,-5.5,-3.15):
        flange('Junta',p+x*X,X,.34,.525,.06,R.iron,12)
    for x in (-8,-6,-4,-3):
        R.perfil('Consolo',(x,.77,4.72),(x,1.59,4.72),'U',.10,.128,.01,R.dark)
        box('Berço',(x,1.13,4.904),(.14,.29,.24),R.head)
        flange('Cinta',p+x*X,X,.34,.372,.096,R.zinc)
    a=p-2.85*X
    for b in [V((-2.27,1.59,3.94)),V((-.99,1.48,3.94)),V((.18,1.22,3.94))]:
        pipe('Chegada tangencial',a,b,.34,R.paint,.018)
        cyl('Luva de transição',a,.181,.14,R.head,b-a)
        a=b
    R.tube('Prateleira dissipadora',3.55*Z,1.05,1.56,.038,R.head,axis=Z)
    f=V((-9,1.51,4.84))
    pipe('Polímero',f,(0,1.51,4.84),.076,R.zinc)
    for x in (-8,-6,-4,-3):
        box('Sela de dosagem',(x,1.51,4.793),(.08,.12,.023),R.head)
    cyl('Medidor',f+1.48*X,.083,.24,R.motor,X)
    cyl('Registro',f+.73*X,.069,.13,R.head,X)
    pipe('Fuso',f+.73*X,f+.73*X+.22*Z,.027,R.steel)
    wheel(f+.73*X+.22*Z,.11)
    for x in (-.8,-.4,0):
        pipe('Dosador',(x,1.51,4.84),(x,1.23,4.14),.039,R.zinc)
    R.conexao('floculante',f,-X,.065,'água')
    R.conexao('alimentacao',p-9*X,-X,.304)

def drive():
    R.usar('Acionamento')
    for z,r,h,m in [(4.89,.74,.10,R.dark),(5.08,.66,.28,R.gearbox),
                    (5.26,.685,.08,R.iron),(5.37,.51,.14,R.head),
                    (5.51,.38,.14,R.gearbox)]:
        cyl('Coroa de acionamento',z*Z,r,h,m,faces=96,bevel=.012)
    R.anel_parafusos(4.84*Z,Z,.702,24,.033,.10)
    R.anel_parafusos(5.22*Z,Z,.61,24,.031,.08)
    for i in range(32):
        a = tau*i/32
        box('Nervura',.667*radial(a)+5.08*Z,(.072,.028,.28),R.gearbox,.004,Q(Z,a))
    p=.88*X
    box('Berço do pinhão',p+5.065*Z,(.54,.58,.45),R.gearbox,.045)
    cyl('Planetário',p+5.43*Z,.224,.28,R.head)
    motor(p+5.57*Z,.73)
    for s in [-1,1]:
        a=.49*s*Y
        cyl('Base hidráulica',a+5.355*Z,.134,.11,R.dark)
        cyl('Elevador de rastelos',a+5.855*Z,.093,.89,R.paint)
        for z in (5.46,6.28):
            cyl('Gaxeta',a+z*Z,.109,.078,R.iron)
        cyl('Haste cromada',a+6.446*Z,.055,.26,R.steel)
        u=a+5.59*Z
        for v in [V((-.72,s*.49,5.54)),V((-.93,s*.49,4.5)),V((-1.08+.07*s,-1.59,4.5)),V((-1.08+.07*s,-1.59,5.26))]:
            pipe('Flexível',u,v,.028,R.rub)
            u=v
    box('Travessa guiada',6.64*Z,(.29,1.25,.14),R.head)
    cyl('Coluna guiada',6.095*Z,.127,1.03,R.steel)
    p=V((-1.15,-1.72,4.84))
    box('Reservatório hidráulico',p+.225*Z,(.77,.55,.45),R.paint,.023)
    motor(p+.45*Z,.51)
    p=V((.61,-1.99,5.67))
    box('Indicador de torque',p,(.44,.29,.53),R.head,.018)
    cyl('Mostrador',p-.149*Y,.157,.028,R.white,Y)
    pipe('Ponteiro',p-.167*Y,p-.167*Y+.09*Z+.075*X,.012,R.dark)
    for i in range(11):
        a=i*pi/10
        d=X*cos(a)+Z*sin(a)
        pipe('Escala',p-.165*Y+.12*d,p-.165*Y+.14*d,.008,R.dark)

def knife(p,d,sense=1):
    up=sense*Z
    cyl('Guilhotina',p,d*.78,.116,R.head,X)
    for s in [-1,1]:
        flange('Contraflange',p+s*.08*X,X,d,d*1.56,.044,R.iron,8,.018)
        pipe('Guia',p+s*d*.56*Y,p+s*d*.56*Y+2.36*d*up,.032,R.head)
    box('Travessa do castelo',p+2.36*d*up,(.11,1.29*d,.055),R.head)
    pipe('Fuso',p,p+2.69*d*up,.029,R.steel)
    wheel(p+2.69*d*up,.69*d)

def underflow():
    R.usar('Underflow')
    R.usar('União do cone')
    pipe('Pescoço do cone',2.16*Z,1.91*Z,.28,R.iron,.03)
    R.usar('Underflow')
    flange('Garganta',2.11*Z,Z,.28,.41,.07,R.head,8)
    a=1.91*Z
    for b in (1.36*X+1.91*Z,2.62*X+.65*Z,7.83*X+.65*Z):
        pipe('Sucção',a,b,.28,R.paint,.03)
        cyl('Joelho revestido',a,.158,.29,R.iron,(b-a).normalized()-Z)
        a=b
    knife(.62*X+1.91*Z,.28,-1)
    knife(7.15*X+.65*Z,.28)
    w=1.05*X+1.91*Z
    pipe('Lavagem',w,w-.65*Y,.09,R.zinc)
    cyl('Válvula de esfera',w-.38*Y,.082,.16,R.head,Y)
    pipe('Alavanca',w-.38*Y,w-.57*Y+.17*Z,.037,R.yellow)
    R.conexao('lavagem',w-.65*Y,-Y,.08,'água')
    for x in [3.6,7.66]:
        flange('Junta de polpa',(x,0,.65),X,.28,.43,.071,R.iron,10)
    for x in [3.04,4.74,6.69]:
        box('Bloco de apoio',(x,0,.235),(.45,.64,.47),R.con)
        box('Calço',(x,0,.49),(.3,.32,.04),R.rub)
    box('Radier comum',(8.4,0,.082),(1.94,1.38,.164),R.con,.018)
    for y in [-.43,.43]:
        R.perfil('Chassi',(7.54,y,.244),(9.26,y,.244),'I',.16,.16,.014,R.dark)
        for x in (7.65,8.16,8.65,9.15):
            R.parafuso((x,y+.051,.164),Z,.024,.016)
    box('Mesa comum',(8.4,0,.34),(1.72,1.04,.032),R.head)
    p=V((7.995,0,.65))
    cyl('Voluta',p,.293,.33,R.motor,X,bevel=.02)
    flange('Tampa da bomba',p-.165*X,X,.28,.61,.048,R.head,12,.02)
    cyl('Selo',p+.234*X,.153,.14,R.head,X)
    cyl('Proteção de acoplamento',p+.395*X,.126,.19,R.yellow,X)
    box('Mesa do motor',p+.808*X-.249*Z,(.76,.466,.09),R.head)
    box('Redutor coaxial',p+.401*X-.023*Z,(.18,.296,.392),R.gearbox,.027)
    box('Pé do redutor',p+.401*X-.254*Z,(.18,.315,.08),R.head)
    cyl('Motor',p+.82*X,.205,.66,R.motor,X,bevel=.016)
    for i in range(24):
        a = tau*i/24
        box('Aleta de refrigeração',p+.79*X+.218*(Y*cos(a)+Z*sin(a)),(.48,.032,.01),R.motor,.002,Q(X,a))
    cyl('Defletor',p+1.12*X,.223,.135,R.motor,X,bevel=.018)
    box('Terminais',p+.8*X+.235*Z,(.188,.178,.103),R.motor)
    a=p+.23*X
    pipe('Selagem',a,a+.66*Y,.034,R.zinc)
    R.conexao('selagem',a+.66*Y,Y,.025,'água')
    b=p-.22*Y+.59*Z
    pipe('Recalque',p-.22*Y,b,.185,R.motor)
    for j in range(1,17):
        t=j*pi/32
        c=p-.22*Y+.59*Z+.28*((1-cos(t))*X+sin(t)*Z)
        pipe('Curva de recalque',b,c,.185,R.motor)
        b=c
    out=V((9.215,-.22,1.52))
    pipe('Recalque flangeado',b,out,.185,R.motor,.015)
    cyl('Retenção',b+.18*X,.149,.195,R.head,X)
    knife(b+.51*X,.185)
    for a in [b+.32*X,p+.23*X+.43*Y]:
        pipe('Tomada',a,a+.28*Z,.023,R.zinc)
        cyl('Manômetro',a+.28*Z,.069,.06,R.head,Y)
        cyl('Dial',a+.28*Z-.032*Y,.06,.009,R.white,Y)
        pipe('Agulha',a+.28*Z-.038*Y,a+.31*Z-.038*Y-.03*X,.008,R.dark)
    R.perfil('Suporte de recalque',(9.05,-.54,.164),(9.05,-.54,1.38),'H',.09,.09,.009,R.dark)
    box('Sela',(9.05,-.38,1.398),(.11,.42,.046),R.iron)
    R.tube('Abraçadeira',(9.05,-.22,1.52),.093,.103,.062,R.zinc,axis=X)
    flange('Saída de lodo',out-.02*X,X,.185,.315,.04,R.steel,8,.02)
    R.conexao('underflow',out,X,.155)

if __name__ == '__main__':
    R.reset()
    foundations()
    fixed=set(bpy.data.objects)
    basin()
    rakes()
    bridge()
    drive()
    # Elevação rígida da superestrutura. Os filhos acompanham o pivô.
    for o in set(bpy.data.objects)-fixed:
        if not o.parent:
            o.location.z+=LIFT
    underflow()
    R.vazio('CAM_escala',(6.85,-6.09,0),'Referências')
    R.close('a',(0,0,6.66),(.47,-1,.83),8.0)
    R.close('b',(0,0,3.39),(.29,-1,.49),18.7,['Parede','Água','Ponte','Acesso','Acionamento','Poço'])
    finish()
