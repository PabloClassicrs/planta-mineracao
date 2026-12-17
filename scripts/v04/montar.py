"""Blender -b -P scripts/v04/montar.py [-- render verificar]"""
import sys,bpy,math,time,json
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=map(str,[here,here.parent/'equipamentos',here.parent/'lib'])
import realista as R
from correia import correia
start=time.time()
s=R.reset()
out=root/'renders/v04'
out.mkdir(exist_ok=True,parents=True)
agitators={}
assets={}
staged={}
def staging(n):
    if n not in staged:staged[n]=bpy.data.collections.new(n)
    return staged[n]
R.colecao=staging
ports={}
layout={}
groups={}
report=dict(layout=layout,links=[],angles={})
def group(n):
    c=R.usar(n)
    groups[n]=c
    return c
def place(n,x,y,z,w,h):
    print(n,time.time()-start,flush=True)
    key='tanque_cil' if n.startswith('CIL') else n
    parent=group(n)
    layout[n]=(x,y,z)
    if key not in assets:
        if key in ('tanque_cil','espessador','barragem'):
            source=root/'equipamentos'/(key+'.blend')
            while (delay:=121+source.stat().st_mtime-time.time())>0:
                print('Aguardando gravação',key,delay,flush=True)
                time.sleep(min(delay,121))
        with bpy.data.libraries.load(str(root/'equipamentos'/(key+'.blend')),link=False) as (src,dst):
            dst.objects=src.objects
            dst.collections=src.collections
        children={k for c in dst.collections for k in c.children}
        for c in dst.collections:
            if c not in children:parent.children.link(c)
        assets[key]=parent
        obs=list(parent.all_objects)
        for o in obs:
            if not o.parent:
                o.location+=V((x,y,z))
                if n=='pilha' and not o.name.startswith('CX_entrada') and not any(c.name.startswith('Britado') for c in o.users_collection):
                    o.location.z-=3.5
        if n=='CIL1':
            agitators[n]=[o for o in obs if o.parent and 'Agitador' in o.parent.name]
            assert agitators[n]
    else:
        template=assets[key]
        copies={}
        for i,o in enumerate(template.all_objects):
            k=copies[o]=o.copy()
            if k.type=='MESH':k.name=f'{n}_{i}'
        for o,k in copies.items():
            if o.parent:
                k.parent=copies[o.parent]
                # Blender clears the parent inverse on reassignment.
                k.matrix_parent_inverse=o.matrix_parent_inverse.copy()
            else:k.location+=V((x,y,z))-V(layout[template.name])
            parent.objects.link(k)
        obs=copies.values()
        agitators[n]=[copies[o] for o in agitators['CIL1']]
    for o in obs:
        if o.name.startswith('CX_'):ports[n+'.'+o.name.split('.')[0][3:]]=o
    for i,o in enumerate(obs):
        if o.type=='MESH':
            o.name=f'{n}_{i} '+o.name
            if not o.data.name.startswith(n) and not n.startswith('CIL'):o.data.name=f'{n}_{i} '+o.data.name
    R.usar('Obras civis')
    if n=='peneira':
        R.box('Radier',(x,y,.58),(w,h,1.48),R.con)
        for side in (-1,1):R.box('Longarina',(x,side*2.09,1.985),(w,2.42,1.33),R.con)
    elif w:R.box('Fundação '+n,(x,y,(z-.16)/2),(w,h,z+.16),R.con,.025)
