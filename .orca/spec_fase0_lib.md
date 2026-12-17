FASE 0 — biblioteca comum + polimento final do moinho (r04). O usuário aprovou o moinho r03. Próximo objetivo do projeto: TODOS os equipamentos da planta realistas no mesmo padrão do moinho, depois juntar tudo numa planta v04 realista. Outros workers Codex vão modelar os demais equipamentos EM PARALELO usando a biblioteca que você criar agora, então ela precisa ser estável e documentada. Não faça git commit.

1. Crie scripts/lib/realista.py (importável via sys.path a partir de qualquer script em scripts/equipamentos/), extraindo e generalizando o que já funciona em scripts/moinho/moinho.py e render.py:
   - reset de cena; criação de coleções; helpers de primitivas (caixa, cilindro, cone, tubo entre 2 pontos, perfil I/H/U/cantoneira, chapa, parafuso sextavado+porca, anel de parafusos, flange, grade de piso, guarda-corpo com corrimão/travessa/rodapé 150 mm, escada com degraus e corrimão, escada marinheiro com gaiola).
   - bevel padrão (modificador + harden normals / smooth by angle).
   - biblioteca de materiais PBR procedurais com os MESMOS nomes/cores do moinho r03: aço pintado azul, cinza grafite, cinza-azulado, verde motor, amarelo segurança envelhecido (guarda/corrimão), aço usinado, galvanizado/grade, concreto, borracha, poliuretano/emborrachado (revestimentos), polpa/água turva, minério (pilha), sujeira de minério SUTIL (corrija: no r03 a sujeira em close parecia manchas grandes de ferrugem; deixe fina e de baixo contraste).
   - verificação genérica: peças sem apoio (caminho até o solo), abaixo do piso, interseções por BVH entre coleções, relatório impresso; função de checagem de folga entre duas coleções.
   - conexões: função conexao(nome, posição, direção, diâmetro) que cria um Empty "CX_<nome>" (custom props: tipo=polpa|sólidos|água|ar, diametro_m, direcao) para a integração da planta ligar tubos/correias depois.
   - render: script genérico scripts/lib/render_equip.py -- <arquivo.blend> <pasta_saida> que enquadra pelo bounding box e gera 6 PNG 1920x1080 (01_geral 3/4, 02_frente, 03_lado, 04_topo, 05_close_a, 06_close_b; closes por Empties "CAM_close_a"/"CAM_close_b" se existirem no .blend), Cycles OptiX GPU com fallback CUDA→CPU, denoise, figura humana de escala 1,75 m incluída automaticamente, mesmo céu/sol/chão neutro do moinho.
   - Documente em scripts/lib/LEIAME.md: API, convenções (metros, origem no centro da base do equipamento em Z=0, fluxo principal no +X, nomes de coleções, CX_ conexões, peças girantes sob Empty próprio), comandos de execução.
2. Refaça scripts/moinho/moinho.py para usar a lib (resultado visual igual ao r03) e aplique o polimento r04:
   - sujeira sutil (ver acima);
   - tubos de lubrificação: hoje formam uma "cerca" de postes baixos em volta da base do acionamento (01_geral, 04_topo). Passe-os rente à base metálica/pedestais (presos por abraçadeiras) ou numa canaleta no piso, sem bloquear a circulação;
   - adicione Empties CX_ para: alimentação (chute), retorno de underflow (no chute), descarga de polpa (flange inferior da caixa de descarga), rejeito (saída frontal), e CAM_close_a/b nas posições dos closes atuais.
   - renders em renders/r04/ com scripts/lib/render_equip.py.
3. Teste: rode a lib num equipamento mínimo de exemplo (scripts/equipamentos/_exemplo.py) para provar que outro worker consegue usar só a lib + LEIAME.

Entrega worker_done: arquivos, comandos, tempo de render, verificação do moinho r04, e confirmação de que a API está congelada (outros workers vão depender dela; depois disso só adicione funções, não mude assinaturas).
