"""Blender -b --factory-startup -P scripts/export/exportar_equipamento.py -- [tipo ...]"""
import sys, json, math
from pathlib import Path
from collections import defaultdict
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exportar_moinho as padrao

ROOT = padrao.ROOT
OUT = ROOT / 'export/unreal'
SRC = 'planta.blend/PLANTA_FUNCIONAL.blend'
ZERO = (0,0,0)
ORIGENS = dict(Moega=(0,0,3.4), CT01=(3.533,0,2.846), Britador=(22,0,2.23),
    CT02=(25.11,0,1.54), Peneira=(49,0,2.65), CT03=(53.45,0,1.1),
    Pilha=(73,0,0), CT04=(80.428,0,-2.855), Moinho=(123,0,2),
    Caixa_Bombas=(129.602,-1.5,0), Ciclones=(121,10.65,6.2),
    CIL1=(147,10.65,1.2), Espessador=(213,9.52,.12), Agua_Processo=(228,0,0),
    Barragem=(258,0,0), Tubulacoes=ZERO, Civil=ZERO, Terreno=ZERO)
AREAS = ['01_Britagem']*4 + ['02_PeneiramentoEPilha']*4 + ['03_MoagemECiclonagem']*3 + ['04_CIL'] + ['05_AguaERejeitos']*3 + ['06_Infraestrutura']*3
ALTA = {'Britador','Peneira','Ciclones','Caixa_Bombas','CIL1','Espessador'}
MOINHO = 'ConjuntoGirante AcoCarbono AcoUsinado EixoMotor EstruturaPintada FundidosEsmalte Galvanizado MotoresDetalhes Pinhao Seguranca Base'.split()

def ue(v):
    return [round(x*s,4) for x,s in zip(v,(100,-100,100))]

def nome(k):
    return 'Tanque_CIL' if k=='CIL1' else k

def grupos(k):
    res = defaultdict(list)
    if k=='Moinho':
        return {'_'+n:[] for n in MOINHO}
    objs = list(bpy.data.collections['Civil' if k=='Terreno' else k].objects)
    if k=='CIL1':
        objs.extend(o for o in bpy.data.collections['CIL_Interior'].objects if o.name.startswith('CIL1 /'))
    for o in objs:
        n=o.name
        if o.type!='MESH' or n.startswith('Escala humana') or ('Laterita compactada' in n)!=(k=='Terreno'):
            continue
        if 'CIL_Agitador' in n:
            g='_Agitador'
        elif 'Eixo dos raspadores' in n:
            g='_Rastelos'
        elif k.startswith('CT') and 'Cabeça' in n:
            g='_Tambor'
        elif k not in ('Tubulacoes','Terreno') and any(w in n for w in ('Galvanizado','Concreto','Cascalho','Solo rodado','Terra compactada','Passarela CIL / Estrutura')):
            g='_Pisos'
        else:
            g=''
        res[g].append(o)
    return res

def movimento(g,objs,origem):
    x,z=(1,0,0),(0,0,1)
    # Eixos medidos em equipamentos/moinho.blend
    dados={'_ConjuntoGirante':((0,0,2.75),x,18,1),'_Pinhao':((1.82,-1.87450683,1.29),x,144,-1),
           '_EixoMotor':((-1.385,-2.46450686,1.29),x,144,-1)}
    if g in ('_Agitador','_Rastelos','_Tambor'):
        p=objs[0].parent.matrix_world.translation-Vector(origem)
        dados[g]=(p,(0,-1,0) if g=='_Tambor' else z,
                  {'_Agitador':30,'_Rastelos':.2,'_Tambor':round(60/(math.pi*.209),5)}[g],1)
    if g in dados:
        p,a,r,s=dados[g]
        return dict(pivo_local=ue(p),eixo_local=a,rpm=r,sentido=s,origem_na_malha='auto')

def layout():
    eq=[]
    for (k,pos),area in zip(ORIGENS.items(),AREAS):
        tipo=nome(k).lower()
        base='SM_'+nome(k)
        files=[tipo+'/'+base+'.fbx']
        if k=='Moinho':
            files.append('moinho/SM_Moinho_Base.fbx')
        partes=[]
        for g,objs in grupos(k).items():
            col='complexa' if g in ('_Pisos','_Base','_Galvanizado','_EstruturaPintada') or k=='Terreno' else 'nenhuma' if k=='Tubulacoes' else 'simples'
            parte=dict(mesh=base+g,colisao=col)
            if mov:=movimento(g,objs,pos):
                parte['movel']=mov
            partes.append(parte)
        for i in range(6 if k=='CIL1' else 1):
            eq.append(dict(id='CIL'+str(i+1) if k=='CIL1' else k,tipo=tipo,pasta_outliner=area,
                fbx=files,location=ue(Vector(pos)+Vector((10*i,0,-.2*i))),rotation=ZERO,partes=partes))
    gear=dict(motora='Moinho/SM_Moinho_ConjuntoGirante',movida='Moinho/SM_Moinho_Pinhao',
              dentes_motora=192,dentes_movida=24,relacao=8.,sentido_oposto=True)
    data=dict(versao=1,fonte=SRC,conversao='X*100, -Y*100, Z*100, yaw=-rotZ',
              content_root='/Game/Planta',equipamentos=eq,engrenagens=[gear])
    (OUT/'layout.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    return eq

def abrir():
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/SRC))
    bpy.context.view_layer.layer_collection.children['CIL_Interior'].exclude=False
    bpy.data.collections['CIL_Interior'].hide_render=False
    bpy.context.view_layer.update()

