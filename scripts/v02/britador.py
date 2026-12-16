def britador(x=-47):
    c=grupo('02 Britador de mandíbulas')
    parte(c,'Fundação',(x,0,0),(4,4,.6),piso)
    parte(c,'Corpo',(x,0,.6),(3.7,2.5,2.7),azul)
    for i in [-1,1]:
        parte(c,'Volante',(x+.35,i*1.54,1.05),(2.5,.5,2.5),ouro,'Y')
        parte(c,'Cubo',(x+.35,i*1.84,1.92),(.76,.15,.76),aco,'Y')
        parte(c,'Mandíbula móvel' if i>0 else 'Mandíbula fixa',(x+i*1.1,0,3.3),(.55,2.45,.7),aco)
    parte(c,'Abertura',(x,0,3.3),(1.65,2.4,.03),preto)
britador()
