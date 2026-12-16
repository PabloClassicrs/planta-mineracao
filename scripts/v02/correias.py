def correias():
    c=grupo('Correias')
    for nome,m,w,h in [('CC_ConveyorSupport Generic_Conveyor_Belt_Start',aco,1.5,1.1),('Generic_Conveyor_Belt_Start CC_Belt',preto,1,.17)]:
        original=bpy.data.objects[nome]
        mover(original,c)
        original.data.materials.clear()
        original.data.materials.append(m)
        lo=Vector(original.bound_box[0])
        hi=Vector(original.bound_box[6])
        for v in original.data.vertices:
            v.co=tuple((v.co[k]-lo[k])/(hi[k]-lo[k])-(.5 if k<2 else 0) for k in range(3))
        original.data.update()
        for i,(a,b,z1,z2) in enumerate([(-54.25,-49,1.48,2.3),(-45,-41.5,1.45,2.4),(-36.5,-31.8,1.23,1.1),(-24.4,-19,1.1,2.35)]):
            o=original if i==0 else original.copy()
            if i:c.objects.link(o)
            o.name=('Estrutura ' if m==aco else 'Correia móvel ')+str(i+1)
            ang=math.atan2(z2-z1,b-a)
            dz=-h if m==aco else 0
            o.rotation_euler=(0,-ang,0)
            o.scale=(math.hypot(b-a,z2-z1),w,h)
            o.location=((a+b)/2-dz*math.sin(ang),0,(z1+z2)/2+dz*math.cos(ang))
correias()
