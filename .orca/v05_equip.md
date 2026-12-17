# v05 — Item 2: acabamento dos equipamentos (rodada r04)

Regras: edite só scripts/lib (adições ou ajustes de valor; API v1 congelada), scripts/equipamentos/*, scripts/moinho/*, equipamentos/*.blend e renders/<nome>/r04/. NÃO toque em planta.blend/* (v01..v04 congeladas; a v05 é de outro worker). Effort de render: o mesmo da r03. Cenário, céu e luz NÃO importam (vão para a Unreal): não gaste tempo neles.

Ordem (o moinho primeiro, porque a exportação Unreal começa por ele):
1. AMARELO DE SEGURANÇA DE VERDADE.
   - O usuário ainda vê o amarelo fraco.
   - Use RAL 1003/1023 saturado: base color sRGB ~ #F5B800 (linear ~0.91, 0.48, 0.0). Saturação alta, Roughness ~0.5, Metallic 0.
   - Defina também material.diffuse_color (cor de viewport) igual à base color em TODOS os materiais da lib. No modo Sólido do Blender, a cor exibida vem dela; hoje provavelmente está cinza/bege. Faça isso para todas as cores da lib, não só para o amarelo.
   - Confirme imprimindo a base color e a diffuse_color do material amarelo.
2. CONCRETO: juntas de dilatação/serra (sulcos rasos ~10 mm a cada ~3–4 m nos pisos e bases) e marcas de forma (painéis ~1,2 × 2,4 m com leve variação de tom e linhas de junta, furos de tirante) nas faces verticais de bases e pedestais.
   - Pode ser material procedural na lib, por exemplo uma nova função `concreto_formas`, desde que sobreviva ao bake 2K.
   - Prefira geometria só nas juntas grandes.
3. GUARDA-CORPO:
   - na base/pedestal do moinho (bordas com queda > 0,6 m e o lado do acionamento);
   - em todas as plataformas altas de todos os equipamentos que ainda tiverem borda livre.
   Padrão: 1,1 m, travessão intermediário 0,55 m, rodapé 0,15 m, amarelo.
4. CORTE DO TANQUE CIL: render extra renders/tanque_cil/r04/07_corte.png com metade do costado removida (boolean ou clip só para esse render, sem alterar o blend final), mostrando:
   - o eixo descendo da ponte;
   - os dois impelidores dentro da polpa, perto do fundo;
   - as chicanas (baffles) e a peneira interestágio.
   Escreva uma cota de folga impelidor–fundo no relatório.

Entregas por equipamento alterado: 6 renders r04, mais o corte do CIL. Relatório final com:
- a lista do que mudou;
- as CX alteradas, se alguma mudou (evite mudar);
- testes de apoio e interseção.
Avise assim que o MOINHO estiver pronto (mensagem intermediária), sem esperar os demais.
