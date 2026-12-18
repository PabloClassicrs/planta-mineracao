"""Monta a planta na Unreal 5.9 em três etapas. Veja LEIAME.md.

No Output Log (modo Python):
  import runpy; runpy.run_path(r"D:\\Projetos\\planta-mineracao\\scripts\\unreal\\montar_planta.py", {"ETAPA": "teste"}, "__main__")
ETAPA: "teste" (só a Moega: importa e monta), "importar" (todos os FBX, sem atores),
       "montar" (cria os atores; não importa nada).
Fora da Unreal roda em simulação:  python montar_planta.py [teste|importar|montar]

Segurança (crash de 18/12 com EXCEPTION_ACCESS_VIOLATION em MeshDescription):
- não usa StaticMeshEditorSubsystem (nada que leia ou reconstrua a malha);
- colisão só pelo body_setup: "Use Complex Collision As Simple";
- Nanite ligado no pipeline de importação;
- cada malha é validada antes de ser tocada; inválidas são puladas e registradas;
- um FBX por vez, salvo em seguida; log em arquivo com fsync antes de cada passo;
- estado em export/unreal/estado_unreal.json: rodar de novo continua de onde parou
  e pula um FBX que já derrubou o editor MAX_TENTATIVAS vezes.

Referências Epic
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetImportTask
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeGenericAssetsPipeline
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeGenericMeshPipeline
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/BodySetup
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMesh
https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RotatingMovementComponent
"""
import json
import math
import os
import sys
import time
from pathlib import Path

# CONFIG ---------------------------------------------------------------------
ETAPAS = ("teste", "importar", "montar")
ETAPA = globals().get("ETAPA", "teste")      # padrão: teste
TESTE_ID = "Moega"
AQUI = Path(__file__).resolve().parent
LAYOUT = AQUI.parent.parent / "export/unreal/layout.json"
CONTENT_ROOT = "/Game/Planta"
USAR_TERRENO = True
NANITE = True
MAX_TENTATIVAS = 3

if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))
from validar_layout import ler, checar

try:
    import unreal as ue
    SIM = False
except ModuleNotFoundError:
    import _stub_unreal as ue
    SIM = True
    for arg in sys.argv[1:]:
        if arg in ETAPAS:
            ETAPA = arg
        else:
            LAYOUT = Path(arg)

SUFIXO = "_sim" if SIM else ""
ESTADO = LAYOUT.parent / f"estado_unreal{SUFIXO}.json"
LOG = LAYOUT.parent / f"montar_planta{SUFIXO}.log"
if SIM:
    ue.REG_FILE = str(LAYOUT.parent / "registro_sim.json")


# LOG E ESTADO ----------------------------------------------------------------
def log(msg, aviso=False):
    linha = time.strftime("%Y-%m-%d %H:%M:%S ") + ("AVISO " if aviso else "") + msg
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(linha + "\n")
        f.flush()
        os.fsync(f.fileno())          # sobrevive a um crash logo em seguida
    if SIM:
        print("[SIM]", ("AVISO " if aviso else "") + msg)
    elif aviso:
        ue.log_warning("[Planta] " + msg)
    else:
        ue.log("[Planta] " + msg)


def ler_estado():
    if ESTADO.is_file():
        return json.loads(ESTADO.read_text("utf-8"))
    return {"fbx": {}, "invalidas": {}}


def gravar_estado(estado):
    tmp = ESTADO.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado, indent=2, ensure_ascii=False), "utf-8")
    os.replace(tmp, ESTADO)


# ASSETS ----------------------------------------------------------------------
def inventario():
    if SIM:
        return ue.inventario()
    reg = ue.AssetRegistryHelpers.get_asset_registry()
    reg.wait_for_completion()
    out = {}
    for item in reg.get_assets_by_class(ue.TopLevelAssetPath("/Script/Engine", "StaticMesh")):
        n = str(item.asset_name)
        if n.startswith("SM_"):
            out.setdefault(n, []).append(str(item.package_name))
    return out


def achar(n, pasta, assets):
    """Caminho único do asset; prefere a pasta da planta. None se ausente ou ambíguo."""
    paths = assets.get(n, [])
    if pasta + "/" + n in paths:
        return pasta + "/" + n
    if len(paths) == 1:
        return paths[0]
    if paths:
        log(f"{n} ambígua: {paths}. Apague as cópias extras.", aviso=True)
    return None


