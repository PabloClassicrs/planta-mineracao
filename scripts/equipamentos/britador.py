"""Britagem primária • dimensões em metros • fluxo em +X."""
from pathlib import Path
import sys
from math import pi, sin, cos, atan2, hypot, radians, sqrt
import bpy
from mathutils import Vector as V, Quaternion as Q

sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R

R.reset()
bpy.context.preferences.filepaths.save_version = 0
B, C, T, H, bolt = R.caixa, R.cilindro, R.tubo, R.perfil, R.bolt
X, Y, Z = R.X, R.Y, R.Z
sides = (-1, 1)


def plate(name, points, offset, mat, bevel=.004):
    """Chapa poligonal extrudada pelo vetor offset."""
    n = len(points)
    faces = [list(range(n)), list(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, j, j+n, i+n))
    return R.mesh(name, points+[V(p)+V(offset) for p in points], faces, mat, b=bevel)


def spring(p, height, radius=.11, wire=.022, turns=6):
    # Seção circular varrida pela hélice, com assentos nas extremidades.
    p = V(p)
    for dz in (0, height-.03):
        C('Assento da mola', p+Z*(dz+.015), radius+wire+.025, .03, R.head)
    v, f = [], []
    count = turns*32
    for i in range(count+1):
        a = 2*pi*turns*i/count
        z = .03+wire+(height-.06-2*wire)*i/count
        for j in range(12):
            b = 2*pi*j/12
            r = radius+wire*cos(b)
            v.append((r*cos(a), r*sin(a), z+wire*sin(b)))
            if i:
                k, l = (i-1)*12+j, (i-1)*12+(j+1)%12
                f.append((k,l,l+12,k+12))
    f.extend([list(range(12)), list(range(count*12,count*12+12))])
    R.mesh('Mola helicoidal', v, f, R.iron, pos=p, b=0)



R.usar('Base')
# Duas vigas de fundação deixam livre a passagem da correia sob a câmara.
lift=1.07
for s in sides:
    y = s*.80
    B('Pedestal de concreto',(.70,y,(.78-lift)/2),(4.64,.50,.78+lift),R.con,.028)
    B('Graute',(-.047,y,.802),(2.894,.431,.044),R.sheet)
    B('Chassi',(-.047,y,.867),(2.89,.458,.086),R.dark)
    for x in (-1.382,-.94,-.48,0,.5,.91,1.285):
        bolt((x,.958*s,.91),Z,.037,True)
    B('Coxim',(-.05,s*.694,.952),(2.80,.237,.084),R.rub)
    B('Soleira',(-.05,s*.694,1.03),(2.80,.237,.072),R.head)

