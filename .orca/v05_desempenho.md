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
