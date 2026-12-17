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
    test = R.verificar()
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

def basin():
    R.usar('Base')
    for i in range(16):
        a = tau*(i+.5)/16
        p = radial(a)*7.86
        q = Q(Z,a)
        box('Sapata',p+.14*Z,(.86,.75,.28),R.con,.025,q)
        box('Placa de pé',p+.305*Z,(.54,.51,.05),R.iron,.005,q)
        R.anel_parafusos(p+.28*Z,Z,.226,6,.035,.05)
        R.perfil('Pilar',p+.33*Z,p+1.9*Z,'H',.28,.34,.023,R.dark,a)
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
    R.usar('Água')
    m = water()
    cyl('Decantação',4.009*Z,8.04,.04,m,faces=256)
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
            box('Lâmina inclinada',point(x,0,.173),(.868,.043,.282),R.yellow,.006,
                q @ Q(Y,-.1435) @ Q(Z,-.44))
            box('Rodo',point(x,0,.043),(.87,.054,.057),R.rub,.004,q @ Q(Y,-.1435) @ Q(Z,-.44))

def bridge():
    R.usar('Ponte')
    top = 4.84
    for s in [-1,1]:
        for x in [-8.24,8.24]:
            box('Apoio de ponte',(x,s*.77,4.25),(.69,.23,.096),R.head)
        y = s*.77
        for z in [4.38,4.722]:
            R.perfil('Banzo',(-8.97,y,z),(8.64,y,z),'I',.15,.16,.012,R.dark)
        for i in range(22):
            x = -8.97+i*.8
            for j in [0,1]:
                pipe('Treliça',(x+.8*j,y,4.46),(x+.4,y,4.642),.062,R.zinc)
            box('Nó',(x,y,4.55),(.092,.126,.185),R.gearbox)
        if s<0:
            R.guarda_corpo((-8.30,y,top),(-1.36,y,top))
            R.guarda_corpo((1.36,y,top),(8.63,y,top))
            R.guarda_corpo((-1.36,-1.64,top),(1.36,-1.64,top))
            for x in [-1.36,1.36]:
                R.guarda_corpo((x,y,top),(x,-1.64,top))
            R.grade((0,-1.225,top),2.72,.83)
            for x in [-1.31,0,1.31]:
                R.perfil('Balanço',(x,-.845,4.72),(x,-1.65,4.72),'I',.13,.16,.012,R.dark)
        else:
            R.guarda_corpo((-8.97,y,top),(8.63,y,top))
        end = 8.64 if s>0 else 8.97
        R.grade((s*(end+.85)/2,0,top),end-.85,1.62)
        R.perfil('Travesseiro',(s*.79,-.77,4.68),(s*.79,.77,4.68),'I',.16,.24,.015,R.head)
    for x in range(-8,9):
        if x:
            R.perfil('Transversina',(x,-.695,4.735),(x,.695,4.735),'I',.087,.13,.01,R.dark)
    R.guarda_corpo((8.62,-.77,top),(8.62,.77,top))
    R.guarda_corpo((-8.95,.77,top),(-8.95,-.77,top))
    box('Placa da coroa',(0,0,4.82),(1.7,1.62,.04),R.iron)
    R.usar('Acesso')
    R.marinheiro((-8.64,-.89,0),top,.56)
    R.perfil('Coluna de acesso',(-8.92,-.77,0),(-8.92,-.77,4.30),'I',.105,.115,.01,R.iron)
    for z in [1.1,2.8,4.36]:
        pipe('Enrijecedor',(-8.92,-.803,z),(-8.92,-.89,z),.046,R.iron)
        pipe('Enrijecedor',(-8.92,-.835,z),(-8.36,-.835,z),.06,R.iron)
    R.usar('Poço')
    R.tube('Poço de alimentação',3.73*Z,1.56,1.60,1.1,R.gearbox,axis=Z)
    for z in [3.20,4.28]:
        flange('Flange do poço',z*Z,Z,3.08,3.34,.048,R.head,24,.027)
    for x in [-1.37,1.37]:
        for y in [-.77,.77]:
            pipe('Estai',(x,y,4.18),(x,y,4.38),.074,R.iron)
    p = 1.13*Y+5.21*Z
    pipe('Polpa bruta',p-9*X,p-.38*X,.34,R.paint,.018)
    for x in [-8.97,-5.5,-1.95]:
        flange('Junta',p+x*X,X,.34,.525,.06,R.iron,12)
    for x in [-8,-6,-4,-2]:
        R.perfil('Consolo',(x,.77,4.72),(x,1.39,4.72),'U',.10,.128,.01,R.dark)
        box('Berço',(x,1.13,4.904),(.14,.29,.24),R.head)
        flange('Cinta',p+x*X,X,.34,.372,.096,R.zinc)
    v = []
    for i in range(25):
        a = pi*i/48
        c = p-.38*X+.38*(sin(a)*X+(cos(a)-1)*Z)
        for j in range(40):
            t = tau*j/40
            v.append(c+.17*(cos(t)*Y+sin(t)*(sin(a)*X+cos(a)*Z)))
    R.mesh('Curva 90°',v,R.strip(40,25,False),R.paint,b=0)
    pipe('Entrada tangencial',(0,1.13,4.83),(0,1.13,3.67),.34,R.paint,.018)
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
    motor(5.58*Z,1.08)

