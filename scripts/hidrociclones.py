def criar_hidrociclones(p=(-8,0,0), d=(4,4,6), cor=(.02,.56,.69)):
    par=grupo('06 Hidrociclones',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'06 Hidrociclones',p,d,'cone',3)

criar_hidrociclones()
