# Guia de Importação e Montagem na Unreal Engine 5 — Planta de Mineração

Este guia descreve o fluxo completo para importar, texturizar, montar, iluminar, animar e renderizar a planta de mineração do projeto `D:\Projetos\planta-mineracao` na **Unreal Engine 5** (versão estável atual, UE 5.5+), partindo dos arquivos FBX gerados em `export/unreal/` pelo Blender 5.3.

**Premissas dos ativos gerados em `export/unreal/`:**
- **Um arquivo `.fbx` por equipamento** (`moega`, `britador`, `peneira`, `pilha`, `correia`, `moinho`, `caixa_bombas`, `ciclones`, `tanque_cil`, `espessador`, `barragem`).
- **Materiais PBR já bakeados em texturas 2K/1K** (`BaseColor`, `Normal`, e `ORM` empacotada ou `Roughness`/`Metallic`/`AO` separados).
- **Peças móveis como objetos separados**, com pivô posicionado exatamente no eixo de rotação (conforme `scripts/lib/LEIAME.md`).
- **Unidades na origem (Blender):** metros (`1.0 m`), eixo **Z para cima**, fluxo principal em `+X` e frente em `-Y`.

---

## 1. Requisitos e Criação do Projeto (RTX 5060 8 GB)

### 1.1 Requisitos mínimos e recomendados
- **Sistema:** Windows 10/11 64-bit com DirectX 12 (SM6) e driver NVIDIA atualizado.
- **Memória e armazenamento:** 32 GB de RAM recomendados para manter editor + planta completa sem paginação; SSD NVMe com pelo menos 40 GB livres (cache de shaders + Derived Data Cache).
- **GPU alvo:** **NVIDIA RTX 5060 (8 GB VRAM)** — suporta Nanite, Lumen (Software e Hardware Ray Tracing), Virtual Shadow Maps (VSM) e TSR. O principal limite a gerenciar é o teto de **8 GB de VRAM**.

### 1.2 Criação do projeto
1. Abra a Unreal Engine 5 pelo Epic Games Launcher e clique em **Games > Blank**.
   - *Por que `Games > Blank`?* É o template mais limpo e previsível; permite adicionar depois o pacote **First Person** (Seção 9) sem carregar ativos desnecessários de arquitetura ou jogos.
2. Configure o projeto antes de clicar em **Create**:
   - **Project Defaults:** `Blueprint` (não precisa de C++).
   - **Target Platform:** `Desktop`.
   - **Quality Preset:** `Maximum`.
   - **Starter Content:** **Desmarcado** (evita poluir o projeto com ativos genéricos).
   - **Raytracing:** **Marcado** (habilita suporte a Hardware Ray Tracing; você pode alternar entre Software e Hardware no Lumen conforme o orçamento de VRAM).
   - **Project Name:** `PlantaMineracao`.

### 1.3 Configurações recomendadas para RTX 5060 8 GB
Acesse **Edit > Project Settings > Engine > Rendering** e ajuste:
1. **Platforms > Windows > Default RHI:** `DirectX 12` (com `D3D12 Targeted Shader Formats = SM6`).
2. **Global Illumination > Dynamic Global Illumination Method:** `Lumen`.
3. **Reflections > Reflection Method:** `Lumen`.
4. **Hardware Ray Tracing:**
   - `Support Hardware Ray Tracing`: **ON**.
   - `Use Hardware Ray Tracing when available` (em Lumen): **ON** para maior fidelidade em metais/reflexos; se a VRAM ultrapassar ~7 GB durante edição da planta completa, alterne temporariamente para **OFF** (Software Ray Tracing com Signed Distance Fields) e volte para **ON** no render final.
   - `Ray Lighting Mode`: **`Surface Cache`** (mais econômico em VRAM e FPS que `Hit Lighting for Reflections` em 8 GB).
5. **Shadows > Shadow Map Method:** `Virtual Shadow Maps (Beta/Default)`.
6. **Anti-Aliasing Method:** `Temporal Super Resolution (TSR)` — mantenha **Screen Percentage = 67% a 75%** no viewport para trabalho fluido (e `100%` no Movie Render Queue).
7. **Orçamento de VRAM (arquivo `Config/DefaultEngine.ini`, seção `[/Script/Engine.RendererSettings]` ou console `~`):**
   ```ini
   r.Streaming.PoolSize=3000
   r.Shadow.Virtual.MaxPhysicalPages=2048
   ```
   - `r.Streaming.PoolSize=3000` reserva 3 GB para streaming de texturas 2K/1K, deixando ~5 GB livres para framebuffers, Lumen Surface Cache, VSM e sistema operacional.
   - `r.Shadow.Virtual.MaxPhysicalPages=2048` reduz em ~200–350 MB o uso de VRAM das sombras virtuais sem perda perceptível na planta.
8. **Static Lighting:** se for usar apenas Lumen dinâmico (recomendado), desmarque `Allow Static Lighting` para economizar memória de shaders e eliminar avisos de Lightmap UV.

**Documentação oficial Epic:**
- [Hardware and Software Specifications](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine)
- [Templates Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/templates-reference-in-unreal-engine)
- [Lumen Global Illumination and Reflections](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine)
- [Lumen Performance Guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-in-unreal-engine)
- [Hardware Ray Tracing](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-ray-tracing-in-unreal-engine)
- [Virtual Shadow Maps](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine)
- [Temporal Super Resolution (TSR)](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine)

---

## 2. Configurações de Exportação FBX no Blender 5.3

