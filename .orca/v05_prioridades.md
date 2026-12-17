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
