"""Em cada execução, carrega só as coleções comparadas e o sol, sem alterar a fonte."""
import bpy, sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
ver=sys.argv[-1]
assert ver in ('04','05','base')
temp=root/'.orca/tmp'
temp.mkdir(parents=True,exist_ok=True)
# base = montagem r04 sem otimizar, copiada antes de otimizar.py (prova isolada da otimização).
src=temp/'v05base.blend' if ver=='base' else root/f'planta.blend/planta_v{ver}.blend'
# Leitura sem save. Um único fundo e o mesmo Sol nas duas versões.
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices)
s.cycles.device='GPU'
s.render.use_persistent_data=False
cam=bpy.data.objects.new('Prova',bpy.data.cameras.new('Prova'))
s.collection.objects.link(cam)
s.camera=cam
cena={
 'moinho':[((123,0,4.5),(.57,-1,.55),22),((124.78,-1.84,4.5),(-.48,-1,.76),37)],
 'ciclones':[((121,10.65,11.5),(.48,-1,.45),21),((121,9.55,14.35),(.4,-1,.36),34)],
 'cil':[((147,10.65,6),(.48,-1,.62),21),((147,10.65,9.55),(.56,-1,.54),34)]}
for equip,views in cena.items():
    target='CIL1' if equip=='cil' else equip
    for lc in list(bpy.context.view_layer.layer_collection.children):
        show=lc.name.lower()==target.lower() or (equip=='cil' and lc.name=='CIL_Interior')
        if show:
            print("SHOW",lc.name,len(lc.collection.all_objects),flush=True)
            lc.exclude=False
        lc.collection.hide_render=not show
        if show and lc.name=='CIL_Interior':
            for o in lc.collection.objects:o.hide_render=o.get('v05_equip')!='CIL1'
    bpy.context.view_layer.update()
    for (p,v,lens),dist,r in zip(views,['media','perto'],[15,3]):
        cam.location=Vector(p)+Vector(v).normalized()*r
        cam.rotation_euler=(Vector(p)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        s.render.filepath=str(temp/f'{ver}_{equip}_{dist}.png')
        bpy.ops.render.render(write_still=True)


