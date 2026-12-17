"""Poço de bombeamento. Gerar sem argumentos. Para renderizar com corte:
blender -b --factory-startup --python-exit-code 1 --python scripts/equipamentos/caixa_bombas.py -- equipamentos/caixa_bombas.blend renders/caixa_bombas/r01
"""
from pathlib import Path
from math import sin, cos, pi, atan2, hypot, radians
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
    q = u.to_track_quat('X','Z') if up==Z else Q(Z,atan2(up.y,up.x))@Q(Y,pi/2)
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
    check = R.verificar([('Girante','Guarda'),('Girante','Caixa'),('Girante','Base')],piso=piso)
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
        # Cortar a extensão enterrada junto com o solo nas elevações.
        bpy.data.collections['Subsolo'].hide_render=any(
            k in scene.render.filepath for k in ('02_frente','03_lado'))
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
# Radier com poço de drenagem embutido no canto +Y.
for a,b,c,d in [(-2.65,3.,-1.98,1.46),(-2.65,-2.22,1.46,2.28),
                (-1.40,3.,1.46,2.28),(-2.65,3.,2.28,2.5)]:
    box('Radier',((a+b)/2,(c+d)/2,-1.65),(b-a,d-c,.26),R.con,.006)
sump=V((-1.81,1.87,0))
R.usar('Subsolo')
box('Fundo do poço',sump-2.145*Z,(1.02,1.02,.11),R.con)
for s in (-1,1):
    R.usar('Subsolo')
    box('Poço de piso',sump+s*.46*X-1.935*Z,(.10,1.02,.31),R.con)
    box('Poço de piso',sump+s*.46*Y-1.935*Z,(.82,.10,.31),R.con)
    R.usar('Frente' if s<0 else 'Base')
    if s<0:
        box('Parede longa',(.275,-1.88,-.70),(5.45,.20,1.64),R.con,.012)
    else:
        box('Parede longa',(.175,2.40,-.70),(5.65,.20,1.64),R.con,.012)
    R.usar('Lateral' if s>0 else 'Base')
    box('Parede lateral',(.175+s*2.725,.16 if s<0 else .26,-.70),(.20,4.28 if s<0 else 4.08,1.64),R.con,.012)
    R.usar('Base')
posts=set()
def rail(a,b):
    a,b=V(a),V(b)
    n=int((a-b).length/1.3)+1
    for h in (.55,1.10): pipe('Corrimão',a+h*Z,b+h*Z,.046,R.railpaint)
    R.beam('Rodapé',a+.075*Z,b+.075*Z,.018,.15,R.railpaint)
    for j in range(n+1):
        p=a.lerp(b,j/n)
        key=tuple(round(x,4) for x in p)
        if key in posts: continue
        posts.add(key)
        pipe('Montante',p,p+1.10*Z,.05,R.railpaint)
        box('Platina',p+.006*Z,(.145,.145,.012),R.dark,.003)
        for s in (-1,1): bolt(p+.012*Z+.047*s*(X+Y),-Z,.012,.08)
R.usar('Base')
rail((-2.55,2.40,.12),(.42,2.40,.12))
rail((1.18,2.40,.12),(2.90,2.40,.12))
rail((-2.55,-1.88,.12),(-2.55,2.40,.12))
R.usar('Frente')
rail((-2.55,-1.88,.12),(2.90,-1.88,.12))
R.usar('Lateral')
rail((2.90,-1.88,.12),(2.90,2.40,.12))
R.usar('Base')
R.marinheiro((.8,2.08,-1.52),1.64,.58,gaiola=False)
for x in (.51,1.09):
    for z in (-1.26,.02):
        pipe('Suporte',(x,2.08,z),(x,2.30,z),.043,R.dark)
    pipe('Pega-mão',(x,2.08,1.22),(.42 if x<.8 else 1.18,2.40,1.22),.05,R.railpaint)
box('Passo',(.8,2.19,.101),(.64,.22,.038),R.zinc)
for z in (.67,1.22):
    pipe('Portão automático',(.42,2.36,z),(1.18,2.36,z),.042,R.railpaint)
    cyl('Mola de retorno',(.42,2.38,z),.043,.128,R.iron)
