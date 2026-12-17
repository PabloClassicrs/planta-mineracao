# Revisão Independente — Planta Integrada de Beneficiamento de Ouro (v04)

**Escopo revisado:** Imagens `renders/v04/01_isometrica_geral.png` a `08_perspectiva_baixa.png`, relatório técnico `renders/v04/relatorio.md` e dados de verificação `renders/v04/fluxos.json` e `renders/v04/verificacao.json`.  
**Referência de comparação:** Plantas industriais reais de beneficiamento de ouro em circuito britagem → pilha pulmão → moagem de bolas/hidrociclones → lixiviação/adsorção CIL → espessamento → disposição de rejeitos (boas práticas de engenharia mineral e Código Internacional de Manejo de Cianeto — ICMC).

---

## Os 10 Defeitos Prioritários

### 1. Ausência total de bacia de contenção (bund) de cianeto e de passarela contínua nos 6 tanques CIL
- **Imagens:** `06_cil.png`, `01_isometrica_geral.png`, `02_topo.png`, `04_aerea_moagem_ciclones.png`.
- **O que está errado:** Os 6 tanques CIL (`X = 115..165 m`, `Y = 10,0 m`, espaçamento de `10,0 m` centro a centro e vão livre de `2,86 m`) repousam sobre 6 blocos isolados de concreto diretamente sobre o pátio de solo/brita. Não há laje impermeável contínua, nem mureta periférica de contenção, nem piso inclinado com poço de derramamento (*sump*) e bomba de retorno. Além disso, cada tanque tem uma escada marinheiro isolada a partir do chão, sem passarela ligando os topos de `CIL1` a `CIL6`.
- **O que existe na planta real:** Conforme o ICMC e normas ambientais, toda a bateria CIL fica obrigatoriamente dentro de uma bacia de contenção única em concreto armado impermeabilizado (epóxi/revestimento anticorrosivo ou geomembrana sob laje), com volume útil mínimo de **110% do maior tanque** acrescido da lâmina de chuva de projeto, piso com caimento de 1–2% até um *sump* com bomba vertical de polpa retornando ao `CIL1`. No topo, uma passarela metálica contínua interliga os 6 tanques, com torres de escada inclinada nas extremidades para acesso seguro com ferramentas e amostragem.
- **Correção concreta:**
  - Construir uma bacia de contenção contínua de **64,0 m × 15,0 m** (`X = 110..174 m`, `Y = 2,5..17,5 m`), com mureta periférica em concreto de **1,4 m de altura** e **0,30 m de espessura** (capacidade líquida > `1.000 m³`), mantendo internamente os degraus de `0,20 m` apenas nos pedestais circulares dos tanques.
  - Dar caimento de **1,5%** ao piso da bacia até um *sump* de **2,5 m × 2,5 m × 2,0 m** no canto sudeste (`X = 171 m, Y = 4 m`) equipado com bomba vertical de retorno ao `CIL1`.
  - Interligar todas as plataformas superiores (`Z ≈ 8,5–9,5 m`) com passarelas metálicas de **1,2 m de largura** e guarda-corpo de **1,1 m**, substituindo as 6 escadas marinheiro por **2 torres de escada em lances (45°)** nas extremidades (`X = 110 m` e `X = 170 m`).

---

