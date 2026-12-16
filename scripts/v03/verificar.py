"""Conferências geométricas da montagem, sem incluir a planta antiga oculta."""
bpy.context.view_layer.update()
terrain=bpy.data.collections['Terreno | v03'].objects[0]
def bounds(objects):
    coords=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [(min(a),max(a)) for a in zip(*coords)]

def distance(a,b,n=2):
    return math.sqrt(sum(max(0,a[i][0]-b[i][1],b[i][0]-a[i][1])**2 for i in range(n)))

equipment=[o for o in root.all_objects if o!=terrain]
boxes={o:bounds([o]) for o in equipment}
envelope=bounds(equipment)
for i in range(2):
    terrain.location[i]=sum(envelope[i])/2
terrain.dimensions=(envelope[0][1]-envelope[0][0]+16,envelope[1][1]-envelope[1][0]+16,.2)
bpy.context.view_layer.update()
print('Envelope real',envelope,'| Terreno',tuple(round(x,3) for x in terrain.dimensions),'| Centro',terrain.location[:])
assert all(abs(x-y)<.001 for (a,b),(c1,d) in zip(envelope[:2],bounds([terrain])) for x,y in [(a-8,c1),(b+8,d)])
units=[]
for coll in root.children:
    if coll.name[0].isdigit():
        box=bounds(coll.objects)
        units.append((coll.name,box))
        print(coll.name,[round(b-a,3) for a,b in box],'zmin',round(box[2][0],3))
pairs=sorted((round(distance(a,b),4),n,m) for j,(n,a) in enumerate(units) for m,b in units[:j])
print('Distância XY entre envelopes (m), menores:',pairs[:5])
print('Máximo de triângulos',max((len(o.data.loop_triangles),o.name) for o in root.all_objects))

# Grafo de contato, tolerância de 5 mm. Aterramento só a partir de peças no piso.
todo=[o for o,b in boxes.items() if b[2][0]<=.005]
left=set(equipment)-set(todo)
while todo:
    a=boxes[todo.pop()]
    found={o for o in left if distance(a,boxes[o],3)<=.005}
    left-=found
    todo.extend(found)
unsupported=[o.name for o in new_objects if o in left]
print('Contato AABB 5 mm | sem caminho ao solo, novos:',unsupported,
      '| preexistentes:',sorted(o.name for o in left if o not in new_objects))
print('Abaixo do piso (>5 mm):',[(o.name,round(b[2][0],3)) for o,b in boxes.items() if b[2][0]<-.005])
# Extremidades extraídas das transformações das malhas; não só dos pontos teóricos.
gaps=[]
ascents=[]
for n,points,sections,gravity in routes:
    for a,b,o in zip(points,points[1:],sections):
        if gravity and b[2]>=a[2]: ascents.append((n,a,b))
        h=max(v.co.z for v in o.data.vertices)
        for p,z in [(a,0),(b,h)]:
            gaps.append((o.matrix_world@Vector((0,0,z))-Vector(p)).length)
print('Rotas',len(routes),'| segmentos',len(gaps)//2,'| erro máximo de ponta (mm)',round(max(gaps)*1000,4),
      '| trechos gravitacionais sem queda',ascents)
print('Cotas (m) | descarga',discharge[2],'| polpa',level,'| borda 1.58 | topo distribuidor',top,
      '| ápices',apex,'| retorno',arrival[2],'| CIL',cil[2])
assert not unsupported and not ascents and max(gaps)<.001
assert level<1.58<discharge[2] and arrival[2]<apex and pz<level

