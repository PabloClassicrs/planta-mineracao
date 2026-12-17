# Planta de Beneficiamento de Ouro — Versão v04

> **Versão fechada:** Planta **v04 (revisão 2 · commit `f579e40`)**, montada com os grupos A, B, C e D em `r03` e o moinho em `r06`, consolidada a partir de [relatorio.md](../renders/v04/relatorio.md), [fluxos.json](../renders/v04/fluxos.json) e [verificacao.json](../renders/v04/verificacao.json) (**24 ligações** verificadas).

---

## 1. Resumo da Planta

Esta planta industrial conceitual transforma rocha bruta extraída da mina (chamada de *ROM*, do inglês *Run of Mine*) em uma mistura fina de rocha e água — a **polpa mineral** — da qual o ouro é extraído quimicamente antes do descarte seguro do material restante. O processo acontece em sequência contínua ao longo de aproximadamente **270 metros** de extensão (do recebimento no extremo oeste, em `X = 0 m`, até a bacia de rejeitos no extremo leste, em `X = 258 m`): primeiro, a rocha passa pela **área seca** (recepção na moega, quebra no britador de mandíbulas, separação por tamanho na peneira vibratória e estocagem intermediária na pilha pulmão); depois, segue para a **área úmida**, onde é moída com água até virar lama fina no moinho de bolas em circuito fechado com hidrociclones, passa por seis tanques em série (**CIL**, onde o ouro dissolvido é capturado em grãos de carvão ativado) e termina no espessador e na bacia de rejeitos, que separam a lama final da água limpa para reaproveitá-la novamente na moagem.

![Vista isométrica geral da planta de beneficiamento de ouro v04](../renders/v04/01_isometrica_geral.png)

*Vista geral da planta v04 (`renders/v04/01_isometrica_geral.png`), da esquerda para a direita: área de britagem e pilha pulmão, circuito de moagem/hidrociclones, bateria de seis tanques CIL dentro da bacia de contenção, espessador, tanque de água de processo e bacia de rejeitos.*

---

## 2. Fluxograma do Processo

O diagrama abaixo resume o caminho completo do minério (linha seca), da polpa mineral (linha úmida) e da água recirculada na planta. Note os **dois grandes laços de retorno**:
- **Retorno de grossos (*underflow*) dos hidrociclones ao moinho:** partículas que ainda não ficaram finas o suficiente voltam para ser remoídas.
- **Retorno de água de processo:** tanto a água clarificada que transborda do espessador (*overflow*) quanto a água recuperada na bacia de rejeitos são reunidas no tanque de água de processo e bombeadas de volta à caixa de bombas da moagem.

```mermaid
flowchart LR
    ROM["Minério bruto (ROM)"] --> MOEGA["Moega + Alimentador"]
    MOEGA -->|"Linha 01"| CT01["Correia CT01"]
    CT01 -->|"Linha 02"| BRIT["Britador de Mandíbulas"]
    BRIT -->|"Linha 03"| CT02["Correia CT02"]
    CT02 -->|"Linha 04"| PEN["Peneira Vibratória (2 decks)"]

    PEN -->|"Calha oversize"| CAC_OV["Caçamba Oversize (grosso retido)"]
    PEN -->|"Calha middlings"| CAC_MD["Caçamba Middlings (médio retido)"]
    PEN -->|"Linha 05 (finos / undersize)"| CT03["Correia CT03"]

    CT03 -->|"Linha 06"| PILHA["Pilha Pulmão + Túnel de Retomada"]
    PILHA -->|"Linha 07"| CT04["Correia CT04"]
    CT04 -->|"Linha 08"| MOINHO["Moinho de Bolas (3 x 5 m)"]

    MOINHO -->|"Linha 09 (polpa moída)"| BOMBAS["Caixa de Bombas de Polpa"]
    BOMBAS -->|"Linha 10 (polpa pressurizada)"| CIC["Bateria de Hidrociclones (6 un.)"]
    CIC -->|"Linha 11 (underflow / grossos)"| MOINHO

    CIC -->|"Linha 12 (overflow / finos)"| CIL1["Tanque CIL 1"]
    CIL1 -->|"Linha 13"| CIL2["Tanque CIL 2"]
    CIL2 -->|"Linha 14"| CIL3["Tanque CIL 3"]
    CIL3 -->|"Linha 15"| CIL4["Tanque CIL 4"]
    CIL4 -->|"Linha 16"| CIL5["Tanque CIL 5"]
    CIL5 -->|"Linha 17"| CIL6["Tanque CIL 6"]

    CIL6 -->|"Linha 18 (polpa lixiviada)"| ESP["Espessador (Ø 16 m)"]
    ESP -->|"Linha 19 (underflow / rejeito adensado)"| BARR["Bacia / Barragem de Rejeitos"]
    ESP -->|"Linha 21 (overflow / água clarificada)"| PROC["Tanque de Água de Processo"]
    BARR -->|"Linha 20 (água recuperada pela balsa)"| PROC
    PROC -->|"Linha 22 (água de processo / diluição)"| BOMBAS
```

---

## 3. Tabela Geral de Equipamentos

Coordenadas em metros conforme `renders/v04/fluxos.json` e `scripts/v04/montar.py`. O eixo **X** cresce no sentido principal do processo (oeste → leste), o eixo **Y** indica o deslocamento lateral (norte positivo, sul negativo) e **Z = 0,00 m** corresponde ao nível do pátio. Dimensões gerais consolidadas a partir dos scripts de modelagem trazem a indicação **aprox.** quando arredondadas ao envelope externo.

