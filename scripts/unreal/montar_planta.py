"""Execute pelo editor Unreal ou com Python externo para simular.
Referências Epic
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetImportTask
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangePipelineStackOverride
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeGenericAssetsPipeline
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeGenericCommonMeshesProperties
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeCombineStaticMeshesBehavior
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SubobjectDataSubsystem
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RotatingMovementComponent
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/BodyInstance
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMeshEditorSubsystem
"""
import math
import sys
from pathlib import Path

# CONFIG
AQUI = Path(__file__).resolve().parent
LAYOUT = AQUI.parent.parent / "export/unreal/layout.json"
CONTENT_ROOT = "/Game/Planta"
IMPORTAR = True
SUBSTITUIR_ASSETS = False
USAR_TERRENO = False

if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))
from validar_layout import ler, checar

try:
    import unreal as ue
    SIM = False
except ModuleNotFoundError:
    import _stub_unreal as ue
    SIM = True
    if len(sys.argv)>1:
        LAYOUT = Path(sys.argv[1])


def inventario():
    reg = ue.AssetRegistryHelpers.get_asset_registry()
    reg.wait_for_completion()
    out = {}
    for item in reg.get_assets_by_class(ue.TopLevelAssetPath("/Script/Engine", "StaticMesh")):
        n = str(item.asset_name)
        if n.startswith("SM_"):
            out.setdefault(n, []).append(str(item.package_name))
    return out


def importar(path, pasta):
    task = ue.AssetImportTask()
    task.set_editor_properties(dict(filename=str(path), destination_path=pasta,
                                    automated=True, replace_existing=SUBSTITUIR_ASSETS, save=True))
    if path.suffix.lower()==".fbx":
        pipeline = ue.InterchangeGenericAssetsPipeline()
        pipeline.set_editor_property("use_source_name_for_asset", False)
        pipeline.common_meshes_properties.set_editor_property("bake_meshes", True)
        if hasattr(ue, "InterchangeCombineStaticMeshesBehavior"):
            pipeline.mesh_pipeline.set_editor_property("combine_static_meshes_behavior",
                ue.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE)
        else:
            pipeline.mesh_pipeline.set_editor_property("combine_static_meshes", False)
        stack = ue.InterchangePipelineStackOverride()
        stack.add_pipeline(pipeline)
        task.set_editor_property("options", stack)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    task.get_objects()  # aguarda também os resultados assíncronos


def salvar(obj):
    if not ue.EditorAssetLibrary.save_loaded_asset(obj, only_if_is_dirty=False):
        raise RuntimeError("Erro ao salvar "+obj.get_path_name())


def texturas(folder, pasta):
    mapas = {}
    for path in sorted((folder/"Textures").glob("*.*")):
        grupo, _, canal = path.stem.rpartition("_")
        if canal not in ("BC","N","ORM"):
            continue
        dest = pasta+"/Textures"
        asset = dest+"/"+path.stem
        if SUBSTITUIR_ASSETS or not ue.EditorAssetLibrary.does_asset_exist(asset):
            importar(path, dest)
        tex = ue.load_asset(asset)
        if not tex:
            raise RuntimeError("Falha ao importar "+str(path))
        tc = ue.TextureCompressionSettings
        tex.set_editor_property("compression_settings", {"BC":tc.TC_DEFAULT, "N":tc.TC_NORMALMAP,
                                                         "ORM":tc.TC_MASKS}[canal])
        tex.set_editor_property("srgb", canal=="BC")
        salvar(tex)
        mapas.setdefault(grupo[2:], {})[canal] = tex
    return mapas


def material(grupo, pasta, mapas):
    nome = "M_"+grupo
    path = pasta+"/"+nome
    if ue.EditorAssetLibrary.does_asset_exist(path):
        return ue.load_asset(path)
    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(nome, pasta, ue.Material, ue.MaterialFactoryNew())
    lib, mp, st = ue.MaterialEditingLibrary, ue.MaterialProperty, ue.MaterialSamplerType
    canais = {"BC":(st.SAMPLERTYPE_COLOR, [("",mp.MP_BASE_COLOR)]),
              "N":(st.SAMPLERTYPE_NORMAL, [("",mp.MP_NORMAL)]),
              "ORM":(st.SAMPLERTYPE_MASKS, [("R",mp.MP_AMBIENT_OCCLUSION),
                                            ("G",mp.MP_ROUGHNESS),("B",mp.MP_METALLIC)])}
    for i,(canal,tex) in enumerate(mapas.items()):
        node = lib.create_material_expression(mat, ue.MaterialExpressionTextureSample, -500, i*300)
        sampler, outputs = canais[canal]
        node.set_editor_property("texture", tex)
        node.set_editor_property("sampler_type", sampler)
        for out, prop in outputs:
            lib.connect_material_property(node, out, prop)
    lib.recompile_material(mat)
    salvar(mat)
    return mat


