"""Pilha pulmão com galeria enclausurada e retomada em rampa ascendente."""
import sys
from pathlib import Path
from math import pi, sin, cos, sqrt
from random import Random
from mathutils import Vector, noise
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


def monte():
    R.usar('Britado')
    rng = Random(1702)
    noise.seed_set(1702)
    n,k = 280,115
    verts,faces = [(0,0,4.31)],[]
    for i in range(1,k+1):
        t = i/k
        for j in range(n):
            a = j*2*pi/n
            r = t*(5.42+.073*sin(7*a)+.118*cos(5*a)+.044*cos(19*a))
            x,y = r*cos(a),r*sin(a)
            z = 4.31*(1-t)
            fine = noise.fractal(Vector((x,y,z))*1.6,.9,2.1,5)
            z += min(1,t*6,(1-t)*16)*(.127*fine+.054*sin(31*a+3*t)+rng.uniform(-.041,.041))
            verts.append((x,y,max(0,z)))
            j0 = 1+(i-1)*n+j
            j1 = 1+(i-1)*n+(j+1)%n
            if i==1:
                faces.append((0,j0,j1))
            else:
                faces.extend([(j0-n,j1-n,j0),(j1-n,j1,j0)])
    faces.append(tuple(range(1+n*(k-1),1+n*k)))
    terreno = R.mesh('Talude • material britado',verts,faces,agregado(),b=0)
    # Recorte exato do volume ocupado por paredes, teto e boca da galeria.
    cutter = R.caixa('Gabarito temporário',(1.8,0,1.25),(8.6,2.64,2.62),R.con,0)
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
            if pt.x>-2.5-r and abs(pt.y)<1.32+r and pt.z<2.56+r:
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
        r = 5.39+.073*sin(7*a)+.118*cos(5*a)+.044*cos(19*a)+rng.random()**3*.36
        x,y = r*cos(a),r*sin(a)
        if x>0 and abs(y)<1.65:
            continue
        rocks.append((Vector((x,y,0)),.021+.106*rng.random()**3))
    pedras('Saia • rolados',rocks,937)
    o = R.objects[-1]
    for i in range(0,len(o.data.vertices),10):
        group = o.data.vertices[i:i+10]
        h = min(v.co.z for v in group)
        for v in group:
            v.co.z -= h
    o.data.update()


def galeria():
    R.usar('Galeria')
    caixa = R.caixa
    caixa('Parede de fundo',(-2.39,0,1.16),(.22,2.64,2.32),R.con,.012)
    for s in (-1,1):
        R.usar('Parede frontal' if s<0 else 'Galeria')
        caixa('Muro de contenção',(.55,1.19*s,1.16),(5.66,.26,2.32),R.con,.012)
        # Alas de contenção acompanhando a saia do monte.
        pts = [(x,s*y,z) for y in (1.06,1.32) for x,z in ((3.38,0),(5.55,0),(5.55,.31),(3.38,2.29))]
        R.mesh('Ala da galeria',pts,R.strip(4,2,False)+[range(4),range(4,8)],R.con,b=.017)
        caixa('Pilastra do emboque',(3.305,s*1.22,1.23),(.25,.45,2.46),R.con,.014)
        caixa('Rodapé',(4.57,s*1.19,.095),(2.56,.39,.19),R.con,.012)
        for x in (3.54,4.24,4.94,5.48):
            z = 2.3-(x-3.38)*.91
            R.tubo('Montante de proteção',(x,s*1.18,z-.04),(x,s*1.18,z+.6),.049,R.railpaint)
            caixa('Sapata do montante',(x,s*1.18,z-.011),(.094,.16,.083),R.dark)
        for dz in (.31,.6):
            R.tubo('Defensa',(3.39,s*1.18,2.29+dz),(5.49,s*1.18,.38+dz),.047,R.railpaint)
        # Linhas de serviço presas ao concreto.
        for z in (1.96,2.1):
            R.tubo('Eletroduto',(-2.28,s*.995,z),(3.3,s*.995,z),.046,R.zinc)
        for x in (-2.1,-.91,.28,1.47,2.66,3.26):
            caixa('Abraçadeira',(x,s*1.022,2.03),(.048,.083,.265),R.dark)
    R.usar('Galeria')
    for s in (-1,1):
        caixa('Laje lateral',(.44,s*.88,2.44),(5.88,.88,.24),R.con,.012)
    for x1,x2 in ((-2.5,-1.64),(-.76,.11),(.99,3.38)):
        caixa('Laje entre bocas',((x1+x2)/2,0,2.44),(x2-x1,.88,.24),R.con,.009)
    caixa('Viga de portal',(3.32,0,2.484),(.34,2.95,.342),R.con,.015)
    caixa('Proteção de gabarito',(3.501,0,2.47),(.034,2.74,.194),R.yellow)
    for j in range(-7,8):
        y = j*.177
        pts = [(x,y+dy,z) for x in (3.518,3.524) for dy,z in
               ((-.085,2.373),(.002,2.373),(.087,2.567),(0,2.567))]
        R.mesh('Faixa de advertência',pts,R.strip(4,2,False)+[range(4),range(4,8)],R.rub,b=0)
    for y in (-.81,.81):
        caixa('Caixa da luminária',(3.19,y,2.272),(.33,.155,.082),R.dark)
        caixa('Lente prismática',(3.19,y,2.222),(.303,.138,.021),R.white)


