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
        with bpy.data.libraries.load(str(root/'equipamentos'/(key+'.blend')),link=False) as (src,dst):
            dst.objects=src.objects
            dst.collections=src.collections
        children={k for c in dst.collections for k in c.children}
        for c in dst.collections:
            if c not in children:parent.children.link(c)
        assets[key]=parent
        obs=list(parent.all_objects)
        for o in obs:
            if not o.parent:o.location+=V((x,y,z))
    else:
        template=assets[key]
        copies={}
        for i,o in enumerate(template.all_objects):
            k=copies[o]=o.copy()
            if k.type=='MESH':k.name=f'{n}_{i}'
        for o,k in copies.items():
            if o.parent:k.parent=copies[o.parent]
            else:k.location+=V((x,y,z))-V(layout[template.name])
            parent.objects.link(k)
        obs=copies.values()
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
place('moinho',105,0,1.5,15.8,8)
place('ciclones',103,10,1.25,5,8.3)
place('espessador',181,8.87,.12,19,18)
place('caixa_bombas',112,-8,0,0,0)
place('moega',0,0,3.4,5.8,5.8)
place('peneira',49,0,2.65,7.9,6.6)
place('pilha',73,0,1,12.3,12)
place('barragem',205,0,0,0,0)
place('britador',22,0,2.23,5.2,4)
for i in range(6):place('CIL'+str(i+1),115+10*i,10,1.2-.2*i,8,8.5)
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
    count=math.ceil(length/3.8)
    distance=0
    nextpost=length/count
    ends=[]
    for u,v in zip(path,path[1:]):
        delta=v-u
        axis=delta.normalized()
        if (solid and not via) or (v==q and d!=e):
            R.cone('Transição',(u+v)/2,d/2,e/2,delta.length,m,axis)
        else:R.tubo('Linha',u,v,d,m)
        obj=R.objects[-1]
        ends.extend([obj.location-axis*delta.length/2,obj.location+axis*delta.length/2])
        while nextpost<length-.001 and nextpost<=distance+delta.length:
            pt=u+axis*(nextpost-distance)
            if a=='moinho.descarga_polpa' and pt.y< -4:
                pt=V((109.39,-4.92,1.74))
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
def belt(n,a,b,offset,head,rise):
    p,q=pos(a),pos(b)
    A=p+V((offset,0,-2.58 if n=='CT02' else -1.841 if n=='CT03' else -1.28))
    B=q+V((-head,0,rise))
    angle=math.degrees(math.atan2(B.z-A.z,B.x-A.x))
    report['angles'][n]=angle
    print(n,A,B,angle,flush=True)
    assert angle<=18
    before=len(R.objects)
    cx=correia(n,A,B)
    c=group(n)
    for o in R.objects[before:]:
        if o.type=='MESH':c.objects.link(o)
    for k in ('entrada','saida'):ports[n+'.'+k]=cx[k]
    
    connect(a,n+'.entrada',[(p.x,p.y,3.04),(24.9,0,2.94)] if n=='CT02' else [(49,0,2.67),(53.2,0,2.57)] if n=='CT03' else (),solid=True)
    connect(n+'.saida',b,solid=True)
belt('CT01','moega.saida','britador.entrada',.45,2.6,1.35)
belt('CT02','britador.saida','peneira.entrada',3.6,1.5,.80)
belt('CT03','peneira.undersize','pilha.entrada',4.45,.35,1.35)
belt('CT04','pilha.saida','moinho.alimentacao',.7,1.75,.91)
connect('moinho.descarga_polpa','caixa_bombas.entrada',[(109.742,0,2.18),(109.245,0,2.11),(109.245,-4.3,1.86),(110.14,-8,1.2)])
connect('caixa_bombas.recalque','ciclones.alimentacao',[(112.25,-8.27,5),(115,-8.27,5),(115,5,5),(109,5,2.36),(109,9.58,2.36),(103,9.58,2.36)],gravity=False)
connect('ciclones.underflow','moinho.retorno_underflow',[(99.66,6,5.55)])
connect('ciclones.overflow','CIL1.entrada')
for i in range(1,6):connect(f'CIL{i}.saida',f'CIL{i+1}.entrada')
connect('CIL6.saida','espessador.alimentacao')
connect('espessador.underflow','barragem.entrada',[(193,8.41,.81),(193,9.26,1.52)],hdpe,gravity=False)
connect('barragem.agua_recuperada','caixa_bombas.agua',[(215,-9.4,1.27),(215,-15,1.27),(116,-15,1.27),(116,-5.55,1.27),(111.05,-5.55,1.27)],water,gravity=False)
report['assembly_s']=time.time()-start
(out/'fluxos.json').write_text(json.dumps(report,indent=2))
exec((here/'site4.py').read_text('utf-8-sig'))
for c in staged.values():s.collection.children.link(c)
bpy.context.view_layer.update()
for k,o in ports.items():assert (o.matrix_world.translation-pos(k)).length<.005,k
R.salvar(root/'planta.blend/planta_v04.blend')
if 'verificar' in sys.argv:exec((here/'check.py').read_text('utf-8-sig'))

if 'render' in sys.argv:render()