### 2. Eixos e impelidores dos agitadores de CIL2 a CIL6 montados invertidos/projetados acima dos tanques
- **Imagens:** `06_cil.png`, `01_isometrica_geral.png`.
- **O que está errado:** Enquanto o `CIL1` exibe o motoredutor corretamente apoiado sobre a ponte superior com o eixo imerso na polpa, nos tanques **`CIL2`, `CIL3`, `CIL4`, `CIL5` e `CIL6`** o eixo vertical completo (~`6,5–7,5 m` de comprimento) com seus dois estágios de hélices está deslocado/invertido em `+Z`, projetando-se verticalmente para o céu acima do topo dos tanques.
- **O que existe na planta real:** Acima da ponte estrutural dos tanques CIL ficam apenas o motor elétrico, o redutor vertical, o acoplamento e a base de suporte (altura de ~`1,2–1,8 m` acima da passarela). Todo o eixo (`6,0–7,0 m`) e os impelidores axiais ficam totalmente submersos dentro da polpa, com a pá inferior trabalhando próxima ao fundo do tanque para evitar sedimentação de areia e carvão.
- **Correção concreta:**
  - Corrigir a orientação e o deslocamento vertical dos agitadores em `CIL2`–`CIL6` para replicar exatamente a montagem do `CIL1`: base do motoredutor apoiada sobre a ponte em **`Z_ponte + 0,35 m`**, eixo projetado **para baixo (`-Z`) por 6,2 m** no interior de cada tanque, com o impelidor superior a **-3,2 m** e o inferior a **-5,8 m** abaixo da ponte (folga aproximada de **1,0 m** em relação ao fundo interno).

---

### 3. Tubulações de polpa do circuito de moagem/ciclonagem hidraulicamente inviáveis e com roteamento que bloqueia a manutenção
- **Imagens:** `04_aerea_moagem_ciclones.png`, `05_close_circuito_moagem.png`, `06_cil.png` (e tabela de ligações em `relatorio.md`).
- **O que está errado:**
  1. **Underflow dos ciclones (`Linha 11`):** desce apenas **0,38 m** (`Z = 5,80 m` → `5,42 m`) ao longo de ~**12–13 m** horizontais (declividade de **~3% / < 2°**) e ainda **reduz o diâmetro** de `Ø 325 mm` para `Ø 204 mm` no sentido do fluxo. Com polpa de 72–78% de sólidos grossos, essa linha entupiria em segundos.
  2. **Descarga do moinho (`Linha 09`):** como a `caixa_bombas` está deslocada a `Y = -8,0 m`, a tubulação percorre ~**9–10 m** quase rente à laje na frente do mancal de descarga com cotovelo seco de 90°, sujeita a assoreamento e criando obstáculo no acesso ao moinho.
  3. **Recalque aos ciclones (`Linha 10`, Ø 180 mm):** sobe do fosso, faz um longo desvio para leste em frente ao `CIL1` (`X ≈ 116–118 m`) e retorna para oeste com 6+ cotovelos secos de 90°, causando altíssimo desgaste abrasivo e atravessando a área de circulação entre moinho e `CIL1`. Além disso, não há peneira de lixo (*trash screen*) na `Linha 12` (overflow → `CIL1`).
- **O que existe na planta real:** A caixa de bombas de polpa fica **imediatamente abaixo ou colada à descarga do moinho** (distância < `2,5 m`), com bombas dupla/reserva no piso; o recalque sobe quase direto à bateria de ciclones usando curvas de raio longo (`R ≥ 5D`) revestidas de borracha; o **underflow desce por gravidade em calha aberta ou tubo revestido com inclinação mínima de 30°–45°** direto para o chute de alimentação do moinho; e o overflow passa por uma peneira de lixo (*trash screen*) antes de alimentar o `CIL1`.
- **Correção concreta:**
  - Reposicionar `caixa_bombas` imediatamente à jusante da descarga do moinho em **`X = 112,5 m, Y = 0,0 m`** (fosso integrado de **4,5 m × 4,0 m**, piso em `Z = -1,8 m`), encurtando a `Linha 09` para **≤ 2,5 m** com caimento mínimo de **20°**.
  - Aproximar e elevar a torre de ciclones para **`X = 101,0 m, Y = 6,5 m`**, elevando a saída do underflow de `Z = 5,80 m` para **`Z = 9,20 m`** (`+3,4 m`) de modo a obter declividade **≥ 30°–35°** na `Linha 11`, com seção constante ou crescente (`Ø 350 mm` / calha aberta) até o chute do moinho (`Z = 5,42 m`).
  - Rotear a `Linha 10` em trajeto direto para norte ao longo de `X = 110–112 m`, com no máximo 3 curvas de raio longo (`R = 0,9 m`), sem invadir a frente do `CIL1`, e incluir plataforma de *trash screen* (**3,0 m × 2,5 m**, `Z = 9,0 m`) na `Linha 12`.

