# Coordenadas reais dos eixos. A CT04 é construída com datum no fundo do túnel.
def belt(n,a,b,offset,head,rise,drop):
    p,q=pos(a),pos(b)
    A=p+V((offset,0,-drop))
    B=q+V((-head,0,rise))
    angle=math.degrees(math.atan2(B.z-A.z,B.x-A.x))
    report['angles'][n]=angle
    print(n,A,B,angle,flush=True)
    assert angle<=18
    before=len(R.objects)
    lower=3.5 if n=='CT04' else 0
    cx=correia(n,A+lower*Z,B+lower*Z,chute=not lower)
    c=group(n)
    items=R.objects[before:]
    if lower:
        for o in {o.parent or o for o in items}|{cx['entrada'],cx['saida']}:
            o.location.z-=lower
    feet=set(staged["Base"].objects)
    for o in items:
        if n in ('CT03','CT04') and o in feet:
            staged['Base'].objects.unlink(o)
        elif o.type=='MESH':c.objects.link(o)
    for k in ('entrada','saida'):ports[n+'.'+k]=cx[k]
    if n in ('CT03','CT04'):
        # Pórticos especiais excluem o corpo da pilha e o vão rodoviário.
        xs=[54.1,57,60,63,66] if not lower else [81,84,87,90,93,96,99,102,105,108,116.6]
        for x in xs:
            top=A.lerp(B,(x-A.x)/(B.x-A.x)).z-.21
            base=-3.5 if lower and x<94 else 0
            R.box('Travessa',(x,.22,top-.11),(.16,2.22,.2),R.paint)
            for side in (-1,1):
                y=.79*side
                R.box('Sapata',(x,y,base+.095),(.48,.48,.19),R.con)
                R.beam('Montante',(x,y,base+.19),(x,y,top-.11),.16,.16,R.dark)
                if top-base>1.3:
                    R.beam('X',(x,y,base+.25),(x,-y,top-.24),.042,.042,R.iron)
        if lower:
            for y in (-.79,.79):
                def chord(x):return V((x,y,A.lerp(B,(x-A.x)/(B.x-A.x)).z-.35))
                R.beam('Viga sobre a via',chord(108),chord(116.6),.21,.30,R.dark)
            report['portal_CT04']={'vao':8.44,'livre':chord(109.7).z-.15}
    route={'CT02':[(p.x,p.y,3.12),(24.9,0,3.04)],'CT03':[(49,0,2.67),(53.2,0,2.57)]}
    connect(a,n+'.entrada',route.get(n,()),solid=True)
    connect(n+'.saida',b,solid=True)
belt('CT01','moega.saida','britador.entrada',.45,2.6,1.00,1.49)
belt('CT02','britador.saida','peneira.entrada',3.6,1.5,.60,2.8)
belt('CT03','peneira.undersize','pilha.entrada',4.45,.35,1.35,2.2)
belt('CT04','pilha.saida','moinho.alimentacao',.48,1.75,1.98,.79)
connect('moinho.descarga_polpa','caixa_bombas.entrada',[(127.742,-.26,1.62)])
pump=pos('caixa_bombas.recalque')
feed=pos('ciclones.alimentacao')
connect('caixa_bombas.recalque','ciclones.alimentacao',[(pump.x,pump.y,6.28),(pump.x,feed.y,6.28),(feed.x,feed.y,6.28)],gravity=False)
connect('ciclones.underflow','moinho.retorno_underflow',[(119.38,9.195,10.317),(118.65,9.05,9.963)])
connect('ciclones.overflow','CIL1.entrada')
for i in range(1,6):connect(f'CIL{i}.saida',f'CIL{i+1}.entrada')
connect('CIL6.saida','espessador.alimentacao')
connect('espessador.underflow','barragem.entrada',[(225,pos('espessador.underflow').y,pos('espessador.underflow').z),(236,9.26,3.45),(253.1,9.26,3.45)],hdpe,gravity=False)
R.usar('Água de processo')
for k,pt,axis,d in [('entrada',(224,0,3.16),-R.X,.288),('recuperada',(232,0,4.8),R.X,.133),('saida',(228,-4,1.1),-R.Y,.15)]:
    ports['processo.'+k]=R.conexao('processo_'+k,pt,axis,d,'água')
connect('barragem.agua_recuperada','processo.recuperada',[(262,-9.4,3.2),(269,-9.4,3.2),(269,-16,3.2),(235,-16,3.2),(235,0,4.8)],water,gravity=False)
connect('espessador.overflow','processo.entrada',[(221,1.5,4.25)],water)
inlet=pos('caixa_bombas.agua')
connect('processo.saida','caixa_bombas.agua',[(228,-6.7,1.1),(222,-6.7,6.25),(134,-6.7,6.25),(134,2,3),(inlet.x,2,inlet.z)],water,gravity=False)
