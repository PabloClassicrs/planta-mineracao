exec((here/'refino.py').read_text('utf-8-sig'))
R.usar('Pátio')
soil=R.mat('Laterita compactada','A4896D',.0,.93,46)
road=R.mat('Cascalho','C7AC8B',.0,.91,58)
track=R.mat('Sulcos','92795D',.0,.95,48)
for m in [soil,road,track]:
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.85
    nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1])
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=.43
    noise.inputs['Detail'].default_value=9
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs[0],noise.inputs[0])
    nt.links.new(noise.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs[0])
def patch(a,b,c,d,z,mat,name='Terreno',thick=.22):
    R.box(name,((a+b)/2,(c+d)/2,z-thick/2),(b-a,d-c,thick),mat,0)
# Corte da vala da retomada e do poço das bombas.
for a,b,c,d in [(-15,70,-24,30),(70,94,-24,-2.18),(70,94,2.18,30),(94,126.95,-24,30),
                (126.95,132.26,-24,-3.49),(126.95,132.26,.49,30),(132.26,280,-24,30)]:
    patch(a,b,c,d,0,soil)
patch(70,94,-2.18,2.18,-3.5,R.con,'Fundo de retomada')
patch(126.95,132.26,-3.49,.49,-1.78,R.con,'Fosso de polpa')
for y in [-2.09,2.09]:
    R.box('Contenção da vala',(82,y,-1.75),(24,.18,3.5),R.con)
    R.guarda_corpo((80,y,0),(94,y,0))
patch(70,79.5,-2.18,2.18,0,R.con,'Cobertura da galeria',.27)
# Estradas perimetrais, ligação sob a CT04 e acessos às áreas de processo.
for a,b,y in [(-15,237,-11),(-10,275,24)]:
    patch(a,b,y-2.45,y+2.45,.015,road,'Via')
    for k in (-1,1):
        for j in (-1,1):
            v=y+k*1.13+j*.11
            patch(a,b,v-.08,v+.08,.018,track,'Rodado',.012)
    patch(a,b,y+2.6,y+3.12,.012,R.iron,'Dreno')
    for j in (2.54,3.18):patch(a,b,y+j-.07,y+j+.07,.067,R.con,'Canaleta')
for x in (-9,12,34,61,88,112.35,137,204,235,273):
    a,b=(-11,-5) if x<100 else (-11,24) if x<150 else (-11,4) if x<210 else (12,24)
    patch(x-2.45,x+2.45,a,b,.023,road,'Ramal')
# ROM. Praça lateral, acesso em aterro com inclinação de 9,7%.
rom=pos('moega.entrada').z
patch(-9,8,2.86,19,rom,R.con,'Arrimo da praça ROM',rom)
patch(-8.95,8,2.9,18.95,rom+.04,road,'Praça de basculamento',.04)
for x in (-6,6):
    R.box('Balizador',(x,3.1,rom+.36),(.42,.45,.72),R.yellow)
for y in (9,18):
    R.beam('Defensa da rampa',(8,y,rom+.24),(101,y,.24),.31,.52,R.con)
R.mesh('Aterro da rampa',[(x,y,z) for y in (9,18) for x,z in ((8,0),(101,0),(101,.04),(8,rom))],R.strip(4,2,False)+[(0,1,2,3),(4,5,6,7)],soil,b=.015)
R.beam('Rampa ROM',(8,13.5,rom),(101,13.5,.04),8.95,.09,road)
patch(101,111,9,22,.025,road)
# Radier do moinho, em balanço sobre a caixa de polpa.
patch(115.1,126.95,-4,4,2,R.con,'Radier do moinho',2.14)
for left,right,lo,hi in [(126.95,127.4,-4,4),(128.1,129.45,-4,4),(130.27,131,-4,4),(129.45,130.27,-4,-1.9),(129.45,130.27,-1.1,4),(127.4,128.1,-4,-1.3),(127.4,128.1,.1,4)]:
    patch(left,right,lo,hi,2,R.con,'Mesa de descarga',.26)
for y in (-3.8,3.8):R.box('Apoio da mesa',(130.6,y,.88),(.45,.32,1.76),R.con)
for x,y,z in [(22,-2,2.23),(49,-3.3,2.65),(120,-4,2)]:
    R.escada((x,y-z*1.56,0),(x,y,z),1.15)
for p in [(4,-3,0),(122,-4.4,0),(132,5,0),(205,1,0),(50,-4,0),(164,4,0)]:R.figura(p)
exec((here/'infra.py').read_text('utf-8-sig'))
exec((here/'views.py').read_text('utf-8-sig'))