Antes de exportar cada equipamento para `export/unreal/<equipamento>.fbx`, garanta que a cena esteja em **metros** (`Scene > Units > Metric`, `Unit Scale = 1.0`) e que todos os objetos tenham escala `(1, 1, 1)` sem escala negativa (escala negativa inverte normais na Unreal).

Use as configurações abaixo na janela **File > Export > FBX (.fbx)** (ou nos parâmetros equivalentes de `bpy.ops.export_scene.fbx`):

| Aba / Parâmetro | Valor recomendado | Por quê (exigência do pipeline Unreal) |
|---|---|---|
| **Include > Limit to** | `Selected Objects` (ou cena limpa do equipamento) | Evita exportar câmeras de preview (`CAM_*`), luzes e chão de render. |
| **Include > Object Types** | **`Mesh`** e **`Empty`** apenas | Exporta geometrias + pivôs de rotação (`Conjunto_Girante`, `CIL_Agitador`, `Eixo dos raspadores`) e marcadores `CX_*`, descartando luzes/câmeras. |
| **Transform > Scale** | **`1.00`** | Mantém a unidade física real sem escalonamento arbitrário. |
| **Transform > Apply Scalings** | **`FBX Units Scale`** | Grava o fator de unidade no cabeçalho FBX para a Unreal converter automaticamente `1 m → 100 cm`. |
| **Transform > Forward / Up** | **`-Y Forward`** e **`Z Up`** | Alinha o sistema mão-direita do Blender (frente `-Y`, cima `+Z`) ao sistema mão-esquerda Z-up da Unreal sem tombar o equipamento em 90°. *(Mantenha o mesmo par em todos os equipamentos da planta.)* |
| **Transform > Apply Unit** | **`ON` (marcado)** | Aplica a conversão de unidades do Blender para o espaço do arquivo FBX de forma consistente com `Scale = 1.00`. |
| **Transform > Apply Transform** | **`OFF` (desmarcado)** | Opção experimental no Blender que **quebra rotações e desloca pivôs em hierarquias com filhos/Empties**. Prefira manter `OFF` e garantir escala `1.0` aplicada nas malhas antes de exportar. |
| **Geometry > Smoothing** | **`Face`** | Grava *Smoothing Groups* por face, eliminando o aviso *"No smoothing group information was found"* na Unreal e preservando chanfros/arestas duras (`use_smooth` por ângulo de `realista.py`). |
| **Geometry > Apply Modifiers** | **`ON` (marcado)** | Consolida os modificadores `BEVEL` (`Raio de borda`) e `BOOLEAN` na malha final exportada. |
| **Geometry > Tangent Space** | **`ON` (marcado)** | Exporta tangentes/binormais no padrão **MikkTSpace** usadas no bake dos Normal Maps no Blender, evitando costuras de iluminação na Unreal. |
| **Armature > Add Leaf Bones** | **`OFF` (desmarcado)** | Impede criação de ossos terminais inúteis caso algum ativo futuro possua armadura. |
| **Bake Animation** | **`OFF` (desmarcado)** | As peças móveis serão animadas na Unreal via componente/Blueprint (Seção 7), sem inflar o FBX com keyframes redundantes. |
| **Path Mode** | **`Relative`** (sem embutir texturas) | Mantém os arquivos `.png` bakeados separados em `export/unreal/textures/` para controle direto de compressão e sRGB na Unreal. |

**Documentação oficial Epic:**
- [FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine)
- [Coordinate System and Spaces in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine)

---

## 3. Importação na Unreal Engine 5

### 3.1 Interchange Framework vs. Importador FBX Clássico
- **Interchange (padrão a partir do UE 5.5+):** é o framework moderno da Epic, assíncrono, com janela **Interchange Pipeline Configuration** que filtra opções conforme o conteúdo do arquivo, oferece reimportação não-destrutiva e presets reutilizáveis. **Recomendado manter ativo** para esta planta.
- **Importador Clássico (Legacy FBX):** caso precise reverter temporariamente para a janela clássica (*FBX Import Options*), adicione em `Config/DefaultEngine.ini` e reinicie o editor:
  ```ini
  [ConsoleVariables]
  Interchange.FeatureFlags.Import.FBX=False
  ```

### 3.2 Organização de pastas e nomenclatura no Content Browser
Crie esta estrutura sob `/Game/PlantaMineracao/` antes do primeiro import, seguindo as convenções oficiais de prefixos da Epic (`SM_`, `M_`, `MI_`, `T_`, `BP_`, `LS_`):

```text
Content/
└── PlantaMineracao/
    ├── Blueprints/          # BP_Moinho, BP_TanqueCIL, BP_Espessador, BP_Correia...
    ├── Environment/         # Materiais de terreno, HDRIs, nuvens
    ├── Equipamentos/
    │   ├── Barragem/        # SM_Barragem_*
    │   ├── Britador/        # SM_Britador_*
    │   ├── CaixaBombas/     # SM_CaixaBombas_*
    │   ├── Ciclones/        # SM_Ciclones_*
    │   ├── Correia/         # SM_Correia_*
    │   ├── Espessador/      # SM_Espessador_*
    │   ├── Moega/           # SM_Moega_*
    │   ├── Moinho/          # SM_Moinho_Fixo, SM_Moinho_ConjuntoGirante...
    │   ├── Peneira/         # SM_Peneira_*
    │   ├── Pilha/           # SM_Pilha_*
    │   └── TanqueCIL/       # SM_CIL_Fixo, SM_CIL_Agitador...
    ├── Maps/                # L_PlantaPrincipal
    ├── Materials/
    │   ├── Master/          # M_Equipamento_PBR, M_Correia_Movimento, M_Agua_Polpa
    │   └── Instances/       # MI_Moinho_Casco, MI_CIL_Costado...
    ├── Sequences/           # LS_TourPlanta, LS_CloseMoinho
    └── Textures/            # Subpastas por equipamento: T_<Equip>_<Parte>_BC / _N / _ORM
```