def acesso_final():
    """Diferença geométrica CIL6 - CIL2, acesso de fuga de scripts/v04/infra.py."""
    from mathutils.kdtree import KDTree
    matriz={o.name.split(' / ')[-1]:o for o in bpy.data.collections['CIL2'].objects if o.type=='MESH'}
    for o in bpy.data.collections['CIL6'].objects:
        if o.type!='MESH' or o.parent:
            continue
        a=matriz[o.name.split(' / ')[-1]]
        delta=len(o.data.polygons)-len(a.data.polygons)
        if not delta:
            continue
        tree=KDTree(len(a.data.polygons))
        for f in a.data.polygons:
            tree.insert(f.center,f.index)
        tree.balance()
        tr=a.matrix_world.inverted() @ Matrix.Translation((-40,0,.8)) @ o.matrix_world
        extra=[]
        usados=set()
        for f in o.data.polygons:
            match=next((i for _,i,d in tree.find_range(tr@f.center,.0001) if i not in usados),None)
            if match is None:
                extra.append(f.index)
            else:
                usados.add(match)
        print('Acesso',o.name,len(extra),delta,flush=True)
        assert len(extra)==delta
        yield padrao.extract_submesh_by_polygons(o,extra,'Fuga',Matrix.Identity(4),bpy.context.scene.collection)


def exportar(e):
    k=e['id']
    destino=OUT/e['fbx'][0]
    padrao.TEX_DIR=destino.parent/'Textures'
    padrao.TEX_DIR.mkdir(parents=True,exist_ok=True)
    padrao.TEX_SIZE=2048 if k in ALTA else 1024
    padrao.MARGIN_PX=1
    scene=bpy.context.scene
    padrao.setup_cycles_gpu(scene)
    lotes=grupos(k)
    # A otimização reuniu a rampa com a laterita e os pórticos com o tanque.
    if k=='Civil':
        lotes['_Pisos'].extend(acesso_final())
    if k in ('Civil','Terreno','Agua_Processo'):
        def extrair(o,indices):
            return padrao.extract_submesh_by_polygons(o,indices,'Trecho',Matrix.Identity(4),scene.collection)
        if k!='Agua_Processo':
            solo=grupos('Terreno')[''][0]
            # A rampa é o único componente acima da cota zero, inclusive a face da base.
            rampa={v.index for v in solo.data.vertices if (solo.matrix_world@v.co).z>.01}
            while True:
                antes=len(rampa)
                for edge in solo.data.edges:
                    if rampa.intersection(edge.vertices):
                        rampa.update(edge.vertices)
                if len(rampa)==antes:
                    break
            indices=[f.index for f in solo.data.polygons if (f.vertices[0] in rampa)==(k=='Civil')]
            if k=='Civil':
                lotes['_Pisos'].append(extrair(solo,indices))
            else:
                lotes['']=[extrair(solo,indices)]
        if k!='Terreno':
            for g,objs in grupos('Agua_Processo').items():
                for o in objs:
                    indices=[f.index for f in o.data.polygons if (o.matrix_world@f.center).x<215]
                    if not indices:
                        continue
                    if k=='Civil':
                        lotes[g].append(extrair(o,indices))
                    else:
                        mantidos=sorted(set(range(len(o.data.polygons)))-set(indices))
                        lotes[g].remove(o)
                        if mantidos:
                            lotes[g].append(extrair(o,mantidos))
    dg=bpy.context.evaluated_depsgraph_get()
    partes=[]
    for (g,objs),p in zip(lotes.items(),e['partes']):
        copies=[]
        for o in objs:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            ob=bpy.data.objects.new('_copy',me)
            scene.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(-Vector(ORIGENS[k])) @ o.matrix_world
            copies.append(ob)
        bpy.context.view_layer.update()
        pivot=bl(p['movel']['pivo_local']) if 'movel' in p else Vector(ZERO)
        partes.append(padrao.join_objects(copies,p['mesh'],Matrix.Translation(pivot)))
        triangular(partes[-1])
    bpy.data.batch_remove(ids=[o for o in scene.objects if o not in partes])
    bpy.context.view_layer.update()
    stats={}
    for o in partes:
        tag=o.name[3:]
        print('UV',tag,flush=True)
        stats[o.name]=medir(o)
        padrao.unwrap_group([o])
        *paths,mean=padrao.bake_pbr_group(scene,tag,[o],partes,[o])
        tex=[path.replace(path.with_name(path.name.replace('T_Moinho_','T_',1))) for path in paths]
        mat=padrao.create_simple_pbr_material(tag,*tex,mean)
        mat.name='M_'+tag
        o.data.materials.clear()
        o.data.materials.append(mat)
        stats[o.name]['materiais']=[mat.name]
    padrao.export_fbx_file(destino,partes)
    destino.with_suffix('.json').write_text(json.dumps(stats,indent=2))

def triangular(o):
    # A Unreal 5.9 falhou ao triangular N-gons côncavos da moega (até 64 lados) e
    # criou a malha sem MeshDescription. Entregar só triângulos evita isso.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    soltos=[v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm,geom=soltos,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    print('TRI',o.name,len(o.data.polygons),'soltos removidos',len(soltos),flush=True)

def bl(cm):
    return Vector((cm[0]/100,-cm[1]/100,cm[2]/100))

def medir(o):
    pts=[o.matrix_world@Vector(p) for p in o.bound_box]
    return dict(bbox=[f(v) for f in (min,max) for v in zip(*pts)],tri=len(o.data.loop_triangles),
                pivo=list(o.matrix_world.translation),materiais=sorted(m.name for m in o.data.materials))

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    abrir()
    eq=layout()
    for e in eq:
        if e['id'] in ORIGENS and e['id']!='Moinho' and (not args or e['tipo'] in args):
            print('EXPORT',e['tipo'],flush=True)
            exportar(e)
            abrir()

if __name__=='__main__':
    main()
