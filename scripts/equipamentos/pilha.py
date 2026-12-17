"""Pilha pulmão com galeria enclausurada e retomada em rampa ascendente."""
import sys
from pathlib import Path
from math import pi, sin, cos, sqrt, radians, hypot
from random import Random
from mathutils import Vector, Quaternion, noise
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from correia import correia, pedras, entregar, R


def agregado():
    m = R.mat('Itabirito britado','79614D',.08,.87)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    coord = nodes.new('ShaderNodeTexCoord').outputs['Object']
    def textura(name,scale):
        tex = nodes.new(name)
        link(coord,tex.inputs['Vector'])
        tex.inputs['Scale'].default_value = scale
        return tex
    macro = textura('ShaderNodeTexNoise',1.23)
    macro.inputs['Detail'].default_value = 7
    micro = textura('ShaderNodeTexNoise',96)
    cell = textura('ShaderNodeTexVoronoi',22)
    cell.feature = 'DISTANCE_TO_EDGE'
    def blend(a,b,t):
        o = nodes.new('ShaderNodeMixRGB')
        o.inputs[0].default_value = t
        link(a,o.inputs[1])
        link(b,o.inputs[2])
        return o.outputs[0]
    ramp = nodes.new('ShaderNodeValToRGB')
    for e,pos,c in zip(ramp.color_ramp.elements,(.33,.68),((.053,.039,.034,1),(.29,.194,.129,1))):
        e.position,e.color = pos,c
    link(blend(macro.outputs[0],micro.outputs[0],.42),ramp.inputs[0])
    link(ramp.outputs[0],shader.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .029
    bump.inputs['Strength'].default_value = .8
    link(blend(cell.outputs[0],micro.outputs[0],.58),bump.inputs['Height'])
    link(bump.outputs[0],shader.inputs['Normal'])
    return m


HEIGHT=4.74
RADIUS=5.62
PORTAL=2.72
INSIDE=1.72
OUTSIDE=INSIDE+.26
ROOF=2.72

def monte():
    R.usar('Britado')
    rng = Random(1702)
    noise.seed_set(1702)
    n,k = 280,115
    verts,faces = [(0,0,HEIGHT)],[]
    for i in range(1,k+1):
        t = i/k
        for j in range(n):
            a = j*2*pi/n
            r=t*(RADIUS+.095*cos(5*a)+.073*sin(7*a)+.04*cos(19*a))
            x,y=r*cos(a),r*sin(a)
            # Crista arredondada suave e ombros compactados em torno do túnel.
            z=HEIGHT*(sqrt(1.006)-sqrt(t*t+.006))/(sqrt(1.006)-sqrt(.006))
            dist=hypot(max(-2.51-x,0,x-2.44),max(abs(y)-OUTSIDE,0))
            shoulder=3.09-1.25*dist
            z=.5*(z+shoulder+sqrt((z-shoulder)**2+.035))
            fine=noise.fractal(Vector((x,y,z))*1.83,.9,2.1,5)
            macro=noise.fractal(Vector((x,y,z))*.46,.85,2.13,4)
            # Textura contínua em coordenadas cartesianas para evitar as
            # estrias de ruído independente em triângulos estreitos no topo.
            micro=noise.fractal(Vector((x,y,z))*8.42,.85,2.0,3)
            z+=min(1,t*4,(1-t)*14)*(.105*fine+.17*macro+.042*micro)
            if -2.56<x<PORTAL and abs(y)<OUTSIDE+.08:
                z=max(z,ROOF+.09+min(.23,(PORTAL-x)*.48)+.034*fine)
            if x>PORTAL: z=min(z,ROOF+.116-(x-PORTAL)*.50)
            if i==k: z=0

            verts.append((x,y,max(0,z)))
            j0 = 1+(i-1)*n+j
            j1 = 1+(i-1)*n+(j+1)%n
            if i==1:
                faces.append((0,j0,j1))
            else:
                faces.extend([(j0-n,j1-n,j0),(j1-n,j1,j0)])
    faces.append(tuple(range(1+n*(k-1),1+n*k)))
    # A cobertura em toda a projeção da laje deve anteceder o recorte.
    cover=min(z-ROOF for x,y,z in verts if -2.50<=x<=PORTAL and abs(y)<=OUTSIDE)
    print('Recobrimento mínimo nos vértices (m)',cover)
    assert cover>.03
    terreno = R.mesh('Talude • material britado',verts,faces,agregado(),b=0)
    # Recorte exato do volume ocupado por paredes, teto e boca da galeria.
    cutter = R.caixa('Gabarito temporário',(1.95,0,ROOF/2-.03),(8.90,2*OUTSIDE,ROOF+.06),R.con,0)
    mod = terreno.modifiers.new('Vão da retomada','BOOLEAN')
    mod.operation,mod.solver,mod.object = 'DIFFERENCE','EXACT',cutter
    bpy.context.view_layer.objects.active = terreno
    bpy.ops.object.modifier_apply(modifier=mod.name)
    R.objects.remove(cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    # Amostragem baricêntrica nos triângulos do talude antes do recorte.
    for lote in range(5):
        rocks = []
        for _ in range(3100):
            i = min(k-1,max(1,int(sqrt(rng.random())*k)))
            j = rng.randrange(n)
            face = faces[n+2*((i-1)*n+j)+rng.randrange(2)]
            a,b,c = [Vector(verts[l]) for l in face]
            u,v = rng.random(),rng.random()
            if u+v>1:
                u,v = 1-u,1-v
            pt = a+(b-a)*u+(c-a)*v
            r = .018+.057*rng.random()**2+.092*(i/k)**5*rng.random()**4
            if i/k<.35: r=rng.uniform(.015,.030)
            if pt.x>-2.5-r and abs(pt.y)<OUTSIDE+r and pt.z<ROOF+r:
                continue
            # Ajuste de folga na saia para respeitar o piso.
            if pt.z<r:
                r = pt.z*.91
            if r>.009:
                rocks.append((pt,r))
        pedras('Fragmentos • talude',rocks,51+lote)
    # Fragmentos soltos depositados rente ao piso ao redor da saia.
    rocks = []
    for _ in range(560):
        a = rng.random()*2*pi
        r = RADIUS-.03+.073*sin(7*a)+.118*cos(5*a)+.044*cos(19*a)+rng.random()**3*.36
        x,y = r*cos(a),r*sin(a)
        if x>0 and abs(y)<OUTSIDE+.16:
            continue
        rocks.append((Vector((x,y,0)),.021+.106*rng.random()**3))
    pedras('Saia • rolados',rocks,937)
    o = R.objects[-1]
    for i in range(0,len(o.data.vertices),18):
        group = o.data.vertices[i:i+18]
        h = min(v.co.z for v in group)
        for v in group:
            v.co.z -= h
    o.data.update()


def galeria():
    R.usar('Galeria')
    caixa = R.caixa
    X,Y,Z=R.X,R.Y,R.Z
    lens=R.mat('Lente opalina','E9F3FF',.01,.33)
    led=lens.node_tree.nodes.get('Principled BSDF')
    led.inputs['Emission Color'].default_value=(.81,.92,1,1)
    led.inputs['Emission Strength'].default_value=6
    ceiling=ROOF-.24
    caixa('Parede de fundo',(-2.39,0,ceiling/2),(.22,2*OUTSIDE,ceiling),R.con,.012)
    # Acesso de emergência na lateral do corredor, fora da cauda da correia.
    R.cilindro('Alçapão de fuga',(-2.252,1.177,1.22),.427,.06,R.head,X)
    R.tube('Aro de fuga',(-2.209,1.177,1.22),.389,.448,.044,R.yellow,axis=X)
    for z in (1.08,1.36): R.cilindro('Dobradiça',(-2.18,1.537,z),.032,.12,R.iron)
    R.tubo('Puxador',(-2.18,.902,1.09),(-2.18,.902,1.35),.031,R.zinc)
    for z in (1.09,1.35): R.tubo('Suporte',(-2.24,.902,z),(-2.18,.902,z),.03,R.zinc)
    edge=5.91
    start=PORTAL+.26
    def level(x):
        return ceiling-(ceiling-.31)*(x-PORTAL)/(edge-PORTAL)
    for s in (-1,1):
        R.usar('Parede frontal' if s<0 else 'Galeria')
        caixa('Muro de contenção',((PORTAL-2.28)/2,s*(INSIDE+.13),ceiling/2),
              (PORTAL+2.28,.26,ceiling),R.con,.012)
        pts=[(x,s*y,z) for y in (INSIDE,OUTSIDE) for x,z in
             ((PORTAL,0),(edge,0),(edge,.31),(PORTAL,ceiling))]
        R.mesh('Ala da galeria',pts,R.strip(4,2,False)+[range(4),range(4,8)],R.con,b=.017)
        caixa('Pilastra do emboque',(PORTAL-.075,s*1.85,1.246),(.25,.32,2.492),R.con,.014)
        caixa('Rodapé',((edge+PORTAL)/2,s*1.85,.095),(edge-PORTAL,.32,.19),R.con,.012)
        R.usar('Defensas' if s>0 else 'Defensa frontal')
        for i in range(4):
            x=start+i*(edge-.08-start)/3
            z=level(x)
            R.tubo('Montante de proteção',(x,s*1.85,z-.025),(x,s*1.85,z+1.10),.049,R.railpaint)
            caixa('Sapata do montante',(x,s*1.85,z+.009),(.11,.192,.037),R.dark)
            for k in (-1,1): R.bolt((x,s*1.85+k*.066,z+.0275),Z,.014,True)
        for h in (.55,1.10):
            R.tubo('Defensa',(start,s*1.85,level(start)+h),(edge-.08,s*1.85,level(edge-.08)+h),.047,R.railpaint)
        R.beam('Rodapé da defensa',(start,s*1.85,level(start)+.075),
               (edge-.08,s*1.85,level(edge-.08)+.075),.019,.150,R.yellow)
        R.usar('Parede frontal' if s<0 else 'Galeria')
        for z in (1.96,2.1): R.tubo('Eletroduto',(-2.28,s*1.655,z),(2.61,s*1.655,z),.046,R.zinc)
        for x in (-2.1,-.91,.28,1.47,2.56):
            caixa('Abraçadeira',(x,s*1.68,2.03),(.048,.083,.265),R.dark)
        caixa('Condulete',(2.587,s*1.655,2.03),(.125,.093,.216),R.head)
        for x in (-1.87,-.43,1.01,2.38):
            y=s*1.035
            caixa('Caixa da luminária',(x,y,ceiling-.041),(.39,.165,.082),R.dark)
            caixa('Lente prismática',(x,y,ceiling-.092),(.354,.14,.023),lens)
            R.tubo('Derivação',(x,s*1.655,2.1),(x,s*1.655,2.443),.025,R.zinc)
            R.tubo('Derivação',(x,s*1.655,2.443),(x,y,2.443),.025,R.zinc)
    R.usar('Galeria')
    R.tubo('Duto de ventilação',(-2.28,1.38,2.254),(2.81,1.38,2.254),.35,R.zinc,.008,48)
    for x in (-2,-.55,.9,2.44,2.795):
        R.tube('Cinta de exaustão',(x,1.38,2.254),.175,.192,.043,R.head)
        if x<2.5: caixa('Suspensor',(x,1.38,2.45),(.056,.08,.06),R.dark)
    caixa('Canaleta drenante',(.17,1.556,.019),(4.90,.252,.038),R.dark)
    R.grade((.17,1.556,.058),4.90,.246,.02,.028)
    caixa('Caixa de coleta',(2.915,1.44,.048),(.59,.46,.096),R.head)
    R.grade((2.915,1.44,.121),.56,.434,.025,.032)
    for s in (-1,1):
        caixa('Laje lateral',((PORTAL-2.50)/2,s*(OUTSIDE+.44)/2,ROOF-.12),
              (PORTAL+2.50,OUTSIDE-.44,.24),R.con,.012)
    for x1,x2 in ((-2.5,-1.64),(-.76,.11),(.99,PORTAL)):
        caixa('Laje entre bocas',((x1+x2)/2,0,ROOF-.12),(x2-x1,.88,.24),R.con,.009)
    caixa('Viga de portal',(PORTAL-.06,0,2.674),(.34,4.05,.388),R.con,.015)
    caixa('Pingadeira',(PORTAL+.042,0,2.949),(.178,4.076,.18),R.con)
    R.guarda_corpo((PORTAL+.07,-1.87,3.039),(PORTAL+.07,1.87,3.039))
    R.usar('Gabarito')
    caixa('Proteção de gabarito',(PORTAL+.128,0,2.638),(.034,3.96,.194),R.yellow)
    for j in range(-10,11):
        y=j*.184
        pts=[(x,y+dy,z) for x in (PORTAL+.145,PORTAL+.151) for dy,z in
             ((-.085,2.541),(.002,2.541),(.087,2.735),(0,2.735))]
        R.mesh('Faixa de advertência',pts,R.strip(4,2,False)+[range(4),range(4,8)],R.rub,b=0)
    for group in ('Defensas','Defensa frontal'):
        assert R.folga(group,'Gabarito')>.06


def alimentador(x,numero):
    R.usar('Alimentadores')
    box = R.caixa
    X,Y,Z=R.X,R.Y,R.Z
    pts=[(x+a*r,b*r,z) for r,z in ((.236,1.914),(.44,2.307))
         for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    o=R.mesh('Funil de retomada',pts,R.strip(4,2,False),R.paint,b=0)
    o.modifiers.new('Revestimento','SOLIDIFY').thickness=.016
    for s in (-1,1):
        box('Flange superior',(x,s*.465,2.46),(1,.075,.04),R.head)
        box('Flange superior',(x+s*.465,0,2.46),(.075,.855,.04),R.head)
        box('Comporta de barras',(x,s*.45,2.385),(.974,.056,.159),R.gearbox)
        box('Quadro da comporta',(x+s*.455,0,2.385),(.058,.864,.159),R.head)
        for j in range(-2,3): R.bolt((x+j*.192,s*.466,2.44),-Z,.018)
    # Barras parcialmente recolhidas, com os puxadores do lado de inspeção.
    for j in range(6):
        xx=x+(j-2.5)*.138
        R.tubo('Barra de bloqueio',(xx,-.502,2.38),(xx,.719,2.38),.036,R.steel)
        R.tube('Argola de saque',(xx,.754,2.38),.027,.044,.019,R.yellow,axis=Z)
        R.cilindro('Bucha da barra',(xx,.486,2.38),.036,.032,R.head,Y)
    pivot=Vector((x,0,1.69))
    tilt=Quaternion(Y,radians(9))
    mov=R.vazio('Calha vibratória '+str(numero),pivot,'Alimentadores')
    R.usar('Alimentadores',mov)
    def point(dx,y,z): return pivot+tilt@Vector((dx,y,z))
    def piece(n,dx,y,z,d,m): box(n,point(dx,y,z),d,m,.005,tilt)
    piece('Mesa',.097,0,0,(1.278,.69,.058),R.paint)
    piece('Forro de desgaste',.097,0,.041,(1.278,.628,.024),R.pu)
    piece('Fechamento',-.52,0,.166,(.043,.64,.282),R.paint)
    piece('Brita sobre a mesa',.18,0,.088,(1.05,.50,.07),R.ore)
    rng=Random(numero)
    pedras('Brita de retomada',[(point(rng.uniform(-.33,.715),rng.uniform(-.23,.23),.121),
                                rng.uniform(.014,.042)) for _ in range(360)],numero)
    for s in (-1,1):
        piece('Lateral',.097,s*.334,.169,(1.276,.037,.29),R.paint)
        piece('Rebordo',.097,s*.35,.321,(1.276,.071,.024),R.iron)
        for j in range(9): R.bolt(point(-.46+j*.139,s*.353,.08),s*Y,.014)
        # Contrarrotação em eixos transversais com as sedes inclinadas a 40°.
        q=Quaternion(Y,radians(40))
        center=pivot+.04*X+s*.356*Y+.089*Z
        box('Viga motriz',center,(.591,.091,.22),R.head,.007,q)
        for k in (-1,1):
            u=s*Y
            a=center+q@(.145*k*X)+.043*u
            R.cilindro('Vibrador elétrico',a+.079*u,.096,.159,R.motor,u)
            R.cilindro('Capa do excêntrico',a+.186*u,.112,.059,R.yellow,u)
            R.cilindro('Tampa',a+.219*u,.083,.01,R.head,u)
            R.anel_parafusos(a+.224*u,u,.068,6,.011,.016)
            for j in range(10):
                t=j*pi/5
                R.cilindro('Nervura',a+.08*u+.098*(cos(t)*X+sin(t)*Z),.007,.129,R.motor,u,12)
            rotor=R.vazio('Excêntrico %s %s %s'%(numero,s,k),a,'Alimentadores')
            rotor.parent=mov
            rotor.matrix_parent_inverse=mov.matrix_basis.inverted()
            rotor['sentido']=k
            R.usar('Alimentadores',rotor)
            R.cilindro('Eixo excêntrico',a+.18*u,.022,.052,R.steel,u)
            R.usar('Alimentadores',mov)
            R.usar('Cabos frontais' if s<0 else 'Cabos da galeria')
            path=[a+.073*u+.085*Z,a+.09*u+.168*Z,a+.435*u+.128*Z,Vector((x+.23*k,s*1.655,1.96))]
            for j in range(12):
                def cable(t):
                    return sum((p*f for p,f in zip(path,((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))),Vector())
                R.tubo('Cabo flexível',cable(j/12),cable((j+1)/12),.019,R.rub)
            R.usar('Alimentadores',mov)
        for dx in (-.395,.521):
            xx=x+dx
            base=Vector((xx,s*.526,1.819))
            # Tirante central preso à laje. A orelha corre livre na guia e comprime a mola.
            R.usar('Alimentadores')
            box('Ancoragem',(xx,s*.526,2.45),(.158,.157,.06),R.head)
            R.tubo('Tirante',base-.036*Z,base+.604*Z,.022,R.steel)
            R.bolt(base-.012*Z,-Z,.023,True)
            R.cilindro('Prato inferior',base,.067,.024,R.dark)
            path=[base+Vector((.044*cos(j*2*pi/13),.044*sin(j*2*pi/13),.021+j*.205/91)) for j in range(92)]
            verts=[pt+Vector((.009*cos(j*pi/4)*cos(i*2*pi/13),.009*cos(j*pi/4)*sin(i*2*pi/13),
                               .009*sin(j*pi/4))) for i,pt in enumerate(path) for j in range(8)]
            R.mesh('Mola helicoidal',verts,R.strip(8,len(path),False),R.iron,b=0)
            R.usar('Alimentadores',mov)
            R.tube('Prato deslizante',base+.249*Z,.017,.074,.028,R.head,axis=Z)
            R.tube('Guia de suspensão',base+.29*Z,.015,.026,.065,R.iron,axis=Z)
            R.beam('Orelha de suspensão',point(dx,s*.35,.164),base+.249*Z-s*.054*Y,.065,.055,R.head)
    # Bica de transferência apoiada no cocho, com fechamento flexível junto à lona.
    for s in (-1,1):
        x0,x1=x+.704,x+1.037
        def bottom(a): return .74+(a+1.85)*.65/8.47+.365
        points=[(xx,s*.259,z) for xx,z in [(x0,bottom(x0)),(x1,bottom(x1)),(x1,1.717),(x0,1.759)]]
        R.mesh('Guia de transferência',points+[Vector(p)+s*.024*Y for p in points],
               R.strip(4,2,False)+[range(4),range(4,8)],R.head)
        R.beam('Saia de transferência',(x0,s*.259,bottom(x0)),(x1,s*.259,bottom(x1)),.021,.044,R.rub)
    # Fluxo irregular projetado até a camada transportada.
    stream=[]
    for j in range(435):
        t=rng.random()
        xx=x+.744+.182*t+rng.uniform(-.029,.029)
        z=1.661-(1.661-bottom(xx)-.056)*t*t
        stream.append((Vector((xx,rng.uniform(-.196,.196),z)),rng.uniform(.014,.032)))
    pedras('Fluxo de minério',stream,70+numero)


if __name__ == '__main__':
    R.reset()
    monte()
    galeria()
    alimentador(-1.2,1)
    alimentador(.55,2)
    linha = correia('Retomada',(-1.85,0,.74),(6.62,0,1.39),chute=False,conexoes=False,inicio_carga=1.32)
    R.conexao('entrada',(0,0,HEIGHT),R.Z,.8,'sólidos')
    R.conexao('saida',linha['p'](linha['comprimento']+.33,0,.02),-R.Z,.544,'sólidos')
    R.vazio('CAM_escala',(4.61,-3.93,0),'Referências')
    R.close('a',(4.51,0,1.49),(1,-.49,.45),6.87)
    cam = R.close('b',(-.21,0,1.55),(.275,-1,.042),4.36,ocultar=['Britado','Parede frontal','Defensa frontal','Cabos frontais'])
    cam['luz'] = (.1,-1.32,1.96)
    assert R.folga('Acionamento','Galeria')>.06
    assert R.folga('Acionamento','Parede frontal')>.06
    print('Largura do corredor +Y',INSIDE-(.55+.19))
    assert R.folga('Girante','Alimentadores')>.008
    entregar('pilha')

