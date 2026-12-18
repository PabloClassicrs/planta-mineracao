"""Exportação Unreal Engine 5 do Moinho de Bolas (v05 — Item 3).

Abre equipamentos/moinho.blend apenas em memória (sem alterar a fonte),
aplica otimizar_equipamento() de scripts/v05/otimizar.py, reagrupa malhas
estáticas por família de material preservando peças móveis com pivôs exatos
(Conjunto_Girante, SM_Moinho_Pinhao, SM_Moinho_EixoMotor), executa UV unwrap
2K com margem de 4 px, faz bake PBR 2K (BC sRGB, Normal OpenGL +Y, ORM linear
R=AO G=Roughness B=Metallic) e exporta SM_Moinho.fbx e SM_Moinho_Base.fbx.
"""
import sys
import time
import hashlib
import json
from math import radians
from pathlib import Path
from collections import defaultdict

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
SRC_BLEND = ROOT / "equipamentos" / "moinho.blend"
OUT_DIR = ROOT / "export" / "unreal" / "moinho"
TEX_DIR = OUT_DIR / "Textures"

sys.path.insert(0, str(ROOT / "scripts" / "v05"))
from otimizar import otimizar_equipamento  # noqa: E402

TEX_SIZE = 2048
MARGIN_PX = 4.0

STATIC_GROUP_BY_MAT = {
    "Concreto aparente": "Base",
    "Segurança": "Seguranca",
    "Estrutura | grafite": "EstruturaPintada",
    "Mancais | grafite": "EstruturaPintada",
    "Chapa | cinza basalto": "EstruturaPintada",
    "Fundido | azul ardósia": "FundidosEsmalte",
    "Esmalte | azul petróleo": "FundidosEsmalte",
    "Redutor | aço azulado": "FundidosEsmalte",
    "Motor | verde mineral": "MotoresDetalhes",
    "Elastômero": "MotoresDetalhes",
    "Marfim": "MotoresDetalhes",
    "Polpa | água turva": "MotoresDetalhes",
    "Visor âmbar": "MotoresDetalhes",
    "Galvanizado": "Galvanizado",
    "Aço carbono": "AcoCarbono",
    "Aço torneado": "AcoUsinado",
    "Graxa grafitada": "AcoCarbono",
    "Flanco brunido": "AcoUsinado",
}

