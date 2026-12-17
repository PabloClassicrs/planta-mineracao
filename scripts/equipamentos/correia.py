"""Transportador modular. No Blender, chamar R.reset() uma vez antes da montagem."""
from pathlib import Path
import sys
from math import pi, sin, cos, atan2, radians, ceil
from random import Random
from mathutils import Vector, Quaternion
import bpy

sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R


def pedras(nome, centros, seed):
    """Fragmentos angulosos em lote. Cada centro informa também o raio nominal."""
    rng = Random(seed)
    mat = [R.ore] + [R.mat('Brita '+c,c,.08,.83,64) for c in
                     ('56483F','907864','6A5A4C','837369','514943')]
    v, f, ids = [], [], []
    for p,r in centros:
        i = len(v)
        a = rng.random()*pi
        q = Quaternion(R.Z,a) @ Quaternion(R.Y,rng.uniform(-.65,.65))
        # Três seções irregulares de seis vértices, estreitas nas extremidades.
        for k in (-1,0,1):
            for j in range(6):
                t=j*pi/3+k*.31
                s=r*rng.uniform(.82,1.14)*(1-.36*abs(k))
                v.append(p+q@Vector((s*cos(t),s*sin(t)*.78,k*r*rng.uniform(.34,.63))))
        f.extend([tuple(range(i,i+6)),tuple(range(i+12,i+18))])
        for k in (i,i+6):
            for j in range(6):
                l,h=k+j,k+(j+1)%6
                f.extend([(l,h,h+6),(l,h+6,l+6)])
        ids.extend([rng.randrange(len(mat))]*26)
    if not v:
        return
    o = R.mesh(nome,v,f,mat[0],b=0)
    for m in mat[1:]:
        o.data.materials.append(m)
    # recalc_face_normals preserva a ordem das faces
    o.data.polygons.foreach_set('material_index',ids)
    o.data.polygons.foreach_set('use_smooth',[False]*len(f))


