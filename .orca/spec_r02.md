RODADA 2 do moinho (r01 já está commitada). Edite scripts/moinho/moinho.py e render.py, regenere equipamentos/moinho.blend e os 6 renders em renders/r02/ (mesmos nomes e câmeras da r01, para comparar). Não faça git commit. Não apague renders/r01.

Revisão da r01 — corrigir por prioridade:

1. PROTETOR DA COROA (crítico, segurança e realismo): hoje cobre só ~1/4 da coroa (topo/lado direito em 03_lado e 04_topo); o resto da coroa e o engrenamento ficam expostos. Faça um protetor de chapa envolvendo a coroa 360° e o pinhão, bipartido no plano horizontal (metade superior e inferior com flange parafusado), com portas de inspeção, vedação junto ao casco (folga visível de ~20-30 mm, sem tocar o girante) e apoio próprio no piso/base (sem flutuar). Mantenha o close 05 mostrando o engrenamento: use uma porta de inspeção aberta ou um corte (boolean) no protetor só nessa câmera, ou deixe o protetor inferior/superior em coleção separada que o render 05 oculta. Diga qual escolheu.

2. DENTES DA COROA E DO PINHÃO: os dentes são placas retangulares (05_close). Troque por perfil evolvente ou ao menos trapezoidal com topo arredondado e raiz com raio, mesmo módulo nas duas engrenagens, número de dentes coerente (ex.: coroa ~180-220, pinhão ~18-24), largura de face do pinhão ligeiramente maior que a da coroa. Coroa com aro + alma + flange de fixação, bipartida em 2 metades com junta parafusada visível. Re-rode o teste BVH coroa/pinhão e reporte a folga mínima entre dentes.

3. DESCARGA: o trommel está exposto e há duas pernas escuras penduradas sob ele (06_close, à esquerda do pedestal) que não sustentam nada visível — remova ou explique. Adicione a caixa de descarga (capô de chapa que envolve o trommel, com porta de inspeção, saída inferior para polpa/finos e saída frontal para rejeito/pebbles), apoiada no piso, sem tocar o girante. A saída inferior deve terminar num flange voltado para baixo (vai alimentar a caixa de polpa na planta).

4. ALIMENTAÇÃO: o funil está num único pilar fora de eixo e a escada passa colada a esse pilar (02_frente). Faça um suporte de 4 pernas contraventado, ancorado num bloco, e um bico de alimentação estacionário com selo entrando no munhão (folga visível, sem tocar o girante). Garanta que a escada não colida com o suporte (mova a escada se preciso) e que haja 2,1 m de altura livre sobre os degraus.

5. MATERIAIS (ainda com aspecto de brinquedo: tudo no mesmo azul saturado; concreto parece mármore/nuvem):
   - Casco/tampas: azul industrial menos saturado e mais escuro, com variação sutil (noise grande + pequeno), leve sujeira/poeira de minério marrom-acinzentada concentrada na metade inferior e perto do chão (via gradiente Z ou AO/pointiness), desgaste nas arestas de flanges.
   - Mancais, redutor, protetor: separar cores (ex.: cinza grafite nos mancais, redutor em cinza-azulado diferente do casco); motor pode ficar verde/azul padrão de fabricante.
   - Concreto: granulação fina, contraste baixo, levemente mais escuro e mais sujo perto da base; sem manchas grandes tipo mármore.
   - Aço usinado (eixos, dentes): anisotropia/rugosidade ~0.25, não espelhado.
   - Grade galvanizada um pouco mais clara e fosca.

6. PLATAFORMA: conferir rodapé (toe board 100-150 mm) em todo o guarda-corpo, incluindo a escada no patamar; corrimão contínuo na escada; a plataforma deve dar acesso aos dois mancais (lubrificação) — estenda ou adicione patamar se necessário.

Entrega com worker_done: arquivos, comando, tempo de render, saída da verificação (flutuação, interpenetração, folga dos dentes, folga girante/protetor e girante/caixa de descarga e bico de alimentação).

Depois de entregar a r02, faça em seguida a tarefa PLANTA v03 que mandei antes (mensagem "Proxima tarefa: planta v03", spec em .orca/spec_planta_v03.md) como uma entrega separada com seu próprio worker_done.
