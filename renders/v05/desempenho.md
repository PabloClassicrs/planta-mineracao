# Planta v05 · desempenho

A primeira coluna é a cópia exata da tag v04 (blob Git `d8ea383672bed91cc12874052174d5abb290919a`), equipamentos r03. A segunda é a planta_v05 remontada com os equipamentos r04 (commit 3f1fac5) pela montagem da v04, antes de otimizar. A terceira é a planta_v05 final, depois de `otimizar.py`. Cada medição usou Blender 5.3 em processo separado, abrindo o arquivo sem a interface. O tempo é de uma execução e depende do cache e da carga da máquina. O modo background não tem viewport, então não foi possível medir o redraw do modo Sólido. A contagem de visíveis inclui Empties, câmeras e luz. A contagem total inclui o interior dos tanques, que fica desligado.

| Indicador | v04 em cópia | v05 montada (r04, sem otimizar) | v05 otimizada |
|---|---:|---:|---:|
| Objetos totais | 61.639 | 61.784 | 1.436 |
| Visíveis | 61.639 | 61.784 | 1.406 |
| CAMERA | 8 | 8 | 8 |
| EMPTY | 501 | 501 | 501 |
| LIGHT | 1 | 1 | 1 |
| MESH | 61.129 | 61.274 | 926 |
| Malhas únicas | 5.404 | 5.422 | 442 |
| Usuários de malha | 61.129 | 61.274 | 926 |
| Objetos com malha compartilhada | 58.239 | 58.382 | 558 |
| Triângulos avaliados | 18.996.651 | 19.025.935 | 17.013.391 |
| Modificadores | 60.968 | 61.113 | 0 |
| BEVEL | 60.958 | 61.103 | 0 |
| ARRAY | 0 | 0 | 0 |
| BOOLEAN | 0 | 0 | 0 |
| SUBSURF | 0 | 0 | 0 |
| SOLIDIFY | 10 | 10 | 0 |
| Materiais | 188 | 188 | 188 |
| Materiais usados | 188 | 188 | 188 |
| Arquivo em MB | 48,247 | 48,169 | 162,005 |
| Abertura em segundos | 6,182 | 6,182 | 0,990 |

O arquivo fica maior em disco porque a geometria dos modificadores passa a ser gravada. Em relação à montagem r04 sem otimizar, os objetos visíveis caem 97.7% e os triângulos 10.6%. Os triângulos somam, para cada face, o número de cantos menos dois, em cada instância avaliada.

## Quinze equipamentos com mais triângulos (montagem r04)

| Indicador | v04 em cópia | v05 montada (r04, sem otimizar) | v05 otimizada |
|---|---:|---:|---:|
| ciclones | 1.750.828 | 1.750.828 | 1.750.828 |
| moinho | 1.714.580 | 1.743.124 | 1.743.124 |
| pilha | 1.388.826 | 1.388.826 | 1.266.138 |
| espessador | 1.188.624 | 1.188.624 | 823.824 |
| caixa_bombas | 1.107.880 | 1.107.880 | 789.736 |
| barragem | 1.015.421 | 1.016.161 | 870.561 |
| CT04 | 970.016 | 970.016 | 921.824 |
| CIL6 | 862.768 | 862.768 | 862.768 |
| peneira | 835.064 | 835.064 | 646.104 |
| CIL1 | 797.264 | 797.264 | 797.264 |
| CIL2 | 797.264 | 797.264 | 797.264 |
| CIL3 | 797.264 | 797.264 | 797.264 |
| CIL4 | 797.264 | 797.264 | 797.264 |
| CIL5 | 797.264 | 797.264 | 797.264 |
| CT02 | 711.240 | 711.240 | 617.160 |

## Geometria e organização

O processamento identificou 4.382 geometrias de origem por hash. Os lotes estáticos usam equipamento e material. Cada grupo rígido conserva o Empty pai, com materiais por face. As malhas finais com mesma topologia e materiais passam por comparação das coordenadas locais com tolerância de 0,035 mm. Houve 484 reutilizações (linked duplicates). Todas as 61.274 peças de origem entraram nos lotes. Os microchanfros de até 3 mm foram simplificados apenas nas fixações fora do moinho, dos ciclones e dos CIL. Nos três equipamentos de prova, os modificadores foram incorporados integralmente após revisão dos brilhos nas fixações a 3 m.