def alimentador(x,numero):
    R.usar('Alimentadores')
    box = R.caixa
    # Transição fixa da abertura da laje até a bica do alimentador.
    pts = [(x+a*r,b*r,z) for r,z in ((.241,1.81),(.44,2.32))
           for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    o = R.mesh('Funil de retomada',pts,R.strip(4,2,False),R.paint,b=0)
    o.modifiers.new('Revestimento','SOLIDIFY').thickness=.016
    for s in (-1,1):
        box('Flange superior',(x,s*.465,2.3),(1,.075,.04),R.head)
        box('Flange superior',(x+s*.465,0,2.3),(.075,.855,.04),R.head)
        for j in range(-2,3):
            R.bolt((x+j*.192,s*.466,2.28),-R.Z,.018)
    mov = R.vazio('Calha vibratória '+str(numero),(x,0,1.65),'Alimentadores')
    R.usar('Alimentadores',mov)
    box('Mesa',(x+.097,0,1.529),(1.278,.69,.058),R.paint)
    box('Forro de desgaste',(x+.097,0,1.57),(1.278,.628,.024),R.pu)
    box('Fechamento',(x-.52,0,1.695),(.043,.64,.282),R.paint)
    for s in (-1,1):
        box('Lateral',(x+.097,s*.334,1.7),(1.276,.037,.29),R.paint)
        box('Rebordo',(x+.097,s*.35,1.85),(1.276,.071,.024),R.iron)
        for j in range(9):
            R.bolt((x-.46+j*.139,s*.353,1.609),s*R.Y,.014)
        R.cilindro('Vibrador elétrico',(x+.055,s*.48,1.681),.117,.357,R.motor,R.X)
        box('Mesa do vibrador',(x+.055,s*.385,1.68),(.286,.068,.184),R.dark)
        for k in (-1,1):
            R.cilindro('Capa do excêntrico',(x+.055+k*.187,s*.48,1.681),.131,.098,R.yellow,R.X)
            R.cilindro('Tampa',(x+.055+k*.238,s*.48,1.681),.097,.01,R.head,R.X)
            R.anel_parafusos((x+.055+k*.243,s*.48,1.681),R.X*k,.076,6,.012,.016)
        for j in range(9):
            t = j*2*pi/9
            R.cilindro('Nervura',(x+.055,s*(.48+.115*cos(t)),1.681+.115*sin(t)),.009,.255,R.motor,R.X,12)
        for xx in (x-.394,x+.504):
            box('Orelha de suspensão',(xx,s*.449,1.65),(.17,.198,.058),R.head)
            R.usar('Alimentadores')
            box('Ancoragem',(xx,s*.48,2.277),(.17,.164,.067),R.head)
            R.tubo('Tirante',(xx,s*.48,1.614),(xx,s*.48,2.244),.024,R.steel)
            R.bolt((xx,s*.48,1.621),-R.Z,.024,True)
            for z in (1.72,1.993):
                R.cilindro('Prato',(xx,s*.48,z),.064,.025,R.dark)
            path = []
            for j in range(92):
                t = j*2*pi/13
                path.append(Vector((xx+.044*cos(t),s*.48+.044*sin(t),1.732+j*.249/91)))
            verts = [pt+Vector((.009*cos(j*pi/4)*cos(i*2*pi/13),
                                .009*cos(j*pi/4)*sin(i*2*pi/13),.009*sin(j*pi/4)))
                     for i,pt in enumerate(path) for j in range(8)]
            R.mesh('Mola helicoidal',verts,R.strip(8,len(path),False),R.iron,b=0)
            R.usar('Alimentadores',mov)
    box('Brita sobre a mesa',(x+.18,0,1.617),(1.05,.51,.068),R.ore,.014)
    rng = Random(numero)
    pedras('Brita de retomada',[(Vector((x+rng.uniform(-.33,.696),rng.uniform(-.247,.247),1.65)),
                                 rng.uniform(.014,.043)) for _ in range(375)],numero)


if __name__ == '__main__':
    R.reset()
    monte()
    galeria()
    alimentador(-1.2,1)
    alimentador(.55,2)
    linha = correia('Retomada',(-1.85,0,.74),(5.72,0,1.39),chute=False,conexoes=False,inicio_carga=1.32)
    R.conexao('entrada',(0,0,4.31),R.Z,.8,'sólidos')
    R.conexao('saida',linha['p'](linha['comprimento']+.33,0,.02),-R.Z,.544,'sólidos')
    R.vazio('CAM_escala',(4.61,-3.93,0),'Referências')
    R.close('a',(4.13,0,1.43),(1,-.49,.45),5.49)
    cam = R.close('b',(-.21,0,1.55),(.275,-1,.042),4.36,ocultar=['Britado','Parede frontal'])
    cam['luz'] = (.1,-1.32,1.96)
    entregar('pilha')

