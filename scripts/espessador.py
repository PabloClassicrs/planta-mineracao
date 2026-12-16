def criar_espessador(p=(36,5,0), d=(17,17,3), cor=(.26,.19,.54)):
    par=grupo('08 Espessador',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Cuba',p,(l,w,h-.15),'cil')
    forma(par,'Braço móvel',(x,y,z+h-.15),(l*.95,.38,.15))

criar_espessador()
