import bpy,math
from mathutils import Vector
s=bpy.context.scene
root=bpy.data.collections['Planta v02']
bpy.context.view_layer.update()
boxes=[]
for c in root.children:
    if c.name[0].isdigit():
        pts=[o.matrix_world@Vector(v) for o in c.objects for v in o.bound_box]
        bounds=[(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
        boxes.append((c.name,bounds))
        print(c.name,[round(b-a,3) for a,b in bounds],round(bounds[2][0],3))
print(min((math.hypot(*[max(0,a[i][0]-b[i][1],b[i][0]-a[i][1]) for i in range(2)]),n,m) for j,(n,a) in enumerate(boxes) for m,b in boxes[:j]))
print(max((len(o.data.loop_triangles),o.name) for o in root.all_objects))
bpy.ops.object.select_all(action='DESELECT')
s.display.shading.show_object_outline=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.shadow_intensity=.22
s.render.resolution_x=2600
s.view_settings.exposure=.55
cam=s.camera
for name,loc,scale,h in [('topo',(0,0,160),125,1768),('moinho',(-8,-16,10),15,1550),('isometrica',(100,-100,100),149,1534)]:
    cam.location=loc
    alvo=Vector((-16,0,2)) if name=='moinho' else Vector((0,0,0))
    cam.rotation_euler=(alvo-Vector(loc)).to_track_quat('-Z','Y').to_euler() if name!='topo' else (0,0,0)
    cam.data.ortho_scale=scale
    s.render.resolution_y=h
    s.render.filepath='D:/Projetos/planta-mineracao/'+name+'_v02.png'
    print(bpy.ops.render.render(write_still=True))
