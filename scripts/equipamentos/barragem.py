"""Bacia de rejeitos, perfil 1V:2H e recuperação de água."""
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



from random import Random
from math import exp
from mathutils.noise import noise

rng = Random(2489)
U = rng.uniform

def contour(r,z):
    return [(cx+r*cos(a),cy+r*sin(a),z)
            for i,(cx,cy) in enumerate([(2.55,7.55),(-2.55,7.55),(-2.55,-7.55),(2.55,-7.55)])
            for a in [(i+j/24)*pi/2 for j in range(25)]]

def band(name,profile,m,bevel=.003):
    v = [p for r,z in profile for p in contour(r,z)]
    if name=='Canaleta de pé':
        return R.mesh(name,v,R.strip(100,len(profile)),m,b=bevel)
    rings=[[(2.55+r,-2.58,z)]+contour(r,z)+[(2.55+r,-3.82,z)] for r,z in profile]
    v=[p for ring in rings for p in ring]
    f=[face for face in R.strip(102,len(profile)) if face[0]%102!=101]
    for i in [0,101]:
        ids=[j*102+i for j in range(len(profile))]
        f.append(ids if i else ids[::-1])
    return R.mesh(name,v,f,m,b=bevel)

def sheet(name,r,z,m):
    return R.mesh(name,contour(r,z),[list(range(100))],m,b=0)

def soil(name, dark, light, scale):
    m = R.mat(name,dark,0,.91,88)
    tree=m.node_tree
    link=tree.links.new
    p=tree.nodes.get('Principled BSDF')
    geo=tree.nodes.new('ShaderNodeNewGeometry')
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[0].default_value=.39
    for i,k in enumerate([scale,55],1):
        tex=tree.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=k
        tex.inputs['Detail'].default_value=4
        link(geo.outputs['Position'],tex.inputs[0])
        link(tex.outputs[0],mix.inputs[i])
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    for e,h,t in zip(ramp.color_ramp.elements,[dark,light],[.35,.65]):
        e.position=t
        e.color=(*[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)],1)
    link(mix.outputs[0],ramp.inputs[0])
    link(ramp.outputs[0],p.inputs['Base Color'])
    return m

def slope(m):
    # Amostrar o perímetro para modelar as ravinas na própria superfície.
    path=[]
    a,b=contour(0,0),contour(1,0)
    for i in range(100):
        n=max(3,round((V(a[i])-V(a[i-1])).length/.041))
        for j in range(n):
            c=V(a[i-1]).lerp(V(a[i]),j/n)
            d=V(b[i-1]).lerp(V(b[i]),j/n)-c
            path.append((c,d))
    grass=[([],[]) for _ in range(4)]
    v=[]
    for j in range(46):
        t=j/45
        r=5.8-2.24*t
        for c,d in path:
            p=c+r*d
            q=c+4.6*d
            g=noise((q.x*1.8,q.y*1.8,t*.55))
            p.z=1.12*t+sin(pi*t)*(.029*noise(p*3)-.043*exp(-145*g*g))
            v.append(p)
            if not 2<j<44 or (p.x>6 and abs(p.y+3.2)<.83):
                continue
            if noise((p.x*1.35,p.y*1.35,1.3))+.18*noise(p*7)<.18 or U(0,1)>.42:
                continue
            blades,faces=rng.choice(grass)
            for _ in range(9):
                base=p+radial(U(0,tau))*U(0,.04)-.024*Z
                side=radial(U(0,tau))*.006
                k=len(blades)
                blades.extend([base-side,base+side,base+U(.057,.16)*Z+radial(U(0,tau))*U(.02,.076)])
                faces.append((k,k+1,k+2))
    R.mesh('Talude com sulcos',v,[f for f in R.strip(len(path),46,False) if not (v[f[0]].x>6 and abs(v[f[0]].y+3.2)<.62)],m,b=0)
    for (v,f),color in zip(grass,['918041','AF924E','706831','B69F62']):
        R.mesh('Capim seco',v,f,R.mat('Palha '+color,color,0,.88),b=0)