def motivo_invalida(mesh):
    """'' se a malha pode ser usada. Só lê dados de render (nada de MeshDescription)."""
    if mesh is None or not isinstance(mesh, ue.StaticMesh):
        return "não carregou como StaticMesh"
    try:
        if mesh.get_num_lods() < 1:
            return "sem LOD"
        if hasattr(mesh, "get_num_triangles"):
            if mesh.get_num_triangles(0) < 1:
                return "sem triângulos"
        elif mesh.get_num_sections(0) < 1:
            return "sem seções"
        ext = mesh.get_bounds().box_extent
        if max(ext.x, ext.y, ext.z) <= 0:
            return "caixa vazia"
    except Exception as erro:
        return f"erro ao checar: {erro}"
    return ""


def carregar(n, pasta, assets):
    """(mesh, '') ou (None, motivo)."""
    path = achar(n, pasta, assets)
    if not path:
        return None, "ausente ou ambígua"
    if SIM:
        return (None, "quebrada (simulada)") if n in ue.QUEBRADAS else (path, "")
    mesh = ue.load_asset(path)
    motivo = motivo_invalida(mesh)
    return (None, motivo) if motivo else (mesh, "")


def importar_fbx(path, pasta):
    task = ue.AssetImportTask()
    task.set_editor_properties(dict(filename=str(path), destination_path=pasta,
                                    automated=True, replace_existing=True, save=True))
    pipeline = ue.InterchangeGenericAssetsPipeline()
    pipeline.set_editor_property("use_source_name_for_asset", False)
    pipeline.common_meshes_properties.set_editor_property("bake_meshes", True)
    mp = pipeline.mesh_pipeline
    if hasattr(ue, "InterchangeCombineStaticMeshesBehavior"):
        mp.set_editor_property("combine_static_meshes_behavior",
                               ue.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE)
    else:
        mp.set_editor_property("combine_static_meshes", False)
    if NANITE:
        try:
            mp.set_editor_property("build_nanite", True)
        except Exception as erro:
            log(f"Pipeline sem build_nanite ({erro}); Nanite fica como o padrão do projeto", aviso=True)
    stack = ue.InterchangePipelineStackOverride()
    stack.add_pipeline(pipeline)
    task.set_editor_property("options", stack)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    task.get_objects()  # espera o resultado assíncrono do Interchange


def colisao(mesh, p):
    """Só body_setup. Devolve True se mudou (precisa salvar)."""
    if p["colisao"] == "nenhuma":
        return False
    body = mesh.get_editor_property("body_setup")
    if body is None:
        log(f"{p['mesh']} sem body_setup; fica sem colisão", aviso=True)
        return False
    alvo = ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
    if body.get_editor_property("collision_trace_flag") == alvo:
        return False
    body.modify()
    body.set_editor_property("collision_trace_flag", alvo)
    return True


def preparar_partes(partes, pasta, estado):
    """Valida, ajusta colisão e salva cada malha do FBX. Devolve as inválidas."""
    assets = inventario()
    ruins = []
    for p in partes:
        n = p["mesh"]
        log(f"Validar {n}")
        mesh, motivo = carregar(n, pasta, assets)
        if motivo:
            log(f"INVÁLIDA {n}: {motivo}. Pulada.", aviso=True)
            estado["invalidas"][n] = motivo
            ruins.append(n)
            continue
        estado["invalidas"].pop(n, None)
        if SIM:
            continue
        log(f"Colisão {n} ({p['colisao']})")
        try:
            if colisao(mesh, p):
                log(f"Salvar {n}")
                if not ue.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False):
                    log(f"Não salvou {n}", aviso=True)
        except Exception as erro:
            log(f"Erro Python na colisão de {n}: {erro}. Malha usada sem mudar a colisão.", aviso=True)
    return ruins


# ETAPA IMPORTAR --------------------------------------------------------------
def trabalhos(itens, base):
    """{fbx: (pasta, partes)} sem repetir o FBX compartilhado pelos CIL."""
    out = {}
    for e in itens:
        pasta = CONTENT_ROOT + "/" + e["tipo"].title()
        for f in e["fbx"]:
            path = base / f
            if path in out:
                continue
            if len(e["fbx"]) == 1:
                partes = e["partes"]
            elif path.is_file():
                raw = path.read_bytes()
                partes = [p for p in e["partes"] if p["mesh"].encode() + b"\0\1Model" in raw]
            else:
                partes = []
            out[path] = (pasta, partes)
    return out


