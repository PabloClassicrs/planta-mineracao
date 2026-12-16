def pessoa(x=-16,y=-5,h=1.75):
    par=grupo('Escala humana',(.98,.16,.02))
    k=h/1.75
    def bloco(n,a,z,w,d,t,tipo='caixa'):
        forma(par,n,(x+a*k,y,z*k),(w*k,d*k,t*k),tipo)
    for i in (-1,1):
        bloco('Perna',i*.105,0,.17,.22,.86)
        bloco('Braço',i*.26,.82,.11,.18,.62)
    bloco('Tronco',0,.86,.4,.24,.61)
    bloco('Cabeça',0,1.47,.25,.25,.28,'bola')
pessoa()