def spillway():
    R.usar('Extravasor')
    # Soleira livre, passagem sob grelha e rápido revestido no talude.
    def slab(n,x0,z0,x1,z1,y,w,h):
        v=[(x,y+dy,z+dz) for x,z in [(x0,z0),(x1,z1)]
           for dy,dz in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]]
        R.mesh(n,v,R.strip(4,2,False)+[(3,2,1,0),(4,5,6,7)],R.con,b=.007)
    slab('Fundação da soleira',2.73,0,3.38,0,-3.2,1.24,.50)
    slab('Berço de entrada',3.12,.50,3.38,.50,-3.2,1.24,.266)
    slab('Apoio sob o canal',3.38,0,6.6,0,-3.2,1.24,.726)
    slab('Regularização',3.38,.726,6.6,.686,-3.2,1.24,.04)
    R.mesh('Base do rápido',[(x,y,z) for y in [-3.82,-2.58] for x,z in [(6.6,0),(8.28,0),(8.28,.016),(6.6,.726)]],R.strip(4,2,False)+[(3,2,1,0),(4,5,6,7)],R.con)
    for x,z,X1,Z1 in [(3.38,.83,6.6,.79),(6.6,.79,8.28,.08),(8.28,.08,8.45,.066)]:
        slab('Radier',x,z-.064,X1,Z1-.064,-3.2,1.24,.064)
        for s in [-1,1]:
            slab('Mureta',x,z,X1,Z1,-3.2+s*.56,.12,.298 if x<6.6 else .247)
    for s in [-1,1]:
        box('Apoio da grelha',(5.17,-3.2+s*.492,1.062),(2.26,.044,.072),R.head)
    R.grade((5.17,-3.2,1.136),2.26,1.018)
    for x in [7.88,8.11,8.31]:
        for y in [-3.53,-3.2,-2.87]:
            box('Dissipador',(x,y,.123+max(0,8.28-x)*.423),(.11,.145,.137),R.con)

