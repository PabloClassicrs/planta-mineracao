FASE 2 — PLANTA v04 REALISTA. Projeto D:\Projetos\planta-mineracao (nesta pasta). Não faça git commit. NÃO toque em v01/v02/v03 (arquivos, scripts, renders) nem em scripts/lib (só leitura; outro Codex pode estar ajustando VALORES de materiais da lib e o moinho em paralelo — isso é esperado). Não edite os scripts dos equipamentos.

OBJETIVO: scripts/v04/montar.py (+ módulos que precisar em scripts/v04/) que, a partir de cena vazia, APPENDA (bpy.data.libraries.load, link=False) as coleções de cada equipamentos/<nome>.blend — moega, britador, peneira, pilha, moinho, caixa_bombas, ciclones, tanque_cil (6x), espessador, barragem — posiciona tudo, liga os fluxos e salva planta.blend/planta_v04.blend. O script tem de ser reexecutável: quando um equipamento for revisado depois, basta rodar de novo. Correias: importe a função de scripts/equipamentos/correia.py. Tanques CIL: appende uma vez e duplique (ou chame a função paramétrica).

LAYOUT (fluxo principal no +X, como v03, mas reespaçado para os envelopes reais; reporte as posições finais):
moega → correia → britador → correia → peneira → correia → pilha (topo) → galeria/correia de retomada → chute de alimentação do moinho → moinho → descarga → caixa de polpa (fosso) → bombas → topo da torre de ciclones (CX_alimentacao) → UNDERFLOW (grosso) volta por calha/tubo com caimento ao CX de retorno no chute do moinho; OVERFLOW (fino) → CX_entrada do CIL 1 → cascata por gravidade CIL1→…→CIL6 (cada tanque ≥0,15 m mais baixo que o anterior, ou launders com caimento; ajuste Z das bases com pedestais) → CIL6 → alimentação do espessador → underflow do espessador → tubulação de rejeito até CX_entrada da barragem; água recuperada da barragem → tubo de volta à caixa de polpa (CX_agua). 
- Use os CX_ de cada .blend como pontos de ligação (posição e diâmetro). Desníveis: use cotas de implantação (pedestais/aterros de concreto) e correias inclinadas ≤18° para vencer as diferenças reportadas pelos workers (britagem 2,13 m e 3,49 m).
- Tubos: helper da lib; suportes/pipe racks a cada ≤4 m de vão, nada flutuando; curvas nas mudanças de direção; flanges nas conexões; gravidade só desce. Cores por serviço, sutis e realistas (polpa = aço pintado cinza, rejeito = PEAD preto, água = azul-claro pintado); etiqueta pequena de sentido de fluxo opcional.
- Espaço de circulação ≥2 m entre equipamentos; vias de acesso de terra/cascalho ligando as áreas.

TERRENO: proporcional ao envelope da planta + ~10 m de margem por lado. Piso de cascalho/terra compactada procedural realista (variação de cor, marcas de pneu), lajes de concreto sob as áreas de equipamentos, valetas de drenagem simples. Sem mudar a escala dos equipamentos.

VERIFICAÇÃO: rode a verificação da lib na planta inteira (sem apoio, abaixo do piso, interseções entre equipamentos/tubos/correias) e uma checagem de que cada ligação de fluxo encosta no CX de origem e destino (erro < 5 mm). Reporte a tabela.

RENDERS (8, Cycles OptiX, 1920x1080, mesmo céu/sol da lib, sem figura humana obrigatória mas com algumas para escala): renders/v04/ 01_isometrica_geral, 02_topo, 03_aerea_britagem, 04_aerea_moagem_ciclones, 05_close_circuito_moagem, 06_cil, 07_espessador_barragem, 08_perspectiva_baixa (nível do olho, entrada da planta). Fallback CPU só se OptiX falhar 2x.

Entrega worker_done: arquivos, posições dos equipamentos, cotas do circuito, verificação, tempos, limitações.
