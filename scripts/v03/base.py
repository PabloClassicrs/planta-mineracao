def grupo(n):
    c=bpy.data.collections.new(n+' | v03')
    root.children.link(c)
    return c
def mat(n,r,g,b):
    m=bpy.data.materials.new(n)
    m.diffuse_color=(r,g,b,1)
    return m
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