def etapa_importar(itens, base, estado):
    lista = trabalhos(itens, base)
    log(f"IMPORTAR: {len(lista)} FBX")
    for i, (path, (pasta, partes)) in enumerate(lista.items(), 1):
        chave = path.relative_to(base).as_posix()
        info = estado["fbx"].get(chave, {})
        if not path.is_file():
            log(f"[{i}/{len(lista)}] Falta {path}. Pulado.", aviso=True)
            continue
        st = path.stat()
        assin = [st.st_size, int(st.st_mtime)]
        assets = inventario()
        ruins = [p["mesh"] for p in partes if carregar(p["mesh"], pasta, assets)[1]]
        mudou = info.get("status") == "ok" and info.get("assin") != assin
        if not ruins and not mudou:
            log(f"[{i}/{len(lista)}] {chave} já está na Unreal; só confere colisão")
            preparar_partes(partes, pasta, estado)
            estado["fbx"][chave] = {"status": "ok", "assin": assin, "tentativas": 0}
            gravar_estado(estado)
            continue
        if info.get("status") in ("pulado", "com_invalidas") and info.get("assin") == assin:
            log(f"[{i}/{len(lista)}] {chave} marcado '{info['status']}' e o FBX não mudou. Pulado. "
                f"Reexporte o FBX ou apague a entrada em {ESTADO.name} para tentar de novo.", aviso=True)
            continue
        tentativas = info.get("tentativas", 0) if info.get("status") == "iniciado" else 0
        if tentativas >= MAX_TENTATIVAS:
            log(f"[{i}/{len(lista)}] {chave} já derrubou/travou {tentativas} vezes. Pulado. "
                f"Apague a entrada em {ESTADO.name} para tentar de novo.", aviso=True)
            estado["fbx"][chave]["status"] = "pulado"
            gravar_estado(estado)
            continue
        estado["fbx"][chave] = {"status": "iniciado", "assin": assin, "tentativas": tentativas + 1}
        gravar_estado(estado)
        if not SIM:
            for n in ruins:
                path_ruim = pasta + "/" + n
                if ue.EditorAssetLibrary.does_asset_exist(path_ruim):
                    log(f"Apagar malha quebrada {path_ruim}")
                    if not ue.EditorAssetLibrary.delete_asset(path_ruim):
                        log(f"Não apagou {path_ruim}; a importação vai substituir", aviso=True)
        log(f"[{i}/{len(lista)}] Importar {chave} em {pasta} (tentativa {tentativas + 1})")
        if SIM:
            ue.importar(pasta, [p["mesh"] for p in partes])
        else:
            try:
                importar_fbx(path, pasta)
            except Exception as erro:
                log(f"Erro Python ao importar {chave}: {erro}", aviso=True)
        log(f"[{i}/{len(lista)}] Importado {chave}; validando")
        ruins = preparar_partes(partes, pasta, estado)
        estado["fbx"][chave] = {"status": "ok" if not ruins else "com_invalidas",
                                "assin": assin, "tentativas": 0, "invalidas": ruins}
        gravar_estado(estado)
    log("IMPORTAR concluído")


# ETAPA MONTAR ----------------------------------------------------------------
def limpar(ed, ids):
    """ids=None: todos os atores PlantaAuto e o moinho manual. Senão só esses equipamentos."""
    for ator in ed.get_all_level_actors():
        if ids is None:
            nomes = [c.get_editor_property("static_mesh").get_name()
                     for c in ator.get_components_by_class(ue.StaticMeshComponent)
                     if c.get_editor_property("static_mesh")]
            apagar = ator.actor_has_tag("PlantaAuto") or (
                nomes and all(n.startswith("SM_Moinho_") for n in nomes))
        else:
            apagar = any(ator.actor_has_tag("PlantaAuto_" + k) for k in ids)
        if apagar:
            nome = ator.get_actor_label()
            if not ed.destroy_actor(ator):
                raise RuntimeError("Não consegui apagar " + nome)
            log("Apagado " + nome)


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
    return (rot.get_forward_vector() * xyz[0] + rot.get_right_vector() * xyz[1]
            + rot.get_up_vector() * xyz[2])


def perfil(p):
    return "NoCollision" if p["colisao"] == "nenhuma" else "BlockAll"


