"""Verificação independente com Blender em segundo plano. Não grava arquivos .blend de origem."""
import json
import sys
from pathlib import Path
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector, Matrix

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exportar_equipamento as ex

OUT=ex.OUT
RENDER=ex.ROOT/'renders/export'
RENDER.mkdir(parents=True,exist_ok=True)

def referencia_moinho():
    """Repete apenas a preparação geométrica anterior ao bake do moinho."""
    bpy.ops.wm.open_mainfile(filepath=str(ex.padrao.SRC_BLEND),load_ui=False)
    scene=bpy.context.scene
    bpy.data.batch_remove(ids=[o for o in scene.objects if o.type not in ('MESH','EMPTY')
        or any(c.name in ('Referências','Escala humana') for c in o.users_collection)])
    col=bpy.data.collections.new('Moinho')
    scene.collection.children.link(col)
    for c in list(scene.collection.children):
        if c!=col:
            col.children.link(c)
    for o in list(scene.collection.objects):
        col.objects.link(o)
    for group,items in [('Pinhao',['Pinhão | Z24','Eixo do pinhão']),('EixoMotor',['Eixo motor'])]:
        pivot=bpy.data.objects.new(group,None)
        scene.collection.objects.link(pivot)
        pivot.location=scene.objects[items[0]].matrix_world.translation
        bpy.context.view_layer.update()
        for n in items:
            o=scene.objects[n]
            o.parent=pivot
            o.matrix_parent_inverse=pivot.matrix_world.inverted()
    bpy.context.view_layer.update()
    ex.padrao.otimizar_equipamento(col)
    refs=defaultdict(list)
    for o in scene.objects:
        if o.type!='MESH':
            continue
        if o.parent:
            refs[o.parent.name.replace('Conjunto_Girante','ConjuntoGirante')].append(o)
        else:
            buckets=defaultdict(list)
            for f in o.data.polygons:
                buckets[ex.padrao.STATIC_GROUP_BY_MAT[o.data.materials[f.material_index].name]].append(f.index)
            if len(buckets)==1:
                refs[next(iter(buckets))].append(o)
            else:
                for g,indices in buckets.items():
                    refs[g].append(ex.padrao.extract_submesh_by_polygons(o,indices,'ref',Matrix.Identity(4),col))
    res={}
    for k,objs in refs.items():
        orig=objs[0].parent.matrix_world.translation if objs[0].parent else Vector()
        mesh=ex.padrao.join_objects(objs,'ref_'+k,Matrix.Translation(orig))
        bpy.context.view_layer.update()
        s=ex.medir(mesh)
        mats=['GiranteTambor','GiranteCoroa','GiranteMetais'] if k=='ConjuntoGirante' else ['AcoUsinado' if k=='EixoMotor' else k]
        s['materiais']=sorted('M_Moinho_'+n for n in mats)
        res['SM_Moinho_'+k]=s
    return res

def render(nome):
    s=bpy.context.scene
    cam=bpy.data.cameras.new('Comparação')
    o=bpy.data.objects.new(cam.name,cam)
    s.collection.objects.link(o)
    s.camera=o
    target=Vector((129,3,2))
    o.location=(-78,-276,225)
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO'
    cam.ortho_scale=284
    cam.clip_end=1500
    s.render.engine='BLENDER_WORKBENCH'
    s.render.resolution_x=2800
    s.render.resolution_y=1400
    s.render.resolution_percentage=100
    s.render.use_border=False
    s.render.use_compositing=False
    s.render.use_sequencer=False
    s.render.film_transparent=False
    s.display.render_aa='8'
    sh=s.display.shading
    sh.light='STUDIO'
    sh.color_type='SINGLE'
    sh.single_color=(.6,.67,.73)
    sh.show_cavity=True
    sh.cavity_type='BOTH'
    sh.show_shadows=False
    sh.studio_light='paint.sl'
    s.world=bpy.data.worlds.new('Fundo')
    s.world.color=(.08,.1,.13)
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=.6
    s.view_settings.gamma=1
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.filepath=str(RENDER/(nome+'.png'))
    bpy.ops.render.render(write_still=True)

def comparar():
    imagens=[bpy.data.images.load(str(RENDER/(n+'.png'))) for n in ('planta_fonte','planta_fbx')]
    w,h=imagens[0].size
    a=np.ones((h,w*2+12,4),dtype='f')
    for i,img in enumerate(imagens):
        pixels=np.empty(w*h*4,dtype='f')
        img.pixels.foreach_get(pixels)
        x=i*(w+12)
        a[:,x:x+w,:]=pixels.reshape(h,w,4)
    img=bpy.data.images.new('Comparação',width=a.shape[1],height=h,alpha=False)
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw=str(RENDER/'planta_comparacao.png')
    img.file_format='PNG'
    img.save()

def prova():
    layout=json.loads((OUT/'layout.json').read_text())['equipamentos']
    moinho=referencia_moinho()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    resultados={}
    originais={}
    for e in layout:
        print('Verificando',e['id'],flush=True)
        if e['tipo'] in originais:
            for o in originais[e['tipo']]:
                copia=o.copy()
                bpy.context.scene.collection.objects.link(copia)
                copia.location+=bl_delta(e,layout)
            continue
        fonte=moinho if e['tipo']=='moinho' else json.loads((OUT/e['fbx'][0]).with_suffix('.json').read_text())
        antes=set(bpy.context.scene.objects)
        for f in e['fbx']:
            bpy.ops.import_scene.fbx(filepath=str(OUT/f),use_anim=False,use_image_search=False)
        novos=[o for o in bpy.context.scene.objects if o not in antes and o.type=='MESH']
        assert set(fonte)=={o.name for o in novos}=={p['mesh'] for p in e['partes']}
        originais[e['tipo']]=novos
        for o in novos:
            a=fonte[o.name]
            b=ex.medir(o)
            p=next(p for p in e['partes'] if p['mesh']==o.name)
            def erro(k):
                return max(abs(x-y) for x,y in zip(a[k],b[k]))*1000
            r=dict(fonte=a,fbx=b,bbox_mm=erro('bbox'),pivo_mm=erro('pivo'),
                layout_mm=(ex.bl(p.get('movel',{}).get('pivo_local',ex.ZERO))-o.matrix_world.translation).length*1000)
            resultados[o.name]=r
            if a['tri']!=b['tri'] or a['materiais']!=b['materiais'] or max(r['bbox_mm'],r['pivo_mm'],r['layout_mm'])>.1:
                print('DIVERGÊNCIA',o.name,r,flush=True)
            assert not any(e['rotation'])
            world=o.matrix_world.copy()
            o.parent=None
            o.matrix_world=Matrix.Translation(ex.bl(e['location']))@world
        bpy.context.view_layer.update()
    (OUT/'verificacao.json').write_text(json.dumps(resultados,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(RENDER/'planta_fbx.blend'),compress=True)
    render('planta_fbx')
    comparar()

def bl_delta(e,layout):
    primeiro=next(i for i in layout if i['tipo']==e['tipo'])
    return ex.bl(e['location'])-ex.bl(primeiro['location'])

if __name__=='__main__':
    if '--fonte' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(ex.ROOT/ex.SRC),load_ui=False)
        for o in bpy.context.scene.objects:
            if o.name.startswith('Escala humana'):
                o.hide_render=True
        render('planta_fonte')
    else:
        prova()

