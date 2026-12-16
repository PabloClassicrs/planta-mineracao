def peneira(x=-39):
    c=grupo('03 Peneira vibratória')
    for i in [-1,1]:
        for j in [-1,1]:
            parte(c,'Apoio',(x+i*1.9,j*1.15,0),(.3,.3,1.55-i*.33),aco)
    for z in [1.54,2.18]:
        o=parte(c,'Deck vibratório',(x,0,z),(4.96,2.9,.29),ouro)
        o.rotation_euler.y=.16
        for i in [-1,1]:
            o=parte(c,'Longarina',(x,i*1.35,z+.28),(4.96,.17,.25),azul)
            o.rotation_euler.y=.16
peneira()
