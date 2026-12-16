def ligar(par,nome,a,b,w,h,z):
    x,y=a
    u,v=b
    forma(par,nome,((x+u)/2,(y+v)/2,z),(math.hypot(u-x,v-y),w,h),'caixa',1,math.atan2(v-y,u-x))

par=grupo('Correias',(.19,.17,.14))
for i,(a,b) in enumerate([(-53.82,-49),(-45,-41.5),(-36.5,-32),(-24,-18.5)]):
    ligar(par,'Correia '+str(i+1),(a,0),(b,0),1,.2,.9)
par=grupo('Tubulações',(.055,.15,.22))
ligar(par,'Polpa',(-13.5,0),(-9,0),.32,.32,1.34)
pts=[(1,-5),(1,5),(11,5),(11,-5),(21,-5),(21,5)]
def trecho(par,nome,a,b,r,t):
    v=(Vector(b)-Vector(a)).normalized()
    ligar(par,nome,Vector(a)+v*r,Vector(b)-v*t,.32,.32,2.84)
trecho(par,'Alimentação CIL',(-8,0),pts[0],1.34,3)
for i in range(5):
    trecho(par,'CIL ligação '+str(i+1),pts[i],pts[i+1],3,3)
ligar(par,'Saída CIL',(24,5),(27.5,5),.32,.32,2)
ligar(par,'Rejeito',(44.5,5),(48,5),.36,.36,1)
