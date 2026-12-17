"""Poço de bombeamento. Gerar sem argumentos. Para renderizar com corte:
blender -b --factory-startup --python-exit-code 1 --python scripts/equipamentos/caixa_bombas.py -- equipamentos/caixa_bombas.blend renders/caixa_bombas/r01
"""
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
    check = R.verificar([('Girante','Guarda')],piso=piso)
    print(check)
    assert not any(check.values())
    import bpy
    pts = [o.matrix_world@V(v) for o in bpy.context.scene.objects
           if o.type=='MESH' for v in o.bound_box]
    print('Limites',[(min(c),max(c)) for c in zip(*pts)])
    R.salvar(here.parents[2]/'equipamentos'/here.with_suffix('.blend').name)


# No render da biblioteca o plano em Z=0 cobriria as bombas. Rebaixar
# somente o plano de estúdio e remover duas paredes em vistas de corte.
if '--' in sys.argv:
    import bpy, runpy
    @bpy.app.handlers.persistent
    def section(scene, *args):
        for o in scene.objects:
            if o.type=='MESH' and o.active_material and o.active_material.name=='Piso':
                o.location.z = -1.781
        for name in ('Frente','Lateral'):
            bpy.data.collections[name].hide_render = '04_topo' not in scene.render.filepath
    bpy.app.handlers.render_pre.append(section)
    try:
        runpy.run_path(str(here.parents[1]/'lib'/'render_equip.py'))
    finally:
        bpy.app.handlers.render_pre.remove(section)
    sys.exit(0)

R.reset()
R.usar('Base')
box('Radier',(0,0,-1.65),(5.30,3.96,.26),R.con,.018)
for s in (-1,1):
    R.usar('Frente' if s<0 else 'Base')
    box('Parede longa',(0,s*1.88,-.70),(5.30,.20,1.64),R.con,.012)
    R.usar('Lateral' if s>0 else 'Base')
    box('Parede lateral',(s*2.55,0,-.70),(.20,3.56,1.64),R.con,.012)

def rail(a,b):
    a,b = V(a),V(b)
    R.guarda_corpo(a,b,rodape=True)
    for j in range(int((a-b).length/1.3)+2):
        p = a.lerp(b,j/(int((a-b).length/1.3)+1))
        box('Platina',p+.006*Z,(.145,.145,.012),R.dark,.003)
        for s in (-1,1):
            bolt(p+.012*Z+.047*s*(X+Y),-Z,.012,.08)

R.usar('Frente')
rail((-2.55,-1.88,.12),(2.55,-1.88,.12))
R.usar('Lateral')
rail((2.55,-1.79,.12),(2.55,1.79,.12))
R.usar('Base')
rail((-2.55,1.88,.12),(.42,1.88,.12))
rail((1.18,1.88,.12),(2.55,1.88,.12))
for s in (-1,1):
    rail((-2.55,.46*s,.12),(-2.55,1.79*s,.12))
R.marinheiro((.8,1.56,-1.52),1.64,.58,gaiola=False)
for x in (.51,1.09):
    for z in (-1.26,.02):
        pipe('Suporte',(x,1.56,z),(x,1.78,z),.043,R.dark)
    pipe('Pega-mão',(x,1.56,1.22),(.42 if x<.8 else 1.18,1.88,1.22),.05,R.railpaint)
box('Passo',(.8,1.67,.101),(.64,.22,.038),R.zinc)
box('Ralo',(1.24,-1.425,-1.515),(1.42,.29,.01),R.rub)
R.grade((1.24,-1.425,-1.49),1.41,.28,.02,.025,R.iron,giro=0)

# Cuba soldada e revestimento interno em placas.
R.usar('Caixa')
cx = -1.47
box('Berço da caixa',(cx,0,-1.42),(1.79,2.93,.20),R.con,.012)
box('Fundo',(cx,0,-1.29),(1.63,2.79,.06),R.head)
box('Fundo revestido',(cx,0,-1.244),(1.56,2.72,.032),R.rub)
for s in (-1,1):
    box('Parede',(cx+.79*s,0,-.32),(.02,2.76,1.88),R.paint)
    box('Forro',(cx+.767*s,0,-.32),(.026,2.72,1.88),R.rub)
    box('Testeira',(cx,1.37*s,-.32),(1.56,.02,1.88),R.paint)
    box('Forro',(cx,1.347*s,-.32),(1.508,.026,1.88),R.rub)
    for z in (-1.18,-.27,.59):
        box('Cinta',(cx+.832*s,0,z),(.064,2.89,.067),R.head)
        box('Cinta',(cx,1.412*s,z),(1.60,.064,.067),R.head)
    for y in (-1.30,0,1.30):
        for lo,hi in ((-1.147,-.303),(-.237,.557)):
            R.perfil('Enrijecedor',(cx+s*.831,y,lo),(cx+s*.831,y,hi),'U',.062,.07,.008,R.head)
    for x in (-.55,0,.55):
        for lo,hi in ((-1.147,-.303),(-.237,.557)):
            R.perfil('Enrijecedor',(cx+x,s*1.411,lo),(cx+x,s*1.411,hi),'U',.07,.062,.008,R.head)
    box('Borda',(cx+.784*s,0,.635),(.13,2.89,.03),R.gearbox)
    box('Borda',(cx,s*1.377,.635),(1.44,.136,.03),R.gearbox)
    for j in range(11):
        bolt((cx+.819*s,-1.32+.264*j,.65),-Z,.016,.034)
    box('Travessa de tampa',(cx,.5*s,.60),(1.56,.059,.057),R.head)
    R.grade((cx,.922*s,.66),1.43,.864,.032,.032)
    box('Arremate',(cx,.49*s,.642),(1.444,.027,.036),R.zinc)
