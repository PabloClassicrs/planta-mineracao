def moinho(x=-16,y=0,L=5,D=3):
    c=grupo('05 Moinho de bolas')
    def p(n,a,b,z,l,w,h,m,t='box'):
        return parte(c,n,(x+a,y+b,z),(l,w,h),m,t)
    p('Fundação',0,-.42,0,L+1,5,.32,piso)
    z=D/2+.85
    p('Tambor rotativo',0,0,.85,L,D,D,azul,'X')
    for i in [-1,1]:
        p('Mancal',i*(L/2+.25),0,.32,.48,1.32,z-.32,aco)
        p('Munhão',i*(L/2+.25),0,z-.45,.5,.9,.9,claro,'X')
        p('Flange',i*(L/2-.1),0,.79,.2,D+.12,D+.12,ouro,'X')
        p('Cinta',i*L*.24,0,.81,.13,D+.08,D+.08,claro,'X')
    p('Coroa',1.82,0,.67,.34,D+.36,D+.36,aco,'X')
    p('Base do motor',.85,-2.17,.32,2.5,1,.39,aco)
    p('Motor',.28,-2.17,.71,1.23,.85,.85,verde,'X')
    p('Redutor',1.33,-2.17,.71,.82,.95,.97,ouro)
    p('Eixo de saída',1.8,-2.17,1.12,.32,.32,.32,claro,'X')
moinho()
