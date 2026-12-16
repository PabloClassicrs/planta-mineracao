def espessador(x=36,y=5,d=17):
    c=grupo('08 Espessador')
    parte(c,'Base',(x,y,0),(d,d,.45),piso,'Z')
    parte(c,'Cuba',(x,y,.45),(d,d,2.1),azul,'Z')
    parte(c,'Superfície',(x,y,2.55),(d-.48,d-.48,.05),agua,'Z')
    parte(c,'Ponte',(x,y,2.6),(d-.1,1,.22),ouro)
    parte(c,'Raspador',(x,y,.6),(d-.6,.24,.25),aco)
    parte(c,'Acionamento',(x,y,2.82),(1.65,1.65,.72),claro,'Z')
espessador()