# Parede bipartida com olhal circular concêntrico à árvore.
cx,cz = .418,2.86
R.usar('Fixo')
for s in sides:
    u = s*Y
    def wall(contour, y, thick, mat=R.paint, name='Carcaça'):
        plate(name,[(x,y*s,z) for x,z in contour],thick*u,mat,.009)
    wall([(-1.35,1.066),(1.25,1.066),(1.25,2.05),(.845,2.39),
          (-1.18,2.39)],.58,.145)
    wall([(-1.18,2.39),(cx-.47,2.39),(cx-.47,3.33),(-1.06,3.33)],.58,.145)
    for k in range(4):
        a = pi*k/2
        contour = [(cx+.47*cos(a)+t*.47*sin(a),cz+.47*sin(a)-t*.47*cos(a)) for t in (-1,1)]
        for j in range(17):
            b = a-pi/4+j*pi/32
            contour.append((cx+.20*cos(b),cz+.20*sin(b)))
        wall(contour,.58,.145)
    for x in (-1.13,-.786,-.442,-.098,.246,.59,.934):
        h = 2.25 if x<.8 else 1.99
        wall([(x-.08,1.066),(x+.08,1.066),(x+.026,h),(x-.026,h)],
             .725,.084,R.head,'Nervura fundida')
    for z in (1.11,1.93):
        B('Cinta lateral',(-.022,s*.769,z),(2.445,.088,.087),R.head,.012)
        for i in range(7):
            bolt((-1.123+.344*i,.813*s,z),u,.026,True)
    for z in (2.35,2.82,3.24):
        B('Tala da mandíbula',(-.65,.769*s,z),(.8,.088,.09),R.head)
        for x in (-.964,-.65,-.336):
            bolt((x,.813*s,z),u,.027,True)
    for x in (-.992,-.665,-.339):
        B('Reforço do montante',(x,s*.767,2.79),(.074,.084,1.057),R.head)
    p = V((cx,0,cz))
    R.tube('Mancal principal',p+u*.85,.166,.435,.25,R.bearing,.012,96,u)
    R.tube('Labirinto',p+u*1.001,.164,.315,.052,R.steel,.005,96,u)
    R.tube('Retentor',p+u*1.045,.16,.223,.036,R.rub,.004,96,u)
    for j in range(12):
        a = (j+.5)*pi/6
        bolt(p+u*.975+.377*(X*cos(a)+Z*sin(a)),u,.029,True)
    for t in sides:
        B('Orelha do mancal',(cx+t*.413,s*.856,cz),(.188,.25,.115),R.bearing,.017)
        bolt((cx+t*.457,s*.856,cz+.0575),Z,.029,True)
    B('Bordo da boca',(-.128,s*.64,3.36),(1.915,.22,.06),R.head)
    for i in range(7):
        bolt((-1.007+.291*i,s*.648,3.39),Z,.025)
    wall([(-.936,1.072),(-.27,1.072),(.171,3.298),(-1.024,3.298)],.551,.029,R.iron,'Blindagem lateral')

    for x in (-.747,-.405):
        for z in (1.51,2.19,2.87):
            C('Fixação escareada',(x,.551*s,z),.032,.006,R.steel,Y,24)
    B('Base do distribuidor',(-.22,.769*s,3.08),(.154,.088,.129),R.head)
    B('Distribuidor de graxa',(-.22,.849*s,3.08),(.154,.079,.128),R.gearbox)
    for k in sides:
        a=V((-.22+k*.042,.849*s,3.14))
        b=V((cx+.108*k,.859*s,3.282))
        T('Linha de graxa',a,a+.167*Z,.016,R.rub)
        T('Linha de graxa',a+.167*Z,b+.025*Z,.016,R.rub)
        C('Graxeira',b,.019,.064,R.steel,Z,6)

jaw = R.vazio('Pitman oscilante',(cx,0,cz),'Móvel')
for mobile in (False,True):
    R.usar('Móvel',jaw) if mobile else R.usar('Fixo')
    sign = 1 if mobile else -1
    bottom,top = (-.410,.03) if mobile else (-.57,-.82)
    def jaw_point(depth,y,z):
        return (bottom+(top-bottom)*(z-1.04)/2.12+sign*depth,y,z)
    for low, high in [(1.04,2.096),(2.104,3.16)]:
        plate('Placa de manganês',[jaw_point(.061,y,z) for y,z in
              [(-.546,low),(.546,low),(.546,high),(-.546,high)]],X*sign*.092,R.iron)
        for i in range(13 if mobile else 14):
            y = (i-(6 if mobile else 6.5))*.078
            plate('Dente trapezoidal',[jaw_point(d,y+t,low) for d,t in
                  [(.061,-.038),(0,-.01),(0,.01),(.061,.038)]],
                  V(jaw_point(0,0,high))-V(jaw_point(0,0,low)),R.steel,.005)
    if mobile:
        B('Cunha da mandíbula móvel',(.173,0,3.212),(.184,1.078,.104),R.paint)
        B('Proteção do pitman',(.4,0,3.18),(.29,1.049,.08),R.head)
        for y in (-.414,-.138,.138,.414): bolt((.173,y,3.264),Z,.031,True)
        for y in (-.45,.45): C('Graxeira do pitman',(.423,y,3.241),.021,.05,R.steel,Z,6)
        plate('Biela fundida',[jaw_point(d,-.53,z) for d,z in
              [(.153,1.067),(.56,1.067),(.57,2.51),(.153,2.51)]],Y*1.06,R.head,.018)
        plate('Costela do pitman',[jaw_point(d,-.53,z) for d,z in
              [(.153,2.51),(.227,2.51),(.227,3.16),(.153,3.16)]],Y*1.06,R.head)
        R.tube('Alojamento excêntrico',(cx,0,cz),.215,.282,1.065,R.head,.014,96,Y)
        for t in range(-2,3):
            plate('Nervura da biela',[(x,t*.225-.033,z) for x,z in
                  [(.05,1.17),(.29,1.17),(.621,2.673),(.42,2.598)]],Y*.066,R.paint,.014)
    else:
        plate('Encosto fixo',[jaw_point(d,-.547,z) for d,z in
              [(.153,1.04),(.64,1.04),(.256,3.16),(.153,3.16)]],Y*1.094,R.head,.014)
        B('Cunha de fixação',(-.992,0,3.209),(.167,1.16,.098),R.paint)
        for h in (1.235,1.55,1.865,2.18,2.495,2.81):
            x = -1.21+(h-1.04)*.134/2.12
            B('Travessa de encosto',(x,0,h),(.078,1.16,.092),R.head)
        for j in range(6):
            bolt((-.989,-.45+.18*j,3.258),Z,.031,True)

