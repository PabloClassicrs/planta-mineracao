import bpy,time,sys
from pathlib import Path
s=bpy.context.scene
out=Path(__file__).resolve().parents[2]/'renders/v04'
cams=sorted((o for o in s.objects if o.type=='CAMERA' and o.name[:2].isdigit()),key=lambda o:o.name)
def render():
    prefs=bpy.context.preferences.addons['cycles'].preferences
    configured=False
    for cam in cams:
        s.camera=cam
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
