import bpy,time,sys
from pathlib import Path
s=bpy.context.scene
out=Path(__file__).resolve().parents[2]/'renders/v04'
cams=sorted((o for o in s.objects if o.type=='CAMERA' and o.name[:2].isdigit()),key=lambda o:(not o.name.startswith('06'),o.name))
def render():
    prefs=bpy.context.preferences.addons['cycles'].preferences
    configured=False
    # Off-camera geometry still casts nearby shadows. Keep a 16 m buffer.
    from mathutils import Vector
    bpy.context.view_layer.update()
    bounds=[]
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        center=o.matrix_world@((Vector(o.bound_box[0])+Vector(o.bound_box[6]))*.5)
        bounds.append((o,center,o.dimensions.length*.5))
    original=[(m,m.segments) for o,_,_ in bounds for m in o.modifiers if m.type=="BEVEL" and m.segments>1]
    s.render.use_persistent_data=False
    for cam in cams:
        s.camera=cam
        for m,n in original:
            if m.segments!=n:m.segments=n
        view=cam.matrix_world.inverted()
        is_ortho=cam.data.type=='ORTHO'
        for o,center,r in bounds:
            local=view@center
            width=cam.data.ortho_scale if is_ortho else max(0,-local.z)*36/cam.data.lens
            skip=abs(local.x)>width*.5+r*2+16 or abs(local.y)>width*.28125+r*2+16 or local.z>r+16
            if o.hide_render!=skip:o.hide_render=skip
            # Limit tessellation of sub-pixel chamfers only in the render session.
            for mod in o.modifiers:
                if mod.type=='BEVEL' and mod.width<width/1920*.28 and mod.segments>1:
                    mod.segments=1
        s.render.filepath=str(out/(cam.name+'.png'))
        for attempt in range(3):
            try:
                if not configured or attempt:
                    if attempt<2:prefs.compute_device_type='OPTIX'
                    prefs.refresh_devices()
                    for d in prefs.devices:d.use=d.type==('CPU' if attempt==2 else 'OPTIX')
                    assert any(d.use for d in prefs.devices)
                    s.cycles.device='CPU' if attempt==2 else 'GPU'
                    configured=attempt<2
                t=time.time()
                bpy.ops.render.render(write_still=True)
                print('RENDER',cam.name,s.cycles.device,time.time()-t,flush=True)
                break
            except Exception as ex:
                print(ex,flush=True)
                if attempt==2:raise

if Path(__file__).name=='render4.py':
    if '--' in sys.argv:
        selection=sys.argv[sys.argv.index('--')+1:]
        if selection:cams=[c for c in cams if c.name[:2] in selection]
    render()
