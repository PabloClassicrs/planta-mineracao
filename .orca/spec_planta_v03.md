NOVA TAREFA (fazer DEPOIS de terminar e reportar a rodada 1 do moinho; não interrompa o moinho): PLANTA v03 — circuito de moagem + terreno.

Base: scripts/v02/montar.py (+ planta.blend/planta_v02.blend). NÃO edite nem sobrescreva nada v01/v02. Copie para scripts/v03/ e salve em planta.blend/planta_v03.blend. Renders: isometrica_v03.png, topo_v03.png e circuito_v03.png (close do circuito moinho→ciclones, mesma câmera do moinho_v02.png ajustada para enquadrar tudo). Mantenha o moinho blockout v02 na planta por enquanto (o moinho realista será integrado depois da aprovação).

1. CIRCUITO DE MOAGEM (hoje o tubo sai do moinho direto para a base dos ciclones; não há caixa, bomba nem retorno):
   - Descarga do moinho (x≈-13,5, lado da descarga) → calha/chute curto por gravidade → CAIXA DE POLPA (sump) de concreto/aço, abaixo da cota de descarga, ao lado do moinho.
   - Caixa de polpa → BOMBA DE POLPA centrífuga horizontal (carcaça em voluta, motor, base, sucção ligada ao fundo da caixa). Pode ser par operação+reserva.
   - Recalque da bomba → tubo SUBINDO até o distribuidor no TOPO da bateria de hidrociclones (entrada do distribuidor no alto, não na base).
   - UNDERFLOW (grosso): saída inferior (ápice) dos ciclones → calha/tubo coletora → descendo por gravidade até a ALIMENTAÇÃO do moinho (chute de alimentação, x≈-18,5, mesmo ponto onde chega a correia). Tem que ser visível que retorna ao moinho.
   - OVERFLOW (fino): coletor do topo dos ciclones → tubo seguindo para o primeiro tanque CIL (o atual traçado para o CIL).
   - Diferencie as linhas por cor/etiqueta discreta (ex.: alimentação ciclone, underflow, overflow) e mantenha diâmetros coerentes. Nenhum tubo flutuando: suportes/pipe racks onde houver vão > ~4 m, e conexões tocando os bocais.
   - Coerência de cotas: escoamento por gravidade só pode descer.

2. TERRENO: está grande demais (ortho topo 125 m, chão muito maior que a planta). Meça o bounding box de todos os equipamentos e redimensione o terreno para esse envelope + ~8 m de margem em cada lado (aprox. 130 × 40 m, confirme). Ajuste câmeras topo/isométrica para enquadrar o novo terreno.

3. Rode o verificar (distâncias/flutuação) e reporte com worker_done: arquivos, comando, saída da verificação, e as cotas principais do circuito (descarga do moinho, nível da caixa, topo do distribuidor, ápice dos ciclones, ponto de chegada do underflow).
Não faça git commit.