| Equipamento | Qtd. | Função principal | Posição X / Y / Z (m) | Dimensões aproximadas (C × L × A ou Ø × A) |
|---|---:|---|---|---|
| **Moega e alimentador vibratório** | 1 | Recebe rocha bruta, barra matacões na grelha e dosa a entrada no circuito | `0,00 / 0,00 / 3,40` | aprox. `5,6 × 5,6 × 6,2 m` (cocho `4,32 × 1,78 m`) |
| **Correia CT01** | 1 | Transporta rocha bruta da moega ao britador | Cauda `3,53 / 0,00 / 2,85` → Cabeça `19,00 / 0,00 / 7,69` | Compr. `16,21 m` × lona `0,80 m` (incl. `17,38°`) |
| **Britador de mandíbulas** | 1 | Quebra blocos grandes de rocha por compressão | `22,00 / 0,00 / 2,23` | aprox. `5,3 × 3,5 × 5,0 m` (boca `1,10 × 0,85 m`) |
| **Correia CT02** | 1 | Transporta minério britado até a peneira | Cauda `25,11 / 0,00 / 1,54` → Cabeça `44,67 / 0,00 / 7,78` | Compr. `20,53 m` × lona `0,80 m` (incl. `17,68°`) |
| **Peneira vibratória (2 decks)** | 1 | Classifica o minério britado em 3 faixas de tamanho | `49,00 / 0,00 / 2,65` | Decks `5,00 × 2,70 m`; envelope aprox. `8,5 × 7,3 × 4,5 m` |
| **Correia CT03** | 1 | Leva a fração fina da peneira até o topo da pilha | Cauda `53,45 / 0,00 / 1,10` → Cabeça `72,65 / 0,00 / 6,09` | Compr. `19,84 m` × lona `0,80 m` (incl. `14,57°`) |
| **Pilha pulmão e galeria de retomada** | 1 | Estoque regulador entre a britagem e a moagem | `73,00 / 0,00 / 0,00` (túnel a `Z = -3,50`) | Cone `Ø aprox. 11,2 × 4,74 m`; galeria interna `3,44 × 2,48 m` |
| **Correia CT04** | 1 | Retira minério do túnel da pilha e alimenta o moinho | Cauda `80,43 / 0,00 / -2,85` → Cabeça `115,89 / 0,00 / 8,19` | Compr. `37,14 m` × lona `0,80 m` (incl. `17,30°`) |
| **Moinho de bolas** | 1 | Mói o minério com água até granulometria fina (polpa) | `123,00 / 0,00 / 2,00` | Tambor `Ø 3,00 × 5,00 m`; conjunto aprox. `14,5 × 7,1 × 5,0 m` |
| **Caixa de bombas de polpa** | 1 | Recebe polpa do moinho, dilui com água e bombeia aos ciclones | `129,60 / -1,50 / 0,00` (fosso a `Z = -1,78`) | Poço aprox. `5,65 × 4,48 × 1,78 m`; cuba `1,60 × 2,76 × 1,56 m` |
| **Bateria de hidrociclones** | 1 (6 un.) | Separa polpa por centrifugação em finos (*overflow*) e grossos (*underflow*) | `121,00 / 10,65 / 6,20` | Torre `5,10 × 5,10 m` × aprox. `11,3 m` (6 ciclones `Ø 0,40 m`) |
| **Tanques CIL (`CIL1` a `CIL6`)** | 6 | Dissolução química do ouro e captura em carvão ativado | `147,00` a `197,00` (passo `10 m`) `/ 10,65 / 1,20` a `0,20` | Cada casco `Ø 6,00 × 7,00 m` (altura total aprox. `9,9 m`) |
| **Espessador** | 1 | Decanta sólidos da polpa final e recupera água clarificada | `213,00 / 9,52 / 0,12` | Tanque `Ø 16,08 m` (ext. `17,0 m`) × aprox. `8,2 m` |
| **Tanque de água de processo** | 1 | Armazena água clarificada do espessador e recuperada da barragem | `228,00 / 0,00 / 0,18` | Casco `Ø 8,00 × 6,00 m` (radier `Ø 8,72 m`) |
| **Bacia / barragem de rejeitos** | 1 | Recebe a lama final (rejeito) e devolve água decantada | `258,00 / 0,00 / 0,00` | Dique aprox. `17,5 × 27,5 × 1,14 m` (esquemático compacto) |

---

## 4. Detalhamento por Equipamento

### 4.1 Moega de Recepção e Alimentador Vibratório

**Função:** É a "porta de entrada" da usina. Os caminhões ou pás carregadeiras chegam pela praça elevada de basculamento (cota `8,92 m`, conectada ao pátio por uma rampa de aterro de `9,59%` de inclinação) e despejam a rocha bruta sobre uma grelha pesada no topo da moega, que retém blocos grandes demais para o britador. Na base do funil, uma calha vibratória dosa a saída do minério de forma controlada e constante para a primeira correia.

**Principais componentes modelados (`scripts/equipamentos/moega.py`):**
- Pórtico metálico em 4 pilares de perfil H apoiados sobre blocos de concreto e contraventados com mãos francesas;
- Funil piramidal de aço com revestimento interno aparafusado em mosaico de chapas de desgaste (`4 × 4` placas por face), nervuras radiais externas, cintas perimetrais e abas guarda-pedras em 3 lados;
- Grelha superior (*grizzly*) com 8 barras pesadas de seção trapezoidal invertida e capas de desgaste;
- Boca inferior com saias flexíveis de borracha para vedação e comporta deslizante frontal com faca de desgaste para regular a altura da camada de rocha;
- Alimentador vibratório (cocho inclinado a `6°`) revestido internamente, apoiado em 4 molas helicoidais com pinos-guia e acionado por 4 motovibradores laterais (2 por lado em linha de ação a `40°`).

**Dimensões:**
- Abertura superior do funil/grelha: aprox. `5,1 × 5,1 m` (`5,6 × 5,6 m` com as abas guarda-pedras);
- Vão livre entre as 8 barras da grelha: aprox. `0,52 m` (passo de `0,66 m`, barras de `5,12 m`);
- Cocho do alimentador: `4,32 m` de comprimento × `1,78 m` de largura;
- Altura do conjunto metálico: aprox. `6,2 m` (apoiado em base de concreto de `3,40 m`, totalizando aprox. `9,6 m` acima do terreno).

**Entradas e saídas:**
- **Entrada:** minério bruto (ROM) descarregado no topo da grelha (`moega.entrada`, cota `Z = 8,92 m`), vindo da praça de basculamento elevada.
- **Saída:** alimenta diretamente a correia `CT01` pela **Linha 01** (`moega.saida → CT01.entrada`).

![Moega de recepção e alimentador vibratório](../renders/moega/r03/01_geral.png)

---

### 4.2 Britador de Mandíbulas

**Função:** Funciona como um "quebra-nozes" industrial gigante. Uma mandíbula fixa e outra móvel (que faz movimento oscilante contra a fixa) esmagam os blocos de rocha até que fiquem pequenos o suficiente para passar pela abertura inferior de descarga (`160 mm`).

**Principais componentes modelados (`scripts/equipamentos/britador.py`):**
- Dois pedestais elevados de concreto com coxins de borracha e chassi metálico, deixando um vão livre inferior de `1,85 m` de altura por `1,10 m` de largura para a saída do minério;
- Carcaça fundida com nervuras externas, blindagens laterais aparafusadas e par de mandíbulas dentadas em aço manganês (14 dentes na fixa e 13 dentes na móvel / *pitman*);
- Árvore excêntrica apoiada em mancais principais com distribuidor e linhas de lubrificação por graxa;
- Sistema de regulagem da abertura de saída (*CSS*) com cunhas duplas, 2 cilindros hidráulicos, bloco hidráulico com mangueiras, placa articulada (abanadeira) e 2 tirantes com molas helicoidais de retorno;
- Dois volantes de inércia de `Ø aprox. 2,07 m` com contrapesos fundidos, motor elétrico sobre trilhos deslizantes tensores, transmissão por 6 correias em V e guardas de proteção totalmente fechadas (com visores telados) em ambos os lados;
- Plataforma elevada de inspeção com guarda-corpo completo, portinhola auto-fechante e escada marinheiro com gaiola.

