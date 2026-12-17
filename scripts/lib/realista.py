"""Biblioteca realista v1. Coordenadas mundiais em metros, Z para cima."""
import bpy, bmesh, math
from math import pi, sin, cos, tan, acos, sqrt, atan2, radians
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path


cache={}
objects=[]
cols={}
materiais={}
_parent=None
_current=None

def colecao(nome):
    """Obtém ou cria uma coleção na cena sem trocar o destino."""
    c=bpy.data.collections.get(nome)
    if c is None:
        c=bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(c)
    cols[nome]=c
    return c

def usar(nome,pai=None):
    """Escolhe o destino das próximas malhas e, opcionalmente, um pivô."""
    global _parent,_current
    _parent=pai
    _current=colecao(nome)
    return _current

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    cache.clear()
    objects.clear()
    cols.clear()
    materiais.clear()
    paleta()
    usar('Fixo')
    return bpy.context.scene

def salvar(arquivo):
    path=Path(arquivo).resolve()
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    return path

def vazio(nome,posicao=(0,0,0),colecao_nome=None,tamanho=.25):
    if bpy.data.objects.get(nome):
        raise ValueError('Nome duplicado: '+nome)
    o=bpy.data.objects.new(nome,None)
    (colecao(colecao_nome) if colecao_nome else _current).objects.link(o)
    o.location=posicao
    o.empty_display_size=tamanho
    return o

def _unit(v):
    u=Vector(v)
    if u.length<1e-8: raise ValueError('Direção nula')
    return u.normalized()

def conexao(nome,posicao,direcao,diametro,tipo='polpa'):
    if tipo not in ('polpa','sólidos','água','ar') or diametro<=0:
        raise ValueError('Tipo ou diâmetro inválido')
    u=_unit(direcao)
    o=vazio('CX_'+nome,posicao,'Conexões',max(.09,diametro*.6))
    o.empty_display_type='SINGLE_ARROW'
    o.rotation_euler=u.to_track_quat('Z','Y').to_euler()
    o['tipo']=tipo
    o['diametro_m']=float(diametro)
    o['direcao']=list(u)
    return o

def close(letra,alvo,direcao,largura,ocultar=()):
    if letra not in ('a','b') or largura<=0:
        raise ValueError('Close inválido')
    o=vazio('CAM_close_'+letra,alvo,'Referências')
    o['direcao']=list(_unit(direcao))
    o['largura_m']=float(largura)
    o['ocultar']='|'.join(ocultar)
    return o

