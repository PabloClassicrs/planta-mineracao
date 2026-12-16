def acabamentos():
    c=bpy.data.collections['05 Moinho de bolas | v02']
    parte(c,'Pinhão do moinho',(-14.08,-2.17,.588),(.34,1.384,1.384),aco,'X')
    bpy.context.view_layer.update()
    c=bpy.data.collections['Correias | v02']
    for i in range(1,5):
        o=bpy.data.objects['Estrutura '+str(i)]
        for f in [-.26,.26]:
            p=o.matrix_world@Vector((f,0,.06))
            for k in [-1,1]:
                parte(c,'Apoio da correia',(p.x,k*.51,0),(.14,.14,p.z),aco)
            parte(c,'Travessa',(p.x,0,p.z-.1),(.16,1.44,.15),aco)
acabamentos()