**Dimensões:**
- Boca de entrada da câmara: `1,10 m × 0,85 m` (`1100 × 850 mm`); abertura inferior de descarga: `0,16 m` (`160 mm`);
- Envelope geral do equipamento: aprox. `5,3 m` de comprimento × `3,5 m` de largura × `5,0 m` de altura (sobre base civil em `Z = 2,23 m`).

**Entradas e saídas:**
- **Entrada:** recebe rocha bruta da correia `CT01` pela **Linha 02** (`CT01.saida → britador.entrada`).
- **Saída:** descarrega minério britado na correia `CT02` pela **Linha 03** (`britador.saida → CT02.entrada`).

![Britador de mandíbulas](../renders/britador/r03/01_geral.png)

---

### 4.3 Peneira Vibratória Inclinada (2 Decks)

**Função:** Atua como um conjunto de duas peneiras superpostas que vibram rapidamente sobre molas. O minério britado escorrega pela rampa das telas e é separado em três tamanhos: o material fino que atravessa as duas telas (*undersize*) segue para a pilha e moagem; o material médio retido na tela inferior (*middlings*) e o material grosso retido na tela superior (*oversize*) saem separados por bicas independentes.

**Principais componentes modelados (`scripts/equipamentos/peneira.py`):**
- Base metálica estrutural em perfis H/I/U com contraventamento e 4 conjuntos duplos de molas helicoidais (8 molas ao todo);
- Caixa vibratória inclinada a `30%` (`aprox. 16,7°`) com costados reforçados, revestimento interno de borracha e mesa de impacto com 6 placas amortecedoras na alimentação;
- Dois decks modulares vazados (deck superior com painéis de poliuretano, deck inferior com painéis de borracha), travados por trilhos, barras prensoras e pinos;
- Excitador transversal central em tubo de torque com massas excêntricas protegidas por capôs amarelos, acionado por motor elétrico estacionário em pedestal próprio via acoplamento flexível carenado;
- Dois lábios de descarga independentes e escalonados para separar `oversize` e `middlings` sem remistura;
- Funil coletor de finos (*underpan*) fixado à base estacionária e vedado à caixa vibrante por saia flexível de borracha;
- Plataformas de manutenção em dois níveis escalonados nos dois lados do equipamento, com guarda-corpos e escadas inclinadas.

**Dimensões:**
- Área útil de cada tela (deck): `5,00 m` de comprimento × `2,70 m` de largura;
- Envelope completo com plataformas e escadas: aprox. `8,5 m` de comprimento × `7,3 m` de largura × `4,5 m` de altura (montada sobre radier/longarinas em `Z = 2,65 m`).

**Entradas e saídas:**
- **Entrada:** recebe minério britado da correia `CT02` pela **Linha 04** (`CT02.saida → peneira.entrada`).
- **Saídas:**
  - **Finos passantes (*undersize*):** seguem para a correia `CT03` pela **Linha 05** (`peneira.undersize → CT03.entrada`).
  - **Grossos retidos (*oversize*) e médios retidos (*middlings*):** descem por duas calhas laterais abertas até duas caçambas de transferência no pátio (`cacamba_oversize` em `Y = -4,45 m` e `cacamba_middlings` em `Y = +4,45 m`), pois o circuito de rebritagem secundária foi adiado (ver Seção 6).

![Peneira vibratória inclinada de 2 decks](../renders/peneira/r03/01_geral.png)

---

### 4.4 Correias Transportadoras (`CT01` a `CT04`)

**Função:** São as "esteiras rolantes" pesadas que ligam todos os equipamentos da área seca, elevando o minério britado de um estágio ao outro com inclinações seguras (entre `14,6°` e `17,7°`, sempre abaixo do limite típico de `18°` para evitar que as pedras rolem para trás).

**Principais componentes modelados (`scripts/equipamentos/correia.py` e `scripts/v04/fluxo.py`):**
- Estrutura metálica em longarinas U apoiadas sobre pórticos de aço em blocos de concreto, com contraventamento transversal e longitudinal; na `CT03`, dois pórticos treliçados de `13,2 m` de vão cruzam o corpo da pilha; na `CT04`, um pórtico rodoviário garante `8,11 m` de vão livre e `5,76 m` de altura sobre a via interna;
- Lona de borracha de `0,80 m` de largura e `16 mm` de espessura conformada em calha de `35°`, carregando o leito de brita modelado com descarga parabólica na cabeça;
- Cavaletes de carga com 3 roletes, sendo 4 cavaletes de roletes de impacto emborrachados sob a zona de carregamento, 1 cavalete central autoalinhante e roletes de retorno com cestos telados de proteção inferior;
- Tambor de cabeça com revestimento de borracha ranhurado (*lagging* em espinha de peixe), tambor de cauda aletado autolimpante com esticador por fuso protegido e grades laterais contra pinçamento nos dois extremos;
- Acionamento na cabeça composto por motoredutor ortogonal sobre placa-base única, acoplamento protegido e dispositivo contra-recuo (*backstop*) para impedir que a correia carregada volte se faltar energia;
- Chute de alimentação com saias flexíveis, tampa antipoeira e cortinas segmentadas de borracha (nas correias `CT01`–`CT03`); capuz rebatível na descarga, raspador primário de poliuretano com tensionador, raspador secundário, bandeja de finos e raspador em "V" no retorno;
- Passarela lateral de inspeção com piso em grade, travessas antiderrapantes (obrigatórias em rampas acima de `10°`), guarda-corpo interno e externo, escada de acesso com portão de segurança e cabo vermelho de parada de emergência (*pull-cord*) nos dois lados.

**Dimensões na planta v04 (todas com lona de `0,80 m` de largura):**
- **CT01** (Moega → Britador): comprimento `16,21 m`, inclinação `17,38°` (eixos de `Z = 2,85 m` a `7,69 m`);
- **CT02** (Britador → Peneira): comprimento `20,53 m`, inclinação `17,68°` (eixos de `Z = 1,54 m` a `7,78 m`);
- **CT03** (Peneira → Pilha): comprimento `19,84 m`, inclinação `14,57°` (eixos de `Z = 1,10 m` a `6,09 m`);
- **CT04** (Pilha → Moinho): comprimento `37,14 m`, inclinação `17,30°` (eixos de `Z = -2,85 m` no túnel até `8,19 m` na entrada do moinho).

