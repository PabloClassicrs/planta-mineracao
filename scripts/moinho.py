def criar_moinho(p=(-16,0,0), d=(5,3,3), cor=(.08,.34,.62)):
    par=grupo('05 Moinho',cor)
    x,y,z=p
    l,w,h=d
    forma(par,'05 Moinho',p,d,'tambor',1)

criar_moinho()