def reservoir():
    R.usar('Terraplenagem')
    earth=soil('Terra compactada','563F30','B2956A',1.35)
    road=soil('Brita corrida','574B3E','99876E',2.5)
    track=soil('Solo rodado','3B3126','766653',4)
    liner=R.mat('Geomembrana PEAD','292E31',.07,.43,16)
    # Reservar o vão do rápido no trecho reto do lado leste.
    band('Aterro',[(.18,0),(5.8,0),(4.68,.48),(3.56,1.12),(1.72,1.12),(1.68,.89),
                   (1.48,.89),(1.46,1.12),(1.42,1.12),(.18,.5)],earth,0)
    sheet('Leito',.18,.5,earth)
    band('Crista',[(1.72,1.12),(3.56,1.12),(3.54,1.136),(1.72,1.136)],road)
    for r in [2.04,3.2]:
        band('Rodado',[(r-.125,1.136),(r+.125,1.136),(r+.105,1.138),(r-.105,1.138)],track,0)
    band('Revestimento',[(.18,.5),(1.42,1.12),(1.46,1.12),(1.48,.89),(1.68,.89),
                         (1.68,.899),(1.49,.899),(1.47,1.129),(1.419,1.129),(.18,.506)],liner,0)
    band('Reaterro da trincheira',[(1.49,.899),(1.68,.899),(1.72,1.12),(1.49,1.065)],earth)

    for s in [-1,1]:
        for j in range(-5,6):
            if s==1 and j==-2: continue
            pipe('Solda PEAD',(2.73*s,1.45*j,.506),(3.969*s,1.45*j,1.126),.012,R.rub)
        for j in range(-1,2):
            pipe('Solda PEAD',(j*1.45,7.73*s,.506),(j*1.45,8.969*s,1.126),.012,R.rub)
    band('Canaleta de pé',[(5.80,0),(6.21,0),(6.21,.165),(6.14,.165),
                           (6.05,.034),(5.94,.034),(5.845,.06),(5.80,.06)],R.con)
    slope(earth)
    spillway()
    R.usar('Rejeitos')
    lake = R.mat('Água de retorno','406E72',.12,.175,7)
    sheet('Lago',.522,.674,lake)
    sand = R.mat('Silte cinza bege','B6A890',.01,.94,88)
    tree = sand.node_tree
    link = tree.links.new
    bs = tree.nodes.get('Principled BSDF')
    base = bs.inputs['Base Color'].links[0].from_socket
    sep = tree.nodes.new('ShaderNodeSeparateXYZ')
    geo = tree.nodes.new('ShaderNodeNewGeometry')
    link(geo.outputs['Position'],sep.inputs[0])
    ramp = tree.nodes.new('ShaderNodeMapRange')
    ramp.inputs[1].default_value = .674
    ramp.inputs[2].default_value = .767
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = (.095,.074,.051,1)
    link(sep.outputs['Z'],ramp.inputs[0])
    link(base,mix.inputs[2])
    link(ramp.outputs[0],mix.inputs[0])
    link(mix.outputs[0],bs.inputs['Base Color'])
    # Praia inclinada com leques de descarga e sulcos sinuosos.
    nx,ny = 175,325
    v,f = [],[]
    for j in range(ny):
        y = -4+12.89*j/(ny-1)
        for i in range(nx):
            x = -3.89+7.78*i/(nx-1)
            z = .686+.025*y+.075*noise((x*.61,y*.45,1))+.013*noise((x*4,y*3,.3))
            for jet in [-2.25,-.75,.75,2.25]:
                u = x-jet+.09*sin(3*y+jet)+.13*sin(1.72*y)
                z += .094*exp(-((x-jet)**2+(y-7.55)**2)*.72)
                z -= .043*exp(-u*u*48)*max(0,y/8)
            v.append((x,y,max(.526,z)))
            if i*j:
                k = j*nx+i
                f.append((k-nx-1,k-nx,k,k-1))
    R.mesh('Praia de deposição',v,f,sand,b=0)

def header():
    R.usar('Distribuição')
    p = V((0,9.26,1.52))
    pipe('Coletor PEAD',p-4.35*X,p+2.88*X,.24,R.rub,.02)
    R.conexao('entrada',p-4.35*X,-X,.2)
    flange('Entrada',p-4.33*X,X,.24,.37,.04,R.steel,8,.02)
    cyl('Flange cega',p+2.9*X,.182,.04,R.head,X)
    R.anel_parafusos(p+2.92*X,-X,.15,8,.02,.04)
    for x in [-3.38,-1.5,0,1.5,2.75]:
        a=p+x*X
        box('Berço',a-.252*Z,(.31,.39,.264),R.con)
        R.tube('Abraçadeira',a,.12,.132,.078,R.zinc,axis=X)
        for s in [-1,1]:
            R.parafuso(a+s*.151*Y-.12*Z,Z,.019,.06)
    for x in [-2.25,-.75,.75,2.25]:
        a=p+x*X
        pipe('Ramificação',a,a-.83*Y,.132,R.rub)
        for t in [.305,.443]:
            flange('União',a-t*Y,Y,.132,.239,.026,R.steel,6,.015)
        b=a-.374*Y
        cyl('Borboleta',b,.096,.114,R.paint,Y)
        pipe('Haste',b,b+.207*Z,.051,R.head)
        pipe('Alavanca',b+.207*Z,b+.207*Z+.31*X,.038,R.yellow)
        d=V((0,-.91,-.4146))
        b=a-.83*Y
        cyl('Joelho',b,.074,.138,R.rub,X)
        pipe('Spigot',b,b+.842*d,.132,R.rub,.012)
        flange('Ponta',b+.793*d,d,.132,.157,.045,R.yellow)

