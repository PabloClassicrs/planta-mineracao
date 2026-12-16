def criar_britador(p=(-47,0,0), d=(4,4,4), cor=(.68,.12,.055)):
    par=grupo('02 Britador',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Mandíbula fixa',(x-l*.25,y,z),(l*.5,w,h))
    forma(par,'Mandíbula móvel',(x+l*.375,y,z),(l*.25,w,h))

criar_britador()
