def ciclones(x=-8):
    c=grupo('06 Hidrociclones')
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Pilar',(x+i*1.65,j*1.65,0),(.17,.17,3.8),aco)
    parte(c,'Plataforma',(x,0,3.65),(4,4,.18),claro)
    for i in range(6):
        a=i*math.pi/3
        u=x+1.24*math.cos(a)
        v=1.24*math.sin(a)
        parte(c,'Cone',(u,v,1.1),(.94,.94,2.55),azul,5)
        parte(c,'Ciclone',(u,v,3.83),(.94,.94,1.17),azul,'Z')
        parte(c,'Topo',(u,v,5),(.98,.98,.16),ouro,'Z')
        barra(c,'Coletor',(u,v,5.12),(x,0,5.85),.18,aco)
    parte(c,'Distribuidor',(x,0,0),(.6,.6,6),aco,'Z')
ciclones()
