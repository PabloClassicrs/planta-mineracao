def pilha(x=-28):
    c=grupo('04 Pilha pulmão')
    parte(c,'Pilha',(x,0,0),(10,10,4.5),terra,0)
    for i in range(3):bpy.data.objects.remove(bpy.data.objects['boulder_01_LOD'+str(i)],do_unlink=True)
    r=bpy.data.objects['boulder_01_LOD3']
    mover(r,c)
    r.data.materials.clear()
    r.data.materials.append(terra)
    for v in r.data.vertices:v.co.z+=.07168
    for j in range(38):
        o=r if j==0 else r.copy()
        if j:c.objects.link(o)
        a=j*2.39996
        rad=4.2*math.sqrt((j+.5)/38)
        o.location=(x+rad*math.cos(a),rad*math.sin(a),4.5-.9*rad-.36)
        o.rotation_euler.z=a
        o.scale=(.46+.16*math.sin(j),)*3
pilha()
