# Bacia, passarela comum e escada em três lances.
R.usar('Bacia CIL')
patch(141,203,4.7,16.6,.12,R.con,'Bacia de contenção',.29)
for y in (4.8,16.5):
    R.box('Mureta',(172,y,.72),(62,.20,1.2),R.con)
for x in (141.1,202.9):
    R.box('Mureta',(x,10.65,.72),(.2,11.5,1.2),R.con)
R.box('Sump de canto',(201.6,5.9,.135),(1.9,1.6,.03),R.dark)
R.grade((201.6,5.9,.175),1.9,1.6,passo=.085)
for x in (200.7,202.5):
    R.box('Bordadura',(x,5.9,.24),(.14,1.8,.24),R.con)
R.tubo('Sucção do sump',(201.6,5.9,.14),(201.6,5.9,1.75),.125,water)
R.usar('Passarela CIL')
def platform(x,y,z,l,w):
    R.box('Piso antiderrapante',(x,y,z-.05),(l,w,.1),R.zinc)
    for side in (-1,1):
        R.beam('Longarina',(x-l/2,y+side*w*.42,z-.16),(x+l/2,y+side*w*.42,z-.16),.105,.24,R.dark)
def pier(x,y,z):
    R.box('Plinto',(x,y,.26),(.47,.47,.52),R.con)
    R.beam('Pilar',(x,y,.52),(x,y,z-.10),.14,.14,R.dark)
# Substituir acessos individuais pela passarela. Preservar o acesso de fuga do CIL6.
access=[o for o in groups['CIL1'].all_objects if any(col.name.startswith('Acesso') for col in o.users_collection)]
def identity(o,base):
    return (o.data,o.name.split('_',1)[1].split(' ',1)[0]) if o.type=='MESH' else (o.data,o.name)
access_ids={identity(o,V(layout['CIL1'])) for o in access}
for i in range(2,7):
    name='CIL'+str(i)
    base=V(layout[name])
    for o in list(groups[name].objects):
        if identity(o,base) not in access_ids:continue
        rel=o.location-base
        if i==6 and not (rel.z>=7.6 and rel.x<.075 and rel.y>-3.35):continue
        groups[name].objects.unlink(o)
for o in access:
    for col in list(o.users_collection):col.objects.unlink(o)
for i in range(6):
    x,y,h=layout['CIL'+str(i+1)]
    z=h+7.658
    platform(x,5.85,z,2,1.52)
    platform(x-(.48 if i==5 else 0),6.79,z,.8,1.18)
    for side in (-1,1):pier(x+.78*side,5.38,z)
    R.guarda_corpo((x-1,5.12,z),(x+1,5.12,z))
    for sign in (-1,1):
        R.guarda_corpo((x+sign*.4,6.56,z),(x+sign,6.56,z))
    if i==5:continue
    a,b=V((x+1,5.85,z)),V((x+9,5.85,z-.2))
    R.beam('Tabuleiro',a-.05*Z,b-.05*Z,1.52,.10,R.zinc)
    for side in (-1,1):
        off=R.Y*.71*side
        R.guarda_corpo(a+off,b+off)
        R.beam('Viga de borda',a+off-.165*Z,b+off-.165*Z,.15,.25,R.dark)
        pier(x+5,5.85+.71*side,z-.1)
for j in range(3):
    z=(1.2+7.658)/3
    x=141.1+j*1.24
    a=V((x,.67 if j%2==0 else 5.10,z*j))
    b=V((x,5.10 if j%2==0 else .67,z*(j+1)))
    R.escada(a,b,1.07)
    y=b.y+(.75 if j%2==0 else -.75)
    center=x+.62 if j!=2 else (146+x-.59)/2
    platform(center,y,b.z,2.45 if j!=2 else 146-x+.59,1.5)
    for edge in (-.63,.63):pier(center+edge,y,b.z)
    R.guarda_corpo((center-1.2,y+.72*(1 if j%2==0 else -1),b.z),(center+1.2,y+.72*(1 if j%2==0 else -1),b.z))
# Escada e patamar da torre.
for i in range(2):
    y=7.15+i*1.34
    begin,end=(113.9,118.5) if not i else (118.5,113.9)
    R.escada((begin,y,3.1*i),(end,y,3.1*(i+1)),1.14)
    x=end+(.7 if not i else -.7)
    platform(x,y+.67,3.1*(i+1),1.4,2.64)
    pier(x,y+.67,3.1*(i+1))
platform(116.2,10,6.2,5.4,1.25)
R.guarda_corpo((113.5,10.61,6.2),(118.5,10.61,6.2))
# Tanque de água de processo e berços das linhas aéreas.
R.usar('Água de processo')
R.cyl('Radier circular',(228,0,.09),4.36,.18,R.con,Z,96)
R.tube('Tanque de processo',(228,0,3.18),3.96,4,6,R.paint,axis=Z)
R.cyl('Água',(228,0,1.51),3.95,2.66,water,Z,96)
for z in (.26,2.18,4.18,6.16):R.tube('Cinta',(228,0,z),3.99,4.06,.115,R.iron,axis=Z)
R.marinheiro((228,-4.15,0),6.29)
for x in (137,204):
    for j in (-3.15,3.15):
        for y in (-7.34,-6.06):pier(x+j,y,6.16)
        R.beam('Travessa',(x+j,-7.44,6.075),(x+j,-5.96,6.075),.17,.20,R.dark)
    for y in (-7.27,-6.13):
        R.beam('Viga de pórtico',(x-3.15,y,6),(x+3.15,y,6),.19,.34,R.dark)
    R.beam('Berço',(x,-7.27,6.09),(x,-6.13,6.09),.15,.18,R.zinc)
# Travessia do overflow sobre a via de guindaste.
line=groups['Linha 12']
for o in list(line.objects):
    if 133.9<o.location.x<140.1 and o.name.startswith(('Sapata','Montante','Berço')):
        line.objects.unlink(o)
p0,p1=pos('ciclones.overflow'),pos('CIL1.entrada')
def cradle(x):
    return p0.lerp(p1,(x-p0.x)/(p1.x-p0.x))-.21*Z
R.usar('Via do guindaste')
for x in (133.8,140.2):
    a=cradle(x)
    pier(x,a.y,a.z+.12)
R.beam('Travessia alta',cradle(133.8),cradle(140.2),.25,.32,R.iron)
patch(113.1,133.5,-8.55,-4.05,.027,R.con,'Área do guindaste',.12)
# As travessas no túnel não são peças suspensas.
R.box('Fecho do fosso',(70.12,0,-1.75),(.24,4.2,3.5),R.con)