GIRANTE_GROUP_BY_MAT = {
    "Esmalte | azul petróleo": "GiranteTambor",
    "Fundido | azul ardósia": "GiranteTambor",
    "Graxa grafitada": "GiranteCoroa",
    "Flanco brunido": "GiranteCoroa",
    "Galvanizado": "GiranteCoroa",
    "Aço carbono": "GiranteMetais",
    "Aço torneado": "GiranteMetais",
    "Elastômero": "GiranteMetais",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_cycles_gpu(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            for d in prefs.devices:
                d.use = (d.type == backend)
            if any(d.use for d in prefs.devices):
                scene.cycles.device = "GPU"
                print(f"[Cycles] Usando GPU ({backend})", flush=True)
                return backend
        except Exception as exc:
            print(f"[Cycles] Falha {backend}: {exc}", flush=True)
    scene.cycles.device = "CPU"
    print("[Cycles] Usando CPU", flush=True)
    return "CPU"


def extract_submesh_by_polygons(src_obj, poly_indices, new_name, world_frame: Matrix, collection, parent=None):
    """Extrai um subconjunto de polígonos preservando sharp_edge, use_smooth e materiais."""
    src_me = src_obj.data
    bm_src = bmesh.new()
    bm_src.from_mesh(src_me)
    bm_src.faces.ensure_lookup_table()

    keep = set(poly_indices)
    del_faces = [f for i, f in enumerate(bm_src.faces) if i not in keep]
    if del_faces:
        bmesh.ops.delete(bm_src, geom=del_faces, context="FACES")

    # Transformar de espaço local de src_obj para world_frame
    to_frame = world_frame.inverted() @ src_obj.matrix_world
    bmesh.ops.transform(bm_src, matrix=to_frame, verts=bm_src.verts)

    # Compactar slots de materiais usados
    used_old_indices = sorted({f.material_index for f in bm_src.faces})
    remap = {}
    new_mats = []
    for old_idx in used_old_indices:
        mat = src_me.materials[old_idx] if old_idx < len(src_me.materials) else None
        if mat not in new_mats:
            new_mats.append(mat)
        remap[old_idx] = new_mats.index(mat)
    for f in bm_src.faces:
        f.material_index = remap[f.material_index]

    new_me = bpy.data.meshes.new(new_name)
    for m in new_mats:
        new_me.materials.append(m)
    bm_src.to_mesh(new_me)
    bm_src.free()
    new_me.update()

    new_obj = bpy.data.objects.new(new_name, new_me)
    collection.objects.link(new_obj)
    if parent is not None:
        new_obj.parent = parent
        new_obj.matrix_parent_inverse = Matrix.Identity(4)
        new_obj.location = (0.0, 0.0, 0.0)
    else:
        new_obj.matrix_world = world_frame
    return new_obj


def join_objects(objs, target_name, world_frame: Matrix, parent=None):
    """Junta uma lista de objetos MESH num único objeto com pivô em world_frame."""
    assert objs, f"Lista vazia para {target_name}"
    if len(objs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
    merged = objs[0]
    merged.name = target_name
    merged.data.name = target_name

    # Ajustar origem exatamente para world_frame
    delta = world_frame.inverted() @ merged.matrix_world
    if any(abs(delta[r][c] - (1.0 if r == c else 0.0)) > 1e-7 for r in range(4) for c in range(4)):
        merged.data.transform(delta)
        merged.data.update()
    if parent is not None:
        merged.parent = parent
        merged.matrix_parent_inverse = Matrix.Identity(4)
        merged.matrix_basis = Matrix.Identity(4)
    else:
        merged.parent = None
        merged.matrix_world = world_frame
    return merged


def unwrap_group(objs):
    """Marca costuras entre materiais distintos e aplica Smart UV Project 2K (~4 px margem)."""
    for o in objs:
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name="UVMap")

        bm = bmesh.new()
        bm.from_mesh(me)
        for e in bm.edges:
            if len({f.material_index for f in e.link_faces}) > 1:
                e.seam = True
        bm.to_mesh(me)
        bm.free()
        me.update()

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=radians(66.0),
        margin_method="FRACTION",
        island_margin=MARGIN_PX / float(TEX_SIZE),
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False,
    )
    bpy.ops.object.mode_set(mode="OBJECT")


def save_clean_rgb_png(img_rgba, out_path: Path, colorspace: str, default_bg=None):
    """Preenche pixels de fundo não bakeados com a média válida e salva PNG RGB 8-bit."""
    px = np.empty(TEX_SIZE * TEX_SIZE * 4, dtype=np.float32)
    img_rgba.pixels.foreach_get(px)
    px = px.reshape(-1, 4)

    valid = px[:, 3] >= 0.5
    if valid.any():
        mean_rgb = px[valid, :3].mean(axis=0)
    else:
        mean_rgb = np.array(default_bg or (0.5, 0.5, 0.5), dtype=np.float32)

    fill_rgb = np.array(default_bg, dtype=np.float32) if default_bg is not None else mean_rgb
    if (~valid).any():
        px[~valid, :3] = fill_rgb
    px[:, 3] = 1.0

    img_out = bpy.data.images.new(
        out_path.stem + "_save",
        width=TEX_SIZE,
        height=TEX_SIZE,
        alpha=False,
        float_buffer=(colorspace == "Non-Color"),
    )
    img_out.colorspace_settings.name = colorspace
    img_out.pixels.foreach_set(px.ravel())
    img_out.filepath_raw = str(out_path)
    img_out.file_format = "PNG"
    img_out.save()
    bpy.data.images.remove(img_out)
    return tuple(float(x) for x in mean_rgb)


def bake_pbr_group(scene, part_name: str, objs, all_scene_meshes, occluder_subset=None):
    """Realiza bake 2K de BC (sRGB), N (OpenGL +Y linear) e ORM (R=AO, G=Rough, B=Metal linear)."""
    t_start = time.perf_counter()
    bc_path = TEX_DIR / f"T_Moinho_{part_name}_BC.png"
    n_path = TEX_DIR / f"T_Moinho_{part_name}_N.png"
    orm_path = TEX_DIR / f"T_Moinho_{part_name}_ORM.png"

    mats = []
    for o in objs:
        for ms in o.material_slots:
            if ms.material and ms.material not in mats:
                mats.append(ms.material)

    # Controle de oclusores para AO (evita sombras estáticas em peças girantes)
    hidden_restore = {}
    if occluder_subset is not None:
        allowed = set(occluder_subset)
        for m_obj in all_scene_meshes:
            hidden_restore[m_obj] = m_obj.hide_render
            m_obj.hide_render = (m_obj not in allowed)
    else:
        for m_obj in all_scene_meshes:
            hidden_restore[m_obj] = m_obj.hide_render
            m_obj.hide_render = False

    scene.cycles.use_denoising = False
    scene.render.bake.margin = 8
    scene.render.bake.margin_type = "ADJACENT_FACES"
    scene.render.bake.use_clear = True
    scene.render.bake.use_selected_to_active = False

    mean_orm = (1.0, 0.5, 0.0)

    try:
        for mode, out_path, cs, samples in [
            ("BC", bc_path, "sRGB", 1),
            ("N", n_path, "Non-Color", 1),
            ("ORM", orm_path, "Non-Color", 2),
        ]:
            img = bpy.data.images.new(
                f"_bake_{part_name}_{mode}",
                width=TEX_SIZE,
                height=TEX_SIZE,
                alpha=True,
                float_buffer=(cs == "Non-Color"),
            )
            img.colorspace_settings.name = cs

            saved_links = []
            temp_nodes = []

            for m in mats:
                nt = m.node_tree
                out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
                bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
                orig_surf = out_node.inputs["Surface"].links[0].from_socket if out_node.inputs["Surface"].is_linked else None

                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = img
                nt.nodes.active = tex
                created = [tex]

                if mode == "BC":
                    emit = nt.nodes.new("ShaderNodeEmission")
                    created.append(emit)
                    bc_in = bsdf.inputs["Base Color"]
                    if bc_in.is_linked:
                        nt.links.new(bc_in.links[0].from_socket, emit.inputs["Color"])
                    else:
                        emit.inputs["Color"].default_value = bc_in.default_value
                    nt.links.new(emit.outputs["Emission"], out_node.inputs["Surface"])
                elif mode == "ORM":
                    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
                    ao.samples = 4
                    ao.inputs["Distance"].default_value = 0.8
                    comb = nt.nodes.new("ShaderNodeCombineColor")
                    emit = nt.nodes.new("ShaderNodeEmission")
                    created.extend([ao, comb, emit])
                    nt.links.new(ao.outputs["AO"], comb.inputs["Red"])

                    r_in = bsdf.inputs["Roughness"]
                    if r_in.is_linked:
                        nt.links.new(r_in.links[0].from_socket, comb.inputs["Green"])
                    else:
                        comb.inputs["Green"].default_value = r_in.default_value

                    m_in = bsdf.inputs["Metallic"]
                    if m_in.is_linked:
                        nt.links.new(m_in.links[0].from_socket, comb.inputs["Blue"])
                    else:
                        comb.inputs["Blue"].default_value = m_in.default_value

                    nt.links.new(comb.outputs["Color"], emit.inputs["Color"])
                    nt.links.new(emit.outputs["Emission"], out_node.inputs["Surface"])

                saved_links.append((nt, out_node, orig_surf))
                temp_nodes.append((nt, created))

            scene.cycles.samples = samples
            bpy.ops.object.select_all(action="DESELECT")
            for o in objs:
                o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]

            if mode in ("BC", "ORM"):
                bpy.ops.object.bake(type="EMIT")
            elif mode == "N":
                scene.render.bake.normal_space = "TANGENT"
                scene.render.bake.normal_r = "POS_X"
                scene.render.bake.normal_g = "POS_Y"  # OpenGL (+Y)
                scene.render.bake.normal_b = "POS_Z"
                bpy.ops.object.bake(type="NORMAL")

            for nt, out_node, orig_surf in saved_links:
                if orig_surf is not None:
                    nt.links.new(orig_surf, out_node.inputs["Surface"])
            for nt, created in temp_nodes:
                for n in created:
                    nt.nodes.remove(n)

            if mode == "N":
                save_clean_rgb_png(img, out_path, cs, default_bg=(0.5, 0.5, 1.0))
            elif mode == "ORM":
                px = np.empty(TEX_SIZE * TEX_SIZE * 4, dtype=np.float32)
                img.pixels.foreach_get(px)
                px = px.reshape(-1, 4)
                valid = px[:, 3] >= 0.5
                mg = float(px[valid, 1].mean()) if valid.any() else 0.5
                mb = float(px[valid, 2].mean()) if valid.any() else 0.0
                mean_orm = save_clean_rgb_png(img, out_path, cs, default_bg=(1.0, mg, mb))
            else:
                save_clean_rgb_png(img, out_path, cs, default_bg=None)

            bpy.data.images.remove(img)
    finally:
        for m_obj, old_hide in hidden_restore.items():
            m_obj.hide_render = old_hide

    print(f"[Bake 2K] {part_name:18s} concluído em {time.perf_counter()-t_start:.2f}s | ORM médio={tuple(round(x,3) for x in mean_orm)}", flush=True)
    return bc_path, n_path, orm_path, mean_orm