def pontoon():
    R.usar('Estação flutuante')
    p=V((.25,-5.39,1.036))
    for s in [-1,1]:
        a=p+.86*s*X-.235*Z
        cyl('Flutuador',a,.215,2.92,R.yellow,Y,bevel=.053)
        for t in [-1,1]:
            R.tube('Cinta',a+t*1.07*Y,.215,.225,.105,R.dark,axis=Y)
            cyl('Tampão',a+t*1.46*Y,.133,.023,R.bearing,Y)
        R.perfil('Longarina',a+.275*Z-1.36*Y,a+.275*Z+1.36*Y,'I',.14,.12,.009,R.head)
    for y in [-1.25,-.38,.38,1.25]:
        a=p+y*Y+.149*Z
        R.perfil('Travessa',a-1.11*X,a+1.11*X,'U',.086,.1,.008,R.paint)
    p+=.237*Z
    for s in [-1,1]:
        R.grade(p+s*.857*Y,2.22,1.014)
        R.grade(p+s*.73*X,.76,.70)
        R.guarda_corpo(p+s*1.06*X-1.31*Y,p+s*1.06*X+1.31*Y)
    R.guarda_corpo(p-1.06*X+1.31*Y,p+1.06*X+1.31*Y)
    for s in [-1,1]:
        R.guarda_corpo(p+s*.39*X-1.31*Y,p+s*1.06*X-1.31*Y)
    box('Mesa',p+.034*Z,(.82,.86,.068),R.head)
    cyl('Sucção',p-.36*Z,.119,.72,R.iron)
    cyl('Voluta',p+.209*Z,.267,.285,R.paint,bevel=.035)
    flange('Tampa',p+.371*Z,Z,.2,.586,.04,R.steel,12,.018)
    motor(p+.391*Z,.79)
    a=p+.208*Z
    pipe('Recalque',a,a-1.48*Y,.159,R.paint)
    flange('Acoplamento',a-1.43*Y,Y,.159,.266,.047,R.steel,8,.016)
    box('Suporte',p-1.17*Y+.067*Z,(.14,.14,.134),R.head)
    # Mangote em segmentos curtos acompanhando a flecha entre balsa e margem.
    last=a-1.48*Y
    for j in range(1,33):
        t=j/32
        end=a-(1.48+2.53*t)*Y-(.21*t+.444*sin(pi*t))*Z
        pipe('Mangote',last,end,.159,R.rub)
        if j%4==0:
            cyl('Cinta inox',end,.084,.031,R.zinc,end-last)
        last=end
    box('Apoio de margem',last-.1075*Z,(.44,.32,.055),R.con)
    cyl('Curva',last,.091,.17,R.rub,Z)
    pipe('Retorno',last,last+3.09*X,.159,R.rub,.013)
    for x in [1.15,2.87]:
        box('Apoio',last+x*X-.1075*Z,(.24,.31,.055),R.con)
    flange('Retorno flangeado',last+3.07*X,X,.159,.271,.04,R.steel,8,.018)
    R.conexao('agua_recuperada',last+3.09*X,X,.133,'água')
    for s in [-1,1]:
        a=V((4.25*s,-5.39,1.136))
        cyl('Cabeço',a+.12*Z,.067,.24,R.yellow)
        cyl('Colar',a+.24*Z,.098,.034,R.dark)
        for t in [-1,1]:
            pipe('Amarra',p+s*1.06*X+t*1.31*Y+.09*Z,a+.19*Z,.018,R.iron)

if __name__=='__main__':
    R.reset()
    reservoir()
    header()
    pontoon()
    R.vazio('CAM_escala',(5.18,-4.46,1.136),'Referências')
    R.close('a',(.25,-5.39,1.44),(.58,-1,.72),6.8)
    R.close('b',(6.03,-3.2,.77),(.55,-1,1.15),8.3)
    finish()