box('Polpa',(cx,0,.235),(1.508,2.668,.01),R.slurry)
R.conexao('entrada',(-1.86,0,.66),Z,.44)

# Linha de diluição sobre a borda do lado oposto à calha.
xw = -.95
pipe('Água',(xw,.26,.398),(xw,.26,.88),.09,R.motor,.008)
bend('Curva de água',V((xw,.26,.88)),Z,Y,.135,.09,R.motor)
pipe('Água',(xw,.395,1.015),(xw,1.52,1.015),.09,R.motor,.008)
for y in (.62,1.34):
    box('Suporte',(xw,y,.813),(.068,.06,.314),R.head)
    fl('Abraçadeira',(xw,y,1.015),Y,.09,.107,.034,R.zinc)
gate('Volante de diluição',V((xw,.98,1.015)),Y,Z,.074)
fl('Entrada de água',(xw,1.51,1.015),Y,.074,.17,.02,R.head)
R.conexao('agua',(xw,1.52,1.015),Y,.074,'água')


def pair(p,u,d,outer,n=8):
    for s in (-1,1):
        fl('Flange',p+s*.015*u,u,d,outer,.026,R.head)
    fl('Junta',p,u,d,outer-.01,.004,R.rub)
    R.anel_parafusos(p-.028*u,u,(d+outer)*.25,n,.016,.056,.5)


def gauge(p):
    u = (X-.78*Y).normalized()
    v = Z.cross(u)
    pipe('Tomada',p,p+.135*X,.024,R.steel)
    p = p+.135*X
    pipe('Sifão',p,p+.107*Z,.018,R.iron)
    cyl('Registro',p+.04*Z,.021,.05,R.zinc,faces=6)
    h = p+.17*Z
    cyl('Manômetro',h,.083,.054,R.iron,u)
    fl('Aro',h+.028*u,u,.143,.166,.012,R.steel)
    cyl('Mostrador',h+.028*u,.072,.004,R.white,u)
    for i in range(21):
        a = (i-10)*pi*.074
        r = sin(a)*v+cos(a)*Z
        pipe('Escala',h+.032*u+(.048 if i%5==0 else .055)*r,
             h+.032*u+.064*r,.003,R.pu if i>16 else R.dark,faces=8)
    pipe('Ponteiro',h+.035*u,h+.035*u+.026*v+.038*Z,.006,R.pu)
    cyl('Pino',h+.035*u,.008,.011,R.dark,u)


def casing(c):
    # Espiral crescente, duas metades fundidas e ressalto junto à linha de junta.
    n = 96
    for side in (-1,1):
        rows = [(.002,.171,0),(.126,.171,0),(.131,.217,0),(.103,.248,.72),
                (.065,.273,1),(.025,.273,1),(.025,.314,1),(.002,.314,1)]
        verts,faces = [],[]
        for i in range(n+1):
            t = i/n
            r = -cos(2*pi*t)*Y+sin(2*pi*t)*Z
            for j,(x,r0,f) in enumerate(rows):
                verts.append(c+side*x*X+(r0+.079*t*f)*r)
                if i:
                    k = 8*i+j
                    l = 8*i+(j+1)%8
                    faces.append((k-8,l-8,l,k))
        faces.extend([tuple(range(8)),tuple(range(n*8,n*8+8))[::-1]])
        R.mesh('Meia voluta',verts,faces if side<0 else [f[::-1] for f in faces],R.paint,b=.003)
    for i in range(14):
        t = (i+.5)/14
        if t<.13:
            continue
        r = -cos(2*pi*t)*Y+sin(2*pi*t)*Z
        bolt(c-.025*X+(.294+.079*t)*r,X,.021,.05)
    for s in (-1,1):
        fl('Tampa de inspeção',c+s*.122*X,X,.18,.438,.05,R.head)
        R.anel_parafusos(c+s*.147*X,-s*X,.192,12,.018,.054,.5)
        R.cone('Cubo fundido',c+s*.17*X,.163,.104,.066,R.paint,s*X)
    pipe('Bocal tangente',c-.27*Y,c-.27*Y+.39*Z,.156,R.paint)
    pair(c-.27*Y+.39*Z,Z,.156,.256)