A Outliner tem uma coleção por equipamento, as quatro correias, Tubulacoes e Civil. O piso marrom liso (#6B5A45, rugosidade 0,9, diffuse_color igual) preserva os recortes dos fossos. CIL_Interior reúne os eixos internos, impelidores, chicanas e cestas de peneiramento. Está excluída da camada e oculta no render. Para inspecionar, habilite as duas opções. Os acionamentos, as tampas e as pontes ficam à vista.

## Verificações

Os 77 CX e os 45 CAM conservam as matrizes mundiais entre a montagem r04 e a v05 otimizada (a v04 tinha 77 CX). A diferença máxima dos CX foi de 0.000000 mm. Os 379 pais com geometria permanecem independentes. A prova gira efetivamente 305 Empties em 30° no eixo local, mede os extremos mundiais dos vértices antes e depois do giro, na montagem e na versão otimizada, e restaura a posição. A ponte do espessador é fixa e fica separada do eixo dos raspadores.

| Conjunto | Eixo | Quantidade | Δ máximo em repouso (mm) | Δ máximo a 30° (mm) |
|---|---|---:|---:|---:|
| Moinho | X | 1 | 0.0000 | 0.0000 |
| Agitadores | Z | 6 | 0.0000 | 0.0010 |
| Rastelos | Z | 1 | 0.0005 | 0.0153 |
| Britador | Y | 2 | 0.0000 | 0.0000 |
| Tambores | Z | 10 | 0.0001 | 0.0076 |
| Roletes | Z | 285 | 0.0153 | 0.0153 |

## Provas visuais

Cada par usa a mesma câmera, luz solar e céu, com o equipamento isolado e o interior do CIL ligado. Cada fonte é um render Cycles OptiX de 1920 × 1080. O painel de 1920 × 1080 junta os dois recortes centrais de 960 × 1080, sem reamostragem. A diferença média absoluta dos canais RGB é medida antes das legendas. O ruído de amostragem e as coordenadas locais das texturas procedurais podem mudar entre lotes.

Os pares `comparacao_<equip>_<dist>.png` são a prova pedida (v04 à esquerda, v05 à direita). Neles aparecem também as mudanças intencionais dos equipamentos r04: amarelo RAL saturado, concreto com juntas e guarda-corpos. Para isolar a otimização, os pares `comparacao_<equip>_<dist>_r04.png` mostram a mesma montagem r04 sem otimizar à esquerda e otimizada à direita.

| Vista | Distância | v04 × v05: erro médio RGB em 255 | r04 sem otimizar × v05: erro médio RGB em 255 |
|---|---:|---:|---:|
| moinho | 15 m | [3.11](comparacao_moinho_media.png) | [0.49](comparacao_moinho_media_r04.png) |
| moinho | 3 m | [13.96](comparacao_moinho_perto.png) | [1.12](comparacao_moinho_perto_r04.png) |
| ciclones | 15 m | [0.55](comparacao_ciclones_media.png) | [0.35](comparacao_ciclones_media_r04.png) |
| ciclones | 3 m | [1.72](comparacao_ciclones_perto.png) | [1.53](comparacao_ciclones_perto_r04.png) |
| cil | 15 m | [0.44](comparacao_cil_media.png) | [0.30](comparacao_cil_media_r04.png) |
| cil | 3 m | [2.22](comparacao_cil_perto.png) | [1.74](comparacao_cil_perto_r04.png) |

As vistas [01](01_isometrica_geral.png) e [06](06_cil.png) mostram a planta com o piso simplificado e o interior desligado. A mudança do piso é intencional.

## Regeneração

Execute na raiz do repositório, com `blender` = `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1`. `montar.py` usa os equipamentos de `equipamentos/` e a montagem da v04 em memória, gravando só na v05.

```powershell
blender --python scripts/v05/montar.py
blender --python scripts/v05/medir.py -- montada
Copy-Item planta.blend/planta_v05.blend .orca/tmp/v05base.blend
blender --python scripts/v05/otimizar.py
blender --python scripts/v05/medir.py -- depois
blender --python scripts/v05/render.py
blender --python scripts/v05/comparar.py -- 04
blender --python scripts/v05/comparar.py -- base
blender --python scripts/v05/comparar.py -- 05
python scripts/v05/relatorio.py
```

`antes.json` é a medição da cópia da tag v04 e não precisa ser refeita. A cópia em `.orca/tmp/v05base.blend` só serve para a prova `_r04`.

Para o exportador, importe `otimizar_equipamento(raiz)` de `scripts/v05/otimizar.py` numa cena de trabalho. A função aceita uma coleção, o nome de uma coleção ou um objeto pai. Ela substitui em memória as malhas procedurais da hierarquia e devolve estatísticas. Não salva arquivos nem reorganiza a cena.