place('moinho',123,0,2,0,0)
place('ciclones',121,10.65,6.2,5,8.3)
place('espessador',213,9.52,.12,19,18)
place('caixa_bombas',129.602,-1.5,0,0,0)
place('moega',0,0,3.4,5.8,5.8)
place('peneira',49,0,2.65,7.9,6.6)
place('pilha',73,0,0,0,0)
place('barragem',258,0,0,0,0)
place('britador',22,0,2.23,5.2,4)
for i in range(6):place('CIL'+str(i+1),147+10*i,10.65,1.2-.2*i,7.6,8.3)
def pos(k):return ports[k].location.copy()
def diameter(k):return ports[k]['diametro_m']
Z=R.Z
steel=R.mat('Polpa industrial','878F91',.34,.49,22)
water=R.mat('Retorno de água','5998B8',.24,.47,22)
hdpe=R.mat('PEAD','292B2E',.03,.52,28)
def connect(a,b,via=(),m=steel,solid=False,gravity=True):
    p,q=pos(a),pos(b)
    pts=[p,*map(V,via),q]
    if gravity:assert all(u.z>=v.z for u,v in zip(pts,pts[1:])),(a,b,pts)
    group('Linha %02d'%(1+len(report['links'])))
    d,e=diameter(a),diameter(b)
    constant=a=='ciclones.underflow'
    path=[p]
    for u,v,w in zip(pts,pts[1:],pts[2:]):
        r=min(.25 if solid else .55,(u-v).length*.4,(w-v).length*.4)
        l=v+(u-v).normalized()*r
        h=v+(w-v).normalized()*r
        for j in range(9):
            t=j/8
            path.append(l*(1-t)**2+2*v*t*(1-t)+h*t*t)
    path.append(q)
    length=sum((v-u).length for u,v in zip(path,path[1:]))
    report.setdefault('geometry',{})[a]=dict(length=length,elbows=len(via),min_slope=min(math.degrees(math.atan2(u.z-v.z,(u-v).xy.length)) for u,v in zip(path,path[1:])),slope=math.degrees(math.atan2(p.z-q.z,(p-q).xy.length)),diameter=d)
    count=math.ceil(length/3.8)
    distance=0
    nextpost=length/count
    ends=[]
    for u,v in zip(path,path[1:]):
        delta=v-u
        axis=delta.normalized()
        if (solid and not via) or (v==q and d!=e and not constant):
            R.cone('Transição',(u+v)/2,d/2,e/2,delta.length,m,axis)
        else:R.tubo('Linha',u,v,d,m)
        obj=R.objects[-1]
        ends.extend([obj.location-axis*delta.length/2,obj.location+axis*delta.length/2])
        while nextpost<length-.001 and nextpost<=distance+delta.length:
            pt=u+axis*(nextpost-distance)
            if a in ('processo.saida','barragem.agua_recuperada') and (134<pt.x<140 or 201<pt.x<207):
                nextpost+=length/count
                continue
            if a=='caixa_bombas.recalque' and pt.y<1:
                pt.x=132.8
            base=V((pt.x,pt.y,0))
            R.box('Sapata',base+.11*Z,(.52,.52,.22),R.con)
            R.beam('Montante',base+.22*Z,pt-Z*.04,.13,.13,R.zinc)
            R.box('Berço',pt-Z*d*.5,(.38,.55,.08),R.iron)
            nextpost+=length/count
        distance+=delta.length
    for pt,ax,dia in [(p,path[1]-p,d),(q,path[-2]-q,e)]:
        R.flange('Flange',pt+.02*ax.normalized(),ax,.93*dia,dia+.11,.04,R.iron,8,.016)
    err=max((ends[0]-pos(a)).length,(ends[-1]-pos(b)).length)*1000
    assert err<5
    report['links'].append([a,b,*[round(t,4) for t in (p.z,q.z,d,e,err)]])
exec((here/'fluxo.py').read_text('utf-8-sig'))
report['ports']={k:dict(xyz=list(pos(k)),diameter=diameter(k)) for k in ports}
report['assembly_s']=time.time()-start
(out/'fluxos.json').write_text(json.dumps(report,indent=2))
exec((here/'site4.py').read_text('utf-8-sig'))
exec((here/'ajustes.py').read_text('utf-8-sig'))
for c in staged.values():s.collection.children.link(c)
bpy.context.view_layer.update()
for k,o in ports.items():assert (o.matrix_world.translation-pos(k)).length<.005,k
for name,children in agitators.items():
    delta=V(layout[name])-V(layout['CIL1'])
    err=max((o.matrix_world.translation-a.matrix_world.translation-delta).length for o,a in zip(children,agitators['CIL1']))
    print('AGITADOR',name,len(children),err,flush=True)
    assert err<.001
    report.setdefault('agitadores_mm',{})[name]=err*1000
(out/'fluxos.json').write_text(json.dumps(report,indent=2))
R.salvar(root/'planta.blend/planta_v04.blend')
if 'verificar' in sys.argv:exec((here/'check.py').read_text('utf-8-sig'))

if 'render' in sys.argv:render()
