"""Blender 5.3 em modo background. Importar este módulo não abre nem salva arquivos."""
import bpy, sys, time, hashlib, json
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter
from mathutils import Matrix, Vector
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
from medir import FILE, OUT, NAMES, owners
from organizacao import interiores, organizar

def read(items,field,dtype,n=1):
    a=np.empty(len(items)*n,dtype)
    items.foreach_get(field,a)
    return a.reshape(-1,n) if n>1 else a

def geometry(d):
    return (read(d.vertices,'co','f',3),read(d.edges,'vertices','i',2),
        read(d.edges,'use_edge_sharp','?'),read(d.loops,'vertex_index','i'),
        read(d.loops,'edge_index','i'),read(d.polygons,'loop_total','i'),
        read(d.polygons,'use_smooth','?'),read(d.polygons,'material_index','i'))

def mesh(name,a,mats):
    v,e,sharp,l,le,n,smooth,mi=a
    d=bpy.data.meshes.new(name)
    for m in mats:d.materials.append(m)
    d.vertices.add(len(v));d.vertices.foreach_set('co',v.ravel())
    d.edges.add(len(e));d.edges.foreach_set('vertices',e.ravel())
    if sharp.any():d.edges.foreach_set('use_edge_sharp',sharp)
    d.loops.add(len(l));d.loops.foreach_set('vertex_index',l);d.loops.foreach_set('edge_index',le)
    d.polygons.add(len(n))
    d.polygons.foreach_set('loop_start',np.cumsum(n,dtype='i')-n)
    if mi.any():d.polygons.foreach_set('material_index',mi)
    d.polygons.foreach_set('use_smooth',smooth)
    d.update()
    return d

def digest(arrays):
    h=hashlib.blake2b(digest_size=20)
    for a in arrays:h.update(a)
    return h.digest()

def otimizar_equipamento(raiz):
    """Coleção, nome de coleção ou objeto pai. Retorna estatísticas, preserva a raiz e os Empties.
    Para a planta completa, passar bpy.context.scene.collection. Requer objetos na cena ativa.
    Projetado para as malhas procedurais sem UV da planta, antes da exportação."""
    if isinstance(raiz,str):raiz=bpy.data.collections[raiz]
    scene=bpy.context.scene
    whole=raiz==scene.collection
    planta=whole and any(bpy.data.collections.get(n) for n in NAMES)
    scope=raiz.all_objects if isinstance(raiz,bpy.types.Collection) else raiz.children_recursive
    pais={o.parent for o in bpy.data.objects if o.parent}
    obs=[o for o in scope if o.type=='MESH' and not o.get('v05_lote') and o not in pais
         and not o.animation_data and not o.data.shape_keys and not o.data.uv_layers]
    own=owners(scene) if whole else {}
    graph=bpy.context.evaluated_depsgraph_get()
    internal=interiores(scene) if planta else set()
    bridges={o for c in bpy.data.collections if c.name.split(".")[0]=="Ponte" for o in c.objects}
    groups=defaultdict(list); raw={};unique={}; reps=Counter()
    for o in obs:
        # Os microchanfros somem na escala das câmeras. Conservar os demais já avaliados.
        bolt=any(t in o.data.name.lower() for t in ('arruela','sextavada','prisioneiro','porca','parafuso'))
        part=own.get(o,raiz.name)
        proteger=not planta or part.lower().startswith(('moinho','ciclones','cil','tanque_cil'))
        d=o.data if not proteger and bolt and all(m.type=='BEVEL' and m.width<=.00301 for m in o.modifiers) else o.evaluated_get(graph).data
        idx=d.as_pointer()
        if idx not in raw:
            g=geometry(d);h=digest(g)
            raw[idx]=(h,unique.setdefault(h,g))
        h,g=raw[idx]
        mats=tuple(s.material for s in o.material_slots)
        bridge=o in bridges
        # Repetições caras ficam instanciadas. Os lotes restantes compartilham material e referencial.
        retain=len(g[0])>=450 and o.data.users>=5 and reps['total']<95 and not o.parent
        if retain:reps['total']+=1
        group=(part,o.parent,bridge,o in internal,o.hide_render,o.hide_viewport,
               () if o.parent else mats,o if retain else None)
        groups[group].append((o,g,mats))
    print('FONTES',len(obs),len(unique),len(groups),flush=True)
    cache=defaultdict(list); made=[]; linked=0
    for (part,parent,bridge,inside,hr,hv,key,solo),items in groups.items():
        first=items[0][0]
        frame=parent.matrix_world.copy() if parent else (first.matrix_world.copy() if solo else Matrix.Translation(first.matrix_world.translation))
        inv=np.linalg.inv(np.array(frame))
        name=part+' / '+('Ponte / ' if bridge else '')+(parent.name if parent else first.name if solo else (key[0].name if key and key[0] else 'Base'))
        mats=[];arrays=[];nv=ne=0
        for o,g,materials in items:
            v,e,sh,l,le,n,sm,mi=g
            for m in materials:
                if m not in mats:mats.append(m)
            tr=inv@np.array(o.matrix_world)
            coords=(v@tr[:3,:3].T+tr[:3,3]).astype('f')
            indices=np.array([mats.index(m) for m in materials] or [0],dtype='i')[mi]
            arrays.append((coords,e+nv,sh,l+nv,le+ne,n,sm,indices))
            nv+=len(v);ne+=len(e)
        a=[np.concatenate(t) for t in zip(*arrays)]
        sig=(tuple(mats),nv,digest(a[1:]))
        for d in cache[sig]:
            if np.allclose(read(d.vertices,'co','f',3),a[0],rtol=0,atol=.000035):
                linked+=1;break
        else:
            d=mesh(name,a,mats);cache[sig].append(d)
        new=bpy.data.objects.new(name,d)
        new['v05_lote']=len(items)
        new['v05_equip']=part
        new['v05_interno']=inside
        if parent:new.parent=parent
        else:new.matrix_world=frame
        new.hide_render=hr;new.hide_viewport=hv
        col=bpy.data.collections.get(part) if whole and not bridge else None
        (col or first.users_collection[0]).objects.link(new)
        made.append(new)
    bpy.data.batch_remove(ids=obs)
    bpy.context.view_layer.update()
    return dict(sources=len(obs),geometries=len(unique),batches=len(made),reused=linked)