**Entradas e saídas:**
- **CT01:** recebe da moega (**Linha 01**) e alimenta o britador (**Linha 02**).
- **CT02:** recebe do britador (**Linha 03**) e alimenta a peneira (**Linha 04**).
- **CT03:** recebe os finos da peneira (**Linha 05**) e descarrega no topo da pilha pulmão (**Linha 06**).
- **CT04:** recebe da correia interna de retomada sob a pilha (**Linha 07**) e alimenta o moinho de bolas (**Linha 08**).

![Correia transportadora modular (modelo padrão)](../renders/correia/r03/01_geral.png)

---

### 4.5 Pilha Pulmão com Galeria de Retomada

**Função:** Funciona como um "pulmão" (estoque intermediário) entre a britagem e a moagem. Se o britador ou a peneira precisarem parar para manutenção, o moinho continua funcionando retirando minério estocado nessa pilha por baixo, através de um túnel de concreto enterrado.

**Principais componentes modelados (`scripts/equipamentos/pilha.py` e `scripts/v04/site4.py`):**
- Monte cônico de minério britado com crista suavemente arredondada, textura de itabirito e fragmentos rochosos de diferentes tamanhos (mais finos no topo e maiores na saia);
- Galeria de retomada em concreto armado instalada em vala enterrada (`3,50 m` abaixo do pátio), com parede de fundo, muros laterais, laje superior com 2 aberturas de descarga, viga de portal com pingadeira, placa zebrada de gabarito, alas laterais com defensas e guarda-corpos;
- Infraestrutura de túnel: 8 luminárias com eletrodutos, duto metálico de ventilação (`Ø 0,35 m`), canaleta drenante com grade e caixa de coleta, e alçapão circular de fuga de emergência na parede de fundo;
- Dois alimentadores vibratórios suspensos por molas sob as bocas da laje, cada um com funil, comporta de barras (*rod gate*) com argolas de saque para bloqueio em manutenção, calha inclinada a `9°` revestida em poliuretano, 4 vibradores elétricos contrarrotativos e bica guia com fluxo de minério;
- Correia interna de retomada (`8,49 m` de comprimento, lona de `0,80 m`) passando sob os dois alimentadores até a boca do túnel.

**Dimensões:**
- Cone de minério: raio `5,62 m` (diâmetro aprox. `11,2 m`) × altura `4,74 m`;
- Galeria interna de concreto: largura livre `3,44 m` × altura livre `2,48 m` (teto a `2,72 m` do piso do túnel, enterrado a `Z = -3,50 m`); vala de saída no pátio com `24,0 m` de extensão × `4,36 m` de largura.

**Entradas e saídas:**
- **Entrada:** minério peneirado despejado no ápice do cone pela `CT03` (**Linha 06**).
- **Saída:** descarregado pela correia interna de retomada (`Z = -2,06 m`) diretamente na cauda da `CT04` (**Linha 07**).

![Pilha pulmão com galeria de retomada](../renders/pilha/r03/01_geral.png)

---

### 4.6 Moinho de Bolas (`3 × 5 m`)

**Função:** É o coração mecânico da usina. O minério britado entra junto com água e com o retorno grosso dos ciclones dentro de um grande cilindro horizontal giratório parcialmente preenchido com bolas de aço (internas). Ao girar, as bolas caem em cascata e trituram as pedras até virarem uma lama bem fina (polpa), liberando as partículas microscópicas de ouro presas na rocha.

**Principais componentes modelados (`scripts/moinho/moinho.py`):**
- Conjunto girante: tambor cilíndrico de chapa `55 mm` com 10 anéis de parafusos de revestimento e vedações de borracha, boca de visita oval com olhal de içamento, cabeças cônicas nervuradas, munhões ocos nas duas extremidades, coroa dentada bipartida de 192 dentes (`módulo 22 mm`) e peneira cilíndrica rotativa (*trommel*) na descarga para reter bolas gastas e pedaços duros (*scats*);
- Dois pedestais de concreto com mancais bipartidos de munhão equipados com visor de nível de óleo, caixa de sensor de temperatura (RTD), respiro e olhais de içamento;
- Conjunto de alimentação montado sobre carrinho móvel em trilhos (para recuo em manutenção), com bica inclinada a `50°` revestida contra impacto, porta de inspeção e bocal lateral para retorno de *underflow*;
- Caixa de descarga fechada ao redor do *trommel*, equipada com linha de água de lavagem (válvula e bicos), funil inferior de saída de polpa e calha fechada a `45°` que direciona seixos/bolas gastas para uma caçamba metálica no piso;
- Conjunto motriz sobre base metálica única (*skid*) ancorada em radier: motor elétrico principal, redutor de velocidade com trocador de calor óleo-ar e acionamento auxiliar de giro lento (*inching drive*), acoplamentos elásticos com protetores bipartidos, eixo e mancais do pinhão (24 dentes) e carenagem fechada da coroa com caixa de spray de graxa e dreno inferior;
- Unidade central de lubrificação com reservatório, motobomba, filtro, manômetro, canaletas de piso sinalizadas, linhas de retorno de óleo por gravidade com visores de fluxo e caixa coletora;
- Plataforma elevada lateral com guarda-corpos, patamares telados de inspeção junto aos mancais e escada de acesso.

**Dimensões:**
- Tambor cilíndrico: diâmetro interno `3,00 m` (externo `3,11 m`) × comprimento `5,00 m`; altura do eixo acima do radier: `2,75 m` (`Z = 4,75 m` na planta);
- Coroa dentada: diâmetro primitivo `4,22 m` (carenagem de até aprox. `4,44 m`);
- Envelope completo (dos trilhos de alimentação à caçamba de seixos, com acionamento e plataforma): aprox. `14,5 m` × `7,1 m` × `5,0 m` (apoiado sobre radier elevado em `Z = 2,00 m`).

**Entradas e saídas:**
- **Entradas:** minério britado vindo da `CT04` na bica principal (**Linha 08**) e retorno de partículas grossas (*underflow*) vindas dos hidrociclones no bocal lateral (**Linha 11**).
- **Saídas:** polpa moída pelo funil inferior para a caixa de bombas (**Linha 09**); seixos e fragmentos de bolas retidos no *trommel* caem na caçamba acoplada ao próprio equipamento.

![Moinho de bolas 3 x 5 m](../renders/r06/01_geral.png)

---

### 4.7 Caixa de Bombas de Polpa

**Função:** Fica instalada em um poço rebaixado logo na saída do moinho para receber a polpa moída por gravidade, ajustar sua densidade com água de processo e bombeá-la sob pressão até o alto da torre de hidrociclones. Possui duas bombas idênticas em paralelo (uma operando e outra de reserva imediata) para não interromper a usina durante trocas por desgaste.

