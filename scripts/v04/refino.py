R.usar('CT03')
for x in (68.05,72.3):
    z=1.10+(x-53.45)*4.99/19.2-.5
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
# Duas frações retidas, segregadas em caçambas de transferência.
report['retidos']={}
for fraction,side in [('oversize',-1),('middlings',1)]:
    startkey='peneira.'+fraction
    p=pos(startkey)
    group('Calha '+fraction)
    q=V((53.95 if side<0 else 54.55,side*4.45,1.42))
    # Calha aberta de fundo revestido com duas laterais contínuas.
    v=(q-p).normalized()
    lateral=Z.cross(v).normalized()
    for h in (-1,1):
        offset=h*lateral*.266
        R.beam('Guia '+fraction,p+offset,q+offset,.032,.32,R.paint)
    R.beam('Fundo '+fraction,p-Z*.13,q-Z*.13,.57,.06,R.iron)
    R.beam('Revestimento '+fraction,p-Z*.087,q-Z*.087,.495,.028,R.ore)
    for o in groups['Calha '+fraction].objects:
        if o.name.startswith(('Guia '+fraction,'Fundo '+fraction,'Revestimento '+fraction)):
            o.rotation_quaternion=v.to_track_quat('X','Z')
    x,y=q.x,q.y
    R.box('Piso da caçamba',(x,y,.095),(2.25,1.85,.19),R.iron)
    for h in (-1,1):
        R.box('Lateral',(x+h*1.075,y,.8),(.10,1.85,1.30),R.con)
        R.box('Cabeceira',(x,y+h*.875,.8),(2.05,.10,1.30),R.con)
        R.box('Borda reforçada',(x+h*1.075,y,1.43),(.15,1.90,.085),R.head)
        R.box('Borda reforçada',(x,y+h*.875,1.43),(2,.15,.085),R.head)
    R.box('Retido '+fraction,(x,y,.61),(2.05,1.65,.84),R.ore,.05)
    t=p.lerp(q,.57)
    R.beam('Apoio da calha',V((t.x,t.y,0)),t-.12*Z,.14,.14,R.zinc)
    R.box('Sapata da calha',(t.x,t.y,.10),(.44,.44,.20),R.con)
    R.beam('Travessa da caçamba',q-Z*.15,V((x+1.06,y,1.36)),.11,.11,R.iron)
    R.conexao('cacamba_'+fraction,q,Z,.50,'sólidos')
    report['retidos'][startkey]=dict(origem=list(p),destino=list(q),recipiente='cacamba_'+fraction)
(out/'fluxos.json').write_text(json.dumps(report,indent=2))
