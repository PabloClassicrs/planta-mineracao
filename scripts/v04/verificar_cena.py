"""Repete a validação sobre a v04 aberta pelo Blender em modo de leitura."""
from pathlib import Path
import bpy,time,math,json,sys
from mathutils import Vector as V
here=Path(__file__).resolve().parent
root=here.parents[1]
assert Path(bpy.data.filepath).resolve()==root/'planta.blend/planta_v04.blend'
sys.dont_write_bytecode=True
sys.path.insert(0,str(here.parent/'lib'))
import realista as R
out=root/'renders/v04'
report=json.loads((out/'fluxos.json').read_text(encoding='utf8'))
layout=report['layout']
staged=bpy.data.collections
groups={k:staged[k] for k in layout if k!='processo'}
ports={}
for n,c in groups.items():
    for o in c.all_objects:
        if o.name.startswith('CX_'):ports[n+'.'+o.name.split('.')[0][3:]]=o
for name in ['Calha oversize','Calha middlings',*['CT%02d'%i for i in range(1,5)],*['Linha %02d'%i for i in range(1,23)]]:
    groups[name]=staged[name]
for o in bpy.context.scene.objects:
    if o.name.startswith('CX_CT'):ports[o.name[3:7]+'.'+o.name[8:].split('.')[0]]=o
    if o.name.startswith('CX_processo_'):ports['processo.'+o.name[12:]]=o
exec((here/'check.py').read_text('utf-8-sig'))