def perfil(p):
    return "NoCollision" if p["colisao"]=="nenhuma" else "BlockAll"


def preparar(mesh, p, pasta, mapas):
    mesh.modify()
    c = p["colisao"]
    ed = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    if c=="simples" and ed.get_simple_collision_count(mesh)==0:
        if ed.add_simple_collisions(mesh, ue.ScriptingCollisionShapeType.BOX)<0:
            raise RuntimeError("Falha na caixa de "+p["mesh"])
    body = mesh.get_editor_property("body_setup")
    body.modify()
    flag = ue.CollisionTraceFlag
    body.set_editor_property("collision_trace_flag", flag.CTF_USE_COMPLEX_AS_SIMPLE
                             if c=="complexa" else flag.CTF_USE_SIMPLE_AND_COMPLEX)
    inst = body.get_editor_property("default_instance")
    inst.set_editor_property("collision_profile_name", perfil(p))
    body.set_editor_property("default_instance", inst)
    if IMPORTAR:
        if not mesh.get_editor_property("static_materials"):
            grupo = p["mesh"].removeprefix("SM_")
            slot = ue.StaticMaterial()
            slot.set_editor_property("material_interface", material(grupo, pasta, mapas.get(grupo, {})))
            mesh.set_editor_property("static_materials", [slot])
        for i,slot in enumerate(mesh.get_editor_property("static_materials")):
            atual = slot.get_editor_property("material_interface")
            if atual and not atual.get_path_name().startswith("/Engine/"):
                continue
            grupo = str(slot.get_editor_property("material_slot_name")).removeprefix("M_")
            if grupo not in mapas:
                grupo = p["mesh"].removeprefix("SM_")
            mesh.set_material(i, material(grupo, pasta, mapas.get(grupo, {})))
    salvar(mesh)


def limpar(ed):
    for ator in ed.get_all_level_actors():
        nomes = [c.get_editor_property("static_mesh").get_name() for c in ator.get_components_by_class(ue.StaticMeshComponent)
                 if c.get_editor_property("static_mesh")]
        if ator.actor_has_tag("PlantaAuto") or (nomes and all(n.startswith("SM_Moinho_") for n in nomes)):
            nome = ator.get_actor_label()
            if not ed.destroy_actor(ator):
                raise RuntimeError("Não consegui apagar "+nome)
            ue.log("Apagado "+nome)


def adicionar(parent, cls):
    sub = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
    params = ue.AddNewSubobjectParams(parent_handle=parent, new_class=cls,
                                      conform_transform_to_parent=True)
    handle, erro = sub.add_new_subobject(params=params)
    lib = ue.SubobjectDataBlueprintFunctionLibrary
    if not lib.is_handle_valid(handle):
        raise RuntimeError(str(erro))
    return handle, lib.get_object(lib.get_data(handle))


def girar(rot, xyz):
    return (rot.get_forward_vector()*xyz[0] + rot.get_right_vector()*xyz[1]
            + rot.get_up_vector()*xyz[2])