R.usar('Fixo')
B('Travessa de reação',(1.078,0,1.528),(.292,1.16,.768),R.head,.027)
for polygon in [[(.792,1.39),(.894,1.39),(.832,1.77),(.792,1.77)],
                [(.898,1.39),(.932,1.39),(.932,1.77),(.836,1.77)]]:
    plate('Cunha CSS',[(x,-.46,z) for x,z in polygon],.92*Y,R.iron)
B('Bloco hidráulico',(1.276,0,1.785),(.105,.301,.168),R.gearbox)
for s in sides:
    y=s*.33
    C('Cilindro CSS',(1.59,y,1.587),.077,.51,R.gearbox,X)
    C('Haste de ajuste',(1.28,y,1.587),.038,.118,R.steel,X)
    for x in (1.35,1.82): C('Tampa hidráulica',(x,y,1.587),.088,.04,R.head,X)
    for x in (1.41,1.76):
        T('Mangueira CSS',(x,y,1.66),(x,y,1.786),.023,R.rub)
        T('Mangueira CSS',(x,y,1.786),(1.3,s*.142,1.786),.023,R.rub)

B('Sede da abanadeira',(.735,0,1.58),(.113,.937,.253),R.bearing)
toggle = R.vazio('Abanadeira oscilante',(.288,0,1.426),'Móvel')
R.usar('Móvel',toggle)
for x,z in ((.288,1.426),(.679,1.58)):
    C('Rótula',(x,0,z),.084,.894,R.iron,Y)
B('Placa articulada',(.4835,0,1.503),(.42,.86,.092),R.steel,.009,Q(Y,-atan2(.154,.391)))
R.usar('Fixo')
for s in sides:
    y = .352*s
    T('Tirante',(.14,y,1.218),(1.79,y,1.218),.056,R.steel)
    start = len(R.objects)
    spring((0,0,0),.449,.085,.019,7)
    rot = Q(Y,pi/2)
    for o in R.objects[start:]:
        o.location = V((1.224,y,1.218))+rot@o.location
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion = rot@o.rotation_quaternion
    for x in (1.703,1.758):
        C('Porca de ajuste',(x,y,1.218),.064,.055,R.steel,X,6)

# Volantes de seis raios, aro em ferro fundido e polia movida de seis canais.
rotor = R.vazio('Árvore e volantes',(cx,0,cz),'Girante')
R.usar('Girante',rotor)
C('Árvore',p,.159,3.086,R.steel,Y)
R.tube('Moente excêntrico',p+.018*X,.141,.196,1.081,R.steel,.006,96,Y)
for s in sides:
    u = Y*s
    hub = p+u*1.31
    R.tube('Cubo do volante',hub,.159,.317,.392,R.head,.013,96,u)
    R.tube('Disco do cubo',hub,.309,.393,.253,R.paint,.018,96,u)
    R.tube('Anel de encosto',hub+.2125*u,.159,.243,.033,R.head,axis=u)
    C('Chapa de retenção',p+u*1.563,.244,.04,R.iron,u)
    C('Tampa de eixo',p+u*1.603,.128,.04,R.head,u)
    for j in range(8):
        a = j*pi/4
        bolt(p+u*1.583+.193*(X*cos(a)+Z*sin(a)),u,.026)
    for j in range(6):
        a = j*pi/3+.14
        d = X*cos(a)+Z*sin(a)
        t = X*sin(a)-Z*cos(a)
        plate('Raio de inércia',[hub+d*r+t*w-.086*Y for r,w in
              [(.36,-.122),(.88,-.08),(.88,.08),(.36,.122)]],.172*Y,R.paint,.022)
        B('Alma do raio',hub+.624*d,(.503,.213,.043),R.head,.009,Q(Y,-a))
    R.tube('Aro de inércia',hub,.852,.967,.294,R.head,.014,144,u)
    arc=[pi+radians(65)*(j/24-1) for j in range(49)]
    plate('Contrapeso fundido',[hub+.086*u+r*(X*cos(a)+Z*sin(a))
          for r,angles in [(.68,arc),(.857,arc[::-1])] for a in angles],.075*u,R.head,.008)
    if s<0:
        R.tube('Pista lisa',hub,.963,1.037,.31,R.paint,.011,144,u)
    else:
        for j in range(7):
            a = (j-3)*.043
            R.lathe('Canal trapezoidal',hub,[(a-.0215,.967),(a-.007,1.016),
                    (a+.007,1.016),(a+.0215,.967)],R.iron,.002,128,Y)