---

### 4. Moega primária (ROM) elevada ~8 m sem rampa de acesso nem muro de arrimo, e pedestais sem escadas
- **Imagens:** `08_perspectiva_baixa.png`, `03_aerea_britagem.png`, `01_isometrica_geral.png`, `05_close_circuito_moagem.png`.
- **O que está errado:** A moega (`X = 0, Y = 0, Z = 3,40 m`) apoia-se em um bloco vertical isolado de `3,4 m` de altura, deixando a grelha (*grizzly*) a **~7,5–8,0 m acima do terreno** (`Z = 0`), totalmente inacessível a caminhões basculantes ou pás carregadeiras — não há rampa, aterro compactado, muro de arrimo nem praça de manobra. De forma análoga, os pedestais elevados do britador (`Z = 2,23 m`), peneira (`Z = 2,65 m`) e moinho (`Z = 1,50 m`) são blocos verticais sem escadas de acesso ou guarda-corpos periféricos (como visto ao lado do operador em `05_close_circuito_moagem.png` e `08_perspectiva_baixa.png`).
- **O que existe na planta real:** A moega de recebimento ROM é encostada em um **muro de arrimo em concreto armado ou terra armada (MSE)** com **praça de basculamento e rampa de acesso em aterro compactado** (declividade máxima 8–10%), leiras laterais de proteção, batentes de roda (*wheel stops*) na borda da grelha e um rompedor hidráulico (*rock breaker*). Todo patamar acima de `0,6 m` dispõe de escadas inclinadas e guarda-corpos normatizados.
- **Correção concreta:**
  - Construir a oeste/norte da moega uma praça de basculamento de **18,0 m × 18,0 m** na cota **`Z = 7,5 m`**, contida por muro de arrimo/terra armada de **7,5 m de altura** faceando a moega, com batente de concreto de **0,7 m** na borda da grelha e pedestal lateral de rompedor hidráulico.
  - Conectar a praça ao terreno (`Z = 0`) por rampa compactada de **12,0 m de largura útil** e **75–85 m de desenvolvimento** (rampa de 9–10%, podendo dobrar em "L" ao longo do lado norte) com leiras de segurança de **1,5 m de altura**.
  - Adicionar escadas metálicas inclinadas (`largura 1,0 m`) e guarda-corpos (`altura 1,1 m`) nos blocos do britador, peneira e moinho.

---

### 5. Barragem de rejeitos subdimensionada a 6,0 m do espessador, overflow do espessador desconectado e falta de detox de cianeto
- **Imagens:** `07_espessador_barragem.png`, `01_isometrica_geral.png`, `02_topo.png` (e `verificacao.json` / `relatorio.md`).
- **O que está errado:**
  1. A barragem (`X = 205, Y = 0`) mede apenas ~`15 m × 25 m` (porte de pequena lagoa, não de barragem de rejeitos) e está a apenas **6,002 m** de distância do espessador (`verificacao.json`), sobre o mesmo platô plano da usina, com as sapatas e montantes das `Linhas 19 e 20` penetrando o talude/aterro (86 e 117 pares BVH em `relatorio.md`).
  2. Em `07_espessador_barragem.png`, o bocal flangeado de **overflow (água clarificada)** na face sul da calha do espessador está **aberto e desconectado** — nenhuma das 20 linhas do projeto aproveita a água clarificada do espessador (justamente a função principal desse equipamento).
  3. A polpa do `CIL6` segue ao espessador e à barragem sem peneira de segurança de carvão (*safety screen*) e sem tanque de **destruição de cianeto (detox SO₂/ar — processo INCO)**.