def criar(ed, e, p, mesh, pasta, rpm):
    loc, rot = ue.Vector(*e["location"]), ue.Rotator(*e["rotation"])
    m = p.get("movel")
    actor = ed.spawn_actor_from_class(ue.Actor if m else ue.StaticMeshActor, loc, rot)
    actor.set_editor_property("tags", ["PlantaAuto"])
    actor.set_actor_label(e["id"]+"_"+p["mesh"])
    actor.set_folder_path(pasta)
    if m:
        # Um ator por eixo. RotatingMovement atualiza a raiz automaticamente em Play.
        sub = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
        parent = sub.k2_gather_subobject_data_for_instance(actor)[0]
        if not actor.get_editor_property("root_component"):
            adicionar(parent, ue.SceneComponent)
        root = actor.get_editor_property("root_component")
        root.set_mobility(ue.ComponentMobility.MOVABLE)
        x,y,z = m["eixo_local"]
        # Eixos principais usam diretamente Roll/Pitch/Yaw da Unreal.
        if sum(abs(v)>1e-6 for v in (x,y,z)) == 1:
            eixo = ue.Rotator()
            taxa = ue.Rotator(x*rpm*6,y*rpm*6,z*rpm*6)
        else:
            eixo = ue.Rotator(0, math.degrees(math.atan2(z,math.hypot(x,y))), math.degrees(math.atan2(y,x)))
            taxa = ue.Rotator(rpm*6,0,0)
        pivot = m["pivo_local"]
        actor.set_actor_location_and_rotation(loc+girar(rot,pivot), eixo.combine(rot), False, True)
        parent = sub.k2_gather_subobject_data_for_instance(actor)[0]
        _, comp = adicionar(parent, ue.StaticMeshComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        rule = ue.AttachmentRule.KEEP_RELATIVE
        comp.attach_to_component(root, "None", rule, rule, rule, False)
        centro = mesh.get_bounds().origin
        origem = m["origem_na_malha"]
        if origem=="auto":
            xyz = centro.x, centro.y, centro.z
            origem = "zero" if math.dist(xyz,pivot)<=math.hypot(*xyz) else "pivo"
        inv = eixo.inversed()
        offset = girar(inv, [-v for v in pivot]) if origem=="zero" else ue.Vector()
        comp.set_relative_location_and_rotation(offset, inv, False, True)
        _, movimento = adicionar(parent, ue.RotatingMovementComponent)
        movimento.set_editor_property("rotation_in_local_space", True)
        movimento.set_editor_property("rotation_rate", taxa)
        movimento.set_updated_component(root)
    else:
        comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name(perfil(p))


def main():
    layout, base = ler(LAYOUT)
    rpm = checar(layout)
    itens = [e for e in layout["equipamentos"] if USAR_TERRENO or e["tipo"].lower()!="terreno"]
    if not itens:
        raise ValueError("Nenhum equipamento ativo")
    assets = ue.inventario() if SIM else inventario()
    arquivos, partes = {}, {}
    for e in itens:
        pasta = CONTENT_ROOT+"/"+e["tipo"].title()
        for p in e["partes"]:
            partes[p["mesh"]] = (p,pasta)
        if IMPORTAR and (SUBSTITUIR_ASSETS or any(p["mesh"] not in assets for p in e["partes"])):
            for f in e["fbx"]:
                path = base/f
                if not path.is_file():
                    if not SIM:
                        raise FileNotFoundError(path)
                    ue.log("AVISO: falta "+str(path))
                elif not SUBSTITUIR_ASSETS and len(e["fbx"])>1:
                    raw = path.read_bytes()
                    if not any(p["mesh"] not in assets and p["mesh"].encode()+b"\0\1Model" in raw
                               for p in e["partes"]):
                        continue
                arquivos[path] = pasta
    mapas = {}
    for path,pasta in arquivos.items():
        ue.log(f"Importar {path} em {pasta}")
        if not SIM:
            if pasta not in mapas:
                mapas[pasta] = texturas(path.parent,pasta)
            importar(path,pasta)
    meshes = {}
    if not SIM:
        assets = inventario()
        for n,(p,pasta) in partes.items():
            paths = assets.get(n, [])
            if pasta+"/"+n in paths:
                paths = [pasta+"/"+n]
            if len(paths)!=1:
                raise RuntimeError(f"Malha ausente ou ambígua: {n} {paths}")
            ue.log("Usar "+paths[0])
            meshes[n] = ue.load_asset(paths[0])
            if not meshes[n]:
                raise RuntimeError("Erro ao carregar "+n)
        for n,(p,pasta) in partes.items():
            preparar(meshes[n],p,pasta,mapas.get(pasta,{}))
        ed = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    with ue.ScopedEditorTransaction("Montar planta"):
        if SIM:
            ue.limpar()
        else:
            limpar(ed)
        total = 0
        for e in itens:
            pasta = "Planta/"+e["pasta_outliner"]+"/"+e["id"]
            for p in e["partes"]:
                n = p["mesh"]
                taxa = rpm.get(e["id"]+"/"+n,0)
                if not SIM:
                    criar(ed,e,p,meshes[n],pasta,taxa)
                ue.log(f"{'Criaria' if SIM else 'Criado'} {pasta}/{n} {e['location']} "
                       f"{e['rotation']} {p['colisao']} {taxa:g} rpm ({taxa*6:g} graus/s)")
                total += 1
    ue.log(f"Planta concluída: {len(itens)} equipamentos, {total} atores")


if __name__ == "__main__":
    main()
