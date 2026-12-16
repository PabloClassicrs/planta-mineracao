def criar_terreno(p=(0,0,-0.2), d=(120,80,0.2), cor=(0.62,0.68,0.62)):
    par=grupo('Terreno',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'Terreno',p,d,'caixa',1)

criar_terreno()
