"""Broad phase por células. Mantém os predicados e BVH da biblioteca."""
import inspect,itertools,collections,types
t=time.time()
def cells(box):
    return itertools.product(*(range(math.floor((a-.006)*2),math.floor((b+.006)*2)+1) for a,b in box))
grid=collections.defaultdict(set)
def adjacent(box,boxes,left):
    if not grid:
        for o in left:
            for xyz in cells(boxes[o]):grid[xyz].add(o)
    subset=set()
    for xyz in cells(box):subset.update(grid.get(xyz,()))
    return subset & left
source=inspect.getsource(R.verificar).replace('for o in left if all','for o in adjacent(a,boxes,left) if all')
ctx=dict(vars(R),adjacent=adjacent)
exec(source,ctx)
result=ctx['verificar']()
graph=bpy.context.evaluated_depsgraph_get()
bounds={o:R._bounds(o,graph) for o in R._meshes()}
groups['processo']=staged['Água de processo']
layout['processo']=(228,0,.18)
buckets={}
for n,c in groups.items():
    obs=R._meshes(c)
    buckets[n]=obs,[(min(bounds[o][i][0] for o in obs),max(bounds[o][i][1] for o in obs)) for i in range(3)]
class Part:
    def __init__(self,n,obs,box):
        self.name=n
        self.all_objects=[o for o in obs if not R._distance(bounds[o],box)]
    def __str__(self):return self.name
pairs={}
for a,b in itertools.combinations(groups,2):
    u,x=buckets[a]
    v,y=buckets[b]
    if R._distance(x,y):continue
    A,B=Part(a,u,y),Part(b,v,x)
    if A.all_objects and B.all_objects:
        hits=R.intersecoes(A,B)
        if hits:pairs[a+' / '+b]=hits
result['intersecoes']=pairs
result['abaixo_fora_de_civis_e_fosso']=[n for n in result['abaixo'] if not n.startswith(('caixa_bombas_','pilha_')) and not any(c in bpy.data.objects[n].users_collection for c in (groups['CT04'],groups['Linha 07'],staged['Via do guindaste'],staged['Bacia CIL'])) and not any(c in bpy.data.objects[n].users_collection for c in (staged['Obras civis'],staged['Pátio']))]
result['cx_mm']={}
for i,row in enumerate(report['links'],1):
    a,b=row[:2]
    line=groups['Linha %02d'%i]
    ends=[]
    for o in line.objects:
        if o.name.split('.')[0] in ('Linha','Transição'):
            for k in (min,max):
                u=k(v.co.x for v in o.data.vertices)
                ends.append(o.matrix_world@V((u,0,0)))
    result['cx_mm'][a+' / '+b]=[min((ports[key].matrix_world.translation-e).length*1000 for e in ends) for key in [a,b]]

# Distância horizontal conservadora entre caixas de peças individuais.
import numpy as np
result['circulacao_m']={}
for a,b in itertools.combinations(layout,2):
    u,x=buckets[a]
    v,y=buckets[b]
    gap=R._distance(x[:2],y[:2])
    if gap<2:
        boxes=np.asarray([bounds[o][:2] for o in v])
        gap=1e6
        for o in u:
            z=np.asarray(bounds[o][:2])
            if R._distance(z,y[:2])>=gap:continue
            distances=np.maximum(0,np.maximum(boxes[:,:,0]-z[:,1],z[:,0]-boxes[:,:,1]))
            gap=min(gap,float(np.min(np.linalg.norm(distances,axis=1))))
    result['circulacao_m'][a+' / '+b]=round(gap,4)
result['seconds']=time.time()-t
print('CHECK',result['seconds'],flush=True)
assert len(result['cx_mm'])==22 and all(max(errors)<5 for errors in result['cx_mm'].values())
result['calhas_mm']={}
for key,item in report.get('retidos',{}).items():
    fraction=key.split('.')[1]
    walls=[o for o in groups['Calha '+fraction].objects if o.name.startswith('Guia '+fraction)]
    assert len(walls)==2
    endpoints=[]
    for choose in (min,max):
        face=[o.matrix_world@V((choose(v.co.x for v in o.data.vertices),0,0)) for o in walls]
        endpoints.append((face[0]+face[1])/2)
    markers=[ports[key],bpy.data.objects['CX_'+item['recipiente']]]
    result['calhas_mm'][key]=[1000*(o.matrix_world.translation-e).length for o,e in zip(markers,endpoints)]
(out/'fluxos.json').write_text(json.dumps(report,indent=2),encoding='utf8')
(out/'verificacao.json').write_text(json.dumps(result,indent=2))
assert all(max(err)<5 for err in result['calhas_mm'].values())