def create_simple_pbr_material(part_name: str, bc_path: Path, n_path: Path, orm_path: Path, mean_orm):
    """Cria material PBR limpo contendo apenas texturas BC, N e ORM."""
    mat = bpy.data.materials.new(f"M_Moinho_{part_name}")
    nt = mat.node_tree
    nt.nodes.clear()

    out_node = nt.nodes.new("ShaderNodeOutputMaterial")
    out_node.location = (400, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    bsdf.inputs["Roughness"].default_value = float(np.clip(mean_orm[1], 0.04, 1.0))
    bsdf.inputs["Metallic"].default_value = float(np.clip(mean_orm[2], 0.0, 1.0))
    nt.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])

    # Base Color (sRGB)
    img_bc = bpy.data.images.load(str(bc_path), check_existing=True)
    img_bc.colorspace_settings.name = "sRGB"
    tex_bc = nt.nodes.new("ShaderNodeTexImage")
    tex_bc.name = "BaseColorMap"
    tex_bc.label = "BaseColorMap"
    tex_bc.image = img_bc
    tex_bc.location = (-350, 260)
    nt.links.new(tex_bc.outputs["Color"], bsdf.inputs["Base Color"])

    # ORM (Linear / Non-Color: R=AO, G=Roughness, B=Metallic)
    img_orm = bpy.data.images.load(str(orm_path), check_existing=True)
    img_orm.colorspace_settings.name = "Non-Color"
    tex_orm = nt.nodes.new("ShaderNodeTexImage")
    tex_orm.name = "ORM_Map"
    tex_orm.label = "ORM_Map"
    tex_orm.image = img_orm
    tex_orm.location = (-550, -20)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sep.location = (-250, -20)
    nt.links.new(tex_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    # Normal Map (OpenGL +Y, Non-Color)
    img_n = bpy.data.images.load(str(n_path), check_existing=True)
    img_n.colorspace_settings.name = "Non-Color"
    tex_n = nt.nodes.new("ShaderNodeTexImage")
    tex_n.name = "NormalMap"
    tex_n.label = "NormalMap"
    tex_n.image = img_n
    tex_n.location = (-550, -300)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.space = "TANGENT"
    nmap.location = (-250, -300)
    nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def verify_transforms(objs):
    """Garante escala (1, 1, 1) e determinante positivo em todos os objetos exportados."""
    for o in objs:
        loc, rot, sc = o.matrix_world.decompose()
        det = o.matrix_world.determinant()
        if any(abs(s - 1.0) > 1e-5 for s in sc):
            raise AssertionError(f"Escala fora de (1,1,1) em {o.name}: {tuple(sc)}")
        if any(s < 0 for s in o.scale) or det <= 0:
            raise AssertionError(f"Escala negativa / det<=0 em {o.name}: scale={tuple(o.scale)} det={det}")


def export_fbx_file(filepath: Path, objs):
    verify_transforms(objs)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

    # Configuração estrita conforme docs/UNREAL.md Seção 2:
    # Scale 1.0, FBX Units Scale, Apply Unit ON, Apply Transform OFF,
    # Mesh + Empty apenas, -Y Forward / Z Up (mapeia +X do Blender para +X Forward da Unreal).
    bpy.ops.export_scene.fbx(
        filepath=str(filepath),
        use_selection=True,
        object_types={"EMPTY", "MESH"},
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS",
        use_space_transform=True,
        bake_space_transform=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
        use_mesh_modifiers=True,
        use_tspace=True,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="RELATIVE",
        embed_textures=False,
    )


def main():
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TEX_DIR.mkdir(parents=True, exist_ok=True)

    src_hash_before = sha256_file(SRC_BLEND)
    print(f"[Início] Abrindo cópia em memória de {SRC_BLEND}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(SRC_BLEND), load_ui=False)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # 0. Remover câmeras de preview (CAM_*), luzes, câmeras, piso ou figura humana
    to_remove = []
    for o in list(scene.objects):
        cols = [c.name for c in o.users_collection]
        if o.type not in ("MESH", "EMPTY"):
            to_remove.append(o)
        elif "Referências" in cols or o.name.startswith("CAM_") or "Escala humana" in cols:
            to_remove.append(o)
    if to_remove:
        print(f"[Limpeza] Removendo {len(to_remove)} objetos auxiliares: {[o.name for o in to_remove]}", flush=True)
        bpy.data.batch_remove(ids=to_remove)
    col_ref = bpy.data.collections.get("Referências")
    if col_ref:
        bpy.data.collections.remove(col_ref)

    # 1. Proteger peças girantes adicionais (Pinhão + Eixo do pinhão, e Eixo motor) antes de otimizar_equipamento()
    pin_gear = scene.objects["Pinhão | Z24"]
    pin_shaft = scene.objects["Eixo do pinhão"]
    motor_shaft = scene.objects["Eixo motor"]

    pin_pivot_pos = pin_gear.matrix_world.translation.copy()      # (1.82, -1.874505, 1.29)
    motor_pivot_pos = motor_shaft.matrix_world.translation.copy()  # (-1.385, -2.464505, 1.29)

    tmp_piv_pin = bpy.data.objects.new("_Tmp_Pivo_Pinhao", None)
    tmp_piv_pin.location = pin_pivot_pos
    scene.collection.objects.link(tmp_piv_pin)

    tmp_piv_mot = bpy.data.objects.new("_Tmp_Pivo_EixoMotor", None)
    tmp_piv_mot.location = motor_pivot_pos
    scene.collection.objects.link(tmp_piv_mot)

    bpy.context.view_layer.update()
    for o in (pin_gear, pin_shaft):
        o.parent = tmp_piv_pin
        o.matrix_parent_inverse = tmp_piv_pin.matrix_world.inverted()
    motor_shaft.parent = tmp_piv_mot
    motor_shaft.matrix_parent_inverse = tmp_piv_mot.matrix_world.inverted()
    bpy.context.view_layer.update()

    # Envolver coleções em "Moinho" para acionar otimizar_equipamento() com proteção de chanfros do moinho
    col_moinho = bpy.data.collections.new("Moinho")
    scene.collection.children.link(col_moinho)
    for c in list(scene.collection.children):
        if c != col_moinho:
            col_moinho.children.link(c)
    for o in list(scene.collection.objects):
        col_moinho.objects.link(o)

    opt_stats = otimizar_equipamento(col_moinho)
    bpy.data.orphans_purge(do_recursive=True)
    print(f"[Otimizar] Estatísticas: {opt_stats}", flush=True)

    # 2. Recuperar Conjunto_Girante, SM_Moinho_Pinhao e SM_Moinho_EixoMotor com pivôs exatos
    pivo_girante = scene.objects["Conjunto_Girante"]
    gir_children = [o for o in scene.objects if o.type == "MESH" and o.parent == pivo_girante]
    assert len(gir_children) == 1, f"Esperado 1 lote em Conjunto_Girante, encontrado {len(gir_children)}"
    gir_raw = gir_children[0]

    pin_children = [o for o in scene.objects if o.type == "MESH" and o.parent == tmp_piv_pin]
    sm_pinhao = join_objects(pin_children, "SM_Moinho_Pinhao", Matrix.Translation(pin_pivot_pos), parent=None)
    bpy.data.objects.remove(tmp_piv_pin, do_unlink=True)

    mot_children = [o for o in scene.objects if o.type == "MESH" and o.parent == tmp_piv_mot]
    sm_eixo_motor = join_objects(mot_children, "SM_Moinho_EixoMotor", Matrix.Translation(motor_pivot_pos), parent=None)
    bpy.data.objects.remove(tmp_piv_mot, do_unlink=True)

    # Coleção limpa de exportação
    col_export = bpy.data.collections.new("Export_Moinho")
    scene.collection.children.link(col_export)

    # 2a. Separar Conjunto_Girante temporariamente em 3 subgrupos de material para bake 2K dedicado
    gir_buckets = defaultdict(list)
    for idx, poly in enumerate(gir_raw.data.polygons):
        m = gir_raw.data.materials[poly.material_index]
        gname = GIRANTE_GROUP_BY_MAT[m.name]
        gir_buckets[gname].append(idx)

    gir_parts = {}
    gir_world = pivo_girante.matrix_world.copy()
    for gname in ("GiranteTambor", "GiranteCoroa", "GiranteMetais"):
        gir_parts[gname] = extract_submesh_by_polygons(
            gir_raw,
            gir_buckets[gname],
            f"_Tmp_{gname}",
            gir_world,
            col_export,
            parent=pivo_girante,
        )
    bpy.data.objects.remove(gir_raw, do_unlink=True)

    # 2b. Agrupar malhas estáticas por família de material (origem em (0,0,0), escala (1,1,1))
    static_sources = [
        o for o in list(scene.objects)
        if o.type == "MESH" and o.parent is None and o not in (sm_pinhao, sm_eixo_motor)
    ]
    static_buckets = defaultdict(list)
    origin_frame = Matrix.Identity(4)

    for src_o in static_sources:
        by_group = defaultdict(list)
        for idx, poly in enumerate(src_o.data.polygons):
            m = src_o.data.materials[poly.material_index]
            gname = STATIC_GROUP_BY_MAT[m.name]
            by_group[gname].append(idx)
        for gname, p_indices in by_group.items():
            piece = extract_submesh_by_polygons(
                src_o,
                p_indices,
                f"_ piece_{gname}",
                origin_frame,
                col_export,
                parent=None,
            )
            static_buckets[gname].append(piece)

    bpy.data.batch_remove(ids=static_sources)

    static_meshes = {}
    static_order = [
        "Base",
        "Seguranca",
        "EstruturaPintada",
        "FundidosEsmalte",
        "MotoresDetalhes",
        "Galvanizado",
        "AcoCarbono",
        "AcoUsinado",
    ]
    for gname in static_order:
        pieces = static_buckets[gname]
        sm_name = "SM_Moinho_Base" if gname == "Base" else f"SM_Moinho_{gname}"
        static_meshes[gname] = join_objects(pieces, sm_name, origin_frame, parent=None)

    # Reorganizar todos os objetos finais na coleção Export_Moinho
    cx_empties = sorted([o for o in scene.objects if o.type == "EMPTY" and o.name.startswith("CX_")], key=lambda x: x.name)
    for o in [pivo_girante, sm_pinhao, sm_eixo_motor, *cx_empties]:
        if o.name not in col_export.objects:
            col_export.objects.link(o)
    for c in list(bpy.data.collections):
        if c != col_export:
            bpy.data.collections.remove(c)
    for o in list(scene.collection.objects):
        scene.collection.objects.unlink(o)

    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()

    # 3. UV Unwrap (~4 px margem) e Bake PBR 2K por grupo
    setup_cycles_gpu(scene)
    all_bake_meshes = [o for o in scene.objects if o.type == "MESH"]
    gir_occluders = list(gir_parts.values())

    bake_plan = [
        ("Base", [static_meshes["Base"]], None),
        ("GiranteTambor", [gir_parts["GiranteTambor"]], gir_occluders),
        ("GiranteCoroa", [gir_parts["GiranteCoroa"]], gir_occluders),
        ("GiranteMetais", [gir_parts["GiranteMetais"]], gir_occluders),
        ("Pinhao", [sm_pinhao], [sm_pinhao]),
        ("Seguranca", [static_meshes["Seguranca"]], None),
        ("EstruturaPintada", [static_meshes["EstruturaPintada"]], None),
        ("FundidosEsmalte", [static_meshes["FundidosEsmalte"]], None),
        ("MotoresDetalhes", [static_meshes["MotoresDetalhes"]], None),
        ("Galvanizado", [static_meshes["Galvanizado"]], None),
        ("AcoCarbono", [static_meshes["AcoCarbono"]], None),
        ("AcoUsinado", [static_meshes["AcoUsinado"], sm_eixo_motor], None),
    ]

    pbr_materials = {}
    for part_name, group_objs, occluders in bake_plan:
        t_uv = time.perf_counter()
        unwrap_group(group_objs)
        print(f"[UV 2K]   {part_name:18s} concluído em {time.perf_counter()-t_uv:.2f}s", flush=True)
        bc_p, n_p, orm_p, mean_orm = bake_pbr_group(
            scene,
            part_name,
            group_objs,
            all_bake_meshes,
            occluder_subset=occluders,
        )
        pbr_materials[part_name] = create_simple_pbr_material(part_name, bc_p, n_p, orm_p, mean_orm)

    # 4. Atribuir apenas os materiais PBR simples e recompor SM_Moinho_ConjuntoGirante único
    for part_name, group_objs, _ in bake_plan:
        mat = pbr_materials[part_name]
        for o in group_objs:
            o.data.materials.clear()
            o.data.materials.append(mat)

    sm_girante = join_objects(
        [gir_parts["GiranteTambor"], gir_parts["GiranteCoroa"], gir_parts["GiranteMetais"]],
        "SM_Moinho_ConjuntoGirante",
        gir_world,
        parent=pivo_girante,
    )

    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()

    # 5. Exportar SM_Moinho.fbx e SM_Moinho_Base.fbx
    sm_base = static_meshes["Base"]
    moinho_export_objs = [
        pivo_girante,
        sm_girante,
        sm_pinhao,
        sm_eixo_motor,
        *(static_meshes[k] for k in static_order if k != "Base"),
        *cx_empties,
    ]

    fbx_moinho = OUT_DIR / "SM_Moinho.fbx"
    fbx_base = OUT_DIR / "SM_Moinho_Base.fbx"

    export_fbx_file(fbx_moinho, moinho_export_objs)
    export_fbx_file(fbx_base, [sm_base])

    # Confirmar integridade absoluta de equipamentos/moinho.blend
    assert sha256_file(SRC_BLEND) == src_hash_before, "ERRO: equipamentos/moinho.blend foi alterado!"

    summary = {
        "opt_stats": opt_stats,
        "fbx_moinho_bytes": fbx_moinho.stat().st_size,
        "fbx_base_bytes": fbx_base.stat().st_size,
        "textures_count": len(list(TEX_DIR.glob("*.png"))),
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }
    print("[Concluído]", json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