def drive(c,tag):
    R.usar('Acionamento')
    box('Fundação',c+.89*X-.65*Z,(2.29,.86,.18),R.con,.014)
    for s in (-1,1):
        y = s*.30*Y
        R.perfil('Longarina',c-.188*X+y-.504*Z,c+1.975*X+y-.504*Z,'U',.102,.112,.012,R.dark)
        for x in (-.13,.46,.94,1.85):
            if s<0 and x<0:
                continue  # O pé do montante compartilha este chumbador.
            bolt(c+x*X+y-.446*Z,-Z,.026,.181)
    for x,w in ((.342,.655),(1.454,.847)):
        box('Mesa',c+x*X-.426*Z,(w,.68,.044),R.head)
    for x in (.268,.545):
        box('Pedestal',c+x*X-.23*Z,(.088,.293,.35),R.gearbox)
        box('Sapata',c+x*X-.378*Z,(.155,.49,.052),R.bearing)
        for s in (-1,1):
            bolt(c+x*X+s*.2*Y-.352*Z,-Z,.023,.097)
        cyl('Mancal',c+x*X,.15,.098,R.bearing,X)
        cyl('Graxeira',c+x*X+.16*Z,.017,.035,R.steel,faces=6)
    cyl('Porta-mancais',c+.431*X,.124,.445,R.gearbox,X)
    fl('Retentor',c+.648*X,X,.10,.277,.032,R.head,8,.015)
    # Acoplamento direto. Proteção com arcos de reforço.
    R.usar('Guarda')
    h = c+.84*X
    fl('Proteção bipartida',h,X,.324,.345,.336,R.railpaint)
    for x in (-.144,.144):
        fl('Nervura',h+x*X,X,.344,.36,.022,R.yellow)
    for t in (-1,1):
        for z in (-.007,.007):
            box('Aba de fechamento',h+t*.189*Y+z*Z,(.324,.037,.013),R.railpaint,.002)
        for x in (-.108,0,.108):
            bolt(h+t*.192*Y+.0135*Z+x*X,-Z,.012,.027)
    # Reforços longitudinais estampados no guarda-acoplamento.
    for j in range(1,8):
        a = pi*j/8
        box('Friso',h+.174*(cos(a)*Y+sin(a)*Z),(.261,.008,.014),
            R.railpaint,.003,Q(X,a))
    for s in (-1,1):
        box('Pé da guarda',h+s*.135*Y-.255*Z,(.06,.03,.298),R.railpaint)
        box('Apoio da guarda',c+(.631 if s<0 else 1.067)*X+s*.135*Y-.388*Z,(.121,.095,.032),R.dark)
        box('Ponte',h+s*.135*Y-.397*Z,(.40,.075,.014),R.dark)
    R.usar('Acionamento')
    m = c+1.46*X
    cyl('Estator',m,.232,.683,R.motor,X)
    for i in range(36):
        t = i*pi/18
        box('Aleta',m+.244*(cos(t)*Y+sin(t)*Z),(.62,.034,.009),R.motor,.003,Q(X,t))
    for s in (-1,1):
        cyl('Escudo',m+s*.365*X,.252,.052,R.motor,X)
        R.anel_parafusos(m+s*.39*X,-s*X,.21,10,.014,.052)
        for t in (-1,1):
            p = m+s*.239*X+t*.171*Y
            box('Pé do motor',p-.273*Z,(.134,.094,.206),R.motor)
            box('Base do motor',p+t*.038*Y-.385*Z,(.164,.152,.038),R.motor)
            bolt(p+t*.088*Y-.366*Z,-Z,.02,.083)
    cyl('Tampa dianteira',m-.412*X,.153,.046,R.motor,X)
    cyl('Ventilador',m+.456*X,.249,.131,R.motor,X,bevel=.02)
    cyl('Tela escura',m+.523*X,.209,.009,R.bearing,X)
    for i in range(1,10):
        fl('Aro da tela',m+.53*X,X,i*.042-.007,i*.042,.008,R.zinc)
    for i in range(8):
        pipe('Raio da tela',m+.535*X,m+.535*X+.21*(Q(X,i*pi/4)@Y),.008,R.zinc)
    cyl('Cubo da tela',m+.535*X,.04,.018,R.motor,X)
    box('Caixa de ligação',m+.293*Z,(.24,.228,.135),R.motor,.015)
    box('Tampa de bornes',m+.369*Z,(.26,.248,.021),R.head)
    label = m-.046*X-.119*Y+.30*Z
    box('Plaqueta de identificação',label,(.126,.010,.078),R.steel,.003)
    box('Campo gravado',label-.006*Y,(.100,.002,.063),R.dark,.001)
    for j,w in enumerate((.105,.137,.117,.083)):
        box('Gravação',label+(-.042+w*.3)*X-.0075*Y+(.021-.014*j)*Z,
            (.6*w,.001,.004),R.zinc,.0002)
    for s in (-1,1):
        cyl('Rebite',label+s*.056*X-.006*Y,.004,.004,R.iron,Y,16,.0007)
    # Eletroduto pela face dianteira até o piso, fora da sapata e do ralo.
    a = m+.072*X+.29*Z
    cyl('Prensa-cabo',a-.141*Y,.037,.055,R.iron,Y,faces=6)
    pipe('Luva',a-.165*Y,a-.208*Y,.049,R.zinc)
    pipe('Flexível',a-.208*Y,a-.341*Y,.042,R.rub)
    bend('Curva de eletroduto',a-.341*Y,-Y,-Z,.15,.042,R.rub)
    b = m+.072*X-.491*Y
    pipe('Eletroduto',b+.14*Z,b-.68*Z,.042,R.rub)
    for j in range(6):
        cyl('Anel',a-(.210+.024*j)*Y,.023,.008,R.bearing,Y,20,.001)
    for j in range(10):
        t = j*pi/20
        cyl('Anel',b+.14*Z+.15*((1-sin(t))*Y+cos(t)*Z),.023,.008,
            R.bearing,-cos(t)*Y-sin(t)*Z,20,.001)
    for j in range(34):
        cyl('Anel',b+(.137-.024*j)*Z,.023,.008,R.bearing,Z,20,.001)
    cyl('Bucha de piso',b-.694*Z,.041,.078,R.iron,Z,8)
    cyl('Vedação',b-.735*Z,.056,.010,R.rub,Z)
    R.usar('Girante',R.vazio('Rotor '+tag,c,'Girante'))
    pipe('Eixo',c,c+1.44*X,.083,R.steel)
    cyl('Luva elástica',h,.101,.184,R.rub,X)
    for s in (-1,1):
        cyl('Meia luva',h+s*.08*X,.121,.039,R.steel,X)
        cyl('Disco do rotor',c+s*.048*X,.164,.014,R.pu,X)
    for j in range(5):
        r = Q(X,j*2*pi/5)@Y
        pipe('Pá',c+.036*r,c+.141*r+.045*X.cross(r),.026,R.pu)
    R.usar('Fixo')