def mat(name,color,metal=.4,rough=.44,grain=0):
    if bpy.data.materials.get(name): return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    c=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))
    m.diffuse_color=(*c,1)
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    p=nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough)]:
        p.inputs[k].default_value=v
    if metal==.06:
        p.inputs['Coat Weight'].default_value=.18
        p.inputs['Coat Roughness'].default_value=.35
    geo=nodes.new('ShaderNodeNewGeometry')
    clouds=nodes.new('ShaderNodeMixRGB')
    clouds.inputs[0].default_value=.35
    for i,scale in enumerate((3.5,22),1):
        tex_noise=nodes.new('ShaderNodeTexNoise')
        tex_noise.inputs['Scale'].default_value=scale
        link(geo.outputs['Position'],tex_noise.inputs[0])
        link(tex_noise.outputs[0],clouds.inputs[i])
    roughness=nodes.new('ShaderNodeMapRange')
    delta=.05 if name=='Segurança' else (.12 if metal==.55 else .14)
    for i,val in enumerate((.29,.71,max(.04,rough-delta),min(1,rough+delta)),1):
        roughness.inputs[i].default_value=val
    link(clouds.outputs[0],roughness.inputs[0])
    link(roughness.outputs[0],p.inputs['Roughness'])
    if grain:
        tex=nodes.new('ShaderNodeTexCoord')
        noise=nodes.new('ShaderNodeTexNoise')
        link(tex.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=6
        ramp=nodes.new('ShaderNodeValToRGB')
        for e,f in zip(ramp.color_ramp.elements,[.79,1.16] if grain==88 else [.82,1.16]):
            e.color=(*(a*f for a in c),1)
        link(noise.outputs['Fac'],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.0045 if grain==88 else .0022
        bump.inputs['Strength'].default_value=.55
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
        if grain in (3,4,6,8,88):
            sep=nodes.new('ShaderNodeSeparateXYZ')
            link(geo.outputs['Position'],sep.inputs[0])
            fine=nodes.new('ShaderNodeTexNoise')
            fine.inputs['Scale'].default_value=45
            link(geo.outputs['Position'],fine.inputs[0])
            relief=nodes.new('ShaderNodeMixRGB')
            relief.inputs[0].default_value=.35
            link(noise.outputs[0],relief.inputs[1])
            link(fine.outputs[0],relief.inputs[2])
            link(relief.outputs[0],bump.inputs['Height'])
            height=nodes.new('ShaderNodeMapRange')
            height.inputs[1].default_value=0
            height.inputs[2].default_value=.9 if grain==88 else 1.7
            height.inputs[3].default_value=0 if name=='Segurança' else .36
            height.inputs[4].default_value=0 if name=='Segurança' else .026
            link(sep.outputs['Z'],height.inputs[0])
            dirt=nodes.new('ShaderNodeMath')
            dirt.operation='MULTIPLY'
            link(height.outputs[0],dirt.inputs[0])
            link(fine.outputs[0],dirt.inputs[1])
            mix=nodes.new('ShaderNodeMixRGB')
            link(dirt.outputs[0],mix.inputs[0])
            link(ramp.outputs[0],mix.inputs[1])
            mix.inputs[2].default_value=(.106,.078,.054,1)
            link(mix.outputs[0],p.inputs['Base Color'])
            if grain==88 or name.startswith('Esmalte'):
                # Sujeira localizada: poeira de baixa amplitude.
                macro=nodes.new('ShaderNodeTexNoise')
                macro.inputs['Scale'].default_value=46 if grain==88 else 27
                macro.inputs['Detail'].default_value=5
                link(geo.outputs['Position'],macro.inputs[0])
                clouds=nodes.new('ShaderNodeMixRGB')
                clouds.inputs[0].default_value=.38
                link(macro.outputs[0],clouds.inputs[1])
                link(fine.outputs[0],clouds.inputs[2])
                contrast=nodes.new('ShaderNodeMapRange')
                for i,val in enumerate((.32,.69,.19,.81),1): contrast.inputs[i].default_value=val
                link(clouds.outputs[0],contrast.inputs[0])
                link(contrast.outputs[0],dirt.inputs[1])
                height.inputs[1].default_value=0 if grain==88 else .86
                height.inputs[2].default_value=1.90 if grain==88 else 4.35
                height.inputs[3].default_value=.52 if grain==88 else .31
                height.inputs[4].default_value=.012
                mix.inputs[2].default_value=(.059,.04,.024,1) if grain==88 else (.115,.092,.071,1)
                if grain==88:
                    stain=nodes.new('ShaderNodeMapRange')
                    for i,val in enumerate((1.60,1.84,0,.42),1): stain.inputs[i].default_value=val
                    link(sep.outputs['Z'],stain.inputs[0])
                    add=nodes.new('ShaderNodeMath')
                    add.operation='ADD'
                    link(height.outputs[0],add.inputs[0])
                    link(stain.outputs[0],add.inputs[1])
                    link(add.outputs[0],dirt.inputs[0])
            if grain in (4,8):
                wear=nodes.new('ShaderNodeValToRGB')
                wear.color_ramp.elements[0].position=.55 if name=='Segurança' else (.519 if grain==8 else .536)
                wear.color_ramp.elements[1].position=.68 if name=='Segurança' else (.597 if grain==8 else .66)
                link(geo.outputs['Pointiness'],wear.inputs[0])
                edge=nodes.new('ShaderNodeMixRGB')
                link(wear.outputs[0],edge.inputs[0])
                link(mix.outputs[0],edge.inputs[1])
                edge.inputs[2].default_value=(.84,.437,.001,1) if name=='Segurança' else (.24,.22,.19,1)
                link(edge.outputs[0],p.inputs['Base Color'])
    return m

def concreto_formas(m):
    # Máscaras métricas no espaço da cena. A mesma junta altera a cor e o
    # relevo, para preservar a leitura também num bake apenas de albedo.
    tree=m.node_tree
    nodes,link=tree.nodes,tree.links.new
    if nodes.get('Juntas e formas'): return
    p=nodes.get('Principled BSDF')
    geo=nodes.new('ShaderNodeNewGeometry')
    def math_op(op,a,b=0):
        n=nodes.new('ShaderNodeMath')
        n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(float,int)): n.inputs[i].default_value=v
            else: link(v,n.inputs[i])
        return n.outputs[0]
    def xyz(socket):
        n=nodes.new('ShaderNodeSeparateXYZ')
        link(socket,n.inputs[0])
        return n.outputs
    def mul(a,b): return math_op('MULTIPLY',a,b)
    def add(a,b): return math_op('ADD',a,b)
    def dist(v,step,shift):
        u=math_op('FRACT',mul(add(v,shift),1/step))
        return mul(step,math_op('MINIMUM',u,math_op('SUBTRACT',1,u)))
    def mark(d,r):
        n=nodes.new('ShaderNodeMapRange')
        for i,v in enumerate((r*.46,r,1,0),1): n.inputs[i].default_value=v
        link(d,n.inputs[0])
        return n.outputs[0]
    x,y,z=xyz(geo.outputs['Position'])
    nx,ny,nz=xyz(geo.outputs['True Normal'])
    flat=math_op('GREATER_THAN',math_op('ABSOLUTE',nz),.72)
    wall=math_op('SUBTRACT',1,flat)
    # Projetar no plano dominante. Não deixar juntas horizontais em toda a face.
    side=math_op('GREATER_THAN',math_op('ABSOLUTE',nx),math_op('ABSOLUTE',ny))
    u=add(mul(side,y),mul(math_op('SUBTRACT',1,side),x))
    saw=mark(math_op('MINIMUM',dist(x,3.4,.24),dist(y,3.4,.31)),.009)
    seam=mark(math_op('MINIMUM',dist(u,2.4,1.06),dist(z,1.2,.12)),.008)
    a,b=dist(u,1.2,.46),dist(z,.6,-.18)
    tie=mark(math_op('SQRT',add(mul(a,a),mul(b,b))),.025)
    mask=add(mul(flat,saw),mul(wall,math_op('MAXIMUM',mul(.67,seam),tie)))
    panel=add(math_op('FLOOR',mul(add(u,1.06),1/2.4)),mul(13,math_op('FLOOR',mul(add(z,.12),1/1.2))))
    tone=mul(wall,mul(.135,math_op('FRACT',mul(7.3,math_op('SINE',panel)))))
    tint=nodes.new('ShaderNodeMixRGB')
    tint.name='Juntas e formas'
    tint.blend_type='MULTIPLY'
    tint.inputs[2].default_value=(.20,.19,.18,1)
    link(add(tone,mul(.84,mask)),tint.inputs[0])
    link(p.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    link(tint.outputs[0],p.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump')
    bump.invert=True
    bump.inputs['Distance'].default_value=.010
    bump.inputs['Strength'].default_value=.84
    link(mask,bump.inputs['Height'])
    link(p.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],p.inputs['Normal'])

def paleta():
    global paint, head, dark, steel, iron, zinc, rub, con, yellow, motor, white, bearing, gearbox, sheet, railpaint, pu, slurry, ore
    if materiais: return materiais
    paint=mat('Esmalte | azul petróleo','384F5D',.06,.43,3)
    head=mat('Fundido | azul ardósia','303F48',.06,.47,4)
    dark=mat('Estrutura | grafite','313E4A',.06,.46,4)
    steel=mat('Aço torneado','A9B1B5',.88,.28,22)
    iron=mat('Aço carbono','626E76',.78,.36,12)
    zinc=mat('Galvanizado','C5C8C6',.62,.55,36)
    rub=mat('Elastômero','23292F',.04,.68)
    con=mat('Concreto aparente','908D84',0,.86,88)
    yellow=mat('Segurança','F5B800',0,.5,8)
    motor=mat('Motor | verde mineral','2D665F',.06,.43,6)
    white=mat('Marfim','E1E3DA',.06,.47)
    steel.node_tree.nodes.get('Principled BSDF').inputs['Anisotropic'].default_value=.25
    steel.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.25
    bearing=mat('Mancais | grafite','3C4449',.06,.47,4)
    gearbox=mat('Redutor | aço azulado','667882',.06,.44,3)
    sheet=mat('Chapa | cinza basalto','646B6B',.06,.5,4)
    railpaint=yellow
    global gear_grease
    gear_grease=mat('Graxa grafitada','202326',.55,.30,22)
    pu=mat('Revestimento | poliuretano','854633',.04,.67,31)
    slurry=mat('Polpa | água turva','715A41',.05,.21,19)
    ore=mat('Minério | pilha','766254',.11,.81,26)
    materiais.update(paint=paint, head=head, dark=dark, steel=steel, iron=iron, zinc=zinc, rub=rub, con=con, yellow=yellow, motor=motor, white=white, bearing=bearing, gearbox=gearbox, sheet=sheet, railpaint=railpaint, pu=pu, slurry=slurry, ore=ore, gear_grease=gear_grease)
    concreto_formas(con)
    for m in set(materiais.values()):
        m.diffuse_color=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value
    shader=yellow.node_tree.nodes.get('Principled BSDF')
    print('Segurança | Base Color',tuple(shader.inputs['Base Color'].default_value),
          'diffuse_color',tuple(yellow.diffuse_color),'Metallic',shader.inputs['Metallic'].default_value,
          'Roughness',shader.inputs['Roughness'].default_value)
    return materiais

def mesh(n,v,f,m,pos=(0,0,0),b=.004,q=None,key=None):
    k=(key,m.name)
    if key and k in cache:
        d=cache[k]
    else:
        d=bpy.data.meshes.new(n)
        d.from_pydata(v,[],f)
        d.materials.append(m)
        bm=bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        for face in bm.faces: face.smooth=True
        for e in bm.edges: e.smooth=e.is_manifold and e.calc_face_angle()<.42
        bm.to_mesh(d)
        bm.free()
        d.update()
        if key: cache[k]=d
    o=bpy.data.objects.new(n,d)
    _current.objects.link(o)
    objects.append(o)
    if _parent is not None:
        o.parent=_parent
        o.matrix_parent_inverse=_parent.matrix_basis.inverted()
    o.location=pos
    if q:
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=q
    if b:
        mod=o.modifiers.new('Raio de borda','BEVEL')
        mod.width=b
        mod.segments=3 if b>=.006 else 2
        mod.limit_method='ANGLE'
        mod.angle_limit=.42
        mod.harden_normals=True
    return o

X=Vector((1,0,0))
Z=Vector((0,0,1))
Y=Vector((0,1,0))
def box(n,p,d,m,b=.006,q=None):
    x,y,z=[i/2 for i in d]
    v=[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f=[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    return mesh(n,v,f,m,p,min(b,min(d)*.23),q,('box',*d))

def beam(n,a,b,w,h,m):
    u=Vector(b)-Vector(a)
    return box(n,(Vector(a)+Vector(b))/2,(u.length,w,h),m,.004,X.rotation_difference(u.normalized()))

def strip(N,K,loop=True):
    return [(j*N+i,j*N+(i+1)%N,((j+1)%K)*N+(i+1)%N,((j+1)%K)*N+i)
            for j in range(K if loop else K-1) for i in range(N)]

def lathe(n,p,profile,m,b=.004,N=128,axis=X,closed=True):
    v=[(x,r*cos(i*2*pi/N),r*sin(i*2*pi/N)) for x,r in profile for i in range(N)]
    f=strip(N,len(profile),closed)
    if not closed: f.extend([list(range(N)),list(range(len(v)-N,len(v)))])
    return mesh(n,v,f,m,p,b,X.rotation_difference(Vector(axis).normalized()),('rev',tuple(profile),N,closed))

def cyl(n,p,r,l,m=None,axis=X,N=48,b=.003):
    return lathe(n,p,[(-l/2,r),(l/2,r)],m or steel,min(b,l*.18,r*.25),N,axis,False)

def tube(n,p,ri,ro,l,m,b=.004,N=128,axis=X):
    t=l/2
    return lathe(n,p,[(-t,ri),(-t,ro),(t,ro),(t,ri)],m,min(b,l*.22,(ro-ri)*.22),N,axis)

def rod(n,a,b,r,m):
    u=Vector(b)-Vector(a)
    return cyl(n,(Vector(a)+Vector(b))/2,r,u.length,m,u,20,.001)

def bolt(p,axis=X,r=.034,nut=False):
    u=Vector(axis).normalized()
    p=Vector(p)
    cyl('Arruela',p+u*r*.1,r*1.24,r*.2,iron,u,24,.0008)
    cyl('Porca' if nut else 'Cabeça sextavada',p+u*r*.56,r,r*.72,steel,u,6,.0016)
    if nut: cyl('Ponta de prisioneiro',p+u*r*1.09,r*.54,r*.34,iron,u,16,.001)

def circle(N,r,phase=0):
    for i in range(N):
        a=(i+phase)*2*pi/N
        yield a,r*cos(a),r*sin(a)

def figura(posicao):
    paleta()
    usar("Escala humana")
    orange=mat('Alta visibilidade','D66224',.04,.64)
    cloth=mat('Sarja','223449',.02,.77)
    skin=mat('Pele','935F4A',0,.62)
    H=Vector(posicao)
    def person(n,p,rows,m):
        v=[(dx+rx*cos(t*pi/12),dy+ry*sin(t*pi/12),z) for z,rx,ry,dx,dy in rows for t in range(24)]
        mesh(n,v,strip(24,len(rows),False)+[list(range(24)),list(range(len(v)-24,len(v)))],m,H+Vector(p),.003)
    def section(n,p,rows,m):
        person(n,p,[(z,a,b,0,0) for z,a,b in rows],m)
    section('Jaqueta',(0,0,0),[(.855,.15,.114),(.95,.17,.128),(1.05,.16,.115),(1.31,.202,.137),(1.394,.212,.103),(1.46,.084,.077)],orange)
    for h,w,d in [(1.024,.171,.123),(1.237,.20,.139)]:
        section('Refletivo',(0,0,0),[(h,w,d),(h+.04,w+.004,d+.003)],zinc)
    for s in (-1,1):
        x=.114*s
        y=.062*s
        person('Calça',(0,0,0),[(.12,.078,.083,x,y),(.29,.069,.074,x,y),(.48,.078,.09,x*.94,y-.018),(.52,.082,.095,x*.91,y),(.76,.093,.101,x*.77,y*.5),(.932,.084,.11,x*.69,0)],cloth)
        box('Botina',H+Vector((x,y-.038,.068)),(.158,.274,.136),rub,.03)
        person('Manga',(0,0,0),[(.863,.05,.054,.282*s,-.085),(.94,.065,.063,.275*s,-.058),(1.106,.071,.07,.25*s,.017),(1.324,.081,.089,.196*s,0),(1.392,.043,.061,.17*s,0)],orange)
        section('Luva',(.282*s,-.094,0),[(.719,.027,.044),(.79,.051,.064),(.873,.046,.047)],dark)
    cyl('Pescoço',H+1.477*Z,.067,.115,skin,Z)
    section('Rosto',(0,0,0),[(1.494,.055,.078),(1.564,.088,.109),(1.644,.092,.106),(1.69,.057,.079)],skin)
    section('Óculos',(0,-.022,0),[(1.571,.091,.101),(1.616,.097,.099)],dark)
    section('Capacete',(0,0,0),[(1.636,.121,.146),(1.654,.123,.148),(1.661,.112,.123),(1.713,.093,.105),(1.744,.056,.067),(1.75,.036,.038)],white)


def caixa(nome,centro,dim,material=None,bevel=.006,rotacao=None):
    if min(dim)<=0: raise ValueError('Dimensão inválida')
    return box(nome,centro,dim,material or paint,bevel,rotacao)

def chapa(nome,centro,largura,comprimento,espessura,material=None,rotacao=None):
    return caixa(nome,centro,(largura,comprimento,espessura),material or sheet,.003,rotacao)

def cilindro(nome,centro,raio,comprimento,material=None,eixo=Z,faces=64,bevel=.003):
    if min(raio,comprimento)<=0: raise ValueError('Cilindro inválido')
    return cyl(nome,centro,raio,comprimento,material or paint,_unit(eixo),faces,bevel)

def cone(nome,centro,raio_base,raio_topo,altura,material=None,eixo=Z,faces=64,bevel=.004):
    if min(raio_base,raio_topo)<0 or max(raio_base,raio_topo)<=0 or altura<=0:
        raise ValueError('Cone inválido')
    if raio_base*raio_topo:
        return lathe(nome,centro,[(-altura/2,raio_base),(altura/2,raio_topo)],
                     material or paint,bevel,faces,_unit(eixo),False)
    sign=1 if raio_base else -1
    v=[(-sign*altura/2,y,z) for _,y,z in circle(faces,max(raio_base,raio_topo))]
    v.append((sign*altura/2,0,0))
    f=[list(range(faces))]+[(i,(i+1)%faces,faces) for i in range(faces)]
    return mesh(nome,v,f,material or paint,centro,bevel,X.rotation_difference(_unit(eixo)))

def tubo(nome,a,b,diametro,material=None,parede=0,faces=32):
    u=Vector(b)-Vector(a)
    p=(Vector(a)+Vector(b))*.5
    if not 0<=parede<diametro/2: raise ValueError('Parede inválida')
    if parede:
        return tube(nome,p,diametro/2-parede,diametro/2,u.length,material or iron,
                    .003,faces,_unit(u))
    return cilindro(nome,p,diametro/2,u.length,material or iron,_unit(u),faces)

def perfil(nome,a,b,tipo,largura,altura,espessura,material=None,giro=0):
    """Extrusão única sem junções internas, eixo local X longitudinal."""
    a,b=Vector(a),Vector(b)
    u=_unit(b-a)
    w,h,t=largura/2,altura/2,espessura
    if not 0<t<min(w,h): raise ValueError('Espessura inválida')
    if tipo in ('I','H'):
        points=[(-w,-h),(w,-h),(w,-h+t),(t/2,-h+t),(t/2,h-t),(w,h-t),
                (w,h),(-w,h),(-w,h-t),(-t/2,h-t),(-t/2,-h+t),(-w,-h+t)]
    elif tipo=='U':
        points=[(-w,-h),(w,-h),(w,-h+t),(-w+t,-h+t),(-w+t,h-t),(w,h-t),(w,h),(-w,h)]
    elif tipo in ('L','cantoneira'):
        points=[(-w,-h),(w,-h),(w,-h+t),(-w+t,-h+t),(-w+t,h),(-w,h)]
    else: raise ValueError('Perfil inválido: '+tipo)
    n=len(points)
    v=[(x,y,z) for x in [-(b-a).length/2,(b-a).length/2] for y,z in points]
    f=strip(n,2,False)+[list(range(n)),list(range(n,2*n))]
    q=u.to_track_quat('X','Z')@Quaternion(X,giro)
    return mesh(nome,v,f,material or dark,(a+b)*.5,min(.003,t*.18),q)

def parafuso(posicao,eixo=Z,diametro=.024,comprimento=.06):
    """Da face sob a cabeça à face da porca, com haste no meio."""
    start=len(objects)
    p=Vector(posicao)
    u=_unit(eixo)
    bolt(p,-u,diametro*.92)
    tubo('Haste',p,p+u*comprimento,diametro,iron,faces=16)
    bolt(p+u*comprimento,u,diametro*.92,True)
    return objects[start:]

def anel_parafusos(centro,eixo,raio,quantidade,diametro=.024,comprimento=.06,fase=0):
    start=len(objects)
    u=_unit(eixo)
    q=X.rotation_difference(u)
    for a,y,z in circle(quantidade,raio,fase):
        parafuso(Vector(centro)+q@Vector((0,y,z)),u,diametro,comprimento)
    return objects[start:]

def flange(nome,centro,eixo,diametro_interno,diametro_externo,espessura,material=None,
           quantidade=0,diametro_parafuso=.024):
    if not 0<diametro_interno<diametro_externo: raise ValueError('Diâmetros inválidos')
    u=_unit(eixo)
    o=tube(nome,centro,diametro_interno/2,diametro_externo/2,espessura,material or iron,axis=u)
    if quantidade:
        anel_parafusos(Vector(centro)-u*espessura/2,u,(diametro_interno+diametro_externo)/4,
                       quantidade,diametro_parafuso,espessura)
    return o

def grade(centro,comprimento,largura,altura=.038,passo=.04,material=None,giro=0):
    """Centro na superfície de circulação. Barras portantes ao longo de X."""
    start=len(objects)
    q=Quaternion(Z,giro)
    for i in range(2):
        length,span,step,w,h=((comprimento,largura,passo,.006,altura),
                              (largura,comprimento,.10,.009,.012))[i]
        count=max(1,math.ceil((span-w)/step))
        for j in range(count+1):
            t=(span-w)*(j/count-.5)
            delta=Vector((t,0,-h/2) if i else (0,t,-h/2))
            d=(w,length,h) if i else (length,w,h)
            box('Grade | travessa' if i else 'Grade | portante',Vector(centro)+q@delta,
                d,material or zinc,.001,q)
    return objects[start:]

def guarda_corpo(a,b,altura=1.10,passo=1.3,material=None,rodape=True):
    start=len(objects)
    a,b=Vector(a),Vector(b)
    m=material or railpaint
    n=max(1,math.ceil((b-a).length/passo))
    for i in range(n+1):
        p=a.lerp(b,i/n)
        rod('Montante',p,p+Z*altura,.025,m)
    for z in (altura/2,altura):
        rod('Travessa' if z<altura else 'Corrimão',a+Z*z,b+Z*z,.023,m)
    if rodape:
        u=b-a
        q=_unit(u).to_track_quat('X','Z')
        slope=math.hypot(u.x,u.y)/u.length
        if slope<.01: raise ValueError('Rodapé vertical')
        box('Rodapé 150 mm',(a+b)*.5+Z*.075,(u.length,.018,.15*slope),m,.003,q)
    return objects[start:]

def escada(inicio,fim,largura=.95,degraus=None,altura=1.10):
    """Do centro do pé no piso ao centro da borda superior do patamar."""
    start=len(objects)
    a,b=Vector(inicio),Vector(fim)
    d=b-a
    n=degraus or math.ceil(d.z/.18)
    u=_unit(Vector((d.x,d.y,0)))
    if n<2 or d.z<=0: raise ValueError('Escada requer desnível positivo')
    normal=Z.cross(u)
    pitch=math.hypot(d.x,d.y)/n
    giro=math.atan2(u.y,u.x)
    for i in range(1,n+1):
        p=a.lerp(b,i/n)-u*pitch*.5
        grade(p,largura-.04,pitch,altura=.04,giro=giro+pi/2)
        box('Nariz antiderrapante',p-u*(pitch-.016)/2-Z*.021,
            (.016,largura-.04,.043),iron,.002,Quaternion(Z,giro))
    for sign in (-1,1):
        off=normal*sign*largura*.5
        # A lateral segue o lance e termina com cortes verticais nas extremidades.
        v=[p+off+normal*t+Z*h for t in (-.036,.036)
           for p,h in [(a,0),(b,-.155),(b,.045),(a,d.z/n+.045)]]
        mesh('Longarina',v,strip(4,2,False)+[(0,1,2,3),(4,5,6,7)],dark)
        guarda_corpo(a+off+Z*d.z/n,b+off,altura)
    return objects[start:]

def marinheiro(base,altura,largura=.52,passo=.29,gaiola=True):
    """Escada vertical em XZ. Acesso e gaiola no lado -Y."""
    start=len(objects)
    base=Vector(base)
    n=math.ceil(altura/passo)
    for t in (-1,1):
        p=base+X*largura*.5*t
        rod('Montante de escada',p,p+Z*(altura+1.1),.027,dark)
    for j in range(1,n+1):
        p=base+Z*altura*j/n
        rod('Degrau',p-X*largura*.5,p+X*largura*.5,.016,zinc)
    if gaiola:
        bottom=min(2.2,altura*.6)
        count=math.ceil((altura+1.1-bottom)/.9)
        r=max(.36,largura/2+.066)
        outline=[base-X*largura/2]+[base+Vector((-r*cos(a),-.29-r*sin(a),0))
                                   for a in [k*pi/16 for k in range(17)]]+[base+X*largura/2]
        for i in range(count+1):
            off=Z*(bottom+(altura+1.1-bottom)*i/count)
            for a,b in zip(outline,outline[1:]):
                rod('Arco da gaiola',a+off,b+off,.014,railpaint)
        for p in outline[1:-1:4]:
            rod('Barra da gaiola',p+Z*bottom,p+Z*(altura+1.1),.012,railpaint)
    return objects[start:]

# Verificações no estado avaliado da cena, incluindo os modificadores.
def _meshes(group=None):
    if isinstance(group,str): group=bpy.data.collections[group]
    source=bpy.context.scene.objects if group is None else group.all_objects
    return [o for o in source if o.type=='MESH']

def _bounds(o,graph):
    ev=o.evaluated_get(graph)
    pts=[ev.matrix_world@Vector(p) for p in ev.bound_box]
    return [(min(a),max(a)) for a in zip(*pts)]

def _distance(a,b):
    return sum(max(0,x-t,u-y)**2 for (x,y),(u,t) in zip(a,b))**.5

def _compare(a,b,measure):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    meshes={}
    def geom(o):
        if o not in meshes:
            ev=o.evaluated_get(graph)
            v=[ev.matrix_world@p.co for p in ev.data.vertices]
            meshes[o]=(v,BVHTree.FromPolygons(v,[p.vertices[:] for p in ev.data.polygons]))
        return meshes[o]
    first,second=_meshes(a),_meshes(b)
    if not first or not second: raise ValueError('Coleção sem malhas')
    boxes={o:_bounds(o,graph) for o in first+second}
    best=math.inf
    pair=None
    hits=[]
    lower=math.inf
    for i,obj in enumerate(first):
        for j,other in enumerate(second):
            if obj==other or (a==b and j<=i): continue
            dist=_distance(boxes[obj],boxes[other])
            lower=min(lower,dist)
            if dist>0 and (not measure or dist>=best): continue
            v,tr=geom(obj)
            w,st=geom(other)
            if dist==0 and tr.overlap(st):
                hits.append((obj.name,other.name))
                best=0.
                pair=hits[-1]
            if measure and best>0:
                for pts,target in ((v,st),(w,tr)):
                    for p in pts:
                        d=target.find_nearest(p,min(1e20,best))[-1]
                        if d is not None:
                            best=d
                            pair=(obj.name,other.name)
    if math.isinf(lower): raise ValueError('Sem pares para comparar')
    print('BVH',str(a),'x',str(b),'| interseções',len(hits),hits[:12])
    if measure:
        print('Folga BVH amostrada (mm)',round(1000*best,3),pair,
              '| limite inferior AABB (mm)',round(1000*lower,3))
    return best,hits

def folga(a,b):
    return _compare(a,b,True)[0]

def intersecoes(a,b):
    return _compare(a,b,False)[1]

def verificar(pares=(),piso=0.,tolerancia=.006):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    boxes={o:_bounds(o,graph) for o in _meshes()}
    below=[o.name for o,b in boxes.items() if b[2][0]<piso-tolerancia]
    todo=[o for o,b in boxes.items() if b[2][0]<=piso+tolerancia and b[2][1]>=piso-tolerancia]
    left=set(boxes)-set(todo)
    while todo:
        a=boxes[todo.pop()]
        found=[o for o in left if all(x<=t+tolerancia and u<=y+tolerancia
                                       for (x,y),(u,t) in zip(a,boxes[o]))]
        todo.extend(found)
        left.difference_update(found)
    unsupported=sorted(o.name for o in left)
    print('Contato AABB',tolerancia*1000,'mm | objetos',len(boxes),
          '| sem caminho ao solo',len(left),unsupported[:25])
    print('Abaixo do piso',len(below),below[:25])
    hits=[p for a,b in pares for p in intersecoes(a,b)]
    return dict(sem_apoio=unsupported,abaixo=below,intersecoes=hits)