- **O que existe na planta real:** A barragem/pilha de rejeitos fica **fora da área industrial** (geralmente **500 m a 3 km** de distância, em bacia topográfica própria com zona tampão de segurança). Na planta existem: (i) peneira de segurança + tanque de detox de cianeto entre `CIL6` e espessador; (ii) **tanque de água de processo** recebendo o overflow do espessador com bombeamento de retorno à moagem; e (iii) estação de bombeamento de rejeitos enviando polpa por tubulação PEAD em canaleta impermeável até a barragem remota.
- **Correção concreta:**
  - Afastar a bacia de rejeitos para **`X ≥ 250 m`** (mínimo de **45–50 m** livres do espessador mesmo em representação esquemática compacta, ou substituí-la na planta por estação de bombas + pipe-rack com linha de corte indicando saída para TSF remota) e cruzar o dique por cima da crista em berço estruturado, removendo as interseções no talude.
  - Inserir **peneira de segurança + tanque de detox de cianeto** (`Ø 6,5 m × 7,0 m`, `X = 175 m`) entre `CIL6` e o espessador (deslocando o espessador para `X = 192 m`).
  - Instalar um **tanque de água de processo** (`Ø 8,0 m × 6,0 m`, em `X = 188 m, Y = -6 m`) conectado ao bocal de overflow do espessador (`Ø 250 mm`) com bombeamento de retorno à área de moagem.

---

### 6. Ausência completa da área de reagentes (cianeto, cal, floculante, ar/oxigênio) e do módulo de eluição/ADR
- **Imagens:** `01_isometrica_geral.png`, `02_topo.png`, `06_cil.png`, `07_espessador_barragem.png`.
- **O que está errado:** Não existe nenhuma instalação de recebimento, preparo ou dosagem de reagentes na planta: faltam silo/preparo de cal (essencial para manter pH > 10,5 e impedir liberação de gás cianídrico HCN), área segregada de dissolução/estocagem de cianeto de sódio (NaCN), sistema de floculante junto ao espessador, sopradores de ar ou planta de oxigênio para os tanques CIL, e a unidade de eluição/regeneração de carvão e sala de ouro (ADR). O grande terreno vazio de ~`55 m × 18 m` em frente aos CILs (`02_topo.png`) permanece sem uso.
- **O que existe na planta real:** Toda usina CIL possui pátio de reagentes dedicado, coberto e com contenções independentes por compatibilidade química: bacia exclusiva de NaCN (fisicamente segregada de ácidos e com controle de acesso/chuveiro de emergência), silo de cal com *slaker* e anel de recirculação, skid de floculante próximo ao espessador, casa de sopradores/gerador de O₂ para injeção nos tanques CIL e galpão/módulo de eluição/sala de ouro cercado.
- **Correção concreta:**
  - Implantar o **pátio de reagentes** na faixa sul em frente aos CILs (`X = 122..172 m`, `Y = -10..+1 m`, área de **50 m × 11 m**, deslocando a via sul para `Y = -15 m`):
    - **Sistema de cal** (`X = 126 m`): silo vertical (`Ø 3,5 m × 10,0 m`) + tanque de leite de cal (`Ø 3,0 m × 3,0 m`) em base de **8,0 m × 8,0 m**, com linha dosadora até o moinho e `CIL1`.
    - **Área de cianeto (NaCN)** (`X = 140 m`): galpão aberto coberto com bacia de contenção dedicada de **10,0 m × 8,0 m × 1,2 m**, 2 tanques (`Ø 3,0 m × 3,5 m`) e linha elevada exclusiva até `CIL1`/`CIL2`.
    - **Sopradores de ar / planta de O₂** (`X = 154 m`): base coberta de **8,0 m × 5,0 m** com coletor elevado alimentando os 6 CILs.
    - **Skid de floculante** (`X = 172 m, Y = -2 m`): base/contêiner de **6,0 m × 4,0 m** dosando diretamente no *feedwell* do espessador.
    - **Módulo de eluição / sala de ouro (ADR)** (`14,0 m × 10,0 m`): em área cercada ao norte ou sul de `CIL1`–`CIL2`.

---