def rotacoes():
    scene=bpy.context.scene
    pivots={}
    children=defaultdict(list)
    for c in scene.objects:
        if c.parent and c.type=="MESH":children[c.parent].append(c)
    for o in scene.objects:
        if o.type!='EMPTY':continue
        n=o.name
        if n=='Conjunto_Girante':axis='X'
        elif n in ('Árvore e volantes','Polia motora'):axis='Y'
        elif n.startswith('CIL_Agitador') or n=='Eixo dos raspadores' or any(t in n for t in ('Cabeça','Cauda','Roletes')):axis='Z'
        else:continue
        if children[o]:pivots[o]=axis
    def bounds():
        dg=bpy.context.evaluated_depsgraph_get()
        boxes={}
        for o in pivots:
            mins=[];maxs=[]
            for c in children[o]:
                if c.type!='MESH':continue
                ev=c.evaluated_get(dg)
                tr=np.array(ev.matrix_world)
                v=read(ev.data.vertices,'co','f',3)@tr[:3,:3].T+tr[:3,3]
                mins.append(v.min(0));maxs.append(v.max(0))
            boxes[o.name]=np.r_[np.min(mins,0),np.max(maxs,0)].tolist()
        return boxes
    before=bounds()
    old={o:o.matrix_basis.copy() for o in pivots}
    for o,axis in pivots.items():o.matrix_basis=old[o]@Matrix.Rotation(radians(30),4,axis)
    after=bounds()
    for o,m in old.items():o.matrix_basis=m
    bpy.context.view_layer.update()
    return {o.name:[axis,before[o.name],after[o.name]] for o,axis in pivots.items()}

if __name__=='__main__':
    t=time.perf_counter()
    source=FILE.parents[1]/'.orca/tmp/v05base.blend' if '--base' in sys.argv else FILE
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    assert not any(o.get('v05_lote') for o in bpy.context.scene.objects),'Já otimizada'
    a=rotacoes()
    print('BBOX',len(a),flush=True)
    stats=otimizar_equipamento(bpy.context.scene.collection)
    bpy.data.orphans_purge(do_recursive=True)
    b=rotacoes()
    assert a.keys()==b.keys()
    organizar()
    stats['seconds']=time.perf_counter()-t
    print('STATS',stats,flush=True)
    stats.update(before=a,after=b)
    (OUT/'pivos.json').write_text(json.dumps(stats,ensure_ascii=False),encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True)