### 3.3 Passo a passo de importação (FBX Import / Interchange Options)
1. No Content Browser, entre na pasta do equipamento (ex.: `/Game/PlantaMineracao/Equipamentos/Moinho/`).
2. Clique em **Import** (ou arraste `export/unreal/moinho.fbx`) e configure:

| Opção (Interchange / Legacy FBX) | Valor recomendado | Observação prática |
|---|---|---|
| **Force All Mesh as Type / Import as Skeletal** | **`Static Mesh`** (`Skeletal = OFF`) | Todos os equipamentos da planta são corpos rígidos. |
| **Combine Meshes** | **`OFF`** (equipamentos com peças móveis) / **`ON`** (blocos 100% estáticos) | **Crítico:** manter `OFF` em moinho, CIL, espessador, britador, peneira, correias e bombas para manter a parte fixa separada da peça girante com pivô preservado. |
| **Bake Pivot in Vertex / Transform Vertex to Absolute** | **`OFF`** (para peças móveis) | Preserva o pivô individual no eixo de rotação de cada peça móvel em vez de colapsar tudo na origem `(0,0,0)`. |
| **Normal Import Method** | **`Import Normals and Tangents`** | Usa exatamente as normais e tangentes MikkTSpace exportadas pelo Blender. |
| **Normal Generation Method** | **`MikkTSpace`** | Garante consistência caso algum mesh precise recomputar tangentes. |
| **Remove Degenerates** | **`ON`** | Remove triângulos degenerados que causam artefatos no Lumen/Nanite. |
| **Generate Lightmap UVs** | **`OFF`** (com Lumen) / **`ON`** (se usar bake estático) | Economiza memória de vértice e tempo de importação em cenas 100% Lumen. |
| **Auto Generate Collision** | **`OFF`** | Evita que hulls convexos automáticos tampem o topo de tanques abertos ou bloqueiem passarelas/escadas (configure colisão na Seção 5). |
| **Build Nanite** | **`ON`** apenas para malhas estáticas densas | Ver critérios detalhados na Seção 5.3. |
| **Import Materials / Import Textures** | **`ON`** só na 1ª importação (para criar os *Material Slots*), ou **`OFF`** se atribuir `MI_*` manualmente | Mesmo importando texturas junto, revise sempre sRGB e Compressão na Seção 4! |
| **Offset Translation / Rotation / Uniform Scale** | `(0, 0, 0)` / `(0, 0, 0)` / **`1.0`** | Não reescale na importação se o FBX foi exportado corretamente em `FBX Units Scale`. |

3. Clique em **Import** (ou **Import All**). Salve um preset no Interchange se for importar os 11 equipamentos em lote.