for s,tag in ((-1,'A'),(1,'B')):
    c = V((.25,s*.72,-.78))
    R.usar('Fixo')
    casing(c)
    drive(c,tag)
    pipe('Sucção',c-.935*X,c-.19*X,.194,R.paint)
    pair(c-.823*X,X,.194,.317)
    pair(c-.256*X,X,.194,.317)
    gate('Volante sucção '+tag,c-.618*X,X,Z,.17)
    p = c-.27*Y
    pipe('Recalque',p+.39*Z,p+1.12*Z,.142,R.paint)
    gate('Volante recalque '+tag,p+.614*Z,Z,X,.125)
    gauge(p+.883*Z)
    pair(p+1.036*Z,Z,.142,.237)
    bend('Curva de recalque',p+1.12*Z,Z,-s*Y,.21,.142,R.paint)
    pair(p+1.33*Z-s*.329*Y,Y,.142,.228)
    # Tubos presos por abraçadeiras a montantes independentes.
    b = p-.167*X-.03*Y
    R.perfil('Montante',b-.426*Z,b+1.00*Z,'U',.064,.068,.008,R.dark)
    box('Base de apoio',b+.045*X-.436*Z,(.155,.115,.024),R.head)
    bolt(b+.088*X-.424*Z,-Z,.021,.206)
    pipe('Braço',b+.956*Z,p+.956*Z,.048,R.dark)
    fl('Abraçadeira',p+.956*Z,Z,.142,.159,.046,R.zinc)

p = V((.25,-.27,.55))
pipe('Coletor',p-.51*Y,p+.51*Y,.142,R.paint)
cyl('Tê',p,.101,.375,R.head,Y)
pipe('Saída',p,p+.38*Z,.206,R.paint,.013)
fl('Recalque comum',p+.363*Z,Z,.18,.32,.034,R.head,8,.021)
R.conexao('recalque',p+.38*Z,Z,.18)
R.vazio('CAM_escala',(3.07,-.24,-1.78),'Referências')
R.close('a',(.91,-.82,-.63),(.37,-1,.46),3.72)['luz']=(.31,-2.46,1.27)
R.close('b',(-.95,-.02,.27),(.75,-.64,1.8),5.30)['luz']=(-.16,-1.47,1.44)
finish(-1.78)
