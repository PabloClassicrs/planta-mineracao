Projeto: D:\Projetos\planta-mineracao (Git, trabalhe nesta pasta, sem worktree). Você é o ÚNICO que escreve scripts e roda o Blender. O coordenador (Claude) só revisa imagens/código e faz os commits — NÃO faça git commit.

CONTEXTO
- Moinho de bolas atual (blockout v02): scripts/v02/moinho.py + scripts/v02/acabamentos.py, montados por scripts/v02/montar.py. Referência visual: moinho_v02.png. Tambor L=5 m, D=3 m, eixo em X.
- "planta.blend" é uma PASTA. NÃO apague nem sobrescreva nada v01/v02 (planta_v01*, planta_v02*, *_v01.png, *_v02.png, scripts/v02/).
- Blender 5.3 por linha de comando, sem MCP. Executável: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python <script>

OBJETIVO DA RODADA 1
Criar scripts/moinho/moinho.py (novo, autocontido, cena vazia) que modela um moinho de bolas realista 3 x 5 m (D interno ~3 m, comprimento do casco 5 m), centrado na origem, eixo em X, e salva equipamentos/moinho.blend.

Peças obrigatórias, com proporções de moinho real:
1. Casco cilíndrico com chapa de espessura real, flanges de união parafusados (anel de parafusos com cabeça sextavada + porca, ~32-48 por flange), boca de visita (manhole) parafusada.
2. Tampas (cabeças) de alimentação e descarga, levemente cônicas, parafusadas ao casco.
3. Munhões (trunnions) ocos saindo das tampas, com bocal de alimentação (chute) e trommel/boca de descarga.
4. Mancais de munhão em pedestais (caixa do mancal com tampa parafusada) sobre pedestais de concreto.
5. Coroa dentada (girth gear) com dentes modelados de verdade, parafusada a um flange do casco, perto da descarga, com protetor (guarda) de chapa parcial.
6. Pinhão engrenando com a coroa (dentes casados, sem interpenetração; distância entre centros coerente), eixo do pinhão com 2 mancais próprios.
7. Acoplamento pinhão-redutor, redutor (carcaça com nervuras, eixo de entrada/saída), acoplamento redutor-motor, motor elétrico (carcaça aletada, caixa de ligação, pés).
8. Base: blocos de concreto para mancais e skid/base metálica para pinhão-redutor-motor, chumbadores visíveis.
9. Plataforma de manutenção ao longo de um lado (estrutura metálica, piso em grade), escada com degraus e guarda-corpo (corrimão, travessa intermediária, rodapé) seguindo norma (~1,1 m).

Regras de modelagem:
- Conjunto girante SEPARADO: tudo que gira (casco, tampas, munhões, coroa, parafusos do casco) como filhos de um Empty "Conjunto_Girante" na coleção "Girante"; o resto em coleções "Fixo", "Acionamento", "Base", "Plataforma". Girar o Empty em X não pode mover nada fixo.
- Bevel em todas as arestas visíveis (modificador Bevel, largura proporcional ao tamanho, limit angle, harden normals/shade auto smooth). Nada de arestas vivas de cubo.
- Nenhuma peça flutuando nem atravessando outra (exceto encaixes intencionais tipo eixo dentro de furo). Escreva um teste de verificação no script (bounding/contato) e imprima o relatório.
- Materiais PBR (Principled) plausíveis: aço pintado (cor industrial com rugosidade ~0.4-0.5 e leve variação por noise), aço usinado nas engrenagens/eixos, concreto com textura procedural, grade galvanizada, amarelo segurança só em guarda-corpo/protetor. Evite cores chapadas de cartoon.
- Uma figura humana de escala (1,75 m) ao lado.

RENDERS (obrigatório)
Engine Cycles (ou EEVEE se Cycles for lento demais; diga qual usou), iluminação HDRI/sky + sol, sombra no chão, chão neutro. 1920x1080. Salve 6 PNG em renders/r01/:
 01_geral.png (3/4 perspectiva), 02_frente.png, 03_lado.png, 04_topo.png, 05_close_coroa_pinhao.png, 06_close_plataforma_mancal.png.
Se possível, script de render separado (scripts/moinho/render.py) que abre equipamentos/moinho.blend e recebe a pasta de saída como argumento, para reusar nas próximas rodadas.

ENTREGA (worker_done)
- Lista de arquivos criados, comando exato rodado, tempo de render, engine, saída do teste de verificação (flutuação/interpenetração), e qualquer limitação conhecida.
- Não espere minha aprovação no meio: rode tudo até ter o .blend e os 6 renders. Se o Blender falhar, corrija e rode de novo.