**Documentação oficial Epic:**
- [Interchange Framework in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine)
- [FBX Import Options Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-import-options-reference-in-unreal-engine)
- [FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine)
- [Recommended Asset Naming Conventions](https://dev.epicgames.com/documentation/en-us/unreal-engine/recommended-asset-naming-conventions-in-unreal-engine-projects)

---

## 4. Texturas PBR e Criação de Material Master + Material Instances

### 4.1 Configuração obrigatória de cada textura importada
Importe as texturas bakeadas (2K para cascos/estruturas principais; 1K para peças pequenas/acessórios) em `/Game/PlantaMineracao/Textures/<Equipamento>/`. Abra cada textura no **Texture Asset Editor** (ou use *Asset Actions > Bulk Edit via Property Matrix* para editar em lote) e configure:

| Tipo de Mapa | Sufixo | `sRGB` | `Compression Settings` | Ajuste extra obrigatório |
|---|---|---|---|---|
| **Base Color (Albedo)** | `_BC` | **`ON`** (marcado) | `Default (DXT1/5, BC1/3 on DX11)` | `Max Texture Size = 2048` (ou `1024`). |
| **Normal Map** | `_N` | **`OFF`** (automático) | `Normalmap (DXT5, BC5 on DX11)` | Marcar **`Flip Green Channel = True`** (converte OpenGL +Y do Blender para DirectX −Y da Unreal). |
| **ORM Empacotada** | `_ORM` | **`OFF`** (desmarcado) | `Masks (no sRGB)` | **Canal R** = Ambient Occlusion, **G** = Roughness, **B** = Metallic. |
| **Roughness / Metallic / AO separados** | `_R`, `_M`, `_AO` | **`OFF`** (desmarcado) | `Masks (no sRGB)` ou `Grayscale` (com `sRGB = OFF`) | Nunca deixar `sRGB = ON` em mapas de dados lineares. |

> **Atenção:** Se `sRGB` ficar ligado em `_ORM`, `_R` ou `_M`, a Unreal aplica correção gama (~2.2) sobre valores matemáticos, deixando tintas industriais e metais visualmente lavados, excessivamente brilhantes ou com aspecto plástico.

### 4.2 Criação do Material Master (`M_Equipamento_PBR`)
1. Em `/Game/PlantaMineracao/Materials/Master/`, clique com o botão direito > **Material** e nomeie `M_Equipamento_PBR`.
2. Monte o grafo abaixo (use botão direito no editor para criar cada nó):
   - **Base Color:**
     1. Crie `TextureSampleParameter2D` chamado `BaseColorMap` (`Sampler Type = Color`).
     2. Crie `VectorParameter` chamado `BaseColorTint` com valor padrão `(1, 1, 1, 1)`.
     3. Multiplique `BaseColorMap (RGB)` × `BaseColorTint` → ligue em **Base Color**.
   - **ORM (Ambient Occlusion, Roughness, Metallic):**
     1. Crie `TextureSampleParameter2D` chamado `ORM_Map` (`Sampler Type = Masks`).
     2. **AO (Canal R):** ligue `1.0` (A), `ORM_Map.R` (B) e `ScalarParameter AO_Strength` (padrão `1.0`) em um nó `Lerp` → ligue em **Ambient Occlusion**.
     3. **Roughness (Canal G):** multiplique `ORM_Map.G` por `ScalarParameter RoughnessMult` (padrão `1.0`), passe por `Clamp (Min = 0.04, Max = 1.0)` → ligue em **Roughness**.
     4. **Metallic (Canal B):** multiplique `ORM_Map.B` por `ScalarParameter MetallicMult` (padrão `1.0`), passe por `Clamp (Min = 0.0, Max = 1.0)` → ligue em **Metallic**.
     - *Caso o equipamento use mapas separados (`_R`, `_M`, `_AO`):* crie um `StaticSwitchParameter` chamado `UseSeparateMaps` (padrão `False`) alternando entre os canais de `ORM_Map` e três `TextureSampleParameter2D` lineares (`RoughnessMap`, `MetallicMap`, `AOMap`, todos com `Sampler Type = Masks` ou `Linear Grayscale`).
   - **Normal Map:**
     1. Crie `TextureSampleParameter2D` chamado `NormalMap` (`Sampler Type = Normal`).
     2. Ligue em um nó `FlattenNormal` com `Flatness` controlado por `1 - ScalarParameter NormalStrength` (padrão `NormalStrength = 1.0`) → ligue em **Normal**.
   - **Tiling opcional:** conecte `TextureCoordinate` × `ScalarParameter UV_Tiling` (padrão `1.0`) nas entradas `UVs` dos samplers.
3. Clique em **Apply** e **Save**.

### 4.3 Criação das Material Instances (`MI_*`)
1. Clique com o botão direito em `M_Equipamento_PBR` > **Create Material Instance** e mova para `/Game/PlantaMineracao/Materials/Instances/` (ex.: `MI_Moinho_Casco`, `MI_CIL_Costado`, `MI_Espessador_Ponte`).
2. Abra a Material Instance, marque as caixas das texturas (`BaseColorMap`, `ORM_Map`, `NormalMap`) e associe as texturas correspondentes do equipamento.
3. Atribua a `MI_*` aos *Material Slots* de cada `SM_*` no Static Mesh Editor. Todas as alterações de `RoughnessMult`, `BaseColorTint` ou `NormalStrength` atualizam em tempo real **sem recompilar shaders**.

**Documentação oficial Epic:**
- [Texture Properties in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-properties-in-unreal-engine)
- [Physically Based Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine)
- [Instanced Materials (Material Instances)](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine)

---

## 5. Montagem da Planta: Coordenadas, Datasmith, Nanite e Colisão

### 5.1 Conversão de coordenadas Blender → Unreal
O Blender usa sistema **mão direita em metros** (`Z-up`); a Unreal usa sistema **mão esquerda em centímetros** (`1 m = 100 uu`, `Z-up`). Ao posicionar cada equipamento (ou seu Blueprint) no mapa `L_PlantaPrincipal`, aplique a conversão exata:

- `Location X (UE)` = `X_Blender × 100`
- `Location Y (UE)` = **`-Y_Blender × 100`** *(eixo Y invertido)*
- `Location Z (UE)` = `Z_Blender × 100`
- `Rotation Z / Yaw (UE)` = **`-RotZ_Blender`** *(em graus)*

**Boas práticas de montagem:**
1. Monte cada equipamento primeiro em um **Blueprint Actor** (`BP_Moinho`, `BP_TanqueCIL`, `BP_Espessador`) com todas as submalhas nas coordenadas locais originais ao redor de `(0, 0, 0)`.
2. Arraste o Blueprint para o nível `L_PlantaPrincipal` e aplique apenas a translação/rotação global do layout da planta (usando os marcadores `CX_*` como conferência de alinhamento entre entradas e saídas de correias, chutes e tubulações).
3. Organize o **World Outliner** em pastas por área de processo: `01_Britagem`, `02_PilhaECorreias`, `03_MoagemECiclonagem`, `04_CIL`, `05_Espessamento`, `06_Barragem`, `07_IluminacaoECameras`.

### 5.2 Datasmith como alternativa — vale a pena neste projeto?
O **Datasmith** da Epic é excelente para importar cenas inteiras de softwares CAD/BIM (Revit, 3ds Max, Rhino, SketchUp, SolidWorks, `.step`/`.iges`) preservando hierarquias e metadados. Porém, **não existe plugin oficial de Datasmith para Blender** na documentação da Epic, e o nosso pipeline já entrega **FBX limpos por equipamento com materiais PBR bakeados**. Portanto, **não vale a pena adotar Datasmith aqui**: o pipeline **FBX via Interchange** é oficialmente suportado, mais leve e direto. Considere Datasmith apenas se futuramente integrar arquivos CAD nativos de terceiros.

### 5.3 Nanite para malhas densas
Ative **Nanite** (`Static Mesh Editor > Details > Nanite Settings > Enable Nanite Support = True`, seguido de **Apply Changes**) seletivamente:
- **Ativar Nanite (`ON`):** malhas opacas de alta contagem de polígonos — tambor/coroa/parafusos do moinho, rip-rap/enrocamento da barragem, pilha de minério, grades de piso vazadas e treliças detalhadas. Nanite suporta normalmente transformações rígidas (rotação do moinho, agitadores e rastelos).
- **Manter Nanite desligado (`OFF`):** malhas com materiais **Translucent** (superfícies de água/polpa transparentes caso use translucidez — Nanite exige `Opaque` ou `Masked`), ou malhas muito simples (< 2.000 triângulos) onde o ganho é irrelevante.

### 5.4 Configuração de colisão
Como `Auto Generate Collision` ficou desligado na importação, defina a colisão no **Static Mesh Editor > Details > Collision** conforme a função da malha:
1. **Passarelas, escadas, plataformas e pontes transitáveis no tour:** defina `Collision Complexity = Use Complex Collision As Simple` (permite caminhar sobre grades, subir degraus e respeitar guarda-corpos sem bloquear corredores).
2. **Corpos fechados externos (motores, redutores, caixas, colunas, britador):** no menu **Collision > Add Box Simplified Collision** (ou **Auto Convex Collision** com `Hull Count = 8`, `Max Hull Verts = 16`).
3. **Peças móveis internas ou apenas visuais (impelidores submersos, rastelos, rolos, parafusos isolados):** no ator/componente, configure `Collision Presets = NoCollision` para eliminar custo de física.

**Documentação oficial Epic:**
- [Coordinate System and Spaces in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine)
- [Datasmith Plugins Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/datasmith-plugins-overview)
- [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine)
- [Setting Up Collisions with Static Meshes](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-collisions-with-static-meshes-in-unreal-engine)

---

## 6. Iluminação Realista (Externa + HDRI Backdrop Opcional)

### 6.1 Conjunto físico de céu e sol (cena externa principal)
Crie um nível vazio (`File > New Level > Empty Level`), salve como `/Game/PlantaMineracao/Maps/L_PlantaPrincipal` e adicione os 6 atores abaixo (via **Place Actors** ou **Window > Env. Light Mixer**):

1. **Directional Light (Sol):**
   - `Mobility = Movable`
   - `Intensity = 8.0` a `10.0 lux`
   - `Atmosphere Sun Light = True` (`Atmosphere Sun Light Index = 0`)
   - `Source Angle = 0.5357` (diâmetro angular real do sol — produz penumbras fisicamente corretas com VSM)
   - `Use Temperature = True`, `Temperature = 5800 K` (sol pleno) ou `4500 K` (fim de tarde industrial)
   - Rotação inicial sugerida: `Pitch = -35°`, `Yaw = -125°` (luz rasante que destaca relevo de virolas, nervuras e pilhas).
2. **Sky Atmosphere:**
   - Mantenha os parâmetros físicos terrestres padrão.
   - Para simular leve névoa/poeira seca típica de mineração, aumente `Mie Scattering Scale` de `0.003996` para **`0.007`** e ajuste `Ground Albedo` para tom terroso (`#5A4636`).
3. **Sky Light:**
   - `Mobility = Movable`
   - `Real Time Capture = True` (alimenta o Lumen automaticamente com a luz difusa e reflexos do céu físico).
   - `Intensity Scale = 1.0`.
4. **Volumetric Cloud:**
   - `Layer Bottom Altitude = 5.0` (km), `Layer Height = 10.0` (km).
   - Use o material padrão `m_SimpleVolumetricCloud_Inst` com cobertura baixa/média para criar reflexos naturais nos aços e na água do espessador/barragem.
5. **Exponential Height Fog:**
   - `Fog Density = 0.008` (ajuste entre `0.005` e `0.015`)
   - `Fog Height Falloff = 0.2`
   - `Start Distance = 2500` (25 m — mantém os equipamentos em primeiro plano nítidos e suaviza o horizonte da barragem)
   - `Volumetric Fog`: deixe **`OFF`** por padrão na RTX 5060 8 GB para economizar VRAM/FPS; ligue apenas em planos específicos que exijam fachos de luz (*light shafts*).
6. **Post Process Volume:**
   - Marque **`Infinite Extent (Unbound) = True`**.
   - **Lens > Exposure:**
     - Para tour interativo: `Metering Mode = Auto Exposure Histogram`, `Min EV100 = 0.0`, `Max EV100 = 1.5`, `Exposure Compensation = 0.0`.
     - Para renders consistentes (sem variação de brilho entre câmeras): `Metering Mode = Manual` ou fixe **`Min EV100 = Max EV100 = 0.0`** ajustando apenas `Exposure Compensation` (ex.: `0.0` a `+0.3`).
   - **Global Illumination > Lumen Global Illumination:** `Lumen Scene Lighting Quality = 1.0` (`2.0` no Movie Render Queue), `Final Gather Quality = 1.0` (`2.0` no MRQ).
   - **Reflections > Lumen Reflections:** `Quality = 1.0` (`2.0` no MRQ).

### 6.2 Alternativa opcional: HDRI Backdrop (inspeção de equipamento isolado)
Para renderizar equipamentos individuais em ambiente de estúdio/pátio fotográfico:
1. Ative o plugin **HDRI Backdrop** em **Edit > Plugins** e reinicie o editor.
2. Crie um nível separado (`L_EstudioEquipamento`) **sem** `Sky Atmosphere` nem `Sky Light` duplicado.
3. Arraste **Place Actors > Lights > HDRI Backdrop**, atribua um mapa `.exr`/`.hdr` em `Cubemap`, ajuste `Size = 15000` (150 m) e `Intensity = 1.0`. O ator projeta o piso de sombra e gera iluminação + reflexos compatíveis com o Lumen.

**Documentação oficial Epic:**
- [Directional Lights](https://dev.epicgames.com/documentation/en-us/unreal-engine/directional-lights-in-unreal-engine)
- [Sky Atmosphere Component](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine)
- [Sky Lights](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine)
- [Volumetric Cloud Component](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine)
- [Exponential Height Fog](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine)
- [Volumetric Fog](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine)
- [Auto Exposure](https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-in-unreal-engine)
- [Post Process Effects](https://dev.epicgames.com/documentation/en-us/unreal-engine/post-process-effects-in-unreal-engine)
- [HDRI Backdrop Visualization Tool](https://dev.epicgames.com/documentation/en-us/unreal-engine/hdri-backdrop-visualization-tool-in-unreal-engine)

---

## 7. Animação de Peças Móveis e Correias Transportadoras

### 7.1 Tabela de velocidades de rotação da planta
Como cada conjunto girante vem do Blender com o pivô no eixo real de rotação (`scripts/lib/LEIAME.md`), use as taxas abaixo (em **graus por segundo**, onde `°/s = RPM × 6`):

| Equipamento | Objeto/Pivô no projeto | Eixo de rotação | RPM típico | `Rotation Rate` (°/s) |
|---|---|---|---|---|
| **Moinho de bolas** | `Conjunto_Girante` (tambor + coroa) | **X (`Roll`)** | `16 rpm` | `Roll = 96.0` |
| **Moinho (pinhão)** | Pinhão de acionamento (`Z24` vs. `Z192`) | **X (`Roll`)** | `128 rpm` (8×, inverso) | `Roll = -768.0` |
| **Tanque CIL** | `CIL_Agitador` (árvore + pás hidrofoil) | **Z (`Yaw`)** | `35 rpm` | `Yaw = 210.0` |
| **Espessador** | `Eixo dos raspadores` (tubulão + rastelos) | **Z (`Yaw`)** | `0,20 rpm` | `Yaw = 1.2` |
| **Britador / Bombas** | `Árvore e volantes` / `Polia motora` / `Rotor` | **Y (`Pitch`)** ou **X (`Roll`)** | `120–240 rpm` *(visual)* | `720.0` *(limitar em vídeo para evitar estroboscopia)* |
| **Correias (tambores/rolos)** | Tambores de acionamento e retorno | **Y (`Pitch`)** | `45 rpm` | `Pitch = 270.0` |

### 7.2 Opção A — `RotatingMovement` Component (sem Blueprint gráfico)
Ideal quando a peça girante é um **Actor separado** anexado à base fixa no Outliner (porque o `URotatingMovementComponent` gira o `RootComponent` inteiro do Actor):
1. Crie um Blueprint `BP_Girante_Generico` (pai `Actor`), adicione o componente `StaticMesh` da peça móvel como `DefaultSceneRoot` (com `Mobility = Movable`) e clique em **+ Add > Rotating Movement**.
2. Em **Details > Rotating Component**, preencha **Rotation Rate** (`X`, `Y`, `Z` em °/s conforme a tabela) e mantenha `Pivot Translation = (0, 0, 0)` e `Rotation in Local Space = True`.
3. Arraste `BP_Girante_Generico` para dentro do equipamento fixo no World Outliner (como filho) mantendo Location/Rotation relativos em `(0, 0, 0)`.

### 7.3 Opção B — Blueprint único por equipamento (`Event Tick` + `AddLocalRotation`)
Recomendado quando o equipamento possui base fixa + uma ou mais peças móveis no mesmo Blueprint (ex.: `BP_Moinho` com tambor + pinhão):
1. Crie `BP_Moinho` (pai `Actor`). Adicione `SM_Moinho_Fixo` (`Mobility = Static` ou `Movable`) e, como filhos no eixo correto, `SM_Conjunto_Girante` (`Mobility = Movable`).
2. Crie uma variável float `RPM` exposta (`Instance Editable = True`, padrão `16.0`).
3. No **Event Graph**, conecte:
   - `Event Tick (Delta Seconds)` × (`RPM` × `6.0`) → `Make Rotator (X = resultado, Y = 0, Z = 0)` → **`AddLocalRotation`** com `Target = SM_Conjunto_Girante`.
   - Para equipamentos de eixo vertical (CIL e Espessador), ligue o resultado no pino **`Z (Yaw)`** do `Make Rotator`.

### 7.4 Correias transportadoras em movimento (`Panner` no Material)
Para animar a manta de borracha e o minério sobre a correia sem mover geometria:
1. Duplique `M_Equipamento_PBR` para `M_Correia_Movimento` (em `/Game/PlantaMineracao/Materials/Master/`).
2. No grafo do material, adicione um nó **`TextureCoordinate`** e conecte-o na entrada `Coordinate` de um nó **`Panner`** (atalho: segure `P` e clique).
3. Conecte a saída do `Panner` nas entradas `UVs` de `BaseColorMap`, `ORM_Map` e `NormalMap`.
4. Para controlar a velocidade via Material Instance, multiplique um nó `Time` por `VectorParameter` (ou dois `ScalarParameter`: `SpeedU`, `SpeedV`) somando ao `TextureCoordinate`, ou defina diretamente `Speed X` / `Speed Y` no `Panner`:
   - **Cálculo prático:** `Speed = Velocidade_Correia (m/s) ÷ Comprimento_1_Tile_UV (m)`. Exemplo: correia a `1,8 m/s` com textura repetindo a cada `2,0 m` → **`Speed = 0.90`** (inverta o sinal para `-0.90` se a manta correr ao contrário).
5. Crie `MI_Correia_Manta` e `MI_Correia_Minerio` a partir de `M_Correia_Movimento` e aplique aos slots da manta e do fluxo de minério.

**Documentação oficial Epic:**
- [URotatingMovementComponent API Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/GameFramework/URotatingMovementComponent)
- [Blueprints Visual Scripting](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine)
- [Coordinates Material Expressions (Panner / TextureCoordinate)](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinates-material-expressions)

---

## 8. Terreno (Landscape vs. Malha Exportada) e Materiais Quixel/Fab

### 8.1 Landscape nativo vs. malha exportada do Blender
Use uma estratégia híbrida:
- **Terreno nativo (`Landscape`) para o pátio geral e entorno da mina:**
  1. Troque o modo do editor para **Landscape Mode** (`Shift + 2`) > aba **Manage > New**.
  2. Dimensões sugeridas para pátio industrial + horizonte (~500 × 500 m): `Scale = (100, 100, 100)`, `Section Size = 63×63 Quads`, `Sections Per Component = 1×1`, `Number of Components = 8×8` (total `505 × 505` vértices) e clique em **Create**.
  3. Na aba **Sculpt**, use a ferramenta **Flatten** na cota `Z = 0.0` (ou nos patamares da planta) sob todas as fundações/sapatas, e **Sculpt/Erosion** apenas nas bordas e morros distantes.
- **Malha exportada (`Static Mesh`) para volumes de engenharia do projeto:**
  - Mantenha a **pilha pulmão (`pilha.py`)** e a **barragem de rejeitos (`barragem.py`)** como `Static Meshes` importados do FBX, assentados sobre áreas planas (`Flatten`) do `Landscape` para preservar exatamente os taludes, a galeria de retomada, a manta PEAD e os leques da praia.

### 8.2 Materiais de cascalho/terra via Fab (Quixel Megascans) e licenças
1. Abra o **Fab Plugin** integrado à Unreal em **Window > Fab** (ou pelo botão **Fab** no Content Drawer; em UE 5.3/5.4 instale antes pela Biblioteca do Epic Games Launcher).
2. Pesquise por superfícies Quixel Megascans (`Gravel`, `Compacted Dirt`, `Laterite Soil`, `Crushed Rock`) e faça o download na resolução **Medium (2K)** — mantém nitidez sem estourar os 8 GB de VRAM da RTX 5060.
3. No material do Landscape (`M_Terreno_Mina`), combine 3 a 4 camadas (`Laterita`, `Cascalho`, `Terra_Compactada`, `Concreto_Patio`) usando nós `LandscapeLayerBlend` e `LandscapeLayerCoords` (escala `400` a `800` cm por tile) para pintar estradas e pátios diretamente na aba **Landscape > Paint**.
4. **Licenciamento oficial no Fab (verifique sempre na página de cada ativo):**
   - **Creative Commons (CC BY):** gratuita, exigindo atribuição ao autor.
   - **Standard License (Personal vs. Professional):** usada em ativos gratuitos e pagos no Fab (incluindo biblioteca Quixel). O tier **Personal** cobre usuários/empresas com receita bruta comercial anual de **até US$ 100.000** nos últimos 12 meses; acima desse valor, é obrigatório o tier **Professional**. Ativos com tag *NoAI* não utilizam Creative Commons e seguem exclusivamente a Standard License.

**Documentação oficial Epic:**
- [Landscape Outdoor Terrain](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-outdoor-terrain-in-unreal-engine)
- [Fab Plugin for Unreal Engine](https://dev.epicgames.com/documentation/en-us/fab/fab-plugin-for-unreal-engine)
- [Licenses and Pricing in Fab](https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing)

---

## 9. Câmeras, Render (Movie Render Queue) e Tour em Primeira Pessoa

### 9.1 Render de imagens e vídeo com Sequencer + Movie Render Queue
1. Habilite o plugin **Movie Render Queue** em **Edit > Plugins** e reinicie o editor.
2. Crie um **Level Sequence** em `/Game/PlantaMineracao/Sequences/` (`Botão direito > Cinematics > Level Sequence`, nome `LS_Planta_Apresentacao`) e abra-o no **Sequencer**.
3. Clique no ícone de câmera do Sequencer para criar um **Cine Camera Actor** (`Lens Settings > Focal Length = 28–35 mm` para vistas gerais da planta; `50–85 mm` para closes de equipamentos; `Current Aperture = 5.6` a `8.0` para nitidez industrial).
4. Defina a taxa em **30 fps** (ou **24 fps**), adicione keyframes de `Transform` na câmera e salve o Sequence.
5. Abra **Window > Cinematics > Movie Render Queue**, clique em **+ Render** e selecione `LS_Planta_Apresentacao`.
6. Clique em **Unsaved Config** e adicione/ajuste os módulos abaixo:
   - **Export (`PNG Sequence` ou `EXR Sequence`):** prefira **PNG Sequence** (1920×1080 para vídeo; 3840×2160 para imagens estáticas) — permite retomar caso interrompa e evita perda de compressão antes da edição final.
   - **Anti-Aliasing:**
     - `Spatial Sample Count = 1`
     - `Temporal Sample Count = 8` (vídeo) ou `16` (stills/alta qualidade — suaviza peças girantes, `Panner` das correias e ruído do Lumen)
     - `Override Anti Aliasing = True`, `Anti-Aliasing Method = None` (quando `Spatial × Temporal ≥ 8`)
     - `Use Camera Cut for Warm Up = True` e **`Engine Warm Up Count = 48`** frames (evita estouro de exposição, nuvens ou `Panner` "pulando" no frame 0).
   - **Console Variables (opcional para qualidade extra na RTX 5060 8 GB):**
     - `r.Lumen.FinalGather.Quality 2`
     - `r.Lumen.Reflections.Quality 2`
     - `r.ScreenPercentage 100`
     - *Se renderizar em 4K e faltar VRAM:* adicione o módulo **High Resolution** com `Tile Count = 2` e `Overlap Ratio = 0.1` (divide o quadro em ladrilhos dentro dos 8 GB).
7. Clique em **Accept** e depois em **Render (Local)**.

### 9.2 Tour interativo em primeira pessoa
1. No Content Drawer, clique em **+ Add > Add Feature or Content Pack > First Person > Add to Project**.
2. Abra **Window > World Settings** e em **GameMode Override** selecione `BP_FirstPersonGameMode`.
3. *(Opcional)* Para tour técnico sem braços/arma na tela, abra `BP_FirstPersonCharacter`, oculte a malha de braços (`Visible = False`) e mantenha a `FirstPersonCamera` a `~165 cm` do piso (compatível com o operador de `1,75 m` do projeto).
4. Arraste um ator **Player Start** (`Place Actors > Basic`) para o pátio ou uma passarela com colisão configurada (`Z = +100 cm` acima do piso).
5. Pressione **Alt + P** (*Play in Editor*) para caminhar com `WASD`, olhar com o mouse e inspecionar escadas, plataformas e equipamentos em escala real.

**Documentação oficial Epic:**
- [Sequencer Movie Tool Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-sequencer-movie-tool-overview)
- [Rendering High Quality Frames with Movie Render Queue](https://dev.epicgames.com/documentation/en-us/unreal-engine/rendering-high-quality-frames-with-movie-render-queue-in-unreal-engine)
- [Cinematic Rendering Export Formats](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-rendering-export-formats-in-unreal-engine)
- [First Person Template](https://dev.epicgames.com/documentation/en-us/unreal-engine/first-person-template-in-unreal-engine)

---

## 10. Checklist de Problemas Comuns

| Problema observado | Causa mais provável | Correção imediata |
|---|---|---|
| **Equipamento 100× maior ou 100× menor** | `Apply Unit` ou `Apply Scalings` incorreto no export FBX do Blender, ou escala diferente de `1.0` na importação. | Reexportar do Blender com `Scale = 1.00`, `Apply Scalings = FBX Units Scale`, `Apply Unit = ON` e importar com `Uniform Scale = 1.0`. Conferir dimensões no Static Mesh Editor (ex.: tambor do moinho `Ø300 × 500 cm`; tanque CIL `Ø600 × 700 cm`). |
| **Faces invisíveis (normais invertidas) ou sombreamento "estufado"** | Escala negativa em algum objeto no Blender, `Smoothing = Normals Only` no FBX, ou Normal Map em padrão OpenGL sem inversão do verde. | No Blender, aplicar `Ctrl+A > Scale`, recalcular normais (`Shift+N`) e exportar com `Smoothing = Face` + `Tangent Space = ON`. Na Unreal, importar com `Import Normals and Tangents` e marcar **`Flip Green Channel = True`** em todas as texturas `_N`. |
| **Peça girante orbita fora do eixo (pivô deslocado)** | `Combine Meshes = ON` ou `Transform Vertex to Absolute / Bake Pivot` ativado na importação, ou `Apply Transform = ON` no Blender. | Reimportar com `Combine Meshes = OFF` e `Bake Pivot / Transform Vertex to Absolute = OFF`, mantendo `Apply Transform = OFF` no Blender. Conferir o gizmo de pivô no Static Mesh Editor. |
| **Texturas lavadas, plástico brilhante ou metal fosco errado** | `sRGB` deixado **`ON`** em mapas de dados (`_ORM`, `_R`, `_M`, `_AO`) ou `Sampler Type` incompatível no Material Master. | Abrir todas as texturas de dados na *Property Matrix*, definir `sRGB = OFF` e `Compression Settings = Masks (no sRGB)` (`Normalmap` para `_N`). Conferir se `ORM_Map` usa `Sampler Type = Masks` no Master Material. |
| **Avisos de "Overlapping Lightmap UVs" ou manchas pretas no bake** | Projeto ainda com *Static Lighting* ativo sem canal UV1 de lightmap gerado. | Se usar **Lumen** (padrão deste guia), desmarque `Project Settings > Rendering > Allow Static Lighting`. Se precisar de iluminação estática (Lightmass), habilite `Generate Lightmap UVs = True` na importação, defina `Lightmap Coordinate Index = 1` e `Min Lightmap Resolution = 128` a `512` no Static Mesh Editor. |
| **Aviso "Texture Streaming Pool Over Budget" ou travamentos na RTX 5060 8 GB** | Texturas 4K/8K excessivas (ex.: Megascans em High/Raw) ou VSM consumindo VRAM demais. | Fixar `r.Streaming.PoolSize=3000` e `r.Shadow.Virtual.MaxPhysicalPages=2048` no `DefaultEngine.ini`, limitar `Max Texture Size = 2048` nas texturas de equipamento/terreno e usar `TSR` com `Screen Percentage = 70%` no viewport. |
| **Jogador não consegue entrar em passarelas ou atravessa o chão** | `Auto Generate Collision` gerou um invólucro convexo fechando o vão, ou a malha ficou sem colisão. | No Static Mesh Editor das passarelas/escadas, remover hulls simples (`Collision > Remove Collision`) e definir `Collision Complexity = Use Complex Collision As Simple`. |

**Documentação oficial Epic:**
- [Understanding Lightmapping in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-lightmapping-in-unreal-engine)
- [Generating Lightmap UVs](https://dev.epicgames.com/documentation/en-us/unreal-engine/generating-lightmap-uvs)
- [FBX Static Mesh Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine)
- [Texture Properties in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-properties-in-unreal-engine)
