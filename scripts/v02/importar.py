import bpy
def carregar(path):
    before=set(bpy.context.scene.objects)
    if path.endswith('obj'):
        bpy.ops.wm.obj_import(filepath=path,forward_axis='NEGATIVE_Y',up_axis='Z',use_split_groups=True)
    else:
        bpy.ops.import_scene.fbx(filepath=path,use_image_search=False)
    for o in bpy.context.scene.objects:
        if o not in before:print(o.name,tuple(round(a,3) for a in o.dimensions),len(o.data.polygons) if o.type=='MESH' else o.type)
carregar('D:/Projetos/planta-mineracao/modelos/skillscommons/Generic_Conveyor_Belt_Start_Segment.obj')
carregar('D:/Projetos/planta-mineracao/modelos/rocha/boulder_01.fbx')
