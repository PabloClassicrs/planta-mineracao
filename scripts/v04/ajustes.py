"""Detalhes locais da montagem aplicados após a construção dos circuitos."""
R.usar('Apoios especiais')
def brace(a,b):
    R.beam('Console de linha',a,b,.155,.16,R.zinc)
for name in ('Linha 10','Linha 12'):
    for o in list(groups[name].objects):
        if not o.name.startswith(('Montante','Sapata','Berço')):continue
        x,y,z=o.location
        if name=='Linha 12' and x<128:
            o.location.y+=.84
            if o.name.startswith('Montante'):
                brace((x,y,2*z-.22),(x,y+.84,2*z-.22))
        if name=='Linha 10' and x>132.5:
            o.location.x+=.46
            if o.name.startswith('Montante'):
                brace((129.852,y,2*z-.22),(x+.46,y,2*z-.22))
# Bases sobre a crista apoiadas na malha do aterro.
from mathutils.bvhtree import BVHTree
dam=next(o for o in groups['barragem'].all_objects if o.type=='MESH' and o.name.endswith(' Aterro'))
surface=BVHTree.FromPolygons([dam.matrix_basis@v.co for v in dam.data.vertices],[p.vertices[:] for p in dam.data.polygons])
for name in ('Linha 19','Linha 20'):
    for o in groups[name].objects:
        x,y,z=o.location
        if not o.name.startswith(('Montante','Sapata')) or not 248<x<267:continue
        point=surface.ray_cast(V((x,y,8)),-Z)[0]
        if point is None:continue
        height=point.z
        if o.name.startswith('Montante'):
            length=2*(z-.22)
            o.scale.x*=(length-height)/length
            o.location.z+=height/2
        else:o.location.z+=height
# Deslocar apoios de chegada para liberar o trilho do chute.
for o in groups['CT04'].objects:
    x,y,z=o.location
    if o.name.startswith(('Montante','Sapata','X.','Travessa')) and abs(x-116.6)<.012:o.location.x-=.59
    if o.name.startswith(('Montante','Sapata','X.','Travessa')) and abs(x-108)<.012:o.location.x-=.26
    if 78.92<x<79.38 and y>0 and o.name.startswith(('Pilar do patamar','Sapata de chegada')):o.location.x-=.35
report['portal_CT04']['vao']=8.11
# Folgas de guarda nas interfaces da britagem.
for o in groups['CT01'].objects:
    if o.name.startswith('Portão de segurança') and o.location.x<2.5:o.location.x+=.15
for o in groups['CT02'].objects:
    x,y,z=o.location
    if o.name.startswith(('Corrimão','Montante','Portão de segurança')) and .7<y<1.2 and x<25.04:
        o.location.y+=.39
    if o.name.startswith('Corrimão') and 34<x<36 and .70<y<.78:
        o.location.x+=.18
# O corredor norte da praça é independente da via sob os tubos.
for o in staged['Pátio'].objects:
    if o.name.startswith(('Via','Rodado','Dreno','Canaleta')) and o.location.y<0 and o.location.x>100:
        o.scale.x*=246/252
        o.location.x-=3
