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
    cyl('Polpa em lixiviação',6.966*Z,2.976,.04,R.slurry,faces=192)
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
        R.guarda_corpo((s*.86,-3.28,top),(s*.86,3.1,top))
        R.grade((s*.659,-.09,top),6.42,.46,giro=pi/2)
        end = 3.12 if s>0 else 3.3
        R.grade((0,s*(end+.47)/2,top),end-.47,.86,giro=pi/2)
        for yy in [1.76,end-.075]:
            R.perfil('Travessa',(-.73,s*yy,7.55),(.73,s*yy,7.55),'I',.092,.14,.01,R.dark)
        for t in [-1,1]:
            box('Chapa de apoio',(s*.81,t*2.89,7.355),(.27,.26,.03),R.iron)
        R.perfil('Travessa',(-.8,s*.47,7.52),(.8,s*.47,7.52),'I',.10,.2,.011,R.dark)
    R.guarda_corpo((-.86,3.1,top),(.86,3.1,top))
    R.usar('Acesso')
    R.marinheiro((0,-3.35,0),top,.64)
    for s in [-1,1]:
        R.guarda_corpo((s*.35,-3.28,top),(s*.86,-3.28,top))
        for z in [1.1,3.15,5.1,7.1]:
            R.perfil('Console',(s*.32,-3.35,z),(s*.32,-2.98,z),'U',.06,.085,.008,R.dark)
    R.usar('Acionamento')
    flange('Base anular',(0,0,7.66),Z,.29,1.04,.08,R.iron,16,.026)
    for z,r,h,m in [(7.81,.33,.22,R.head),(8.07,.415,.30,R.gearbox),(8.25,.36,.06,R.head)]:
        cyl('Redutor planetário',Z*z,r,h,m,bevel=.014)
    flange('União',8.08*Z,Z,.82,.96,.064,R.dark,16)
    motor(8.28*Z)
    R.usar('Girante',R.vazio(nome+'_Agitador',7.70*Z,'Girante'))
    cyl('Árvore',4.28*Z,.088,6.84,R.steel)
    flange('Acoplamento',7.21*Z,Z,.175,.41,.10,R.iron,8)
    for j,z in enumerate([1.18,4.37]):
        cyl('Cubo',z*Z,.195,.36,R.head)
        flange('Retentor',(z+.18)*Z,Z,.175,.414,.04,R.iron,8)
        for i in range(3):
            hydrofoil(z,i*tau/3+j*pi/3)
    R.usar('Transferência')
    for s, name in [(-1,'entrada'),(1,'saida')]:
        x0,x1 = (2.47,3.35) if s<0 else (2.43,3.65)
        p = s*(x0+x1)/2*X
        length = x1-x0
        pitch = .045
        z = 6.83 if s>0 else 6.92
        for y0 in [-.25,.25]:
            box('Calha | lateral',p+y0*Y+7.08*Z,(length,.03,.58),R.paint)
            box('Vedação lateral',(s*2.982,y0,7.07),(.052,.036,.54),R.head)
            box('Aba',p+y0*Y+7.38*Z,(length,.08,.024),R.iron)
        box('Calha | soleira',p+z*Z,(length,.48,.034),R.head,.004,Q(Y,pitch))
        box('Chapa de fechamento',(s*2.982,0,(6.79+z-s*pitch*(2.982-(x0+x1)/2))/2),(.026,.48,z-s*pitch*(2.982-(x0+x1)/2)-6.79),R.head)
        box('Fluxo',p+(z+.072)*Z,(length,.47,.11),R.slurry,.004,Q(Y,pitch))
        R.conexao(prefix+name,(s*x1,0,z+.19-s*pitch*length/2),s*X,.44)
    p = 2.04*X
    for i in range(144):
        a = i*tau/144
        d = p+.45*radial(a)
        box('Tela MPS | barra',d+6.02*Z,(.024,.012,1.82),R.steel,.002,Q(Z,a))
    for z in [5.12,5.56,6.02,6.46,6.78,7.21]:
        flange('Tela | cinta',p+z*Z,Z,.84,.95,.042,R.dark)
    cyl('Fundo de tela',p+5.1*Z,.46,.042,R.iron)
    for s in [-1,1]:
        R.perfil('Berço da peneira',(.88,s*.35,7.42),(3.08,s*.35,7.42),'U',.085,.16,.008,R.dark)
        pipe('Tirante',p+s*.35*Y+.28*X+7.2*Z,p+s*.35*Y+.28*X+7.53*Z,.04,R.zinc)
    cyl('MPS | tampa',p+7.255*Z,.48,.05,R.gearbox)
    R.anel_parafusos(p+7.23*Z,Z,.433,12,.021,.05)
    motor(p+7.28*Z,.55)
    R.usar('Dreno')
    p = .74*Z
    pipe('Bocal',p+2.985*X,p+3.77*X,.19,R.iron,.015)
    for r in [3.03,3.31,3.46,3.75]:
        flange('Flange DN160',p+r*X,X,.19,.34,.04,R.steel,8,.019)
    cyl('Válvula gaveta',p+3.385*X,.146,.11,R.pu,X)
    box('Castelo',(3.385,0,.915),(.105,.232,.27),R.pu,.017)
    pipe('Haste',(3.385,0,1.05),(3.385,0,1.32),.03,R.steel)
    w = V((3.385,0,1.32))
    R.tube('Volante',w,.17,.19,.023,R.railpaint,axis=Z)
    for a in [0,pi/2]:
        pipe('Raio',w-.18*radial(a),w+.18*radial(a),.016,R.railpaint)
    R.conexao(prefix+'dreno',p+3.77*X,X,.16)
    if not prefix:
        R.vazio('CAM_escala',(2.8,-2.74,0),'Referências')
        R.close('a',(1.05,0,7.76),(.97,-.44,.91),7.1)
        R.close('b',(0,0,2.83),(.16,-1,.26),9.35,
                ['Acesso','Costado sul','Polpa','Chicanas frontais'])
    for o in set(bpy.data.objects)-first:
        if not o.parent:
            o.location += V((x,y,0))

if __name__ == '__main__':
    R.reset()
    tanque_cil('CIL',0,0)
    finish()