**Principais componentes modelados (`scripts/equipamentos/caixa_bombas.py`):**
- Poço rebaixado de concreto armado com guarda-corpo perimetral, portão automático, escada marinheiro e poço de piso auxiliar equipado com bomba vertical de limpeza (recalca respingos e lavagens de volta à caixa);
- Caixa de polpa revestida internamente com borracha, com fundo inclinado em tremonha (evitando acúmulo de areia), grades superiores, sensor radar de nível em braço metálico, válvula guilhotina de dreno inferior, ladrão de transbordo e linha submersa de água de diluição com válvula;
- Duas bombas centrífugas horizontais de polpa em paralelo (Bombas A e B), cada uma com voluta bipartida apoiada em quadro estrutural, caixa de gaxeta com linha dedicada de água de selagem (rotâmetro, válvula agulha e manômetro), mancais, acoplamento protegido por guarda bipartida e motor elétrico com eletroduto externo;
- Sucções com válvulas guilhotina e carretéis removíveis de borracha para manutenção; recalques verticais com válvulas de retenção de esfera, guilhotinas de bloqueio, isoladores de diafragma com manômetros e curvas de raio longo convergindo em forquilha simétrica em "Y" até a saída comum (`Ø 0,18 m`).

**Dimensões:**
- Poço civil de concreto: aprox. `5,65 m × 4,48 m`, com piso rebaixado `1,78 m` abaixo do pátio (`Z = -1,78 m`);
- Cuba de polpa: `1,60 m × 2,76 m` × aprox. `1,56 m` de altura útil; volutas das bombas com `Ø aprox. 0,78 m`.

**Entradas e saídas:**
- **Entradas:** polpa vinda da descarga do moinho (**Linha 09**) e água de processo/diluição vinda do tanque de água de processo (**Linha 22**).
- **Saída:** polpa bombeada sob pressão para a alimentação da bateria de hidrociclones (**Linha 10**).

![Caixa de bombas de polpa](../renders/caixa_bombas/r03/01_geral.png)

---

### 4.8 Bateria de Hidrociclones (6 Unidades)

**Função:** É uma "peneira centrífuga" sem partes móveis internas que classifica a polpa já moída. A polpa entra sob pressão girando em espiral dentro de seis cones metálicos/revestidos: a força centrífuga empurra os grãos pesados e grossos para as paredes, fazendo-os sair por baixo (**underflow**) de volta ao moinho; os grãos finos e leves sobem pelo centro e saem por cima (**overflow**) prontos para a etapa química de extração do ouro.

**Principais componentes modelados (`scripts/equipamentos/ciclones.py`):**
- Torre metálica estrutural de 4 pilares H contraventados em dois níveis, plataforma superior de grade recortada (com corredor livre mínimo de `0,90 m`), guarda-corpos, patamar intermediário e escada marinheiro em 2 lances com portões de retorno automático (apoiada na planta sobre pedestal de concreto de `6,20 m` com escada de acesso);
- Tubulação vertical central de alimentação com válvula guilhotina na base, dreno inferior e câmara distribuidora pressurizada equipada com manômetro (com selo diafragma) e transmissor eletrônico de pressão (`PT`);
- 6 hidrociclones radiais de `Ø 0,40 m` com ramais flangeados, registros individuais atuados (`HC01`–`HC06`), volutas espirais de entrada tangencial, cones segmentados nervurados e bicos inferiores (*spigots/apex*) de troca rápida;
- Calha anelar inferior de grossos (*underflow*) revestida em borracha, com caimento interno de `7%`, coifa antirespingo em setores removíveis e janelas articuladas de amostragem;
- Tubos superiores em pescoço de ganso (*vortex finder*) com tubos de respiro/quebra-sifão, descarregando na calha anelar atmosférica superior de finos (*overflow*);
- Lança giratória no topo da torre equipada com trole e talha manual para içar peças pesadas em manutenção.

**Dimensões:**
- Torre metálica: plataforma de `5,10 × 5,10 m` a `7,08 m` da base (na planta, base em `Z = 6,20 m`, levando o piso da plataforma a `Z = 13,28 m` e o topo da talha a `Z = 17,48 m`);
- Cada hidrociclone: diâmetro `0,40 m` × comprimento aprox. `2,07 m`.

**Entradas e saídas:**
- **Entrada:** polpa pressurizada vinda da caixa de bombas (**Linha 10**).
- **Saídas:**
  - **Grossos (*underflow*):** descem por gravidade (`Ø 325 mm` constante, caimento mínimo de `25,30°` e adaptação no bocal de `204 mm`) de volta à alimentação do moinho (**Linha 11**).
  - **Finos (*overflow*):** descem por gravidade (`~20,6°`) em travessia alta até o tanque `CIL1` (**Linha 12**).

![Bateria radial de 6 hidrociclones](../renders/ciclones/r03/01_geral.png)

---

### 4.9 Tanques CIL (`CIL1` a `CIL6`)

**Função:** É onde o ouro é realmente separado da rocha. **CIL** significa *Carbon-in-Leach* (carvão em lixiviação): os seis grandes tanques ficam ligados em série e montados em degraus de `20 cm` para a polpa correr naturalmente de um para o outro por gravidade. Em cada tanque, a mistura recebe agitação contínua e injeção de ar/oxigênio enquanto o ouro se dissolve na solução química (processo de cianetação) e gruda na superfície de grãos de carvão ativado — que depois são retidos por peneiras especiais no topo de cada tanque enquanto a polpa segue adiante.

**Principais componentes modelados (`scripts/equipamentos/tanque_cil.py` e `scripts/v04/infra.py`):**
- Casco cilíndrico de aço em 5 virolas soldadas sobre anel de concreto, cinta de rigidez, 4 chicanas verticais internas (que evitam redemoinhos e melhoram a mistura), boca de visita lateral inferior (`DN 750`) com braço giratório e dreno de fundo (`DN 160`) com válvula gaveta;
- Agitador central acionado por motor vertical e redutor planetário sobre lanterna protegida, com eixo longo (`7,22 m`), dois estágios de 3 pás hidrofoil aparafusadas e anel estabilizador inferior (todos submersos corretamente nos 6 tanques);
- Tubo vertical de entrada (*downcomer*, `Ø 0,42 m`) com comporta guilhotina, levando a polpa para o fundo e evitando curto-circuito hidráulico;
- Sistema de injeção de ar/oxigênio com linha vertical, manômetro e anel *sparger* de fundo com 36 bicos;
- Peneira interestágio cilíndrica (*MPS*, 144 barras) com caixa de transbordo, comporta de isolamento, motoredutor próprio e braço giratório (*davit*) de içamento;
- Bomba vertical submersa de transferência de carvão ativado (para avanço do carvão em contracorrente);
- Infraestrutura integrada da bateria na v04: **bacia de contenção contínua em concreto** (`62,0 × 11,9 m`, mureta de `1,20 m` de altura e *sump* de coleta no canto sudeste) e **passarela metálica superior contínua** interligando `CIL1` a `CIL6`, com escada principal em 3 lances junto ao `CIL1` e escada marinheiro de fuga no `CIL6`.

