def criar_barragem(p=(54,5,0), d=(12,24,2), cor=(.085,.45,.57)):
    par=grupo('09 Barragem',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'09 Barragem',p,d,'caixa',1)

criar_barragem()
