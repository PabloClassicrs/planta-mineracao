# v05 desempenho (continuação; outro agente começou e parou por cota)

Antes de começar, leia o que já existe em scripts/v05/ e renders/v05/ e continue a partir daí; não recomece do zero se o que existe estiver correto. Rode o Blender com: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python <script>. Não faça commit; avise ao terminar.

# v05 — Item 1: desempenho (planta_v05 em cópia)

Regras:
- A v04 está FECHADA (tag v04). Não altere planta.blend/planta_v0[1-4].blend nem scripts/v0[1-4].
- Trabalhe em scripts/v05/ e planta.blend/planta_v05.blend.
- Cenário, chão, céu e luz vão para a Unreal: não gaste tempo neles. O terreno pode ficar simples.

1. MEDIR ANTES, sobre uma cópia da v04 (planta_v05 = cópia exata da v04 no início). Escreva renders/v05/desempenho.md, contando:
   - objetos por tipo;
   - malhas únicas versus usuários;
   - triângulos totais e por equipamento (top 15);
   - modificadores por tipo (e quantos são Bevel/Array/Boolean/Subsurf);
   - materiais;
   - tamanho do .blend.
2. OTIMIZAR com scripts/v05/otimizar.py, reaproveitável e com uma função pública otimizar_equipamento(raiz) que o exportador da Unreal também vai usar:
   - aplique os modificadores (ou troque Bevel caro por bevel aplicado com poucos segmentos);
   - compartilhe malhas idênticas (parafusos, porcas, roletes, grades, flanges, pessoas) como linked duplicates, detectando por hash de geometria;
   - una as peças pequenas ESTÁTICAS por equipamento e por material;
   - mantenha SEPARADAS e com pivô intacto as peças móveis (Conjunto_Girante, agitadores, ponte/rastelos do espessador, volantes, tambores de correia) e os Empties CX_* e CAM_*;
   - remova geometria invisível/interna óbvia, se for barato.
3. MEDIR DEPOIS, com a mesma tabela lado a lado.
   - Meta: navegação fluida no modo Sólido, ou seja, objetos visíveis < ~3.000 e triângulos o mais baixo possível sem perda visual.
   - Meça também o tempo de abrir o arquivo e o de um redraw em modo Sólido, se possível em background (senão, diga que não foi possível).
4. CONFERIR:
   - render 01 e 06 da v05 versus v04 (sem diferença visual relevante);
   - peças móveis giram em torno do eixo certo (gire o Empty 30° e compare as bbox);
   - ligações CX continuam no lugar.
Ao final, a planta_v05 deve ser regenerável: montar (dos equipamentos) → otimizar. Quando os equipamentos r04 chegarem, eu peço a remontagem.

# v05 — prioridades do usuário (valem acima da spec anterior)

Objetivo: planta COMPLETA, navegação fluida e qualidade visual mantida. Otimize JUNTANDO objetos, não removendo detalhe visível.

PODE reduzir:
- bevel e número de lados em parafusos, porcas e tubos finos;
- faces ocultas ou enterradas;
- peças internas invisíveis;
- variedade de pedras (pilha/correias podem compartilhar poucas pedras instanciadas).

NÃO reduza: silhueta, dentes da coroa, escadas, guarda-corpos, grades, motores, tubulação, cores. Nenhum parafuso visível some; só fica mais leve.

Organização da planta_v05:
- Uma coleção por equipamento (Moega, Britador, Peneira, CT01..CT04, Pilha, Moinho, Caixa_Bombas, Ciclones, CIL1..CIL6, Espessador, Agua_Processo, Barragem, Tubulacoes, Civil), para ligar e desligar na outliner.
- Terreno: plano liso, material marrom simples sem textura (Base Color ~#6B5A45, Roughness 0.9), com diffuse_color igual.
- Interior dos tanques CIL (eixo, impelidores, chicanas, peneira interna) numa coleção separada "CIL_Interior", DESLIGADA por padrão (exclude no view layer e hide_render). A tampa e a ponte ficam visíveis.
- As peças móveis continuam separadas e com pivô no eixo.

PROVA OBRIGATÓRIA: renders lado a lado, v04 à esquerda e v05 à direita, mesma câmera, mesma luz, 1920×1080, de:
- moinho;
- ciclones;
- CIL (com a coleção interior ligada só para esse render, se ela fizer diferença).
Faça cada um em duas distâncias: média (~15 m) e de perto (~3 m da peça). Grave em renders/v05/comparacao_<equip>_<dist>.png. Se a diferença for perceptível a 3 m, refaça a otimização desse equipamento.

META: < 1.500 objetos. Se não alcançar sem perder qualidade, priorize a qualidade e informe o número alcançado.

Relatório renders/v05/desempenho.md, com a tabela antes e depois:
- objetos;
- malhas únicas;
- triângulos;
- modificadores;
- materiais;
- MB;
- tempo de abertura.

O exportador Unreal do moinho vai usar otimizar_equipamento(); mantenha a função pública.

Os equipamentos r04 já estão commitados (3f1fac5). Monte a planta_v05 a partir deles (montagem da v04 → otimizar). Outro worker exporta o moinho chamando otimizar_equipamento(raiz); mantenha essa assinatura.
