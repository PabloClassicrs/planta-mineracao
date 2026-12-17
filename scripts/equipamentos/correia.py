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
        for k in [-1,1]:
            for j in range(5):
                t = j*2*pi/5 + k*.28
                s = r*rng.uniform(.57,1.1)
                v.append(p+q@Vector((s*cos(t),s*sin(t)*.85,k*r*rng.uniform(.28,.62))))
        f.extend([tuple(range(i,i+5)),tuple(range(i+5,i+10))])
        for j in range(5):
            l, h = i+j, i+(j+1)%5
            f.extend([(l,h,h+5),(l,h+5,l+5)])
        ids.extend([rng.randrange(len(mat))]*12)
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
    if L < 2.8 or min(A.z,B.z)<.62 or w<.6 or abs(B.z-A.z)>L*sin(radians(18.1)):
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
    for x in [0,.27,.57,.86,L-.86,L-.57,L-.27,L]:
        sec(x,.21,0,ang*min(1,x/.86,(L-x)/.86))
    for i in range(1,33):
        t = i*pi/32
        sec(L+.21*sin(t),.21*cos(t),t)
    for i in range(32):
        t = pi+i*pi/32
        sec(.21*sin(t),.21*cos(t),t)
    R.mesh('Lona EP • 16 mm',rings,R.strip(8,len(rings)//8),R.rub,b=.002)

    if carga:
        rng = Random(943)
        start = inicio_carga if inicio_carga is not None else (.87 if chute else .53)
        n = ceil((L-start)/.065)
        verts, chips = [], []
        for i in range(n+1):
            x = start+(L-start)*i/n
            t = min(1,x/.86,(L-x)/.86)
            width = w*(.095+.138*min(1,max(0,(x-1.56)*2) if chute else 1))*rng.uniform(.92,1.04)
            height = (.071+.013*sin(4*x))*min(1,.3+i*.2)
            for j in range(-5,6):
                u = j/5
                y = u*width
                z = .226+max(0,abs(y)-a)*sin(ang*t)/cos(ang*t)
                z += (.001+height*(1-u*u)*rng.uniform(.74,1.16))
                verts.append(p(x,y,z))
                if i and i<n and abs(j)<=(3 if chute and x<1.59 else 4):
                    # Limitar cada fragmento à profundidade local da camada.
                    r = min(rng.uniform(.012,.031 if x<1.59 else .038),
                            (z-.226-max(0,abs(y)-a)*sin(ang*t)/cos(ang*t))*.56)
                    chips.append((p(x+rng.uniform(-.009,.009),y,z),r))
            inner = min(a,width*.999)
            verts.extend([p(x,width,.226+max(0,width-a)*sin(ang*t)/cos(ang*t)),p(x,inner,.226),
                          p(x,-inner,.226),p(x,-width,.226+max(0,width-a)*sin(ang*t)/cos(ang*t))])
        R.mesh('Leito transportado',verts,R.strip(15,n+1,False)+[range(15),range(n*15,n*15+15)],R.ore,b=0)
        pedras('Brita em trânsito',chips,36)

    R.usar('Fixo')
    for s in (-1,1):
        R.perfil('Longarina U',p(-.36,s*d,-.095),p(L+.29,s*d,-.095),'U',.10,.19,.01,R.paint,pi if s<0 else 0)
    count = ceil((L-1.72)/1.2)
    for i in range(count+1):
        x = .86+(L-1.72)*i/count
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
                R.beam('Orelha lateral',p(x,s*d,.055),end,.055,.025,R.paint)
                R.rod('Eixo lateral',start-axis*.037,end,.014,R.steel)
            else:
                R.rod('Eixo central',start,start+axis*length,.014,R.steel)
            mid = start+axis*(length/2)
            girar('Roletes %02d %d'%(i,s),mid,axis)
            R.cilindro('Rolete de carga',mid,.06,length-.035,R.sheet,axis,32)
            for sign in (-1,1):
                R.cilindro('Vedação',mid+sign*axis*(length/2-.014),.044,.007,R.yellow,axis,24)
            R.usar('Fixo')

    nr = max(1,round(L/3))
    for i in range(nr):
        x = L*(i+.5)/nr
        for s in (-1,1):
            box('Pendural',x,s*(d-.038),-.248,.085,.026,.176,R.head)
        cyl('Eixo de retorno',x,0,-.286,.015,2*d+.055,R.steel)
        girar('Retorno '+str(i),p(x,0,-.286),Y)
        cyl('Rolete de retorno',x,0,-.286,.06,w+.12,R.iron)
        R.usar('Fixo')

    alta = max(A.z,B.z)>2
    np = max(1,ceil((L-.84)/3))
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
            R.beam('Perna',foot+R.Z*.164,top,.125,.13,R.dark)
            box('Cabeçote',x,s*d,-.21,.23,.15,.04,R.paint)
            if top.z>.94:
                R.beam('Mão francesa',top-R.Z*.48,p(x+(.39 if i<np else -.39),s*d,-.19),.063,.063,R.paint)
            if top.z>1.25:
                R.tubo('Cruzeta',foot+R.Z*.24+H@Vector((s*.048,0,0)),
                       p(x+s*.048,-s*d,-.49),.045,R.iron)
        box('Travamento',x,0,-.444,.095,2*d,.09,R.dark)
        if alta:
            box('Console',x,d+.49,-.233,.105,1,.086,R.dark)
            R.beam('Escora',p(x,d,-.25)-R.Z*min(.55,top.z-.29),p(x,d+.87,-.276),.064,.064,R.paint)

    if alta:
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

    for x,label in ((0,'Cauda'),(L,'Cabeça')):
        girar(label,p(x),Y)
        cyl('Tambor revestido',x,0,0,.21,w+.08,R.rub,Y,72)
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
                cyl('Contraporca',-.345,s*(d+.065),0,.035,.038,R.steel,X,6)
            R.usar('Girante',bpy.data.objects[nome+' • '+label])
    R.usar('Acionamento')
    y = -d-.332
    box('Redutor ortogonal',L,y,0,.413,.307,.386,R.gearbox,.035)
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
    for u in (.08,.68):
        box('Console do motor',L-u,-d-.21,-.23,.104,.56,.083,R.dark)
        box('Sapata motriz',L-u,y,-.175,.139,.24,.082,R.gearbox)
        for s in (-1,1):
            R.bolt(p(L-u,y+s*.132,-.188),Z,.018)
        box('Enrijecedor',L-u,-d,-.206,.13,.095,.053,R.paint)
    raspador = R.vazio(nome+' • Raspador',p(L+.271,0,-.121),'Guarda',.08)
    raspador.rotation_euler = Y.to_track_quat('Z','Y').to_euler()
    R.usar('Guarda',raspador)
    cyl('Barra raspadora',L+.271,0,-.121,.027,2*d+.12,R.yellow)
    R.caixa('Lâmina de PU',p(L+.239,0,-.106),(.070,w,.028),R.pu,.003,Q@Quaternion(R.Y,.417))
    R.usar('Guarda')
    for s in (-1,1):
        cyl('Tensionador do raspador',L+.271,s*(d+.057),-.121,.059,.058,R.yellow)
        R.bolt(p(L+.271,s*(d+.086),-.121),s*Y,.021)
    if chute:
        # Boca retangular com quatro painéis inclinados e flange segmentada.
        b = w*.14
        for s in (-1,1):
            box('Saia flexível',.984,s*b,.279,1.13,.015,.104,R.rub)
            box('Guia de carga',.984,s*(b+.016),.394,1.13,.019,.215,R.paint)
            box('Barra de aperto',.984,s*(b+.032),.322,1.13,.015,.048,R.iron)
            for i in range(7):
                R.bolt(p(.49+i*.164,s*(b+.04),.322),s*Y,.011)
            for x in (.54,1.42):
                box('Pé do chute',x,s*d,.243,.068,.068,.486,R.paint)
                box('Braço do chute',x,s*((d+b)/2+.012),.453,.068,d-b-.024,.064,R.head)
            box('Aba lateral',.95,s*(w*.39+.021),.826,1.014,.066,.019,R.yellow)
            box('Aba frontal',.95+s*.474,0,.826,.066,.78*w-.024,.019,R.yellow)
            for j in range(5):
                R.bolt(p(.51+j*.22,s*(w*.39+.025),.836),Z,.014)
        box('Espelho traseiro',.427,0,.369,.016,2*b,.265,R.paint)
        verts = [p(.95+k*dx,j*dy,z) for dx,dy,z in ((.31,b+.023,.5),(.45,w*.39,.82))
                 for k,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        o = R.mesh('Chute de alimentação',verts,R.strip(4,2,False),R.paint,b=0)
        o.modifiers.new('Chapa 12','SOLIDIFY').thickness=.012
    if capota:
        for s in (-1,1):
            box('Assento da capota',L/2+.55,s*(d-.021),.036,L-2,.046,.072,R.head)
        for i in range(ceil((L-2)/.9)):
            x = 1.55+i*.9
            for u,v,m in [(x,min(x+.9,L-.45),R.sheet),(x,min(x+.035,L-.45),R.zinc)]:
                verts = [p(xx,(d-.021)*cos(t*pi/28),.072+.58*sin(t*pi/28))
                         for xx in (u,v) for t in range(29)]
                o = R.mesh('Capota',verts,[(j,j+1,j+30,j+29) for j in range(28)],m,b=0)
                o.modifiers.new('Dobra','SOLIDIFY').thickness=.008 if m==R.sheet else .018
    R.usar('Fixo')
    result = dict(p=p,comprimento=L)
    if conexoes:
        result['entrada'] = R.conexao(nome+'_entrada',p(.95,0,.836 if chute else .37),Z,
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
    R.close('b',(-5.17,0,1.61),(-.7,-1,.72),3.48)
    entregar('correia')



