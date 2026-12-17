# Remover apoios convencionais da área ocupada pelo cone de minério.
c=groups['CT03']
remove=[]
for o in c.objects:
    if o.location.x<66.8:continue
    if o.name.startswith(('Perna','Cruzeta','Mão francesa','Escora','Bloco de ancoragem','Placa de base')) or o.location.z<.35:remove.append(o)
for o in remove:
    for col in list(o.users_collection):col.objects.unlink(o)
R.usar('CT03')
for x in (68.05,72.3):
    z=1.459+(x-53.45)*5.201/19.2-.5
    R.beam('Travessa do pórtico',(x,-6.6,z),(x,6.6,z),.26,.32,R.paint)
    for side in (-1,1):
        y=side*6.5
        R.box('Fundação do pórtico',(x,y,.21),(.85,.85,.42),R.con)
        R.beam('Pilar',(x,y,.42),(x,y,z),.27,.27,R.paint)
        R.beam('Mísula',(x,y,z-1.6),(x,y-side*2,z),.15,.15,R.paint)
        for j in range(6):
            a=V((x,side*j,z))
            R.beam('Treliça',a-Z*(j%2)*.66,a+V((0,side,0))-Z*((j+1)%2)*.66,.09,.09,R.paint)
        R.beam('Banzo',(x,0,z-.66),(x,y,z-.66),.13,.13,R.paint)
        R.beam('Ligação',(x,side*.53,z),(x,side*.53,z+.31),.15,.15,R.paint)
# Suportes dos tubos sobre o fosso são fixados à borda.
for n in ('Linha 09','Linha 10'):
    c=groups[n]
    R.usar(n)
    for o in list(c.objects):
        if not o.name.startswith('Montante'):continue
        x,y,z=o.location
        if 109.35<x<114.65 and -9.98<y<-6.02:
            dx=114.99-x if n=='Linha 10' else 108.94-x
            for k in c.objects:
                if k.name.startswith('Sapata') and abs(k.location.x-x)<.01 and abs(k.location.y-y)<.01:k.location.x+=dx
            o.location.x+=dx
            R.beam('Balanço',(x,y,2*z-.22),(x+dx,y,2*z-.22),.13,.13,R.zinc)

