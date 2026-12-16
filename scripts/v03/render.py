"""Mesma direção da câmera de moinho da v02. Escala obtida por projeção."""
bpy.ops.object.select_all(action='DESELECT')
s.display.shading.show_object_outline=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.shadow_intensity=.22
s.render.resolution_x=2600
s.render.resolution_percentage=100
s.view_settings.exposure=.55
cam=s.camera
cam.data.type='ORTHO'
def view(name,direction,objects,h,margin):
    d=Vector(direction).normalized()
    cam.rotation_euler=(0,0,0) if name=='topo' else (-d).to_track_quat('-Z','Y').to_euler()
    q=cam.rotation_euler.to_quaternion()
    inv=q.inverted()
    pts=[inv@(o.matrix_world@v.co) for o in objects for v in o.data.vertices]
    limits=[(min(k),max(k)) for k in zip(*pts)]
    centre=q@Vector([sum(k)/2 for k in limits])
    cam.location=centre+d*180
    w,y=[b-a for a,b in limits[:2]]
    cam.data.ortho_scale=max(w,y*s.render.resolution_x/h)*margin
    s.render.resolution_y=h
    s.render.filepath=str(project/(name+'_v03.png'))
    print(name,'ortho',cam.data.ortho_scale)
    bpy.ops.render.render(write_still=True)

focus=[o for collection in root.children if collection.name.startswith(('05','06','Circuito','Escala humana'))
       for o in collection.objects]
view('topo',(0,0,1),root.all_objects,960,1.046)
view('circuito',(8,-16,8),focus,1770,1.105)
view('isometrica',(1,-1,1),root.all_objects,1650,1.055)