pipe('Batente',(1.15,2.36,.67),(1.15,2.36,1.22),.041,R.railpaint)
# Bomba vertical de limpeza com retorno à caixa.
box('Mesa de drenagem',sump-1.49*Z,(.94,.42,.06),R.head)
for s in (-1,1): R.grade(sump+s*.31*Y-1.482*Z,.82,.20)
R.usar('Subsolo')
cyl('Bomba de piso',sump-1.957*Z,.161,.162,R.paint)
cyl('Coluna enterrada',sump-1.84*Z,.077,.12,R.iron)
R.usar('Base')
cyl('Coluna da bomba',sump-1.65*Z,.077,.26,R.iron)
cyl('Motor vertical',sump-1.25*Z,.145,.42,R.motor)
for a,x,y in R.circle(16,.15):
    box('Aleta vertical',sump+x*X+y*Y-1.25*Z,(.022,.012,.356),R.motor,.002,Q(Z,a))
p=sump-.225*X
R.usar('Subsolo')
pipe('Sucção de piso',sump-1.96*Z,p-1.96*Z,.076,R.head)
pipe('Tubo enterrado',p-1.96*Z,p-1.78*Z,.076,R.head)
R.usar('Base')
pipe('Recalque de piso',p-1.78*Z,p+.728*Z,.076,R.head)
bend('Curva de limpeza',p+.728*Z,Z,-Y,.123,.076,R.head)
pipe('Lavagem',p+.851*Z-.123*Y,p+.851*Z-1.493*Y,.076,R.head)
bend('Bica de limpeza',p+.851*Z-1.493*Y,-Y,-Z,.12,.076,R.head)
pipe('Retorno de piso',p+.731*Z-1.613*Y,p+.384*Z-1.613*Y,.076,R.head,.006)
box('Suporte da lavagem',(-2.035,1.37,.732),(.06,.09,.167),R.iron)

# Cuba soldada e revestimento interno em placas.
R.usar('Caixa')
cx = -1.47
# Tremonha revestida descarrega na canaleta das duas sucções.
def rect(x0,x1,y,z):
    return [(x0,-y,z),(x1,-y,z),(x1,y,z),(x0,y,z)]
top=rect(-2.27,-.67,1.38,.62)
neck=rect(-2.27,-.67,1.38,-.153)
base=rect(-1.125,-.67,1.018,-.90)
for name,a,b in [('Parede',top,neck),('Tremonha',neck,base)]:
    obj=R.mesh(name,a+b,R.strip(4,2,False),R.paint,b=.002)
    obj.modifiers.new('Chapa','SOLIDIFY').thickness=.018
    liner=R.mesh('Forro',[(cx+(x-cx)*.961,y*.978,z) for x,y,z in a+b],R.strip(4,2,False),R.rub,b=.001)
    liner.modifiers.new('Revestimento','SOLIDIFY').thickness=.012
box('Fundo de sucção',(-.8975,0,-.921),(.455,2.036,.042),R.head)
for s in (-1,1):
    for x,h in [(-2.174,-.18),(-.895,-.942)]:
        y=.91*s
        box('Placa do berço',(x,y,-1.492),(.307,.305,.056),R.head)
        R.perfil('Berço da tremonha',(x,y,-1.464),(x,y,h),'H',.138,.15,.014)
        box('Apoio de caixa',(x,y,h),(.18,.221,.039),R.head)
        for t in (-1,1): R.bolt((x+t*.115,y,-1.464),Z,.019,True)
    for z in (-.15,.59):
        box('Cinta',(cx+.832*s,0,z),(.064,2.89,.067),R.head)
        box('Cinta',(cx,1.412*s,z),(1.60,.064,.067),R.head)
    for y in (-1.30,0,1.30):
        R.perfil('Enrijecedor',(cx+s*.831,y,-.117),(cx+s*.831,y,.557),'U',.062,.07,.008,R.head)
    for x in (-.55,0,.55):
        R.perfil('Enrijecedor',(cx+x,s*1.411,-.117),(cx+x,s*1.411,.557),'U',.07,.062,.008,R.head)
    box('Linha de polpa',(cx+.756*s,0,.265),(.009,2.68,.071),R.ore)

    box('Borda',(cx+.784*s,0,.635),(.13,2.89,.03),R.gearbox)
    box('Borda',(cx,s*1.377,.635),(1.44,.136,.03),R.gearbox)
    for j in range(11):
        bolt((cx+.819*s,-1.32+.264*j,.65),-Z,.016,.034)
    box('Travessa de tampa',(cx,.5*s,.60),(1.56,.059,.057),R.head)
    R.grade((cx,.922*s,.66),1.43,.864,.032,.032)
    box('Arremate',(cx,.49*s,.642),(1.444,.027,.036),R.zinc)
