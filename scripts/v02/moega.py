def moega(x=-55):
    c=grupo('01 Moega')
    parte(c,'Boca',(x,0,2),(5,5,3),ouro,3)
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Pilar',(x+i*1.46,j*1.46,0),(.24,.24,3.4),aco)
    parte(c,'Descarga',(x,0,1.48),(1.52,1.52,.52),aco)
moega()