def criar(ed, e, p, mesh, pasta, rpm):
    loc, rot = ue.Vector(*e["location"]), ue.Rotator(*e["rotation"])
    m = p.get("movel")
    actor = ed.spawn_actor_from_class(ue.Actor if m else ue.StaticMeshActor, loc, rot)
    actor.set_editor_property("tags", ["PlantaAuto", "PlantaAuto_" + e["id"]])
    actor.set_actor_label(e["id"] + "_" + p["mesh"])
    actor.set_folder_path(pasta)
    if m:
        # Um ator por eixo. RotatingMovement gira a raiz (no pivô) em Play/Simulate.
        sub = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
        parent = sub.k2_gather_subobject_data_for_instance(actor)[0]
        if not actor.get_editor_property("root_component"):
            adicionar(parent, ue.SceneComponent)
        root = actor.get_editor_property("root_component")
        root.set_mobility(ue.ComponentMobility.MOVABLE)
        x, y, z = m["eixo_local"]
        if sum(abs(v) > 1e-6 for v in (x, y, z)) == 1:
            eixo = ue.Rotator()
            taxa = ue.Rotator(x * rpm * 6, y * rpm * 6, z * rpm * 6)
        else:
            eixo = ue.Rotator(0, math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x)))
            taxa = ue.Rotator(rpm * 6, 0, 0)
        pivot = m["pivo_local"]
        actor.set_actor_location_and_rotation(loc + girar(rot, pivot), eixo.combine(rot), False, True)
        parent = sub.k2_gather_subobject_data_for_instance(actor)[0]
        _, comp = adicionar(parent, ue.StaticMeshComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        rule = ue.AttachmentRule.KEEP_RELATIVE
        comp.attach_to_component(root, "None", rule, rule, rule, False)
        centro = mesh.get_bounds().origin
        origem = m["origem_na_malha"]
        if origem == "auto":
            xyz = centro.x, centro.y, centro.z
            origem = "zero" if math.dist(xyz, pivot) <= math.hypot(*xyz) else "pivo"
        inv = eixo.inversed()
        offset = girar(inv, [-v for v in pivot]) if origem == "zero" else ue.Vector()
        comp.set_relative_location_and_rotation(offset, inv, False, True)
        _, movimento = adicionar(parent, ue.RotatingMovementComponent)
        movimento.set_editor_property("rotation_in_local_space", True)
        movimento.set_editor_property("rotation_rate", taxa)
        movimento.set_updated_component(root)
    else:
        comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name(perfil(p))


def etapa_montar(itens, rpm, so_ids):
    log(f"MONTAR: {len(itens)} equipamentos")
    assets = inventario()
    meshes = {}
    for e in itens:
        pasta = CONTENT_ROOT + "/" + e["tipo"].title()
        for p in e["partes"]:
            n = p["mesh"]
            if n not in meshes:
                log(f"Validar {n}")
                meshes[n], motivo = carregar(n, pasta, assets)
                if motivo:
                    log(f"INVÁLIDA {n}: {motivo}. Atores dela serão pulados.", aviso=True)
    ed = None if SIM else ue.get_editor_subsystem(ue.EditorActorSubsystem)
    total = pulados = 0
    with ue.ScopedEditorTransaction("Montar planta"):
        log("Limpar atores anteriores" + ("" if so_ids is None else f" de {so_ids}"))
        if SIM:
            ue.limpar()
        else:
            limpar(ed, so_ids)
        for e in itens:
            pasta = "Planta/" + e["pasta_outliner"] + "/" + e["id"]
            for p in e["partes"]:
                n = p["mesh"]
                taxa = rpm.get(e["id"] + "/" + n, 0)
                if meshes[n] is None:
                    pulados += 1
                    log(f"Pular ator {e['id']}/{n} (malha inválida)", aviso=True)
                    continue
                log(f"{'Criaria' if SIM else 'Criar'} {pasta}/{n} {e['location']} {e['rotation']} "
                    f"{p['colisao']} {taxa:g} rpm ({taxa * 6:g} graus/s)")
                if not SIM:
                    try:
                        criar(ed, e, p, meshes[n], pasta, taxa)
                    except Exception as erro:
                        pulados += 1
                        log(f"Erro Python ao criar {e['id']}/{n}: {erro}", aviso=True)
                        continue
                total += 1
    log(f"Planta concluída: {len(itens)} equipamentos, {total} atores, {pulados} pulados")


# PRINCIPAL -------------------------------------------------------------------
def main():
    if ETAPA not in ETAPAS:
        raise ValueError(f"ETAPA deve ser uma de {ETAPAS}, não {ETAPA!r}")
    layout, base = ler(LAYOUT)
    rpm = checar(layout)
    itens = [e for e in layout["equipamentos"] if USAR_TERRENO or e["tipo"].lower() != "terreno"]
    if ETAPA == "teste":
        itens = [e for e in itens if e["id"] == TESTE_ID]
    if not itens:
        raise ValueError("Nenhum equipamento ativo")
    log(f"===== ETAPA {ETAPA} ({'simulação' if SIM else 'Unreal'}) =====")
    estado = ler_estado()
    if ETAPA in ("teste", "importar"):
        etapa_importar(itens, base, estado)
    if ETAPA in ("teste", "montar"):
        etapa_montar(itens, rpm, [TESTE_ID] if ETAPA == "teste" else None)
    ruins = sorted(estado["invalidas"])
    if ruins:
        log(f"Malhas inválidas registradas: {ruins}", aviso=True)
    log(f"===== FIM {ETAPA} =====")


if __name__ == "__main__":
    main()
