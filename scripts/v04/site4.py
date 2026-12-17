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
for a,b,c,d in [(-13,109.35,-25,28),(114.65,225,-25,28),(109.35,114.65,-25,-9.98),(109.35,114.65,-6.02,28)]:
    patch(a,b,c,d,0,soil)
patch(109.35,114.65,-9.98,-6.02,-1.78,R.con,'Fosso')
for a,b,y in [(-13,105,-9),(105,193,-12.65),(-9,220,21)]:
    patch(a,b,y-2.45,y+2.45,.015,road,'Via')
    for k in (-1,1):
        for j in (-1,1):
            v=y+k*1.13+j*.11
            patch(a,b,v-.08,v+.08,.018,track,'Rodado',.012)
    patch(a,b,y+2.6,y+3.12,.012,R.iron,'Dreno')
    for j in (2.54,3.18):patch(a,b,y+j-.07,y+j+.07,.067,R.con,'Canaleta')
for x in (-7,12,34,61,88,95,121,170,194,219):
    patch(x-1.9,x+1.9,-11 if x<200 else -5,-3 if x<90 else 21 if x in (95,194,219) else 5,.023,road,'Ramal')
for p in [(4,-3,0),(104,-4.4,0),(112,4.4,0),(173,-1.4,0),(50,-4,0),(137,4.7,0)]:R.figura(p)
exec((here/'views.py').read_text('utf-8-sig'))