verts=[]
for i in range(41):
    for j in range(25):
        x,y=cx+1.524*(j/24-.5),2.688*(i/40-.5)
        r=hypot(x+1.86,y)
        verts.append((x,y,.235+.012*sin(r*39)/(1+r*2)+.003*cos(y*45+x*21)))
R.mesh('Polpa',verts,[(k,k+1,k+26,k+25) for k in range(1000) if k%25!=24],R.slurry,b=0)
for i in range(36):
    a=i*2.4
    r=.173+.045*sin(i)
    cyl('Espuma',(-1.86+r*cos(a),r*sin(a),.241),.008+.006*cos(i),.009,R.ore,Z,10)
pipe('Dreno inferior',(-.87,-1.04,-.826),(-.87,-1.64,-.826),.114,R.head,.007)
R.usar('Fixo')
gate('Volante de dreno',V((-.87,-1.39,-.826)),-Y,Z,.1)
R.conexao('dreno',(-.87,-1.64,-.826),-Y,.1)
pipe('Ladrão',(-1.77,-1.36,.406),(-1.77,-1.69,.406),.219,R.head,.0095)
fl('Transbordo',(-1.77,-1.675,.406),Y,.2,.296,.03,R.head,8,.016)
R.conexao('transbordo',(-1.77,-1.69,.406),-Y,.2)
R.perfil('Haste de nível',(-1.35,1.398,.65),(-1.35,1.398,1.124),'U',.057,.062,.007)
R.perfil('Braço do radar',(-1.35,1.398,1.124),(-1.35,.24,1.124),'U',.058,.062,.007)
cyl('Radar de nível',(-1.35,.24,1.04),.061,.247,R.gearbox)
cyl('Sensor',(-1.35,.24,.914),.078,.032,R.iron)

R.conexao('entrada',(-1.86,0,.66),Z,.44)

# Linha de diluição sobre a borda do lado oposto à calha.
xw = -.95
pipe('Água',(xw,.26,-.15),(xw,.26,.88),.09,R.motor,.008)
bend('Curva de água',V((xw,.26,.88)),Z,Y,.135,.09,R.motor)
pipe('Água',(xw,.395,1.015),(xw,2.26,1.015),.09,R.motor,.008)
for y in (.62,1.34):
    box('Suporte',(xw,y,.813),(.068,.06,.314),R.head)
    fl('Abraçadeira',(xw,y,1.015),Y,.09,.107,.034,R.zinc)
gate('Volante de diluição',V((xw,2.105,1.015)),Y,Z,.074)
fl('Entrada de água',(xw,2.25,1.015),Y,.074,.17,.02,R.head)
R.conexao('agua',(xw,2.26,1.015),Y,.074,'água')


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


def casing(c,sign):
    # Espiral crescente, duas metades fundidas e ressalto junto à linha de junta.
    n = 96
    for side in (-1,1):
        rows = [(.002,.171,0),(.126,.171,0),(.131,.217,0),(.103,.248,.72),
                (.065,.273,1),(.025,.273,1),(.025,.314,1),(.002,.314,1)]
        verts,faces = [],[]
        for i in range(n+1):
            t = i/n
            r = -sign*cos(2*pi*t)*Y+sin(2*pi*t)*Z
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
        r = -sign*cos(2*pi*t)*Y+sin(2*pi*t)*Z
        bolt(c-.025*X+(.294+.079*t)*r,X,.021,.05)
    for s in (-1,1):
        fl('Tampa de inspeção',c+s*.122*X,X,.18,.438,.05,R.head)
        R.anel_parafusos(c+s*.147*X,-s*X,.192,12,.018,.054,.5)
        R.cone('Cubo fundido',c+s*.17*X,.163,.104,.066,R.paint,s*X)
    pipe('Bocal tangente',c-sign*.27*Y,c-sign*.27*Y+.39*Z,.156,R.paint)
    pair(c-sign*.27*Y+.39*Z,Z,.156,.256)