R.usar('Acionamento')
mx,mz = 2.61,1.394
mp = V((mx,0,mz))
for y in (-.78,.78):
    H('Trilho de ajuste',(1.881,y,.852),(2.988,y,.852),'I',.243,.144,.014,R.dark)
    for x in (1.935,2.93):
        bolt((x,y,.924),Z,.031,True)
    B('Batente',(2.076,y,1.003),(.067,.169,.158),R.bearing)
    T('Fuso tensor',(1.975,y,.993),(2.429,y,.993),.031,R.steel)
    bolt((2.043,y,.993),-X,.033,True)
for x in (mx-.216,mx+.216):
    H('Carro deslizante',(x,-.921,.981),(x,.921,.981),'U',.163,.114,.012,R.head)
    for y in (-.806,.826):
        bolt((x,y,1.038),Z,.025,True)
    B('Pé de motor',(x,.531,1.069),(.155,.784,.062),R.motor)
    B('Apoio',(x,.531,1.153),(.108,.624,.108),R.motor)
    for y in (.187,.876):
        bolt((x,y,1.1),Z,.022,True)
first_motor=len(R.objects)
C('Estator',mp+.24*Y,.292,.806,R.motor,Y)
for i in range(40):
    a = 2*pi*i/40
    B('Aleta do estator',mp+.24*Y+Q(Y,a)@(.308*Z),(.012,.698,.038),R.motor,.003,Q(Y,a))
for s in sides:
    if s>0:
        R.tube('Escudo vazado',mp+.675*Y,.079,.321,.064,R.motor,.005,96,Y)
        R.tube('Mancal de saída',mp+.759*Y,.077,.139,.104,R.bearing,.005,96,Y)
    else:
        C('Escudo',mp-.195*Y,.321,.064,R.motor,Y)
    for i in range(12):
        a = i*pi/6
        bolt(mp+(.24+.467*s)*Y+.278*(X*cos(a)+Z*sin(a)),s*Y,.019)
C('Defletor',mp-.341*Y,.265,.228,R.motor,Y,64,.026)
C('Entrada de ar',mp-.462*Y,.215,.014,R.dark,Y)
for i in range(1,9):
    R.tube('Proteção do ventilador',mp-.476*Y,i*.025,i*.025+.008,.014,R.iron,.002,64,Y)
for i in range(6):
    T('Raio da grade',mp-.488*Y,mp-.488*Y+Q(Y,i*pi/3)@(.215*X),.013,R.steel)
B('Caixa de ligação',(mx,.242,1.763),(.281,.324,.144),R.motor,.014)
B('Tampa de bornes',(mx,.242,1.847),(.293,.337,.024),R.head)
for i in sides:
    for j in sides:
        bolt((mx+i*.116,.242+j*.14,1.859),Z,.012)
for obj in R.objects[first_motor:]: obj.location.y+=.30
for y in (.475,.608):
    C('Prensa-cabo',(mx+.172,y,1.766),.037,.063,R.iron,X,6)
    path=[(mx+.20,y,1.766),(mx+.352,y,1.766),(mx+.38,y,1.715),
          (mx+.38,y,.942),(mx+.371,.753,.862),(mx+.371,.753,.78)]
    for a,b in zip(path,path[1:]): T('Eletroduto',a,b,.048,R.rub)
motor = R.vazio('Polia motora',mp,'Girante')
R.usar('Girante',motor)
C('Ponta de eixo',mp+1.231*Y,.074,.572,R.steel,Y)
R.tube('Polia motora',mp+1.31*Y,.074,.199,.29,R.head,.005,96,Y)
for j in range(7):
    a = (j-3)*.043
    R.lathe('Canal da polia',mp+1.31*Y,[(a-.0215,.199),(a-.007,.248),
            (a+.007,.248),(a+.0215,.199)],R.iron,.002,96,Y)
bolt(mp+1.517*Y,Y,.046)

