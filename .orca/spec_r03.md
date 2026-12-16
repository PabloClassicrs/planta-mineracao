RODADA 3 do moinho (r02 commitada). Edite scripts/moinho/moinho.py e render.py, regenere equipamentos/moinho.blend e os 6 renders em renders/r03/ (mesmas câmeras). Não faça git commit. Não apague r01/r02.

A r02 melhorou muito (protetor 360°, caixa de descarga, suporte do funil, materiais). Pendências por prioridade:

1. PLATAFORMA x PROTETOR DA COROA (06_close e 04_topo): o guarda-corpo interno do braço da plataforma junto à descarga encosta/entra no protetor amarelo (travessa superior termina dentro do flange do protetor, ~x da coroa), e no topo o protetor chega até a borda da passarela principal. Garanta folga mínima de 50 mm entre plataforma/guarda-corpo e o protetor, e 100 mm entre qualquer parte da plataforma e o conjunto girante (tampa de descarga). Reporte essas folgas medidas por BVH.
2. RODAPÉ: ainda não aparece na borda frontal do patamar (06_close, borda perto da caixa de descarga) nem nos braços. Rodapé 150 mm em TODAS as bordas livres de piso, inclusive patamar da escada.
3. COROA: no close 05 os dentes ainda parecem placas finas penduradas num disco; falta corpo de aro. Dê ao aro uma espessura radial visível abaixo da raiz (~2,5 × módulo), alma com furos de alívio ou nervuras, flange de fixação parafusado ao flange do casco, e chanfro/bevel pequeno nas faces dos dentes. Shade smooth com auto smooth nos flancos para não parecer facetado.
4. MATERIAIS: a sujeira de minério pedida na r02 não aparece; o casco ainda está limpo demais. Adicione poeira/respingo marrom-acinzentado sutil na metade inferior do casco, na base dos pedestais e no piso em volta da caixa de descarga e do funil (máscara por Z + noise). Protetor amarelo: menos saturado (amarelo segurança RAL 1003 envelhecido), rugosidade ~0.55, leve desgaste nas arestas.
5. DETALHES DE REALISMO (simples, sem exagero):
   - Unidade de lubrificação (skid pequeno com tanque e bomba) no piso perto do mancal de alimentação, com tubos finos (Ø 25-40 mm) indo aos dois mancais do munhão e aos dois mancais do pinhão, apoiados em suportes (nada flutuando).
   - Eletroduto/cabo flexível saindo da caixa de ligação do motor até o piso (ou bandeja de cabos).
   - Plaqueta de identificação no motor e no redutor (retângulo metálico com bevel).
6. Mantenha tudo o que passou na r02 (folgas do girante, engrenamento 192/24, escada livre 2,1 m).

Entrega com worker_done: arquivos, comando, tempo, verificação (flutuação, interpenetração, folgas plataforma/protetor, plataforma/girante, dentes) e lista do que não conseguiu.