def underflow():
    R.usar('Underflow')
    pipe('Pescoço do cone',.66*Z,.51*Z,.28,R.iron,.03)
    flange('Garganta',.625*Z,Z,.28,.41,.07,R.head,8)
    cyl('Cotovelo revestido',.51*Z,.152,.293,R.iron,Y)
    pipe('Sucção',.51*Z,7.83*X+.51*Z,.28,R.paint,.03)
    for x in [.48,3.6,7.66]:
        flange('Junta de polpa',(x,0,.51),X,.28,.43,.071,R.iron,10)
    for x in [1.38,4.74,6.69]:
        box('Bloco de apoio',(x,0,.165),(.45,.64,.33),R.con)
        box('Calço',(x,0,.35),(.3,.32,.04),R.rub)
    box('Base da bomba',(7.995,0,.084),(.94,1.27,.168),R.con,.018)
    box('Chassi',(7.995,0,.20),(.86,1.15,.064),R.dark)
    p = V((7.995,0,.51))
    cyl('Voluta',p,.293,.33,R.motor,X,bevel=.02)
    flange('Tampa da bomba',p-.165*X,X,.28,.61,.048,R.head,12,.02)
    cyl('Selo',p+.234*X,.153,.14,R.head,X)
    cyl('Proteção de acoplamento',p+.395*X,.126,.19,R.yellow,X)
    box('Mesa do motor',p+.808*X-.241*Z,(.76,.466,.074),R.head)
    for x in [8.53,9.06]:
        box('Pedestal',(x,0,.116),(.16,.46,.232),R.con)
    cyl('Motor',p+.82*X,.205,.66,R.motor,X,bevel=.016)
    for i in range(24):
        a = tau*i/24
        box('Aleta de refrigeração',p+.79*X+.218*(Y*cos(a)+Z*sin(a)),(.48,.032,.01),R.motor,.002,Q(X,a))
    cyl('Defletor',p+1.12*X,.223,.135,R.motor,X,bevel=.018)
    box('Terminais',p+.8*X+.235*Z,(.188,.178,.103),R.motor)
    out = p-.46*Y+.176*Z
    pipe('Recalque',p+.176*Z,out,.185,R.motor)
    cyl('Cotovelo',out,.097,.19,R.motor,Z)
    pipe('Recalque flangeado',out,out+1.22*X,.185,R.motor,.015)
    flange('Saída de lodo',out+1.20*X,X,.185,.315,.04,R.steel,8,.02)
    R.conexao('underflow',out+1.22*X,X,.155)

if __name__ == '__main__':
    R.reset()
    basin()
    rakes()
    bridge()
    drive()
    underflow()
    R.vazio('CAM_escala',(6.85,-6.09,0),'Referências')
    R.close('a',(0,0,4.86),(.47,-1,.83),8.0)
    R.close('b',(0,0,1.89),(.29,-1,.49),18.7,['Parede','Água','Ponte','Acesso','Acionamento','Poço'])
    finish()