# Tangentes externas comuns e arcos de contato nas duas rodas.
def contour(extra):
    from math import acos
    angle = atan2(mz-cz,mx-cx)
    alpha = acos(.768/hypot(mz-cz,mx-cx))
    points = []
    for center,r,a,b,n in [(p,1.016,alpha,2*pi-alpha,88),(mp,.248,-alpha,alpha,40)]:
        for j in range(n+1):
            t = angle+a+(b-a)*j/n
            points.append(center+(r+extra)*(X*cos(t)+Z*sin(t)))
    return points


def loop(name,y,width,gap,th,mat):
    v,f = [],[]
    for h,d in [(y,gap),(y+width,gap),(y+width,gap+th),(y,gap+th)]:
        v.extend([pt+h*Y for pt in contour(d)])
    n = len(v)//4
    for i in range(4):
        for j in range(n):
            f.append([k*n+l for k,l in [(i,j),(i,(j+1)%n),((i+1)%4,(j+1)%n),((i+1)%4,j)]])
    R.mesh(name,v,f,mat,b=.002)


R.usar('Correias',R.vazio('Jogo de correias',p,'Correias'))
for i in range(6):
    loop('Correia em V',1.31+(i-2.5)*.043-.012,.024,-.007,.023,R.rub)
R.usar('Guarda')
R.tube('Capa do volante',p-1.37*Y,1.094,1.115,.584,R.yellow,axis=Y)
R.tube('Espelho traseiro',p-1.078*Y,.19,1.115,.018,R.yellow,axis=Y)
R.tube('Espelho de inspeção',p-1.666*Y,.41,1.115,.022,R.yellow,axis=Y)
R.tube('Aro da tela',p-1.681*Y,.395,.447,.029,R.head,axis=Y)
for a,x,z in R.circle(24,1.061):
    bolt(p+x*X+z*Z-1.677*Y,-Y,.018)
for i in range(-11,12):
    d=.034*i
    w=sqrt(.406**2-d*d)
    for axis,other in ((X,Z),(Z,X)):
        center=p-1.67*Y+d*axis
        T('Tela do volante',center-w*other,center+w*other,.009,R.iron)

