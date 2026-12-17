# Revisão Independente — Moinho de Bolas 3 × 5 m (`r04`)

**Escopo auditado:** `renders/r04/01_geral.png` a `06_close_b.png` (com referência histórica a `renders/r01..r03`), `scripts/moinho/moinho.py` e `scripts/lib/realista.py`.  
**Referência técnica:** Moinhos de bolas industriais de descarga por transbordo (*overflow ball mills*, Ø ~3 m × 5 m, ~600–900 kW, acionamento periférico por coroa e pinhão) de fabricantes como Metso, FLSmidth (MAAG), CITIC HIC e thyssenkrupp Polysius.

---

## Os 10 Defeitos Prioritários

### 1. Acoplamentos e ponta do eixo do pinhão expostos, sem *inching drive* nem resfriamento no redutor
- **Imagem:** `01_geral.png` (terço inferior central), `02_frente.png` (terço inferior central) e `05_close_a.png` (metade esquerda e canto inferior direito).
- **O que está errado vs. a realidade:** Os dois acoplamentos elásticos (`coupling(-1.14, MY, .19)` de Ø380 mm e `coupling(.65, PY, .251)` de Ø502 mm) e a extremidade não acionada do eixo do pinhão (`x = 2.32..2.54`, Ø258 mm, visível em `05_close_a.png`) giram completamente desprotegidos a menos de 1,4 m do piso, ao lado do corredor do operador — violando diretamente [OSHA 29 CFR 1910.219](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.219) (que exige proteção de eixos e acoplamentos abaixo de 2,1 m) e contrastando de forma artificial com a carenagem completa da coroa. Além disso, o redutor (`Cárter` 1,10 × 1,26 m, distância entre eixos de apenas 0,59 m) parece uma caixa simétrica de estágio único sem **acionamento auxiliar de giro lento (*inching drive*)** — indispensável em moinhos ≥3 m para posicionar a boca de visita na troca de revestimentos ([Metso Inching Drive Leaflet](https://www.metso.com/globalassets/saleshub/documents---episerver/leaflet-grinding-retrofits-inching-drive-4129-en.pdf)) — e sem **sistema de resfriamento do óleo** (ventoinha carenada no eixo de entrada ou trocador lateral óleo-ar/óleo-água), item padrão em redutores de 600–900 kW ([Metso Select™ Ball Mills](https://www.metso.com/portfolio/select-mills/)).
- **Correção concreta em Blender (script):**
  - Envolver ambos os acoplamentos com proteções cilíndricas/em "U" bipartidas em chapa de `4 mm` (material `yellow`/`railpaint`), fixadas por pés aparafusados às travessas do skid: `Ø0.46 × 0.38 m` centrada em `(-1.14, MY, PZ)` e `Ø0.58 × 0.42 m` centrada em `(0.65, PY, PZ)`, com abertura telada de inspeção estroboscópica no topo.
  - Fechar a ponta livre do eixo do pinhão em `x = 2.49..2.56` (`05_close_a.png`, canto inferior direito) com uma tampa cega aparafusada (`cyl` `r = 0.165 m`, `l = 0.065 m`, material `bearing`) + anel de 8 parafusos M16 no mancal externo (`x = 2.32`).
  - Alongar o redutor para perfil assimétrico de 2 estágios (`l = 1.55 m`, `w = 1.32 m`, 3 tampas de rolamento alinhadas), acoplar um motoredutor auxiliar de *inching drive* (`Ø0.26 × 0.42 m` + pequeno redutor + embreagem) na face `+X` do eixo de entrada (`x ≈ 0.55, y = MY, z = PZ`) e adicionar trocador/ventoinha de resfriamento (`Ø0.42 m`) na face lateral `-Y` do cárter.
- **Gravidade:** alta

---

### 2. Sistema de lubrificação incompleto (sem retorno de óleo, sem spray na coroa) e tubulações soltas em balanço
- **Imagem:** `06_close_b.png` (centro-esquerda, barra metálica saindo do mancal), `05_close_a.png` (centro, tubos verticais em "trave" sobre os mancais do pinhão) e `01_geral.png` (borda inferior).
- **O que está errado vs. a realidade:** Há quatro falhas mecânicas visíveis no circuito de óleo:
  1. Em `06_close_b.png`, `Linha de graxa` + `Engraxadeira` (`moinho.py`, linhas 467–468) é uma barra rígida de aço de Ø30 mm projetada **533 mm em balanço no ar** (`y = 0.40..0.951`), parando 284 mm antes do guarda-corpo (`y = 1.235`), sem suporte algum — e mancais de munhão de moinho 3 m são lubrificados por circulação de óleo hidrostática/hidrodinâmica, não por uma haste rígida de graxa ([Metso Trunnion Bearing Lubrication System](https://www.metso.com/globalassets/services/grinding-mill-services/trunnion-bearing-lubrication-system-en_lowres.pdf)).
  2. Os mancais do munhão (`x = ±3.5`) e do pinhão (`x = 1.31, 2.32`) recebem apenas um tubo fino de alimentação (Ø32 mm / Ø28 mm) e **não possuem tubulação de retorno de óleo por gravidade** (DN80–DN150 inclinada ≥1:50 saindo do fundo de cada mancal de volta ao reservatório, com visor de fluxo).
  3. Em `05_close_a.png`, os tubos `Lubrificação do pinhão` (linhas 594–596) sobem `0.94 m` livres no ar (`z = -2.00` a `-1.07`) com a última abraçadeira em `z = -1.80`, formando dois arcos suspensos sem apoio sobre os mancais.
  4. A coroa/pinhão não tem **barra de bicos de spray de lubrificante** na guarda nem poço/dreno de coleta na parte inferior da carenagem — equipamento padrão em engrenamentos abertos ([SKF/Lincoln Open-Gear Grease Spraying](https://www.skf.com/group/products/lubrication-management/automatic-lubrication-systems/special-solutions/grease-spraying); [Metso Grinding Mill Retrofits](https://www.metso.com/contentassets/660e20e108fe4eaa8480315426070331/leaflet-grinding-mill-retrofits-4126-en.pdf)).
- **Correção concreta em Blender (script):**
  - Remover `Linha de graxa` e `Engraxadeira` em balanço (`moinho.py`, linhas 467–468); caso queira manter ponto remoto para o selo labirinto, usar tubo fino Ø10 mm abraçado à caixa do mancal e à coluna até um pequeno bloco manifold fixado no montante do guarda-corpo (`y = 1.235`).
  - Adicionar tubos de retorno por gravidade DN100 (`r = 0.057 m`, material `iron`) saindo da base do cárter de ambos os mancais do munhão (`z = -0.68`, `y = -0.66`) com caimento contínuo até o topo do reservatório (`lx = -4.59`), incluindo visor de fluxo transparente (`cyl` Ø80 mm) na descida junto ao pedestal.
  - Redesenhar os tubos do pinhão rente ao contorno do `Calço do mancal` e da carcaça (`y = PY - 0.30`), com abraçadeiras fixas no topo do mancal a cada `0.35 m`, e acrescentar retorno DN50 na lateral inferior de cada mancal do pinhão.
  - Instalar caixa/barra de bicos spray de graxa (`box` `0.36 × 0.16 × 0.14 m` + 3 injetores e 2 mangueiras flexíveis `Ø22 mm`) na parede da guarda da coroa (`a ≈ phi + 0.35`) e caixa de drenagem/sump (`0.60 × 0.50 × 0.22 m` + tubo de dreno DN65 com válvula) no ponto inferior da guarda (`z = -2.22`).
- **Gravidade:** alta

---

### 3. Alimentação com "funil de taça" e curva tubular de 90° em balanço (em vez de bica inclinada sobre carrinho retrátil)
- **Imagem:** `01_geral.png` (canto superior esquerdo), `02_frente.png` (extrema esquerda) e `04_topo.png` (extrema esquerda).
- **O que está errado vs. a realidade:** O conjunto `Alimentação` (`moinho.py`, linhas 183–219) modela um funil cônico perfeitamente simétrico (`Moega`, Ø1,44 m) montado no alto de uma mesa esbelta de 4 pernas, descarregando numa **curva circular lisa de 90°** (`Curva de alimentação`, Ø672 mm) pendurada em balanço sem apoio inferior. Em moinhos de bolas industriais úmidos de 3 m, uma curva de 90° entope rapidamente com polpa espessa/bolas e fura por abrasão no dorso externo; na prática utiliza-se uma **bica/calha inclinada revestida (*spout feeder / feed chute*)** em chapa reforçada com costelas (inclinação 45°–55°, caixa de impacto/desgaste no fundo, porta de desobstrução e bocal lateral de água de diluição/underflow de ciclone) montada sobre um **carrinho retrátil em trilhos (*feed chute trolley*)** para recuar a calha durante a troca dos revestimentos internos ([Metso Feed Chute Mobilization](https://www.metso.com/contentassets/a2c452c6150143afbe323d4ea68b7491/brochure-feed-chute-mobilization-en-5272.pdf); [FLSmidth Ball Mills](https://fls.com/en/equipment/grinding/ball-mills); [911Metallurgist — Ball Mill](https://www.911metallurgist.com/blog/ball-mill/)).
- **Correção concreta em Blender (script):**
  - Substituir `Moega`, `bend()` e a torre fixa por um conjunto retrátil sobre 2 trilhos paralelos no piso (`x = -6.20..-4.05`, `y = ±0.72`, perfil trilho `h = 0.12 m` sobre base de concreto).
  - Modelar o carrinho estrutural em perfis `I`/`H` (`0.16 × 0.16 m`) com 4 rodas flangeadas (`Ø0.26 × 0.08 m`, material `iron`) apoiadas nos trilhos e travas de ancoragem.
  - Construir a bica de alimentação como caixa superior retangular/trapezoidal (`0.95 × 1.05 m`, `z = 0.70..1.45`) com costelas externas (`50 × 12 mm`), descendo em plano inclinado a `50°` até uma transição cilíndrica revestida (`Ø0.64 m`) acoplada ao selo do munhão (`x = -4.05`), incluindo porta de inspeção lateral (`0.40 × 0.45 m`), bocal lateral DN200 de água/polpa e 4 olhais de içamento.
- **Gravidade:** alta

---

### 4. Parafusos de revestimento esparsos, "faixas carecas" no casco e cabeças cônicas sem nenhum parafuso
- **Imagem:** `01_geral.png` (casco e cabeça cônica), `02_frente.png` (terço central e cabeças), `03_lado.png` (cabeça cônica azul) e `06_close_b.png` (cabeça cônica).
- **O que está errado vs. a realidade:** No casco de `5,0 m × Ø3,11 m` (perímetro `9,77 m`), `moinho.py` (linhas 38–40) coloca apenas **18 parafusos por anel** (passo circunferencial de **543 mm**) em 7 anéis irregulares (`[-2.11, -1.55, -1.1, -0.1, 0.34, 0.84, 1.25]`). Isso cria uma **faixa vazia de 1,00 m** em toda a circunferência em torno de `x = -0.6` (para desviar da boca de visita, o código omitiu o anel inteiro nos 360°) e outra **faixa vazia de 1,25 m** entre `x = 1.25` e o flange em `x = 2.50`. Ainda mais evidente em `03_lado.png` e `06_close_b.png`: as duas **cabeças cônicas (`Cabeça cônica`) não possuem nenhum parafuso de fixação de revestimento**, deixando grandes superfícies lisas irreais. Em moinhos reais de 3 m, o casco apresenta malha densa e regular (24–32 fileiras circunferenciais, passo ~300–400 mm, e 9–11 anéis ao longo dos 5 m, suprimindo apenas os poucos parafusos que coincidem com a boca de visita), cada um com arruela de vedação elastomérica em copo; e as cabeças exibem 2 anéis concêntricos de parafusos de revestimento entre as nervuras radiais ([Metso Mill Lining Solutions](https://www.metso.com/globalassets/parts-pages/mill-liners/brochure-mill-lining-4402-en-rebranded.pdf); [CITIC HIC Mine Mills](https://citicheavyindustries.com/mine-mill.html); [Wikimedia Commons — Geevor Mine Ball Mill](https://commons.wikimedia.org/wiki/File:Geevor_Mine_13.jpg)).
- **Correção concreta em Blender (script):**
  - Alterar as linhas 38–40 de `moinho.py` para `28` posições circunferenciais (`circle(28, 1.555, .5)`, passo `349 mm`) em `10` anéis uniformes de `x = -2.20` a `x = +2.20` (passo `0.489 m`), filtrando individualmente apenas os parafusos com distância `< 0.50 m` do centro da boca de visita ou que colidam com `Flange de apoio da coroa` (`1.55 < x < 1.92`).
  - Acrescentar sob cada arruela metálica do casco um anel de vedação cônico de borracha (`rub`, `r = 0.036 m`, `h = 0.014 m`).
  - Nas cabeças cônicas (`s in (-1, 1)`), adicionar 2 anéis de 16 parafusos de revestimento (`r = 0.027 m`, `nut=True`, orientados segundo a normal do cone `(±0.93, 0.37*cos(a), 0.37*sin(a))`), em `r = 0.92 m` (`x = s*2.85`) e `r = 1.28 m` (`x = s*2.70`), com fase `0.5` para cair exatamente no meio do vão entre as 16 nervuras radiais.
- **Gravidade:** alta

---

### 5. Materiais com aparência de "plástico/alumínio anodizado", concreto liso e engrenagens prateadas sem graxa
- **Imagem:** `01_geral.png` (equipamento inteiro), `05_close_a.png` (engrenagens brilhantes e redutor uniforme) e `06_close_b.png` (pedestal de concreto liso e guarda cor mostarda).
- **O que está errado vs. a realidade:** A inspeção de `scripts/lib/realista.py` (linhas 86–195) revela causas diretas do visual "de maquete/brinquedo":
  1. **`Metallic` fisicamente errado nas pinturas:** tintas industriais epóxi/poliuretano são dielétricas (`Metallic = 0.00–0.06`), mas o script aplica `Metallic` entre `0.24` e `0.54` em `paint` (`0.34`), `head` (`0.48`), `dark` (`0.54`), `bearing` (`0.53`), `gearbox` (`0.44`), `sheet` (`0.39`), `motor` (`0.37`) e `yellow` (`0.24`), conferindo aspecto de alumínio anodizado/miniatura *die-cast*.
  2. **Rugosidade uniforme na quase totalidade dos materiais:** somente `con` e `Esmalte` recebem variação procedural de `Roughness` (linhas 136, 155–159); redutor, mancais, motor, guarda, caixa de descarga e aços têm rugosidade escalar chapada.
  3. **Bump anulado e gradiente de sujeira fora de cota:** na linha 120, o ruído `fine` (`Scale = 97` / `185` em metros mundiais, `Distance = 0.00038 m`) sobrescreve o bump de média escala, sumindo por aliasing em planos abertos. Além disso, o gradiente vertical de sujeira `height` em `con` termina em `Z = 0.85 m`, deixando a metade superior dos pedestais (`Z = 0.85..1.84 m`) parecendo blocos de gesso sem juntas de fôrma nem manchas de óleo; e em `Esmalte` termina em `Z = 2.65 m`, deixando o topo do tambor (`Z = 2.65..4.30 m`) imaculado.
  4. **Engrenagens secas e guarda sem cor de segurança:** em `05_close_a.png`, coroa e pinhão usam `steel` (`#A9B1B5`, `Roughness = 0.25`) prateado e seco, quando engrenamentos abertos reais ficam recobertos por película escura de graxa asfáltica/grafitada com faixa polida apenas nos flancos ativos ([Metso Gears & Pinions Services](https://www.metso.com/globalassets/services/grinding-mill-services/gears-and-pinions-services-leaflet-3716-en-mse_lowres_combined.pdf); [Wikimedia Commons — Category:Ball mills](https://commons.wikimedia.org/wiki/Category:Ball_mills)). Já `yellow` (`#C0943D`) resulta num bege-papelão apagado que destoa do amarelo segurança `railpaint` (`#E3A126`).
- **Correção concreta em Blender (script):**
  - Em `realista.py`, baixar `Metallic` das tintas (`paint`, `head`, `dark`, `bearing`, `gearbox`, `sheet`, `motor`, `yellow`) para `0.04–0.08`, mantendo `Coat Weight = 0.15–0.22` (`Coat Roughness = 0.35`) para brilho de epóxi industrial.
  - Adicionar `ShaderNodeAmbientOcclusion` (`Distance = 0.35 m`, multiplicado na `Base Color`) e mapa de `Roughness` (`rough ± 0.14` via mistura de `Noise Scale = 3.5` e `Scale = 22`) para TODOS os materiais em `mat()`.
  - Corrigir o `Bump` combinando `noise` (`Scale = 5`, peso `0.65`) + `fine` (`Scale = 45`, peso `0.35`) com `Distance = 0.0022 m` (`0.0045 m` no concreto).
  - Estender `height` do concreto para `Z = 0.0..1.90 m` e incluir escurecimento próximo ao topo do pedestal (`Z = 1.60..1.84 m`, marcas de graxa/óleo), além de criar o material `gear_grease` para a coroa e o pinhão (`#202326`, `Metallic = 0.55`, `Roughness` variando de `0.18` a `0.42` via ruído fino) e ajustar `yellow` para `#D99B1E` (amarelo segurança NR-26/RAL 1003 com sujeira de óleo).
- **Gravidade:** alta

---

### 6. Caixa de descarga cúbica sobre 4 pernas sem contraventamento, bocal horizontal de seixos no vazio e ausência de água de lavagem do trommel
- **Imagem:** `01_geral.png` (extrema direita), `02_frente.png` (extrema direita), `03_lado.png` (centro) e `06_close_b.png` (terço esquerdo).
- **O que está errado vs. a realidade:** A carenagem do trommel (`moinho.py`, linhas 237–274) tem formato de armário elétrico perfeitamente reto apoiado em **4 pernas quadradas esbeltas (`135 × 135 mm`, altura `1,78 m`) sem nenhuma travessa horizontal nem contraventamento em X** (`02_frente.png` e `03_lado.png`). Na face frontal (`03_lado.png`, centro), `Bocal frontal de seixos` é um tubo horizontal aberto de **Ø832 mm** apontando para o vazio a `2,75 m` de altura — em moinhos reais, rejeitos/bolas gastas (*scats*) caem por gravidade em uma **calha inclinada fechada voltada para baixo** até uma caçamba de rejeitos no piso ou transportador, nunca saem horizontalmente por um tubo reto no alto. Também falta o **coletor externo de água de lavagem do trommel** (tubo com válvula e bicos spray para evitar cegamento da tela) ([FLSmidth Ball Mills](https://fls.com/en/equipment/grinding/ball-mills); [Metso Mill Lining & Trommel Screens](https://www.metso.com/globalassets/parts-pages/mill-liners/brochure-mill-lining-4402-en-rebranded.pdf)).
- **Correção concreta em Blender (script):**
  - Travar as 4 `Perna do capô` (`x = 4.54, 5.148`, `y = ±0.86`) com travessas horizontais em `z = -1.75` e diagonais em X (`perfil 'L'` `75 × 75 × 8 mm`) nas faces `+X`, `+Y` e `-Y`.
  - Substituir `Bocal frontal de seixos` por uma calha fechada de rejeitos (seção quadrada `0.56 × 0.56 m`, chapa `10 mm`) saindo de `x = 5.34, z = 0` inclinada a `45°` para baixo até `x = 6.25, z = -1.35`, com tampa basculante de desobstrução e aba guia sobre uma caçamba de rejeitos (ou cota de descarga inferior).
  - Trocar o `Teto removível` plano por uma tampa superior semicilíndrica (`r = 0.78 m`) ou chanfrada a 30° com 4 olhais de içamento, e acrescentar uma linha de água de lavagem DN65 (`iron`) subindo pela lateral `+Y` da caixa com válvula gaveta, manômetro e 2 entradas superiores para os bicos do trommel.
- **Gravidade:** média

---

### 7. Ausência de chumbadores nas bases principais (skid de acionamento solto sobre o radier e placa dos mancais sem ancoragem)
- **Imagem:** `01_geral.png` (base do acionamento e dos mancais), `02_frente.png` (terço inferior), `03_lado.png` (canto inferior esquerdo — pontas abertas das vigas I) e `06_close_b.png` (base do mancal de descarga).
- **O que está errado vs. a realidade:** No código (`moinho.py`, linhas 157–165 e 282–290), **não há nenhum chumbador (*anchor bolt*) prendendo o skid metálico do acionamento (`z = -2.40`) ao `Radier da transmissão`** — os parafusos da linha 290 ficam somente no topo das travessas (`z = -2.06`) — e em `03_lado.png` (canto inferior esquerdo) as 3 vigas I longitudinais do skid estão totalmente abertas nas pontas, sem chapas de topo, sem enrijecedores de alma sob as cargas do motor/redutor/pinhão e sem camada de graute. Do mesmo modo, em `06_close_b.png`, a `Placa de assentamento` do mancal do munhão (`0.94 × 1.90 m`) repousa sem nenhum chumbador de fundação perimetral nem blocos/parafusos niveladores e de alinhamento lateral (*jacking screws*), contrariando o padrão estrutural de bases de moinhos industriais ([thyssenkrupp Polysius Ball Mills](https://ucpcdn.thyssenkrupp.com/_legacy/UCPthyssenkruppBAIS/assets.files/products___services/cement_plants_2/polysius_1554_en.pdf); [Metso Premier™ Mills](https://www.metso.com/portfolio/premier-mills/)).
- **Correção concreta em Blender (script):**
  - Nas `Placa de assentamento` dos dois mancais (`x = ±3.5`, `z = -0.765`), adicionar 6 ou 8 chumbadores M48 (`bolt(..., Z, .048, True)` com placas-arruela de `140 × 140 × 20 mm`) nas bordas (`y = ±0.85`, `x = ±3.5 ± 0.36`), mais 4 blocos de parafuso de alinhamento horizontal (`jacking lugs`) e chanfro de 45° (`50 mm`) no `Graute`.
  - No skid do acionamento (`y = -3.02, -2.28, -1.48`), adicionar chapas de fechamento nas pontas (`x = -3.36` e `+2.74`), enrijecedores verticais de alma (`16 mm`) sob cada apoio do motor, redutor e mancais do pinhão, uma camada de graute de `40 mm` sob o skid e 16 chumbadores M36 com orelhas de ancoragem soldadas à mesa inferior das vigas I (`z = -2.36`).
- **Gravidade:** média

---

### 8. Engrenagem de dentes retos recuada no casco e geometria simplificada dos mancais de munhão
- **Imagem:** `05_close_a.png` (coroa e pinhão), `02_frente.png` (posição da coroa no tambor) e `06_close_b.png` (carcaça do mancal do munhão).
- **O que está errado vs. a realidade:**
  1. Em `05_close_a.png` e `02_frente.png`, a coroa (`Z192`, `M = 22 mm`) e o pinhão (`Z24`) têm **dentes retos** (extrusão linear em `gear()`), e a coroa está montada **620 mm para dentro do flange do casco** (`GX = 1.82` vs. flange em `x = 2.44`) sobre uma aba fina (`90 mm`) soldada no meio do cilindro. Moinhos industriais modernos dessa classe empregam engrenagens **helicoidais simples (6°–10°) ou bi-helicoidais** segundo ANSI/AGMA 6014 para reduzir vibração e aumentar a razão de contato, com a coroa parafusada diretamente ao flange integral da cabeça de descarga (ou muito próxima a ele, onde a cabeça fundida garante rigidez radial) ([FLSmidth MAAG Open Gearing](https://pdf.directindustry.com/pdf/flsmidth-maag-gears-drives/open-gearing/68076-695154.html); [Metso Gear Set Replacement](https://www.metso.com/globalassets/services/grinding-mill-services/gear-set-replacement-leaflet-3717-en-mse_lowres.pdf?r=3)).
  2. Em `06_close_b.png`, `Caixa do mancal` (`moinho.py`, linhas 162–179) é um tubo cilíndrico contínuo sem linha de bipartição visível em `z = 0`, apoiado sobre duas barras retangulares (`Berço`) sem nervuras inclinadas, sem cárter inferior alargado para banho/dreno de óleo, sem visor de nível, sem caixa de sensor de temperatura (RTD) e sem olhais de içamento na tampa superior.
- **Correção concreta em Blender (script):**
  - Em `annulus()`/`gear()`, dividir a largura axial em 6 segmentos aplicando torção helicoidal de `8°` (`d_a = dx * tan(radians(8)) / rp`, sinais opostos em coroa e pinhão) e aproximar o conjunto coroa/guarda/pinhão para `GX = 2.18` sobre flange reforçado (`espessura 120 mm`) com nervuras ligadas ao flange do casco.
  - Remodelar `Caixa do mancal` (`x = ±3.5`) em duas peças distintas: base/cárter inferior alargado (`1.56 × 0.80 m`, `z = -0.60..0.0`) com 4 nervuras triangulares descendo até `Pé da caixa`, visor de nível circular (`Ø65 mm`) e caixa de terminais RTD na lateral; e tampa superior semicilíndrica (`z = 0.0..+0.66`) com flange de bipartição destacado em `z = 0` e 2 olhais de içamento (`chapa 25 mm`, furo `Ø55 mm`) no topo.
- **Gravidade:** média

---

### 9. Boca de visita tipo "tampa com puxadores de gaveta" e prensa-cabo aberto/ocioso no motor elétrico
- **Imagem:** `01_geral.png` (centro do casco e motor verde no canto inferior esquerdo) e `02_frente.png` (centro do casco e topo do motor verde).
- **O que está errado vs. a realidade:**
  1. Em `01_geral.png` e `02_frente.png`, a boca de visita (`moinho.py`, linhas 43–51) projeta-se como um tubo reto de `130 mm` sobre o cilindro curvo e traz **duas alças finas (`Alça`, Ø28 mm)** idênticas a puxadores de armário. Uma tampa real de moinho 3 m tem formato oval/retangular arredondado (~500 × 600 mm), colar de reforço soldado acompanhando a curvatura do casco, pesa 100–180 kg e é manuseada por talha via **olhais de içamento ou braço giratório (davit)**, apresentando ainda parafusos do revestimento interno atravessando a própria tampa ([911Metallurgist — Ball Mill](https://www.911metallurgist.com/blog/ball-mill/); [Wikimedia Commons — Geevor Mine Ball Mill](https://commons.wikimedia.org/wiki/File:Geevor_Mine_13.jpg)).
  2. No topo do motor principal verde (`01_geral.png` e `02_frente.png`, linhas 352–353 e 521–522), a `Caixa de ligação` exibe dois prensa-cabos (`x = -2.133` e `-1.907`), mas o prensa-cabo esquerdo fica completamente vazio/aberto sem eletroduto nem tampão, enquanto o direito sai com um único eletroduto fino de borracha (Ø54 mm) que desce sem abraçadeira ao lado do skid — detalhe inconsistente com motores de média tensão de 600–900 kW ([Metso Select™ Ball Mills](https://www.metso.com/portfolio/select-mills/)).
- **Correção concreta em Blender (script):**
  - Substituir a boca de visita circular por abertura oval/estádio (`0.56 × 0.72 m`) com colar de reforço curvo ajustado a `R = 1.555 m` (espessura `45 mm`, projeção `70 mm`), 12 prisioneiros M30, 2 parafusos de revestimento no centro da tampa e 1 olhal de içamento central/superior (`chapa 25 mm`, furo `Ø60 mm`) ou dobradiça lateral tipo *davit* no lugar das duas alças `Alça`.
  - No motor, conectar o segundo eletroduto (força trifásica + comando/RTDs) ao prensa-cabo em `x = -2.133` (ou fechá-lo com tampão sextavado), deslocar a caixa principal de força para a lateral `-Y` do estator com abraçadeiras fixando os eletrodutos ao skid, e acrescentar 2 olhais de içamento no topo do estator (`x = -2.55` e `-1.75`).
- **Gravidade:** média

---

### 10. Canaleta de piso com cantos abertos no corredor, patamares estreitos junto ao flange girante e pé da escada sem base
- **Imagem:** `01_geral.png` (cantos inferiores junto ao operador e ao grupo de óleo), `02_frente.png` (extrema esquerda, base da escada), `04_topo.png` (bordas superior e inferior) e `06_close_b.png` (metade inferior direita).
- **O que está errado vs. a realidade:**
  1. Em `01_geral.png` (canto inferior direito, bem diante das botas do operador, e canto inferior esquerdo), os segmentos retos de `Canaleta de óleo` (`moinho.py`, linhas 579–586) terminam em seções triangulares abertas sem junção em meia-esquadria nem caixa de canto, deixando o tubo visível nos cotovelos e criando um degrau escuro sem sinalização no piso de circulação.
  2. Em `06_close_b.png` e `04_topo.png`, os dois patamares de inspeção dos mancais (`x = ±3.03..±3.75`) têm apenas `0,72 m` entre eixos (`~0,67 m` livres) e expõem o operador no guarda-corpo aberto a cerca de `0,40 m` do flange girante da cabeça de descarga (`x = 2.61`, Ø3,47 m), sem tela/chapa protetora lateral contra contato acidental ([OSHA 29 CFR 1910.219](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.219); [Metso Premier™ Mills](https://www.metso.com/portfolio/premier-mills/)).
  3. Em `02_frente.png` (extrema esquerda), o pé da escada (`x = -6.24`) apoia-se direto no plano do piso sem bloco/patamar de concreto (diferente de todas as colunas da plataforma) e o tubo vertical de fechamento do corrimão (`x = -6.162`, linha 493) termina suspenso no último degrau.
- **Correção concreta em Blender (script):**
  - Fechar os 4 cantos e derivações da `Canaleta de óleo` com caixas de passagem chanfradas (`0.22 × 0.22 × 0.065 m`) ou cortes em meia-esquadria de 45°, aplicando faixa amarela de advertência nas abas inclinadas (ou embutindo a canaleta sob grade nivelada no piso).
  - Alargar os patamares para `1.00 m` livres (`x = ±2.95..±3.95`) e instalar fechamento em chapa perfurada/tela metálica (`z = deck+0.15..deck+1.10`) na face interna voltada ao tambor girante (`x = ±2.95`, `y = 1.235..2.55`).
  - Adicionar sapata/patamar de chegada em concreto (`0.42 × 1.28 × 0.14 m`) sob `Pé da escada` em `x = -6.24` e prolongar o montante final do corrimão até soldar na longarina inferior da escada.
- **Gravidade:** baixa

---

## O que já está bom

- **Proporções macro e coerência de escala:** o tambor 3 × 5 m (`D_int = 3.00 m`, `L = 5.00 m`), a altura do eixo (`Z = 2.75 m`) e a relação com a figura humana (`1.75 m`) transmitem corretamente o porte de um moinho industrial.
- **Engrenamento evolvente real e verificado:** a coroa (`Z192`) e o pinhão (`Z24`, módulo `22 mm`, ângulo de pressão `20°`) têm geometria evolvente funcional validada por BVH em 49 poses sem colisões, com alma bipartida, talas de junta e nervuras de fundição bem resolvidas.
- **Evolução limpa de `r03` para `r04`:** a remoção dos postes de tubulação ao redor do corredor (presentes em `renders/r03/01_geral.png`) melhorou significativamente a legibilidade da área de operação.
- **Detalhamento secundário e organização da cena:** boa modelagem das nervuras radiais das cabeças cônicas, grade de piso vazada, escada com narizes antiderrapantes, portas de inspeção com gaxeta e dobradiças, plaquetas de identificação rebitadas no motor e no redutor, além da hierarquia limpa do pivô `Conjunto_Girante`.
