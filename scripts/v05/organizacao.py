"""Organização da montagem completa e classificação dos interiores pela coleção da matriz."""
import bpy,re
from medir import owners,NAMES

def interiores(scene):
    matriz=bpy.data.collections.get('CIL1')
    if not matriz:return set()
    interior={o for c in matriz.children_recursive if c.name.split('.')[0] in
        ('Chicanas','Chicanas frontais','Cesta') for o in c.all_objects}
    for o in matriz.all_objects:
        if o.parent and o.parent.name.startswith('CIL_Agitador') and o.matrix_world.translation.z<o.parent.matrix_world.translation.z:
            interior.add(o)
    ids={o.name.split(' ')[0].split('_')[1] for o in interior if o.name.startswith('CIL1_')}
    return {o for o in scene.objects if o.type=='MESH' and re.match(r'CIL[1-6]_\d+',o.name) and o.name.split(' ')[0].split('_')[1] in ids}

def organizar():
    scene=bpy.context.scene
    own=owners(scene)
    current=list(scene.collection.children)
    dest={}
    for c in NAMES:
        name='Agua_Processo' if c=='Água de processo' else 'Caixa_Bombas' if c=='caixa_bombas' else c[0].upper()+c[1:]
        dest[c]=name
    cols={}
    for k in list(dest.values())+['Tubulacoes','Civil','CIL_Interior']:
        old=bpy.data.collections.get(k)
        if old:old.name='origem_'+k
        col=cols[k]=bpy.data.collections.new(k)
        scene.collection.children.link(col)
    for o in list(scene.objects):
        if o.type in ('CAMERA','LIGHT'):continue
        k=o.get('v05_equip',own.get(o,'Cena'))
        ct=re.search(r'CT0[1-4]',o.name)
        if ct and o.type=='EMPTY':k=ct.group()
        n=dest.get(k,'Tubulacoes' if k.startswith(('Linha ','Calha ')) else 'Civil')
        if o.get('v05_interno'):n='CIL_Interior'
        cols[n].objects.link(o)
        if o.name in scene.collection.objects:scene.collection.objects.unlink(o)
    for c in current:scene.collection.children.unlink(c)
    bpy.data.orphans_purge(do_recursive=True)
    cols['CIL_Interior'].hide_render=True
    bpy.context.view_layer.layer_collection.children['CIL_Interior'].exclude=True
    # Planos recortados nas valas e no fosso, sem textura ou relevo de solo.
    for name in ('Laterita compactada','Cascalho','Sulcos'):
        m=bpy.data.materials.get(name)
        if not m:continue
        rgb=tuple(((int(c,16)/255+.055)/1.055)**2.4 for c in ('6B','5A','45'))+(1.,)
        m.diffuse_color=rgb
        m.roughness=.9
        nt=m.node_tree
        nt.nodes.clear()
        bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Base Color'].default_value=rgb
        bs.inputs['Roughness'].default_value=.9
        nt.links.new(bs.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    bpy.context.view_layer.update()


