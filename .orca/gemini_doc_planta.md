Você só escreve em docs/. Não rode Blender e não altere outros arquivos.

Escreva docs/PLANTA_V04.md, documento de apresentação da planta de beneficiamento de ouro v04, em português, para um leitor que não é engenheiro de processo.

Fontes: renders/v04/relatorio.md (posições e ligações), renders/v04/*.png, renders/<equipamento>/r03/*.png e renders/r06/*.png (moinho), scripts/equipamentos/*.py e scripts/moinho/moinho.py (dimensões e componentes), docs/REVISAO_GEMINI_*.md (contexto).

Estrutura:
1. Resumo da planta (o que ela faz, em 1 parágrafo) e imagem geral (link relativo para renders/v04/01_isometrica_geral.png).
2. Fluxograma do processo em bloco mermaid (flowchart LR), incluindo underflow voltando ao moinho e água recuperada da barragem.
3. Tabela geral: equipamento, quantidade, função, posição X/Y/Z, dimensões aproximadas.
4. Uma seção por equipamento (moega, britador, peneira, correias CT01–CT04, pilha, moinho, caixa de bombas, hidrociclones, tanques CIL 1–6, espessador, barragem): função, principais componentes modelados, dimensões, entradas e saídas (de onde vem, para onde vai), imagem (link relativo para o 01_geral do equipamento).
5. Tabela das 20 ligações do circuito em linguagem simples.
6. Limitações conhecidas (itens adiados: reagentes, ADR, elétrica, drenagem segregada, britagem secundária, detox) e arquivos para abrir no Blender (planta.blend/planta_v04.blend).

Use só dados presentes nas fontes; quando estimar, escreva "aprox.". Ao fim, informe o caminho do arquivo.