**Dimensões:**
- Cada tanque: diâmetro `6,00 m` × altura do casco `7,00 m` (altura total aprox. `9,9 m` até o topo do *davit*/acionamento);
- Bateria completa (6 tanques espaçados a cada `10,0 m`, em cascata de `Z = 1,20 m` até `0,20 m`): bacia de contenção de `62,0 m × 11,9 m`.

**Entradas e saídas:**
- **Entrada da bateria (`CIL1`):** recebe os finos (*overflow*) dos hidrociclones (**Linha 12**).
- **Transferência interna (`CIL1 → CIL6`):** escoamento por gravidade em cascata pelas **Linhas 13 a 17** (`Ø 0,44 m`, `3,00 m` entre tanques).
- **Saída da bateria (`CIL6`):** polpa final já exaurida segue por gravidade para o espessador (**Linha 18**).

![Tanque CIL com agitador e peneira interestágio](../renders/tanque_cil/r03/01_geral.png)

---

### 4.10 Espessador (`Ø 16 m`)

**Função:** Funciona como um grande decantador circular para separar a água da lama restante após os tanques CIL. A polpa entra pelo centro e recebe reagente floculante, que aglutina as partículas finas fazendo-as afundar lentamente. No fundo cônico, braços raspadores lentos empurram a lama adensada (*underflow*) para o centro, de onde é bombeada para a barragem; na borda superior, a água limpa (*overflow*) transborda por um vertedouro serrilhado e é reaproveitada no processo.

**Principais componentes modelados (`scripts/equipamentos/espessador.py`):**
- Bacia circular metálica elevada sobre 16 pilares H contraventados (com pé-direito útil de aprox. `2,1–2,2 m` sob o fundo cônico para circulação e inspeção), fundo cônico com funil central de lodo, costado nervurado, defletor de espuma (*scum baffle*), vertedouro serrilhado contínuo (*V-notch*) e calha anelar de água clarificada;
- Ponte treliçada integral apoiada em 4 pilares-contrafortes externos, com plataforma central de manutenção, escada marinheiro com portinhola, tubulação de alimentação tangencial ao poço central (*feedwell*, `Ø 3,12 m`) e linha de dosagem de floculante com medidor e 3 bicos dosadores;
- Mecanismo girante de raspagem com 2 braços treliçados longos (com lâminas inclinadas e rodos de borracha), 2 braços curtos internos, raspador do funil de lodo e 16 barras verticais de desaguamento (*pickets*);
- Cabeçote de acionamento com coroa, motoredutor planetário lateral, 2 cilindros hidráulicos de levantamento automático dos rastelos (*rake lift*), unidade hidráulica compacta (HPU) e indicador local de torque;
- Sistema de bombeamento de *underflow*: tubulação saindo do funil central com 2 válvulas guilhotina, derivação de água de lavagem, bomba horizontal de polpa com redutor e motor em base única (com água de selagem), retenção, válvula guilhotina de recalque e manômetros.

**Dimensões:**
- Tanque: diâmetro interno `16,08 m` (externo com calha periférica `17,00 m`);
- Ponte treliçada: comprimento `19,2 m` × largura `1,62 m` (altura estrutural da treliça `1,22 m`);
- Altura total do conjunto: aprox. `8,2 m` acima da base (`Z = 0,12 m`).

**Entradas e saídas:**
- **Entrada:** polpa lixiviada vinda do tanque `CIL6` (**Linha 18**).
- **Saídas:**
  - **Lama adensada (*underflow*):** bombeada em tubulação PEAD para a bacia de rejeitos (**Linha 19**).
  - **Água clarificada (*overflow*):** escoada por gravidade para o Tanque de Água de Processo (**Linha 21**).

![Espessador de ponte integral de 16 m](../renders/espessador/r03/01_geral.png)

---

### 4.11 Tanque de Água de Processo

**Função:** Reservatório intermediário que centraliza toda a água reaproveitada da usina — somando a água clarificada que vem do espessador com a água devolvida pela balsa da barragem — e garante abastecimento contínuo para a caixa de bombas na área de moagem, reduzindo o consumo de água nova.

**Principais componentes modelados (`scripts/v04/infra.py` e `scripts/v04/fluxo.py`):**
- Radier circular de concreto (`Ø 8,72 m`, altura `0,18 m`);
- Casco cilíndrico metálico aberto no topo com 4 cintas externas de reforço, escada marinheiro lateral (`6,29 m`) e três conexões hidráulicas (entrada do espessador, chegada da barragem e saída para a moagem).

**Dimensões:**
- Casco cilíndrico: diâmetro externo `8,00 m` × altura `6,00 m`, posicionado em `X = 228,00 m, Y = 0,00 m, Z = 0,18 m`.

**Entradas e saídas:**
- **Entradas:** água clarificada do espessador (**Linha 21**) e água recuperada da bacia de rejeitos (**Linha 20**).
- **Saída:** água de processo/diluição enviada por tubulação elevada ao sul até a caixa de bombas (**Linha 22**).

![Espessador, tanque de água de processo e bacia de rejeitos na planta v04](../renders/v04/07_espessador_barragem.png)

---

### 4.12 Bacia / Barragem de Rejeitos

**Função:** É o destino final da lama estéril (rejeito sem ouro). A lama chega por uma tubulação na extremidade norte e é distribuída em quatro pontos para formar uma praia inclinada onde a areia e o silte se depositam; a água limpa se acumula no lago da extremidade sul, de onde uma balsa flutuante com bomba a devolve para o tanque de água de processo. *(Na planta v04, trata-se de uma representação esquemática compacta dentro do pátio para demonstrar o fechamento do circuito de água.)*

**Principais componentes modelados (`scripts/equipamentos/barragem.py`):**
- Dique perimetral em terra compactada (talude externo 1V:2H com sulcos naturais e capim seco), pista de crista em brita, revestimento interno em geomembrana PEAD ancorada em trincheira, canaleta de drenagem de pé em concreto e extravasor lateral de concreto (com grelha, rápido e blocos dissipadores);
- Interior dividido em praia inclinada de deposição de rejeitos (com leques aluviais sob os 4 lançamentos) e lago de água decantada;
- Coletor de distribuição de rejeitos em PEAD (`Ø 0,24 m`) sobre berços de concreto no dique norte, com manômetro, ventosa/purga e 4 pontos de lançamento (*spigots*) com válvulas mangote e mangotes flexíveis descarregando sobre a praia;
- Estação flutuante de recuperação de água: balsa sobre 2 flutuadores amarelos com guarda-corpo, portinhola, boia salva-vidas e braço giratório (*davit*); bomba vertical de coluna submersa com crivo de sucção, retenção, registro e manômetro; passarela articulada de acesso; cabos de amarração com esticadores em cabeços na margem; mangote e cabo elétrico sobre flutuadores de PEAD; e painel elétrico local com IHM e botão de emergência na margem sul.