def drive(c,tag,sign):
    R.usar('Acionamento')
    box('Fundação',c+.98*X-.67*Z,(2.47,.86,.14),R.con,.014)
    box('Graute',c+.98*X-.58*Z,(2.38,.788,.04),R.sheet,.009)
    # Quadro da voluta, com dois pés nervurados.
    box('Mesa da voluta',c+.014*X-.426*Z,(.38,.68,.044),R.head)
    for t in (-1,1):
        a=c+.119*X+t*.19*Y
        box('Sapata da voluta',a-.38*Z,(.169,.242,.048),R.head)
        R.beam('Quadro de apoio',a-.356*Z,a-.12*Z,.117,.129,R.gearbox)
        R.beam('Nervura de apoio',a+t*.09*Y-.356*Z,a-.148*Z,.04,.087,R.head)
        bolt(a+t*.083*Y+.051*X-.356*Z,-Z,.019,.092)
        R.tube('Olhal da bomba',c+t*.066*X+.363*Z,.023,.048,.022,R.head,axis=X)
    # Caixa de gaxeta e água de selagem no lado de serviço.
    fl('Gaxeta',c+.263*X,X,.092,.162,.12,R.rub)
    fl('Prensa-gaxeta',c+.318*X,X,.092,.229,.031,R.head)
    for t in (-1,1): bolt(c+.347*X+t*.097*Y,-X,.016,.143)
    u=sign*Y
    a=c+.264*X+.076*Z
    b=a+.365*u
    pipe('Selagem',a,b,.022,R.steel)
    pipe('Água de selo',b,b-.474*Z,.022,R.steel)
    cyl('Rotâmetro',b-.163*Z,.023,.143,R.zinc)
    for dz in (.085,.241): cyl('União',b-dz*Z,.031,.021,R.iron,faces=6)
    cyl('Agulha',b-.31*Z,.035,.06,R.gearbox)
    pipe('Manete',b-.31*Z,b-.31*Z+.082*u,.016,R.yellow)
    pipe('Tomada do selo',b,b+.066*Z,.012,R.steel)
    cyl('Pressão de selo',b+.097*Z,.036,.03,R.iron,u)
    cyl('Mostrador do selo',b+.097*Z+.016*u,.031,.003,R.white,u)
    pipe('Ponteiro',b+.097*Z+.019*u,b+.114*Z+.019*u+.013*X,.004,R.dark)
    pipe('Entrada de selo',b-.474*Z,b-.474*Z+.164*u,.022,R.steel)
    R.conexao('selagem_'+tag,b-.474*Z+.164*u,u,.020,'água')
    for s in (-1,1):
        y = s*.30*Y
        R.perfil('Longarina',c-.188*X+y-.504*Z,c+2.155*X+y-.504*Z,'U',.102,.112,.012,R.dark)
        for x in (-.13,.46,.94,1.85):
            bolt(c+x*X+y-.446*Z,-Z,.026,.181)
    rotor_center=c
    c=c+.18*X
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
    R.tube('Olhal do motor',m-.222*X+.284*Z,.022,.046,.025,R.head,axis=Y)
    # A descida acompanha a borda externa das fundações.
    outside=-sign*Y
    a = m+.072*X+.29*Z
    cyl('Prensa-cabo',a-.141*outside,.037,.055,R.iron,Y,faces=6)
    pipe('Luva',a-.165*outside,a-.208*outside,.049,R.zinc)
    pipe('Flexível',a-.208*outside,a-.341*outside,.042,R.rub)
    bend('Curva de eletroduto',a-.341*outside,-outside,-Z,.15,.042,R.rub)
    b = m+.072*X-.491*outside
    pipe('Eletroduto',b+.14*Z,b-.68*Z,.042,R.rub)
    for j in range(6):
        cyl('Anel',a-(.210+.024*j)*outside,.023,.008,R.bearing,Y,20,.001)
    for j in range(10):
        t = j*pi/20
        cyl('Anel',b+.14*Z+.15*((1-sin(t))*outside+cos(t)*Z),.023,.008,
            R.bearing,-cos(t)*outside-sin(t)*Z,20,.001)
    for j in range(34):
        cyl('Anel',b+(.137-.024*j)*Z,.023,.008,R.bearing,Z,20,.001)
    cyl('Bucha de piso',b-.694*Z,.041,.078,R.iron,Z,8)
    cyl('Vedação',b-.735*Z,.056,.010,R.rub,Z)
    c=rotor_center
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
    casing(c,s)
    drive(c,tag,s)
    pipe('Sucção',c-.935*X,c-.548*X,.194,R.paint)
    pipe('Carretel removível',c-.548*X,c-.256*X,.205,R.rub,.017)
    for x in (.33,.47): fl('Reforço do mangote',c-x*X,X,.205,.224,.029,R.iron)
    pipe('Adaptador de entrada',c-.256*X,c-.19*X,.194,R.head)
    pair(c-.548*X,X,.205,.317)
    pair(c-.823*X,X,.194,.317)
    pair(c-.256*X,X,.194,.317)
    gate('Volante sucção '+tag,c-.681*X,X,Z,.17)
    p=c-s*.27*Y
    pipe('Recalque',p+.39*Z,p+1.005*Z,.142,R.paint)
    cyl('Retenção de esfera',p+.551*Z,.124,.216,R.gearbox,Z,48,.036)
    for dz in (.447,.659): fl('Anel de retenção',p+dz*Z,Z,.142,.246,.03,R.head)
    cyl('Tampa de inspeção',p+.55*Z+.126*X,.078,.036,R.head,X)
    for a,y,z in R.circle(6,.059): R.bolt(p+(.55+z)*Z+.144*X+y*Y,X,.011)
    # Volantes oblíquos acessíveis do corredor, fora dos mancais.
    gate('Volante recalque '+tag,p+.753*Z,Z,(-.76*X-s*.65*Y).normalized(),.125)
    for dz in (.846,.935): fl('Isolador de diafragma',p+dz*Z,Z,.142,.231,.025,R.steel)
    fl('Membrana',p+.891*Z,Z,.142,.19,.068,R.rub)
    gauge(p+.891*Z)
    # Curvas de raio 3D, junção em Y no plano de simetria.
    angle=radians(41)
    bend('Curva longa',p+1.005*Z,Z,-s*Y,.42,.142,R.paint,b=angle)
    a=p+(1.005+.42*sin(angle))*Z-s*.42*(1-cos(angle))*Y
    join=V((.25,0,a.z+abs(a.y)*cos(angle)/sin(angle)))
    pipe('Forquilha revestida',a,join,.142,R.paint)
    pair(a.lerp(join,.34),(join-a).normalized(),.142,.222)
    b=c+.02*X+s*.62*Y
    R.perfil('Montante externo',b-.68*Z,b+1.021*Z,'U',.074,.084,.008)
    box('Sapata externa',b-.71*Z,(.20,.196,.06),R.head)
    for t in (-1,1): bolt(b+t*.068*X-.68*Z,-Z,.016,.14)
    R.perfil('Travessa de descarga',b+.985*Z,p+.985*Z,'U',.048,.05,.006)
    fl('Abraçadeira',p+.985*Z,Z,.142,.164,.043,R.zinc)
assert .8<join.z<.92
R.cone('Confluência',join,.121,.103,.142,R.head)
pipe('Saída comum',join, (.25,0,1.05),.206,R.paint,.013)
fl('Recalque comum',(.25,0,1.033),Z,.18,.32,.034,R.head,8,.021)
R.conexao('recalque',(.25,0,1.05),Z,.18)

R.vazio('CAM_escala',(3.48,-.24,-1.78),'Referências')
R.close('a',(.91,-.82,-.465),(.37,-1,.46),4.05)['luz']=(.31,-2.46,1.27)
R.close('b',(-.95,-.02,.27),(.75,-.64,1.8),5.30)['luz']=(-.16,-1.47,1.44)
finish(-2.2)
