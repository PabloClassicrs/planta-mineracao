def tanque(i,x,y,d=6,h=7):
    c=grupo('07 CIL %02d'%i)
    for z,r,t,m in [(0,d,.3,piso),(.3,d-.1,h-1.2,verde),(h-.9,d,.15,ouro),(h-.75,d-.2,.05,aco),(h-.58,.78,.58,azul)]:
        parte(c,'Tanque %02d'%i,(x,y,z),(r,r,t),m,'Z')
    parte(c,'Ponte',(x,y,h-.7),(d,.84,.12),claro)
    parte(c,'Eixo agitador',(x,y,.6),(.16,.16,h-1.18),aco,'Z')
for i,(x,y) in enumerate(pts):tanque(i+1,x,y)