**Dimensões:**
- Footprint externo do dique (com canaleta de pé): aprox. `17,5 m` (X) × `27,5 m` (Y) × altura de crista `1,14 m`;
- Balsa flutuante: plataforma aprox. `2,22 × 2,62 m` sobre 2 flutuadores de `Ø 0,43 × 2,92 m`, ligada à margem por passarela de `2,68 m`.

**Entradas e saídas:**
- **Entrada:** lama adensada (*underflow*) bombeada do espessador até o coletor PEAD norte (**Linha 19**).
- **Saída:** água decantada bombeada pela estação flutuante de volta ao Tanque de Água de Processo (**Linha 20**).

![Bacia de rejeitos com spigots e balsa de recuperação de água](../renders/barragem/r03/01_geral.png)

---

## 5. Tabela das 24 Ligações do Circuito

A montagem final da **v04** ([relatorio.md](../renders/v04/relatorio.md), [fluxos.json](../renders/v04/fluxos.json) e [verificacao.json](../renders/v04/verificacao.json)) fecha **24 ligações** com erro máximo de continuidade de **`0,0305 mm`**: são **22 linhas principais** interligando todos os equipamentos em circuito fechado de sólidos, polpa e água, mais **2 calhas abertas** levando os retidos da peneira (*oversize* e *middlings*) às suas caçambas. As alturas **Z** estão em metros acima do pátio (`Z = 0`); trechos descendentes operam por gravidade e linhas **pressurizadas** são impulsionadas por bombas.

| Ligação | Origem → Destino | O que transporta (em linguagem simples) | Cota Z inicial → final (m) | Ø inicial → final (m) | Compr. aprox. (m) | Regime |
|---:|---|---|---:|---:|---:|---|
| **01** | `moega.saida` → `CT01.entrada` | Rocha bruta dosada pelo alimentador caindo na correia CT01 | `4,34 → 4,23` | `0,67 → 0,82` | `2,06` | Gravidade |
| **02** | `CT01.saida` → `britador.entrada` | Rocha bruta da CT01 entrando na boca do britador | `7,81 → 6,69` | `0,54 → 1,09` | `2,55` | Gravidade |
| **03** | `britador.saida` → `CT02.entrada` | Rocha já britada caindo sob o britador até a correia CT02 | `4,34 → 2,93` | `0,47 → 0,82` | `6,34` | Gravidade |
| **04** | `CT02.saida` → `peneira.entrada` | Minério britado da CT02 caindo na mesa de impacto da peneira | `7,89 → 7,18` | `0,54 → 1,49` | `1,39` | Gravidade |
| **05** | `peneira.undersize` → `CT03.entrada` | Fração fina que atravessou as duas telas seguindo para a CT03 | `3,30 → 2,40` | `1,25 → 0,82` | `6,67` | Gravidade |
| **06** | `CT03.saida` → `pilha.entrada` | Minério peneirado caindo quase na vertical sobre o topo da pilha | `6,19 → 4,74` | `0,54 → 0,80` | `1,45` | Gravidade |
| **07** | `pilha.saida` → `CT04.entrada` | Minério retomado no túnel subterrâneo passando para a CT04 | `-2,06 → -2,22` | `0,54 → 0,82` | `1,29` | Gravidade |
| **08** | `CT04.saida` → `moinho.alimentacao` | Minério da pilha entrando na bica inclinada do moinho de bolas | `8,31 → 6,21` | `0,54 → 0,86` | `2,54` | Gravidade |
| **09** | `moinho.descarga_polpa` → `caixa_bombas.entrada` | Polpa recém-moída descendo do *trommel* direto para a caixa de bombas (caimento mín. `37,75°`) | `3,01 → 0,66` | `0,40 → 0,44` | `2,94` | Gravidade |
| **10** | `caixa_bombas.recalque` → `ciclones.alimentacao` | Polpa bombeada sob pressão (3 curvas) até a entrada inferior da torre de ciclones | `1,05 → 7,38` | `0,18 → 0,18` | `26,75` | Pressurizada |
| **11** | `ciclones.underflow` → `moinho.retorno_underflow` | Partículas ainda grossas descendo dos ciclones (`Ø 325 mm` constante, caimento mín. `25,30°`) de volta ao moinho | `10,75 → 5,92` | `0,33 → 0,20` | `10,87` | Gravidade |
| **12** | `ciclones.overflow` → `CIL1.entrada` | Polpa fina pronta descendo da torre de ciclones ao 1º tanque CIL | `15,75 → 8,33` | `0,30 → 0,44` | `21,13` | Gravidade |
| **13** | `CIL1.saida` → `CIL2.entrada` | Polpa em lixiviação passando do 1º para o 2º tanque CIL | `8,19 → 8,13` | `0,44 → 0,44` | `3,00` | Gravidade |
| **14** | `CIL2.saida` → `CIL3.entrada` | Polpa em lixiviação passando do 2º para o 3º tanque CIL | `7,99 → 7,93` | `0,44 → 0,44` | `3,00` | Gravidade |
| **15** | `CIL3.saida` → `CIL4.entrada` | Polpa em lixiviação passando do 3º para o 4º tanque CIL | `7,79 → 7,73` | `0,44 → 0,44` | `3,00` | Gravidade |
| **16** | `CIL4.saida` → `CIL5.entrada` | Polpa em lixiviação passando do 4º para o 5º tanque CIL | `7,59 → 7,53` | `0,44 → 0,44` | `3,00` | Gravidade |
| **17** | `CIL5.saida` → `CIL6.entrada` | Polpa em lixiviação passando do 5º para o 6º tanque CIL | `7,39 → 7,33` | `0,44 → 0,44` | `3,00` | Gravidade |
| **18** | `CIL6.saida` → `espessador.alimentacao` | Polpa já lixiviada saindo do último CIL para o poço do espessador | `7,19 → 6,83` | `0,44 → 0,30` | `3,37` | Gravidade |
| **19** | `espessador.underflow` → `barragem.entrada` | Rejeito adensado (lama espessa) bombeado em tubo PEAD até o coletor da barragem | `1,64 → 1,52` | `0,16 → 0,20` | `32,89` | Pressurizada |
| **20** | `barragem.agua_recuperada` → `processo.recuperada` | Água decantada bombeada pela balsa da barragem até o tanque de processo | `1,27 → 4,80` | `0,13 → 0,13` | `67,75` | Pressurizada |
| **21** | `espessador.overflow` → `processo.entrada` | Água clarificada que transborda do espessador descendo ao tanque de processo | `5,06 → 3,16` | `0,29 → 0,29` | `5,86` | Gravidade |
| **22** | `processo.saida` → `caixa_bombas.agua` | Água de processo retornando em pipe-rack elevado ao sul (`5,83 m` livres nos pórticos) até a caixa de bombas | `1,10 → 1,02` | `0,15 → 0,07` | `114,01` | Pressurizada |
| **23** | `peneira.oversize` → `cacamba_oversize` | Calha lateral aberta levando a fração grossa retida no deck superior à caçamba sul (`X = 53,95; Y = -4,45`) | `4,71 → 1,42` | `1,02 → 0,50` | `5,73` | Gravidade |
| **24** | `peneira.middlings` → `cacamba_middlings` | Calha lateral aberta levando a fração média retida no deck inferior à caçamba norte (`X = 54,55; Y = +4,45`) | `4,23 → 1,42` | `1,02 → 0,50` | `5,91` | Gravidade |

