"""Vistas de controle da v05, com as configurações originais da cena."""
import bpy,time,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from medir import FILE,OUT
bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False)
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices)
s.cycles.device='GPU'
s.render.use_persistent_data=False
for name in ('06_cil','01_isometrica_geral'):
    s.camera=s.objects[name]
    s.render.filepath=str(OUT/(name+'.png'))
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print('RENDER',name,time.perf_counter()-t,flush=True)