### 7. Ausência total de subestação elétrica, sala elétrica (MCC / E-house), sala de controle e eletrocalhas
- **Imagens:** `01_isometrica_geral.png`, `02_topo.png`, `03_aerea_britagem.png`, `04_aerea_moagem_ciclones.png`.
- **O que está errado:** A planta de `220 m` não possui subestação de entrada, transformadores, sala elétrica (MCC/*E-house*), sala de controle central (CCO), postes de iluminação de pátio nem leitos de cabos (*cable trays*) alimentando os motores de grande porte (moinho de bolas, britador, bombas de polpa, agitadores CIL e espessador).
- **O que existe na planta real:** Uma planta de ouro deste porte consome da ordem de 1,5 a 5+ MW (com ~50–60% concentrados na moagem) e exige: (i) **subestação principal cercada** com transformadores sobre bacias de contenção de óleo, em área seca e limpa; (ii) **sala elétrica / E-house elevada e climatizada** contendo painéis de média/baixa tensão, CCMs e inversores de frequência, próxima ao centro de carga (moagem); (iii) **sala de controle** com visibilidade operacional; e (iv) **leitos de cabos elevados** correndo ao longo dos transportadores e pipe-racks.
- **Correção concreta:**
  - Instalar **Subestação principal cercada** de **14,0 m × 10,0 m** no quadrante norte/seco próximo ao centro de carga (`X = 80..94 m`, `Y = 16..26 m`, afastada ≥ `10 m` da área úmida de CIL), com 2 transformadores em bacias de óleo e pórtico de chegada.
  - Instalar **E-house (MCC) + Sala de Controle** de **16,0 m × 6,0 m** elevada em **`Z = 2,5 m`** sobre pilares (`X = 62..78 m, Y = 16..22 m` ou `X = 96..112 m, Y = -18..-24 m`), protegida de derramamentos de polpa.
  - Adicionar **leitos de cabos elevados** (`largura 0,6 m`, `Z = 4,5–5,5 m`) interligando a E-house ao acionamento do moinho, caixa de bombas, britagem (acompanhando as longarinas das correias) e passarela superior dos CILs.

---

### 8. Peneira sem descarga/retorno de oversize (circuito aberto inválido) e pilha pulmão sem túnel de retomada
- **Imagens:** `03_aerea_britagem.png`, `02_topo.png`, `01_isometrica_geral.png` (e `relatorio.md`).
- **O que está errado:**
  1. A peneira vibratória (`X = 49 m`) possui apenas saída de `undersize` (`Linha 05` → `CT03`). Não há chute nem correia para o material retido (*oversize*), tampouco britagem secundária/terciária cônica — o material grosso desaparece sem destino, e um único britador de mandíbulas não produz granulometria fina (`~10–15 mm`) compatível com alimentação de moinho de bolas.
  2. A pilha pulmão (`X = 73 m`, base ~`10 m × 10 m`, altura ~`4,5 m`, volume total ~`140 m³`) não tem túnel subterrâneo de retomada: em `03_aerea_britagem.png` e `relatorio.md`, `pilha.saida` fica a **`Z = 2,44 m`**, fazendo a correia `CT04` retirar minério pela lateral a meia altura do cone, o que deixaria ~80% da pilha como volume morto e soterraria a cauda da correia.
- **O que existe na planta real:** A peneira opera em **circuito fechado com britador cônico secundário/terciário** (chute + correia de *oversize* levando o retido ao cônico e retornando o produto britado à peneira). A pilha pulmão (autonomia típica de 12–24 h, diâmetro `20–30 m`, altura `10–14 m`) descarrega por gravidade através de um **túnel de concreto enterrado** (`Z = -3,5 a -4,0 m`) com 2–3 alimentadores vibratórios ou de sapatas alimentando a `CT04` a partir do fundo do cone, além de chute telescópico ou aspersores contra poeira.
- **Correção concreta:**
  - Instalar **chute de oversize + correia de retorno** (`CT02R`, largura `0,8 m`) conectando a descarga frontal da peneira a um **britador cônico secundário** (`X = 42 m, Y = -9 m`, estrutura de **6,0 m × 6,0 m**), com correia de recirculação devolvendo o produto britado à `CT02` / peneira.
  - Modelar um **túnel de retomada em concreto** sob a pilha (`X = 73 m`, seção interna **3,5 m × 3,5 m**, piso em **`Z = -3,5 m`**, comprimento **18,0 m** emergindo em rampa até `X = 84 m`), rebaixando a cauda da `CT04` para `Z = -2,5 m` sob 2 alimentadores, e ampliar a pilha pulmão para diâmetro de **18–20 m** e altura de **8–9 m**.

---

### 9. Estradas internas bloqueadas por tubulações baixas, travessia sob CT04 sem pórtico e moinho enclausurado sem área de guindaste/ponte rolante
- **Imagens:** `02_topo.png`, `04_aerea_moagem_ciclones.png`, `05_close_circuito_moagem.png`, `07_espessador_barragem.png`.
- **O que está errado:**
  1. A **via transversal leste** entre o espessador e a barragem (`X ≈ 191–195 m`) é bloqueada de lado a lado pela `Linha 19` (rejeitos) a `0,8–1,5 m` do solo, impedindo a passagem de qualquer veículo.
  2. A **via sul** é interrompida pela projeção da `caixa_bombas` em `X = 112 m` e ladeada por `95 m` da `Linha 20` (água recuperada) sobre dormentes baixos (`Z ≈ 1,0 m`), fechando o acesso lateral ao pátio.
  3. A **via transversal entre a pilha e o moinho** (`X ≈ 88–94 m`) cruza sob a `CT04` entre pilares estreitos, sem pórtico rodoviário de gabarito livre nem defensas contra impacto.
  4. O **moinho de bolas** está confinado pelos quatro lados (`moinho / ciclones = 1,561 m`, `moinho / caixa_bombas = 2,184 m`, `moinho / CIL1 = 2,215 m` em `verificacao.json`), sem ponte rolante nem praça para guindaste de manutenção (troca de revestimentos, bolas, redutor ou motor).
- **O que existe na planta real:** As vias internas (`largura 6,0–8,0 m`, raio de giro `≥ 12 m`) formam um **anel viário contínuo** sem bloqueios, com **gabarito vertical livre ≥ 5,5 m** sob pipe-racks e correias (em pórticos protegidos por *bollards*) ou tubos em galerias/bueiros enterrados. A área de moagem conta com **ponte rolante** (15–30 t) ou corredor livre de `8–10 m` no lado do acionamento para operação de guindaste móvel e área de estocagem de bolas/revestimentos.
- **Correção concreta:**
  - Elevar toda travessia de tubulação sobre vias (`Linhas 19 e 20`) em **pórticos pipe-rack com altura livre ≥ 5,5 m** e vão **≥ 8,0 m** (ou passar em galeria enterrada sob a pista com recobrimento ≥ `0,8 m`), movendo o caminhamento longitudinal da `Linha 20` para um corredor de utilidades fora da pista (`Y = -18 m`).
  - Substituir os pilares intermediários da `CT04` sobre a via (`X = 87..95 m`) por um **pórtico rodoviário de 8,0 m de vão livre**, altura útil **≥ 5,5 m** e defensas metálicas/concreto nas colunas.
  - Ampliar a distância horizontal entre `moinho` e `CIL1` de `2,215 m` para **≥ 8,0–10,0 m** (deslocando os CILs para `X = 125..175 m`), criando praça de manutenção de **12,0 m × 10,0 m** ao sul do moinho e/ou pórtico de **ponte rolante** (vão `12 m`, gancho a `10 m` de altura).

---

### 10. Drenagem superficial plana, sem destino final e sem segregação entre água pluvial limpa e área de cianeto
- **Imagens:** `01_isometrica_geral.png`, `02_topo.png`, `03_aerea_britagem.png`, `07_espessador_barragem.png`, `08_perspectiva_baixa.png`.
- **O que está errado:** As duas canaletas azuis longitudinais (~`220 m` cada, lados norte e sul) são valas totalmente horizontais em cota constante (`Z ≈ 0`), cheias de água estagnada e encerradas em **fundos cegos** nos extremos oeste e leste, sem nenhuma bacia de sedimentação ou contenção pluvial. Mais grave: a mesma canaleta contínua recolhe simultaneamente o escoamento limpo da área seca (britagem/pilha) e o escoamento potencialmente contaminado com cianeto da área úmida (moagem, CIL e espessador). Além disso, as travessias sobre a canaleta sul (`08_perspectiva_baixa.png`) têm tampas estreitas que não protegem toda a faixa de manobra.
- **O que existe na planta real:** A drenagem é obrigatoriamente **segregada em dois sistemas independentes**: (i) **rede pluvial limpa** na área seca, com declividade mínima de 0,5–1,0% até uma bacia de sedimentação/contenção de finos; e (ii) **rede de drenagem contaminada/processo** na área de moagem, CIL, reagentes e espessador, isolada por divisores físicos e conduzida exclusivamente para uma **lagoa de eventos impermeabilizada (PEAD)** com bomba de retorno ao processo.
- **Correção concreta:**
  - Dividir fisicamente a drenagem na linha **`X = 95 m`** por lombada/divisor de concreto de **0,25 m de altura**:
    - **Rede limpa (`X = -10..95 m`):** canaletas de **0,6 m × 0,5 m** com declividade de **0,5%** desaguando em uma **bacia de sedimentação** de **12,0 m × 8,0 m × 2,0 m** (`X = -20 m, Y = -18 m`).
    - **Rede contaminada/processo (`X = 95..195 m`):** canaletas estanques (declividade **0,5–1,0%**) interligadas à bacia dos CILs/reagentes e conduzidas a uma **bacia de eventos impermeabilizada (PEAD)** de **14,0 m × 10,0 m × 2,5 m** (`X = 185 m, Y = -20 m`) com bomba de retorno ao tanque de água de processo.
  - Cobrir todos os cruzamentos de veículos com **grelhas pesadas ou bueiros de largura ≥ 8,0 m** nivelados ao pavimento.

---

## O que já está correto na v04

- **Macro-sequência do processo e continuidade geométrica:** o encadeamento principal (moega → britagem → peneiramento → pilha → moagem/ciclonagem → 6 tanques CIL → espessador → rejeitos) está lógico, sem malhas flutuando (`0` sem apoio em `verificacao.json`) e com todas as 20 linhas de ligação fechando com precisão submilimétrica (`erro ≤ 0,0076 mm`).
- **Inclinação realista das correias transportadoras:** `CT01` (`17,86°`), `CT02` (`17,62°`), `CT03` (`15,16°`) e `CT04` (`16,75°`) respeitam o limite operacional usual de ~`18°` para minério britado, já contando com passadiços laterais, guarda-corpos e cavaletes apoiados no piso.
- **Escalonamento gravitacional dos 6 tanques CIL e montagem do CIL1:** a cascata de `0,20 m` entre tanques (`Z = 1,20 m` a `0,20 m`, calhas/tubos `Ø 440 mm` de `8,19 m` a `7,19 m`) representa corretamente o fluxo por gravidade entre reatores CIL, e o agitador do `CIL1` serve de referência correta para corrigir `CIL2`–`CIL6`.
- **Qualidade mecânica e proporção dos equipamentos principais:** o moinho de bolas (`05_close_circuito_moagem.png` — carcaça, coroa/pinhão com proteção, redutor, motor, unidade de lubrificação, trommel e caixa de *scats*), a bateria radial de 6 hidrociclones, o espessador (ponte, *feedwell*, calha periférica e pilares elevados) e a balsa de recuperação de água apresentam excelente nível de detalhamento e proporção coerente com a escala humana (`~1,75 m`).
- **Sinalização de proteção em plataformas e detalhes da bacia:** o uso consistente de guarda-corpos amarelos nas plataformas elevadas e a representação de geomembrana, *spigots* de lançamento e balsa flutuante na bacia de rejeitos são acertos visuais e conceituais que devem ser mantidos.
