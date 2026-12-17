"""Métricas em processo Blender separado. Só abre o arquivo da v05."""
import bpy,time,sys,json
from pathlib import Path
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILE=ROOT/'planta.blend/planta_v05.blend'
OUT=ROOT/'renders/v05'
NAMES=['moega','britador','peneira','pilha','moinho','caixa_bombas','ciclones','espessador','barragem','Água de processo']+['CIL'+str(i) for i in range(1,7)]+['CT0'+str(i) for i in range(1,5)]
def owners(scene):
    result={}
    for c in scene.collection.children:
        for o in c.all_objects:result.setdefault(o,c.name)
    for n in NAMES:
        c=bpy.data.collections.get(n)
        if c:
            for o in c.all_objects:result[o]=n
    return result
def medir(tag):
    t=time.perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False)
    opened=time.perf_counter()-t
    s=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    ready=time.perf_counter()-t
    obs=list(s.objects)
    meshes=[o for o in obs if o.type=='MESH']
    own=owners(s)
    by=Counter()
    count=Counter()
    mods=Counter()
    piv=Counter()
    users=Counter(o.data for o in meshes)
    for o in meshes:
        n=o.get('v05_equip',own.get(o,'Cena'))
        count[n]+=1
        if o.parent:piv[o.parent.name]+=1
        mods.update(m.type for m in o.modifiers)
        data=o.evaluated_get(graph).data
        by[n]+=len(data.loops)-2*len(data.polygons)
    markers={o.name:[list(row) for row in o.matrix_world] for o in obs if o.type=='EMPTY'}
    info=dict(objects=Counter(o.type for o in obs),visible=sum(o.visible_get() for o in obs),
        meshes=len(users),users=len(meshes),linked=sum(k for k in users.values() if k>1),
        triangles=sum(by.values()),equipment=by,counts=count,modifiers=mods,materials=len(bpy.data.materials),
        used_materials=len({m for d in users for m in d.materials if m}),size=FILE.stat().st_size,
        open=opened,ready=ready,parents=piv,markers=markers)
    print('METRIC',tag,{k:v for k,v in info.items() if k not in ('markers','equipment','counts','parents')},flush=True)
    print('PIVOTS',piv.most_common(90),flush=True)
    print('GROUPS',count.most_common(60),flush=True)
    print('MESH',[(m.name,u,len(m.vertices)) for m,u in users.most_common(15)],flush=True)
    print('COLLECTIONS',[(c.name,len(c.all_objects)) for c in s.collection.children],flush=True)
    print('ATTRIBUTES',Counter(a.name for d in users for a in d.attributes).most_common(20),flush=True)
    print('BEVEL',Counter((round(m.width,5),m.segments) for o in meshes for m in o.modifiers if m.type=='BEVEL').most_common(15),flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/(tag+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':medir(sys.argv[-1] if '--' in sys.argv else 'depois')

