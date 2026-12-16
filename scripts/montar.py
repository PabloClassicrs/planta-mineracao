import bpy, math
from mathutils import Vector
s=bpy.context.scene

assert 'Blockout' not in bpy.data.collections
raiz=bpy.data.collections.new('Blockout')
s.collection.children.link(raiz)

def grupo(nome,cor):
    
    col=bpy.data.collections.new(nome)
    raiz.children.link(col)
    mat=bpy.data.materials.new(nome)
    mat.diffuse_color=(*cor,1)

    return col,mat

def forma(par,nome,p,d,tipo='caixa',f=1,ang=0):
    col,mat=par
    x,y,h=d
    if tipo=='caixa':
        bpy.ops.mesh.primitive_cube_add(size=1)
    elif tipo=='bola':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.5)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=.5 if f<=1 else .5/f,radius2=.5*f if f<=1 else .5,depth=1)
    o=bpy.context.object
    o.name=nome
    col.objects.link(o)
    for c in list(o.users_collection):
        if c!=col: c.objects.unlink(o)
    o.data.materials.append(mat)
    for v in o.data.vertices:
        a,b,c=v.co
        v.co=(c*x,b*y,(.5-a)*h) if tipo=='tambor' else (a*x,b*y,(c+.5)*h)
    o.location=p
    o.rotation_euler.z=ang
    o.data.update()
    return o

def criar_terreno(p=(0,0,-0.2), d=(120,80,0.2), cor=(0.62,0.68,0.62)):
    par=grupo('Terreno',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Terreno',p,d,'caixa',1)

criar_terreno()

def criar_moega(p=(-55,0,0), d=(5,5,5), cor=(.92,.38,.06)):
    par=grupo('01 Moega',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'01 Moega',p,d,'cone',3)

criar_moega()

def criar_britador(p=(-47,0,0), d=(4,4,4), cor=(.68,.12,.055)):
    par=grupo('02 Britador',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Mandíbula fixa',(x-l*.25,y,z),(l*.5,w,h))
    forma(par,'Mandíbula móvel',(x+l*.375,y,z),(l*.25,w,h))

criar_britador()

def criar_peneira(p=(-39,0,0), d=(5,3,3), cor=(.96,.64,.05)):
    par=grupo('03 Peneira',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'03 Peneira',p,d,'caixa',1)

criar_peneira()

def criar_pilha(p=(-28,0,0), d=(10,10,4.5), cor=(.49,.27,.13)):
    par=grupo('04 Pilha',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'04 Pilha',p,d,'cone',0)

criar_pilha()

def criar_moinho(p=(-16,0,0), d=(5,3,3), cor=(.08,.34,.62)):
    par=grupo('05 Moinho',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'05 Moinho',p,d,'tambor',1)

criar_moinho()

def criar_hidrociclones(p=(-8,0,0), d=(4,4,6), cor=(.02,.56,.69)):
    par=grupo('06 Hidrociclones',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'06 Hidrociclones',p,d,'cone',3)

criar_hidrociclones()

def criar_cil_01(p=(1,-5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 01',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 01',p,d,'cil',1)

criar_cil_01()

def criar_cil_02(p=(1,5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 02',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 02',p,d,'cil',1)

criar_cil_02()

def criar_cil_03(p=(11,5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 03',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 03',p,d,'cil',1)

criar_cil_03()

def criar_cil_04(p=(11,-5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 04',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 04',p,d,'cil',1)

criar_cil_04()

def criar_cil_05(p=(21,-5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 05',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 05',p,d,'cil',1)

criar_cil_05()

def criar_cil_06(p=(21,5,0), d=(6,6,7), cor=(.025,.42,.31)):
    par=grupo('07 CIL 06',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'07 CIL 06',p,d,'cil',1)

criar_cil_06()

def criar_espessador(p=(36,5,0), d=(17,17,3), cor=(.26,.19,.54)):
    par=grupo('08 Espessador',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Cuba',p,(l,w,h-.15),'cil')
    forma(par,'Braço móvel',(x,y,z+h-.15),(l*.95,.38,.15))

criar_espessador()

def criar_barragem(p=(54,5,0), d=(12,24,2), cor=(.085,.45,.57)):
    par=grupo('09 Barragem',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'09 Barragem',p,d,'caixa',1)

criar_barragem()

def ligar(par,nome,a,b,w,h,z):
    x,y=a
    u,v=b
    forma(par,nome,((x+u)/2,(y+v)/2,z),(math.hypot(u-x,v-y),w,h),'caixa',1,math.atan2(v-y,u-x))

par=grupo('Correias',(.19,.17,.14))
for i,(a,b) in enumerate([(-53.82,-49),(-45,-41.5),(-36.5,-32),(-24,-18.5)]):
    ligar(par,'Correia '+str(i+1),(a,0),(b,0),1,.2,.9)
par=grupo('Tubulações',(.055,.15,.22))
ligar(par,'Polpa',(-13.5,0),(-9,0),.32,.32,1.34)
pts=[(1,-5),(1,5),(11,5),(11,-5),(21,-5),(21,5)]
def trecho(par,nome,a,b,r,t):
    v=(Vector(b)-Vector(a)).normalized()
    ligar(par,nome,Vector(a)+v*r,Vector(b)-v*t,.32,.32,2.84)
trecho(par,'Alimentação CIL',(-8,0),pts[0],1.34,3)
for i in range(5):
    trecho(par,'CIL ligação '+str(i+1),pts[i],pts[i+1],3,3)
ligar(par,'Saída CIL',(24,5),(27.5,5),.32,.32,2)
ligar(par,'Rejeito',(44.5,5),(48,5),.36,.36,1)

def pessoa(x=-16,y=-5,h=1.75):
    par=grupo('Escala humana',(.98,.16,.02))
    k=h/1.75
    def bloco(n,a,z,w,d,t,tipo='caixa'):
        forma(par,n,(x+a*k,y,z*k),(w*k,d*k,t*k),tipo)
    for i in (-1,1):
        bloco('Perna',i*.105,0,.17,.22,.86)
        bloco('Braço',i*.26,.82,.11,.18,.62)
    bloco('Tronco',0,.86,.4,.24,.61)
    bloco('Cabeça',0,1.47,.25,.25,.28,'bola')
pessoa()
