import bpy, math
from mathutils import Vector
s=bpy.context.scene
base=bpy.data.collections['Blockout']
assert 'Planta v02' not in bpy.data.collections
root=bpy.data.collections.new('Planta v02')
s.collection.children.link(root)
base.hide_viewport=True
base.hide_render=True
def grupo(n):
    c=bpy.data.collections.new(n+' | v02')
    root.children.link(c)
    return c
def mat(n,r,g,b):
    m=bpy.data.materials.new(n)
    m.diffuse_color=(r,g,b,1)
    return m
aco=mat('Aço',.14,.22,.28)
claro=mat('Metal claro',.54,.64,.69)
azul=mat('Azul industrial',.045,.26,.48)
verde=mat('Verde CIL',.035,.39,.34)
ouro=mat('Segurança',1,.49,.035)
piso=mat('Concreto',.59,.59,.55)
terra=mat('Minério',.39,.205,.092)
agua=mat('Água',.05,.34,.46)
preto=mat('Borracha',.036,.048,.06)
def mover(o,c):
    c.objects.link(o)
    for old in list(o.users_collection):
        if old!=c:old.objects.unlink(o)
def parte(c,n,p,d,m,t='box',ang=0):
    if t=='box': bpy.ops.mesh.primitive_cube_add(size=1)
    else:
        f=t if isinstance(t,(float,int)) else 1
        bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=min(.5,.5/max(f,.001)),radius2=min(.5,.5*f),depth=1)
    o=bpy.context.object
    mover(o,c)
    o.name=n
    o.data.materials.append(m)
    for v in o.data.vertices:
        a,b,z=v.co
        if t=='X': a,b,z=z,b,-a
        elif t=='Y': a,b,z=a,z,-b
        v.co=(a*d[0],b*d[1],(z+.5)*d[2])
    o.location=p
    o.rotation_euler.z=ang
    o.data.update()
    return o
def barra(c,n,a,b,r,m):
    v=Vector(b)-Vector(a)
    o=parte(c,n,a,(r,r,v.length),m,'Z')
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o
for nome in ['Terreno','Escala humana']:
    c=grupo(nome)
    for ob in bpy.data.collections[nome].objects:c.objects.link(ob.copy())