rear=plate('Proteção traseira',[a+1.077*Y for a in contour(.092)],.018*Y,R.yellow)
for center,r in [(p,.19),(mp,.152)]:
    cutter=C('Recorte',center+1.086*Y,r,.16,R.iron,Y,96,0)
    bpy.context.view_layer.objects.active=rear
    mod=rear.modifiers.new('Passagem do eixo','BOOLEAN')
    mod.object=cutter
    rear.modifiers.move(len(rear.modifiers)-1,0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    R.objects.remove(cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    R.tube('Colar da passagem',center+1.101*Y,r,r+.032,.012,R.head,axis=Y)
loop('Carenagem',1.095,.601,.069,.023,R.yellow)
plate('Proteção lateral',[a+1.696*Y for a in contour(.092)],.018*Y,R.yellow)
loop('Virola',1.714,.026,.033,.059,R.yellow)
for j,pt in enumerate(contour(.061)):
    if j%6==0:
        bolt(pt+Y*1.74,Y,.017)
for s in sides:
    for x,h in ([(-.091,1.88),(.927,1.88)] if s<0 else [(.047,1.845),(mx,1.057)]):
        H('Pé da guarda',(x,.936*s,.931),(x,1.49*s,.931),'U',.106,.088,.009,R.dark)
        H('Coluna da guarda',(x,1.433*s,.975),(x,1.433*s,h),'H',.098,.094,.009,R.yellow)
        H('Mão francesa',(x,s*1.047,.49),(x,s*1.442,.887),'H',.09,.09,.009,R.dark)
        B('Ancoragem',(x,1.065*s,.49),(.169,.03,.187),R.head)

for center,r in [(p,.408),(mp,.162)]:
    C('Visor',center+1.724*Y,r,.02,R.sheet,Y)
    R.tube('Aro do visor',center+1.744*Y,r-.015,r+.04,.033,R.yellow,.003,96,Y)
    for i in range(10):
        a = i*pi/5
        bolt(center+1.76*Y+(r+.012)*(X*cos(a)+Z*sin(a)),Y,.013)
    for i in range(-8,9):
        t = r*i/9
        w = sqrt(r*r-t*t)
        for d in (X,Z):
            e = Z if d==X else X
            T('Tela soldada',center+1.741*Y+t*d-w*e,center+1.741*Y+t*d+w*e,.008,R.iron)

R.usar('Plataforma')
for x in (-2.169,-1.432):
    for y in (-.88,.88):
        if x < -2:
            B('Sapata',(x,y,.111-lift),(.368,.368,.222),R.con,.017)
            floor = .222-lift
        else:
            floor = .78
            assert x-.114>=-1.62 and abs(y)+.114<=1.05

        B('Base do pilar',(x,y,floor+.021),(.228,.228,.042),R.dark)
        H('Montante',(x,y,floor+.042),(x,y,2.262),'H',.119,.119,.011,R.dark)
        for i in sides:
            bolt((x+.081*i,y,floor+.042),Z,.017,True)
    H('Longarina',(x,-1.118,2.332),(x,1.118,2.332),'U',.132,.14,.012,R.head)
R.grade((-1.799,0,2.44),.974,2.24)
R.guarda_corpo((-2.255,-1.08,2.44),(-2.255,1.08,2.44))
R.guarda_corpo((-2.21,1.08,2.44),(-1.345,1.08,2.44))
R.guarda_corpo((-1.345,-1.08,2.44),(-1.345,1.08,2.44))
for x0,x1 in [(-2.255,-2.09),(-1.51,-1.345)]:
    R.guarda_corpo((x0,-1.08,2.44),(x1,-1.08,2.44))
for z in (2.99,3.54):
    T('Portinhola',(-2.09,-1.045,z),(-1.51,-1.045,z),.041,R.railpaint)
    C('Dobradiça de retorno',(-2.09,-1.063,z),.039,.104,R.iron)
T('Fecho da portinhola',(-1.54,-1.045,2.99),(-1.54,-1.045,3.54),.041,R.railpaint)
for s in sides:
    for a,b in ((.87,2.22),(2.22,.87)):
        H('Travamento da plataforma',(-2.169,.88*s,a),(-1.432,.88*s,b),'L',.064,.064,.007)
for x in (-2.09,-1.51):
    T('Fixação da escada',(x,-1.19,2.349),(x,-1.05,2.349),.067,R.dark)
    B('Pé de escada',(x,-1.19,.152-lift),(.145,.14,.024),R.dark)
B('Sapata da escada',(-1.80,-1.19,.07-lift),(.84,.34,.14),R.con)
for o in bpy.context.scene.objects:
    if not o.parent: o.location.z+=lift
deck=2.44+lift
R.marinheiro((-1.80,-1.19,.164),deck-.164,.58,.275,False)
outline=[V((-2.09,-1.19,0))]+[V((-1.80-.37*cos(i*pi/16),-1.48-.37*sin(i*pi/16),0))
                              for i in range(17)]+[V((-1.51,-1.19,0))]
for j in range(4):
    h=2.20+j*(deck+1.10-2.20)/3
    for a,b in zip(outline,outline[1:]):
        T('Arco da gaiola',a+h*Z,b+h*Z,.028,R.railpaint)
for a in outline[1:-1:4]:
    T('Barra da gaiola',a+2.20*Z,a+(deck+1.10)*Z,.024,R.railpaint)


R.conexao('entrada',(-.395,0,3.39+lift),Z,2*sqrt(.85*1.10/pi),'sólidos')
R.conexao('saida',(-.49,0,1.04+lift),-Z,2*sqrt(.16*1.10/pi),'sólidos')
R.close('a',(-.376,0,2.939+lift),(-.234,-.17,1),2.88)
R.close('b',(1.32,1.29,2.431+lift),(.63,1,.27),5.62,ocultar=['Guarda'])
R.vazio('CAM_escala',(3.14,-1.472,0),'Referências')
assert .78+lift>=1.50 and mx-.327-1.79>=.45
print('Vão inferior',.78+lift,'m | motor a',round(mx-.327-1.79,3),'m dos tirantes')
assert R.folga('Girante','Guarda')>.004
test = R.verificar([('Girante',name) for name in ('Guarda','Plataforma','Fixo','Móvel','Acionamento')]
                   + [('Correias','Guarda'),('Correias','Acionamento'),('Guarda','Plataforma'),('Plataforma','Fixo')])
assert not any(test.values()), test
bounds = [o.matrix_world @ V(c) for o in R.objects if o.type == 'MESH' for c in o.bound_box]
print('Limites XYZ', [(round(min(p[k] for p in bounds),4),round(max(p[k] for p in bounds),4)) for k in range(3)])
R.salvar(here.parents[2] / 'equipamentos' / (here.stem+'.blend'))