def correia(nome, ponto_inicial, ponto_final, largura_correia=.8, *,
            carga=True, capota=False, chute=True, conexoes=True, inicio_carga=None):
    """Pontos nos eixos da cauda e cabeça, em metros mundiais. Nome único por linha.

    Retorna os CX, a transformação local e o comprimento. Sem chute, o ponto de
    carga fica livre para alimentação direta por calhas de retomada.
    """
    A,B = Vector(ponto_inicial),Vector(ponto_final)
    L = (B-A).length
    w = largura_correia
    if L < 2.8-1e-6 or min(A.z,B.z)<.62-1e-6 or w<.6 or abs(B.z-A.z)>L*sin(radians(18.1)):
        raise ValueError('Requer L≥2,8 m, eixos≥0,62 m, largura≥0,6 m e inclinação até 18°')
    X = (B-A).normalized()
    Y = R.Z.cross(X).normalized()
    Z = X.cross(Y)
    Q = X.to_track_quat('X','Z')
    H = Quaternion(R.Z,atan2(X.y,X.x))
    def p(x,y=0,z=0):
        return A+x*X+y*Y+z*Z
    def box(n,x,y,z,a,b,c,m,bevel=.004):
        return R.caixa(n,p(x,y,z),(a,b,c),m,bevel,Q)
    def cyl(n,x,y,z,r,l,m,axis=Y,N=40):
        return R.cilindro(n,p(x,y,z),r,l,m,axis,N)
    def girar(n,pos,axis):
        o = R.vazio(nome+' • '+n,pos,'Girante',.075)
        o.rotation_euler = axis.to_track_quat('Z','Y').to_euler()
        R.usar('Girante',o)
        return o
    d = w/2+.15
    a = w*.175
    ang = radians(35)
    mov = girar('Lona',A,Y)
    mov['comprimento_m'] = 2*L+2*pi*.218
    # Seções fechadas: ida em calha com transições, dois abraçamentos e volta plana.
    rings = []
    def sec(x,z,theta=0,beta=0):
        pts = []
        for h,signs in [(0,(-2,-1,1,2)),(.016,(2,1,-1,-2))]:
            for s in signs:
                side = w/2-a if abs(s)==2 else 0
                r = h+side*sin(beta)
                pts.append(p(x+r*sin(theta),(1 if s>0 else -1)*(a+side*cos(beta)),z+r*cos(theta)))
        rings.extend(pts)
    trans=min(1.8125*w,L*.42)
    feed=min(trans+.50,L*.49)
    rear=feed-.60
    front=min(feed+1.20,L-.4)
    for x in [trans*i/6 for i in range(7)]+[L-trans*i/6 for i in reversed(range(7))]:
        sec(x,.21,0,ang*min(1,x/trans,(L-x)/trans))
    for i in range(1,33):
        t = i*pi/32
        sec(L+.21*sin(t),.21*cos(t),t)
    for i in range(32):
        t = pi+i*pi/32
        sec(.21*sin(t),.21*cos(t),t)
    R.mesh('Lona EP • 16 mm',rings,R.strip(8,len(rings)//8),R.rub,b=.002)

    if carga:
        rng = Random(943)
        start = inicio_carga if inicio_carga is not None else (feed-.24 if chute else .53)
        n = max(2,ceil((L-start)/.045))
        verts, chips = [], []
        for i in range(n+1):
            x = start+(L-start)*i/n
            t = min(1,x/trans,(L-x)/trans)
            expand=min(1,max(0,(x-front)/.64)) if chute else min(1,max(0,(x-start-2.1)/.6))
            width = w*(.277+.11*expand)*rng.uniform(.98,1.01)
            height = (.143+.012*sin(3.5*x))*min(1,.52+i*.13)
            def surface(y):
                bottom=.226+max(0,abs(y)-a)*sin(ang*t)/cos(ang*t)
                z=.226+height*(1-.25*(y/width)**2)
                return bottom,max(bottom+.002,z)
            for j in range(-6,7):
                u=j/6
                y=u*width
                base,z=surface(y)
                verts.append(p(x,y,z))
                if i and i<n and abs(j)<=5:
                    r=min(rng.uniform(.015,.044),width-abs(y)-.002,(z-base)*.67)
                    if r>.008: chips.append((p(x+rng.uniform(-.009,.009),y,z),r))
            for frac in (.999,.7,.42,0,-.42,-.7,-.999):
                y=width*frac
                verts.append(p(x,y,surface(y)[0]))
        # A boca de saída termina sob o capuz, além da tangência do tambor.
        for j in range(1,9):
            u=j/8
            for v in verts[n*20:n*20+20]:
                verts.append(v+X*(.39*u)-Z*(.23*u*u))
        R.mesh('Leito transportado',verts,R.strip(20,n+9,False)+[range(20),range((n+8)*20,(n+9)*20)],R.ore,b=0)
        pedras('Brita em trânsito',chips,36)

    R.usar('Fixo')
    for s in (-1,1):
        R.perfil('Longarina U',p(-.36,s*d,-.095),p(L+.29,s*d,-.095),'U',.10,.19,.01,R.paint,pi if s<0 else 0)
        for x in (-.365,L+.295): box('Fechamento da longarina',x,s*d,-.095,.01,.10,.19,R.head)
    # O trecho de retomada cobre as duas descargas sob a pilha.
    limit=L-trans
    first=trans
    last=min(limit,first+(1.14 if chute else 2.28))
    stations=[first+.38*i for i in range(7 if not chute else 4) if first+.38*i<=last+.001]
    last=stations[-1]
    count=ceil((limit-last)/1.2)
    if limit-last>.22:
        stations.extend(last+(limit-last)*j/count for j in range(1,count+1))
    for i,x in enumerate(stations):
        impact=x<=last+.001
        R.usar('Fixo')
        box('Travessa do cavalete',x,0,.028,.085,2*d+.09,.056,R.head)
        for s in (-1,1):
            R.bolt(p(x,s*d,.056),Z,.018)
            box('Garfo interno',x,s*a,.104,.053,.018,.096,R.iron)
        for s in (0,-1,1):
            axis = Y if not s else Y*s*cos(ang)+Z*sin(ang)
            start = p(x,-a,.15) if not s else p(x,s*(a+.06*sin(ang)),.21-.06*cos(ang))
            length = 2*a if not s else (w/2-a)+.045
            if s:
                end = start+axis*length
                for k in (-1,1):
                    R.beam('Garfo lateral',p(x,s*d,.055)+k*.021*X,end+k*.021*X,.012,.022,R.paint)
                R.beam('Base do garfo',p(x,s*d,.055),end-axis*.022-.03*Z,.04,.026,R.paint)
                R.rod('Eixo lateral',start-axis*.037,end,.014,R.steel)
            else:
                R.rod('Eixo central',start,start+axis*length,.014,R.steel)
            mid = start+axis*(length/2)
            girar('Roletes %02d %d'%(i,s),mid,axis)
            R.cilindro('Rolete de carga',mid,.047 if impact else .06,length-.035,R.sheet,axis,32)
            if impact:
                pitch=(length-.038)/10
                for j in range(10):
                    R.tube('Anel de impacto',mid+axis*((j-4.5)*pitch),.047,.06,.89*pitch,R.rub,.001,24,axis)
            for sign in (-1,1):
                R.cilindro('Vedação',mid+sign*axis*(length/2-.014),.044,.007,R.yellow,axis,24)
            R.usar('Fixo')

        if i==len(stations)//2:
            cyl('Pivô de alinhamento',x,0,-.035,.052,.07,R.head,Z)
            for s in (-1,1):
                box('Braço guia',x+.139,s*d,.068,.31,.052,.05,R.head)
                cyl('Rolete guia',x+.27,s*(w/2+.04),.264,.037,.163,R.yellow,Z)
                R.rod('Pino guia',p(x+.27,s*d,.068),p(x+.27,s*(w/2+.04),.20),.016,R.iron)
    nr = max(1,round(L/3))
    for i in range(nr):
        R.usar("Fixo")
        x = L*(i+.5)/nr
        for s in (-1,1):
            box('Pendural',x,s*(d-.038),-.248,.085,.026,.176,R.head)
        cyl('Eixo de retorno',x,0,-.286,.015,2*d+.055,R.steel)
        girar('Retorno '+str(i),p(x,0,-.286),Y)
        cyl('Rolete de retorno',x,0,-.286,.06,w+.12,R.iron)
        R.usar('Fixo')

        if i<2 or p(x).z<2.5:
            R.usar('Guarda')
            for t in (-1,1):
                box('Borda do cesto',x,t*(d-.04),-.366,.45,.025,.08,R.yellow)
                box('Travessa do cesto',x+.21*t,0,-.396,.03,2*d-.06,.023,R.yellow)
            for j in range(10):
                box('Tela de retorno',x-.18+.04*j,0,-.393,.007,2*d-.075,.008,R.iron)
            for j in range(1,17):
                box('Tela de retorno',x,(j/17-.5)*(2*d-.08),-.385,.42,.006,.007,R.iron)
    alta = max(A.z,B.z)>2
    np = max(1,ceil((L-.84)/3))
    portals=[]
    for i in range(np+1):
        x = .42+(L-.84)*i/np
        R.usar('Base')
        for s in (-1,1):
            top = p(x,s*d,-.21)
            foot = Vector((top.x,top.y,0))
            R.caixa('Bloco de ancoragem',foot+R.Z*.066,(.44,.39,.132),R.con,.012,H)
            R.caixa('Placa de base',foot+R.Z*.148,(.34,.29,.032),R.paint,.004,H)
            for k in (-1,1):
                for j in (-1,1):
                    R.bolt(foot+H@Vector((k*.126,j*.105,.164)),R.Z,.022,True)
            R.perfil('Perna',foot+R.Z*.164,top,'H',.14,.14,.010,R.dark,giro=atan2(X.y,X.x))
            box('Cabeçote',x,s*d,-.21,.23,.15,.04,R.paint)
            if top.z>.94:
                R.beam('Mão francesa',top-R.Z*.48,p(x+(.39 if i<np else -.39),s*d,-.19),.063,.063,R.paint)
            for k in (-1,1): R.bolt(p(x+k*.087,s*d,-.23),-Z,.017,True)
            if top.z>1.25:
                for z in (.245,top.z-.30):
                    R.caixa('Nó da cruzeta',foot+R.Z*z,(.164,.145,.153),R.head,.004,H)
                R.tubo('Cruzeta',foot+R.Z*.245+H@Vector((s*.035,0,0)),
                       top-2*s*d*Y-R.Z*.30+H@Vector((s*.035,0,0)),.045,R.iron)
        portals.append(top-d*Y)
        if top.z>1.25:
            R.caixa('Emenda da cruzeta',portals[-1]-R.Z*(top.z+.055)/2,(.04,.161,.161),R.head,.004,H)
        for z in ([top.z-.30,1.90] if top.z>2.8 else [max(.214,top.z-.30)]):
            c=portals[-1]+R.Z*(z-top.z)
            R.perfil('Travamento',c-Y*d,c+Y*d,'H',.093,.089,.008,R.dark)
        if alta:
            box('Console',x,d+.49,-.233,.105,1,.086,R.dark)
            R.beam('Escora',p(x,d,-.25)-R.Z*min(.55,top.z-.29),p(x,d+.87,-.276),.064,.064,R.paint)

    if alta:
        # Cruzamento no vão mais alto, entre as faces externas dos pórticos.
        c1,c2=portals[-2:] if B.z>A.z else portals[:2]
        for s in (-1,1):
            points=[]
            for t,(lo,hi) in enumerate(((c1,c2),(c2,c1))):
                shift=s*(d+.058+.038*t)*Y
                bot=lo+R.Z*(.24-lo.z)+shift
                head=hi-.34*R.Z+shift
                R.perfil('Contraventamento longitudinal',bot,head,'L',.065,.065,.006,R.iron)
                points.append((bot,head))
            u=(c1.z-.58)/(c1.z+c2.z-1.16)
            joint=points[0][0].lerp(points[0][1],u)+.019*s*Y
            R.caixa('Chapa central',joint,(.20,.031,.17),R.head,.004,H)
            for k in (-1,1):
                for j in (-1,1): R.bolt(joint+s*.016*Y+H@Vector((k*.061,0,j*.051)),s*Y,.014)
        R.usar('Plataforma')
        for y in (d+.19,d+.92):
            R.perfil('Viga da passarela',p(-.24,y,-.138),p(L+.24,y,-.138),'U',.06,.104,.007,R.dark)
        for i in range(16):
            box('Grade portante',L/2,d+.18+i*.05,-.063,L+.48,.009,.046,R.zinc,.001)
        for i in range(ceil((L+.48)/.122)):
            box('Lâmina transversal',-.23+i*.122,d+.555,-.046,.011,.78,.012,R.zinc,.001)
        R.guarda_corpo(p(-.21,d+.93,-.04),p(L+.21,d+.93,-.04))
        for x in (L+.21,):
            R.guarda_corpo(p(x,d+.19,-.04),p(x,d+.93,-.04))

        R.guarda_corpo(p(-.21,d+.19,-.04),p(L+.21,d+.19,-.04))
        if abs(X.z)>sin(radians(10)):
            for j in range(ceil(L/.35)): box('Travessa antiderrapante',.35*j,d+.555,-.031,.022,.70,.018,R.iron)
        # Patamar e escada horizontais em planta, independentes da rampa.
        u=H@R.X
        edge=p(-.21,d+.56,-.04)
        end=edge-u
        R.grade(edge-.5*u,1,.81,giro=atan2(u.y,u.x))
        for s in (-1,1):
            t=.37*s*Y
            R.guarda_corpo(edge+t,end+t)
            R.perfil('Viga de chegada',edge+t-.094*R.Z,end+t-.094*R.Z,'U',.078,.112,.008)
            h=end+t-.11*u
            f=h-h.z*R.Z
            R.caixa('Sapata de chegada',f+.06*R.Z,(.34,.27,.12),R.con,.01,H)
            R.perfil('Pilar do patamar',f+.12*R.Z,end+t-.14*R.Z,'H',.094,.094,.008)
        steps=max(3,ceil((edge.z-.08)/.18))
        base=end-.26*steps*u-(edge.z-.08)*R.Z
        R.caixa('Soleira da escada',base-.04*R.Z,(.47,1.03,.08),R.con,.008,H)
        R.escada(base,end,.74,steps)
        for z in (.55,1.10):
            R.rod('Portão de segurança',end-.37*Y+z*R.Z,end+.37*Y+z*R.Z,.023,R.yellow)
            R.cilindro('Mola de retorno',end-.37*Y+z*R.Z,.038,.105,R.iron)
    R.usar('Fixo')
    cord=R.mat('Cabo de emergência','C92913',.03,.51)
    for s in (-1,1):
        ycord=s*(d+.123)
        R.rod('Cabo de parada',p(.39,ycord,.706),p(L-.39,ycord,.706),.007,cord)
        n=ceil((L-.78)/2.5)
        for j in range(n+1):
            x=.39+(L-.78)*j/n
            box('Suporte do cabo',x,s*(d+.072),.304,.034,.034,.80,R.head)
            box('Apoio do cabo',x,s*(d+.046),-.056,.081,.088,.086,R.head)
            if j in (0,n):
                box('Chave de parada',x,ycord,.706,.148,.112,.151,R.yellow)
                cyl('Botão',x,ycord+s*.067,.706,.036,.037,cord)
            else:
                R.tube('Olhal do cabo',p(x,ycord,.706),.014,.026,.015,R.zinc,axis=X)
                box('Ligação do olhal',x,s*(d+.094),.683,.021,.049,.018,R.iron)
    for x,label in ((0,'Cauda'),(L,'Cabeça')):
        girar(label,p(x),Y)
        if x:
            cyl('Tambor de tração',x,0,0,.195,w+.08,R.head,Y,96)
            for j in range(44):
                t=2*pi*j/44
                for k in (-1,1):
                    # Faixas em espinha de peixe no diâmetro de contato da lona.
                    pts=[p(x+r*sin(b),k*y,r*cos(b)) for y in (0,w/2+.04)
                         for r,b0 in [(.195,-.061),(.209,-.061),(.209,.061),(.195,.061)]
                         for b in [t+b0+.28*y]]
                    R.mesh('Lagging ranhurado',pts,R.strip(4,2,False)+[range(4),range(4,8)],R.rub,b=.001)
        else:
            for k in (-1,1):
                R.cone('Núcleo da cauda',p(0,k*(w+.08)/4),.155,.099,(w+.08)/2,R.head,Y*k)
            for j in range(12):
                t=j*pi/6
                for z,h,b,m in ((.146,.103,.012,R.paint),(.203,.012,.031,R.rub)):
                    R.caixa('Aleta da cauda',p(z*sin(t),0,z*cos(t)),(b,w+.078,h),m,.002,Q@Quaternion(R.Y,t))
        cyl('Árvore',x,0,0,.052,2*d+.26,R.steel)
        for s in (-1,1):
            cyl('Disco',x,s*(w/2+.045),0,.192,.01,R.paint)
            cyl('Cubo',x,s*(w/2+.061),0,.09,.032,R.iron)
            for j in range(6):
                t = pi*j/3
                R.bolt(p(x+.069*cos(t),s*(w/2+.077),.069*sin(t)),s*Y,.011)
            R.usar('Fixo')
            box('Assento de mancal',x,s*d,-.07,.285,.093,.126,R.head)
            box('Platina de mancal',x,s*(d+.065),0,.285,.041,.245,R.head)
            cyl('Mancal bipartido',x,s*(d+.105),0,.102,.06,R.bearing)
            cyl('Retentor',x,s*(d+.14),0,.068,.014,R.iron)
            for k in (-1,1):
                for j in (-1,1):
                    R.bolt(p(x+.113*k,s*(d+.086),j*.088),s*Y,.017)
            if not x:
                for k in (-1,1):
                    box('Guia de esticamento',.014,s*(d+.065),k*.139,.68,.062,.034,R.paint)
                box('Batente de fuso',-.302,s*(d+.065),0,.048,.075,.26,R.paint)
                cyl('Fuso tensor',-.282,s*(d+.065),0,.017,.28,R.steel,X)
                for j in range(17):
                    cyl('Filete',-.272+j*.007,s*(d+.065),0,.019,.003,R.iron,X,16)
                cyl('Tampa do esticador',-.379,s*(d+.065),0,.042,.107,R.yellow,X)
                R.tube('Capa do fuso',p(-.21,s*(d+.065)),.021,.031,.134,R.yellow,axis=X)
                for z in (-.14,.14): R.bolt(p(.247,s*(d+.096),z),s*Y,.017)
                cyl('Contraporca',-.345,s*(d+.065),0,.035,.038,R.steel,X,6)
            R.usar('Girante',bpy.data.objects[nome+' • '+label])
    R.usar('Guarda')
    for s in (-1,1):
        # Quadros laterais vazados na região de mancais e esticadores.
        for x0,x1 in ((-.43,.49),(L-.45,L+.49)):
            yy=s*(d-.046)
            for z in (-.266,.289):
                box('Quadro de proteção',(x0+x1)/2,yy,z,x1-x0,.026,.026,R.yellow)
            for xx in (x0,x1):
                box('Montante da proteção',xx,yy,.011,.026,.026,.572,R.yellow)
            for j in range(1,22):
                xx=x0+(x1-x0)*j/22
                for z,h in ((.21,.154),(-.216,.094)):
                    box('Tela lateral',xx,yy,z,.006,.007,h,R.yellow)
                if min(abs(xx),abs(xx-L))>.21:
                    box('Tela lateral',xx,yy,-.017,.006,.007,.313,R.yellow)
            for z in (-.231,-.174,.146,.195,.244):
                box('Malha lateral',(x0+x1)/2,yy,z,x1-x0,.005,.006,R.yellow)
        R.beam('Raspador em V',p(1.15,0,-.149),p(.76,s*(w*.47),-.149),.014,.07,R.head)
        R.beam('Lábio em V',p(1.15,0,-.193),p(.76,s*(w*.47),-.193),.019,.025,R.pu)
        R.rod('Braço articulado',p(.76,s*w*.47,-.136),p(.76,s*d,-.084),.015,R.steel)
    for i in range(16):
        box('Grade traseira',-.399,0,-.24+i*.034,.008,2*d-.09,.009,R.yellow)
    for y0 in (-.27,0,.27): box('Reforço da tela',-.399,y0,.011,.018,.022,.554,R.yellow)
    for xx in (0,L):
        for j in range(9): box('Tela inferior',xx-.24+.06*j,0,-.264,.012,2*d-.09,.009,R.yellow)
    R.usar('Acionamento')
    y = -d-.332
    box('Redutor ortogonal',L,y,0,.413,.307,.326,R.gearbox,.035)
    box('Junta da carcaça',L,y,0,.438,.33,.026,R.head)
    for k in range(5):
        box('Nervura do redutor',L-.148+.074*k,y,.109,.02,.325,.173,R.gearbox)
    cyl('Tampa de inspeção',L,y-.171,0,.136,.026,R.head)
    R.anel_parafusos(p(L,y-.184),-Y,.108,8,.014,.032)
    cyl('Guarda do acoplamento',L,-d-.16,0,.127,.04,R.yellow)
    for u,r,l,m in [(.23,.128,.052,R.iron),(.328,.106,.15,R.yellow),
                    (.425,.159,.046,R.motor),(.618,.135,.342,R.motor),
                    (.797,.158,.043,R.motor),(.892,.154,.147,R.head)]:
        cyl('Motorredutor',L-u,y,0,r,l,m,X)
    for i in range(20):
        t = i*pi/10
        R.caixa('Aleta de dissipação',p(L-.613,y+.144*cos(t),.144*sin(t)),
                (.321,.028,.009),R.motor,.002,Q@Quaternion(R.X,t))
    box('Caixa de bornes',L-.618,y,.187,.19,.174,.084,R.motor)
    box('Tampa',L-.618,y,.236,.204,.187,.014,R.head)
    cyl('Grade de ventilação',L-.97,y,0,.126,.013,R.rub,X)
    for i in range(-6,7):
        box('Veneziana',L-.98,y,i*.018,.01,2*(.126**2-(i*.018)**2)**.5,.006,R.iron)
    for u in (.08,.80):
        console=box('Console do motor',L-u,-d-.21,-.23,.104,.68,.083,R.dark)
        box('Enrijecedor',L-u,-d,-.206,.13,.095,.053,R.paint)
        for offset in (.142,.522): R.bolt(p(L-u,-d-offset,-.1645),Z,.018,True)
    baseplate=box('Placa motriz',L-.386,y,-.1765,1.205,.438,.024,R.head)
    for u in (.508,.733):
        for k in (-1,1):
            box('Pé IEC',L-u,y+k*.096,-.1305,.087,.069,.068,R.motor)
            R.bolt(p(L-u,y+k*.119,-.0965),Z,.012)
    cyl('Prensa-cabo',L-.618,y+.111,.19,.023,.054,R.iron)
    R.rod('Eletroduto',p(L-.618,y+.13,.19),p(L-.618,-d,.019),.016,R.rub)
    cyl('Contra-recuo',L,d+.174,0,.119,.057,R.head)
    R.rod('Braço de reação',p(L,d+.17,.041),p(L-.32,d+.063,-.09),.025,R.head)
    box('Ancoragem do braço',L-.32,d+.049,-.09,.091,.056,.112,R.head)
    # Verificação das cotas de contato e dos chumbadores no plano do skid.
    assert abs((baseplate.location-console.location).dot(Z)-(.083+.024)/2)<1e-5
    for k in (.142,.522):
        assert abs(k-.332)+.023<.219 and abs(k-.21)+.023<.34
        assert abs(k-.332)>.1535+.023
    for u in (.113,-.113):
        box('Calço de assentamento',L+u,y,-.16375,.094,.292,.0015,R.iron)

    raspador = R.vazio(nome+' • Raspador',p(L+.327,0,-.121),'Guarda',.08)
    raspador.rotation_euler = Y.to_track_quat('Z','Y').to_euler()
    R.usar('Guarda',raspador)
    cyl('Barra raspadora',L+.327,0,-.121,.027,2*d+.12,R.yellow)
    R.caixa('Lâmina de PU',p(L+.264,0,-.106),(.115,w,.028),R.pu,.003,Q@Quaternion(R.Y,.417))
    R.usar('Guarda')
    for s in (-1,1):
        cyl('Tensionador do raspador',L+.327,s*(d+.057),-.121,.059,.058,R.yellow)
        R.bolt(p(L+.327,s*(d+.086),-.121),s*Y,.021)
        cyl('Mancal raspador',L+.327,s*d,-.121,.045,.047,R.head)
        box('Placa do mancal',L+.297,s*d,-.123,.116,.052,.104,R.head)
        R.rod('Alavanca',p(L+.327,s*(d+.074),-.121),p(L+.414,s*(d+.074),-.244),.016,R.iron)
        for j in range(6): cyl('Mola de torção',L+.327,s*(d+.033+j*.008),-.121,.065,.005,R.steel)
        box('Face do capuz',L+.14,s*(w/2+.064),.319,.802,.018,.376,R.paint)
        box('Avental do capuz',L+.407,s*(w/2+.064),.015,.257,.018,.234,R.paint)
        box('Suporte da bandeja',L+.26,s*(d-.049),-.236,.069,.06,.177,R.head)
    box('Capuz rebatível',L+.14,0,.517,.828,w+.159,.029,R.head)
    box('Espelho de descarga',L+.54,0,.178,.024,w+.108,.666,R.paint)
    box('Bandeja de finos',L-.027,0,-.325,.752,2*d-.047,.023,R.head)
    cyl('Eixo secundário',L-.328,0,-.294,.021,2*d,R.iron)
    for j in range(8): box('Lâmina secundária',L-.328,(j-3.5)*w/8,-.258,.037,w/8-.006,.056,R.pu)
    if chute:
        # Boca retangular com quatro painéis inclinados e flange segmentada.
        b = w*.31
        mid=(front+rear)/2
        length=front-rear
        skirt=.226+(b-a)*sin(ang)/cos(ang)+.009
        for s in (-1,1):
            box('Saia flexível',mid,s*b,(skirt+.405)/2,length,.015,.405-skirt,R.rub)
            box('Guia de carga',mid,s*(b+.016),.435,length,.019,.132,R.paint)
            box('Barra de aperto',mid,s*(b+.032),.391,length,.015,.048,R.iron)
            for i in range(9): R.bolt(p(rear+.054+i*(length-.108)/8,s*(b+.04),.391),s*Y,.011)
            for x in (rear+.016,front-.035):
                box('Pé do chute',x,s*d,.243,.068,.068,.486,R.paint)
                box('Braço do chute',x,s*((d+b)/2+.012),.453,.068,d-b-.024,.064,R.head)
                R.beam('Mísula do chute',p(x,s*d,.306),p(x,s*(d-.147),.441),.032,.036,R.head)
            box('Aba lateral',feed,s*(w*.39+.021),.826,1.014,.066,.019,R.yellow)
            box('Aba frontal',feed+s*.474,0,.826,.066,.78*w-.024,.019,R.yellow)
            for j in range(5): R.bolt(p(feed-.44+j*.22,s*(w*.39+.025),.836),Z,.014)
        for lo,hi in ((rear,feed-.31),(feed+.31,front)):
            if hi>lo: box('Tampa antipoeira',(lo+hi)/2,0,.507,hi-lo,2*b+.052,.014,R.head)
        for j in range(12):
            y=(j-5.5)*b/6
            z=.234+max(0,abs(y)+b/12-a)*sin(ang)/cos(ang)
            box('Espelho traseiro',rear,y,(.5+z)/2,.019,b/6,.5-z,R.paint)
            for dx in (.018,.11):
                box('Cortina segmentada',front-dx,y,.454,.014,b/6-.003,.103,R.rub)
        verts = [p(feed+k*dx,j*dy,z) for dx,dy,z in ((.31,b+.023,.5),(.45,w*.39,.82))
                 for k,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        o = R.mesh('Chute de alimentação',verts,R.strip(4,2,False),R.paint,b=0)
        o.modifiers.new('Chapa 12','SOLIDIFY').thickness=.012
    if capota:
        for s in (-1,1):
            if L-.45>front: box('Assento da capota',(L-.45+front)/2,s*(d-.021),.036,L-.45-front,.046,.072,R.head)
        for i in range(ceil((L-.45-front)/.9)):
            x = front+i*.9
            for u,v,m in [(x,min(x+.9,L-.45),R.sheet),(x,min(x+.035,L-.45),R.zinc)]:
                verts = [p(xx,(d-.021)*cos(t*pi/28),.072+.58*sin(t*pi/28))
                         for xx in (u,v) for t in range(29)]
                o = R.mesh('Capota',verts,[(j,j+1,j+30,j+29) for j in range(28)],m,b=0)
                o.modifiers.new('Dobra','SOLIDIFY').thickness=.008 if m==R.sheet else .018
    R.usar('Fixo')
    result = dict(p=p,comprimento=L)
    if conexoes:
        result['entrada'] = R.conexao(nome+'_entrada',p(feed if chute else .95,0,.836 if chute else .37),Z,
                                       (.882*(w*.78-.024)*4/pi)**.5,'sólidos')
        result['saida'] = R.conexao(nome+'_saida',p(L+.33,0,.02),-R.Z,w*.68,'sólidos')
    return result


def entregar(arquivo):
    pares = [('Girante','Alimentadores'),('Girante','Galeria')] if arquivo=='pilha' else [('Girante','Plataforma')]
    teste = R.verificar(pares+[('Girante','Guarda')])
    assert not any(teste.values()),teste
    graph = bpy.context.evaluated_depsgraph_get()
    bounds = [R._bounds(o,graph) for o in R._meshes()]
    for axis in range(3):
        lo = min(b[axis][0] for b in bounds)
        hi = max(b[axis][1] for b in bounds)
        print('XYZ'[axis],lo,hi,hi-lo)
    for o in bpy.context.scene.objects:
        if o.name.startswith('CX_'):
            print(o.name,tuple(o.location),o['diametro_m'])
    R.salvar(here.parents[2]/'equipamentos'/(arquivo+'.blend'))


if __name__ == '__main__':
    R.reset()
    linha = correia('CT01',(-6,0,1.18),(6,0,4.18))
    R.vazio('CAM_escala',(-3,-1.52,0),'Referências')
    R.close('a',(5.59,-.39,4.06),(.71,-1,.61),2.84)
    R.close('b',(-4.69,0,1.83),(-.7,-1,.72),4.51)
    entregar('correia')



