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