### Resumo da verificação geométrica final (`verificacao.json` e `relatorio.md`)

- **Apoio e cotas:** `0` malhas sem caminho de apoio ao piso (teste AABB); há `6.313` malhas abaixo de `Z = 0`, das quais **`0` fora das obras civis, do fosso das bombas e do túnel de retomada**.
- **Colisões entre blocos principais:** `0` interseções equipamento–equipamento, `0` linha–linha e `0` equipamento–correia (a caixa de bombas encaixa-se sob a mesa de descarga do moinho). No total bruto constam `1.361` pares de malhas em contato ou sobreposição, incluindo flanges e fixadores.
- **Alinhamento dos agitadores CIL:** desvio máximo de **`0,0011 mm`** entre as `310` peças girantes de cada tanque (`CIL2`–`CIL6`) e a referência do `CIL1`.
- **Folgas e travessias:** `13,16 m` livres entre o moinho e o `CIL1`; `26,87 m` livres entre o espessador e a barragem; pórtico rodoviário da `CT04` com `8,11 m` de vão e `5,76 m` de altura livre; pórticos das linhas de água com `5,83 m` livres.
- **Conexões auxiliares prontas para extensão:** bocais de ar, carvão, floculante, lavagem e água de selagem permanecem modelados e disponíveis nos equipamentos.
- **Tempos de referência:** montagem até as ligações em `270,6 s`, verificação geométrica em `14,8 s` e renderização das 8 vistas Cycles OptiX `1920 × 1080` em `198,5 s`.

---

## 6. Limitações Conhecidas e Arquivos do Blender

### 6.1 Limitações conhecidas (itens adiados)

O modelo v04 é uma **planta conceitual em 3D** voltada à visualização do processo principal e da geometria dos equipamentos. A revisão final da v04 (`f579e40`) já incorporou as correções estruturais prioritárias (rampa ROM em `9,59%`, túnel enterrado da pilha a `-3,50 m`, bacia de contenção e passarela contínua dos CILs, agitadores corrigidos em `CIL2`–`CIL6`, pórtico rodoviário sob a `CT04`, elevação do espessador `r03` e tanque de água de processo conectado ao *overflow* e à barragem), mas permanecem **adiados para revisões futuras** (conforme `docs/REVISAO_GEMINI_v04.md` e `renders/v04/relatorio.md`):

- **Área de reagentes:** não foram modelados o silo/preparo de cal (controle de pH), a área segregada de dissolução e estocagem de cianeto de sódio (NaCN), o skid dedicado de preparo de floculante junto ao espessador nem a casa de sopradores de ar/planta de oxigênio para os tanques CIL.
- **Módulo de eluição, regeneração de carvão e sala de ouro (ADR):** o processo visual termina na adsorção em carvão dentro dos tanques CIL; a etapa posterior que retira o ouro do carvão e produz as barras (*doré*) ainda não está modelada.
- **Infraestrutura elétrica e automação:** faltam a subestação principal com transformadores, a sala elétrica (*MCC / E-house*), a sala de controle central (CCO), postes de iluminação de pátio e leitos de cabos (*cable trays*) alimentando os motores.
- **Drenagem superficial segregada:** as canaletas longitudinais do pátio são contínuas ao longo das vias e não separam fisicamente o escoamento de água de chuva limpa (área seca) da drenagem potencialmente contaminada com reagentes (área úmida), nem possuem bacia de sedimentação e lagoa de eventos impermeabilizada.
- **Britagem secundária em circuito fechado:** a peneira vibratória desvia hoje o material retido (*oversize* e *middlings*) para duas caçambas laterais; numa usina real, esse material retornaria a um britador cônico secundário/terciário até atingir granulometria de alimentação do moinho de bolas.
- **Destruição de cianeto (*detox*) e peneiras auxiliares:** não constam a peneira de lixo (*trash screen*) antes do `CIL1`, a peneira de segurança de carvão (*safety screen*) nem o tanque de destruição de cianeto (*detox*) entre o `CIL6` e o espessador.
- **Escala esquemática da bacia de rejeitos e revisão pré-detalhamento:** a barragem de rejeitos está representada em porte compacto e próxima ao espessador para caber no mesmo pátio visual (em operações reais fica a centenas de metros ou quilômetros, em bacia topográfica própria). Além disso, conforme registrado em [relatorio.md](../renders/v04/relatorio.md), a verificação é estritamente geométrica (sem dimensionamento hidráulico ou estrutural) e recomenda-se revisar as transições de sólidos, o pórtico da peneira e a interface da descarga com a lavagem da caixa antes de qualquer detalhamento para fabricação.

### 6.2 Arquivos para abrir no Blender

Os arquivos do projeto foram gerados para **Blender 5.3** (ver `scripts/v04/LEIAME.md`):

- **Planta completa v04 (arquivo principal):** [`planta.blend/planta_v04.blend`](../planta.blend/planta_v04.blend) — montagem integrada final (tag v04 · commit `f579e40`) com todos os equipamentos `r03`/`r06`, as 4 correias, as 24 ligações, obras civis, rampa ROM, bacia CIL, passarela, tanque de água de processo e terreno.
- **Arquivo base inicial do projeto:** [`planta.blend/planta.blend`](../planta.blend/planta.blend) — arquivo original de referência (e versões anteriores `planta_v01.blend` a `planta_v03.blend` na mesma pasta `planta.blend/`).
- **Biblioteca de equipamentos individuais:** pasta `equipamentos/` (`moega.blend`, `britador.blend`, `peneira.blend`, `correia.blend`, `pilha.blend`, `moinho.blend`, `caixa_bombas.blend`, `ciclones.blend`, `tanque_cil.blend`, `espessador.blend` e `barragem.blend`), útil para inspecionar cada máquina isoladamente em detalhe.
