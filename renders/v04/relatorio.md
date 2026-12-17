# Implantação v04

Coordenadas em metros. Eixo X no sentido da britagem. Referência Z = 0 no terreno.

|Equipamento|X|Y|Z|
|---|---:|---:|---:|
|moega|0.000|0.000|3.400|
|britador|22.000|0.000|2.230|
|peneira|49.000|0.000|2.650|
|pilha|73.000|0.000|1.000|
|ciclones|103.000|10.000|1.250|
|moinho|105.000|0.000|1.500|
|caixa_bombas|112.000|-8.000|0.000|
|CIL1|115.000|10.000|1.200|
|CIL2|125.000|10.000|1.000|
|CIL3|135.000|10.000|0.800|
|CIL4|145.000|10.000|0.600|
|CIL5|155.000|10.000|0.400|
|CIL6|165.000|10.000|0.200|
|espessador|181.000|8.870|0.120|
|barragem|205.000|0.000|0.000|

## Correias

CT01 17.86°, CT02 17.62°, CT03 15.16°, CT04 16.75°

## Ligações

Os erros são as distâncias dos centros das faces terminais ao CX em coordenadas mundiais.

|Linha|Origem|Destino|Z inicial|Z final|Ø inicial|Ø final|Erro início mm|Erro fim mm|
|---|---|---|---:|---:|---:|---:|---:|---:|
|01|moega.saida|CT01.entrada|4.3360|4.1430|0.6733|0.8209|0.0005|0.0000|
|02|CT01.saida|britador.entrada|8.1602|6.6900|0.5440|1.0911|0.0019|0.0005|
|03|britador.saida|CT02.entrada|4.3400|2.8444|0.4734|0.8209|0.0000|0.0000|
|04|CT02.saida|peneira.entrada|8.0940|7.1750|0.5440|1.4948|0.0000|0.0000|
|05|peneira.undersize|CT03.entrada|3.3000|2.5143|1.2540|0.8209|0.0000|0.0038|
|06|CT03.saida|pilha.entrada|6.7656|5.3100|0.5440|0.8000|0.0076|0.0005|
|07|pilha.saida|CT04.entrada|2.4382|2.2325|0.5440|0.8209|0.0000|0.0000|
|08|CT04.saida|moinho.alimentacao|6.7343|5.7100|0.5440|0.8600|0.0005|0.0000|
|09|moinho.descarga_polpa|caixa_bombas.entrada|2.5140|0.6600|0.3960|0.4400|0.0000|0.0000|
|10|caixa_bombas.recalque|ciclones.alimentacao|0.9300|7.6100|0.1800|0.1800|0.0001|0.0000|
|11|ciclones.underflow|moinho.retorno_underflow|5.8000|5.4200|0.3250|0.2040|0.0076|0.0000|
|12|ciclones.overflow|CIL1.entrada|9.7100|8.3298|0.2000|0.4400|0.0000|0.0010|
|13|CIL1.saida|CIL2.entrada|8.1925|8.1298|0.4400|0.4400|0.0000|0.0000|
|14|CIL2.saida|CIL3.entrada|7.9925|7.9298|0.4400|0.4400|0.0000|0.0005|
|15|CIL3.saida|CIL4.entrada|7.7925|7.7298|0.4400|0.4400|0.0000|0.0000|
|16|CIL4.saida|CIL5.entrada|7.5925|7.5298|0.4400|0.4400|0.0005|0.0000|
|17|CIL5.saida|CIL6.entrada|7.3925|7.3298|0.4400|0.4400|0.0000|0.0000|
|18|CIL6.saida|espessador.alimentacao|7.1925|5.3300|0.4400|0.3040|0.0000|0.0000|
|19|espessador.underflow|barragem.entrada|0.8060|1.5200|0.1550|0.2000|0.0000|0.0000|
|20|barragem.agua_recuperada|caixa_bombas.agua|1.2710|1.0150|0.1330|0.0740|0.0000|0.0001|

## Verificação geométrica

Montagem até as ligações em 146.7 s. Verificação em 3.3 s.

Com tolerância de 6 mm, 0 malhas sem caminho AABB até o piso. Há 2104 malhas abaixo da cota zero, das quais 0 fora das obras civis, pátio e caixa de bombas.

BVH encontrou 1210 pares de malhas em contato ou interseção. Inclui as conexões e seus fixadores. O arquivo verificacao.json lista todos os pares.

|Grupos|Pares|
|---|---:|
|moinho / Linha 08|10|
|moinho / Linha 09|14|
|moinho / Linha 11|72|
|ciclones / Linha 10|25|
|ciclones / Linha 11|62|
|ciclones / Linha 12|92|
|espessador / Linha 18|60|
|espessador / Linha 19|105|
|caixa_bombas / Linha 10|101|
|caixa_bombas / Linha 20|25|
|moega / Linha 01|4|
|peneira / Linha 04|10|
|peneira / Linha 05|7|
|pilha / Linha 06|1|
|pilha / Linha 07|2|
|barragem / Linha 19|86|
|barragem / Linha 20|116|
|britador / Linha 02|32|
|britador / Linha 03|34|
|CIL1 / Linha 12|8|
|CIL1 / Linha 13|24|
|CIL2 / Linha 13|14|
|CIL2 / Linha 14|24|
|CIL3 / Linha 14|14|
|CIL3 / Linha 15|24|
|CIL4 / Linha 15|14|
|CIL4 / Linha 16|24|
|CIL5 / Linha 16|14|
|CIL5 / Linha 17|24|
|CIL6 / Linha 17|14|
|CIL6 / Linha 18|30|
|CT01 / Linha 01|17|
|CT01 / Linha 02|17|
|CT02 / Linha 03|17|
|CT02 / Linha 04|19|
|CT03 / Linha 05|15|
|CT03 / Linha 06|9|
|CT04 / Linha 07|17|
|CT04 / Linha 08|13|

O teste de apoio usa caixas envolventes. A continuidade dos eixos não garante vedação, desempenho hidráulico ou acesso de manutenção. O modelo é conceitual.

## Circulação

Menor separação horizontal entre envelopes de equipamentos de 2.215 m no par moinho / CIL1. A medição exclui tubulações, transportadores e obras civis.

## Renders

Tempos informados pelo Blender nos PNGs.

|Arquivo|Resolução|Amostras|Tempo|
|---|---:|---:|---:|
|[01_isometrica_geral.png](01_isometrica_geral.png)|1920 × 1080|12|00:23.69|
|[02_topo.png](02_topo.png)|1920 × 1080|12|00:33.17|
|[03_aerea_britagem.png](03_aerea_britagem.png)|1920 × 1080|12|00:23.71|
|[04_aerea_moagem_ciclones.png](04_aerea_moagem_ciclones.png)|1920 × 1080|12|00:32.34|
|[05_close_circuito_moagem.png](05_close_circuito_moagem.png)|1920 × 1080|12|00:23.68|
|[06_cil.png](06_cil.png)|1920 × 1080|12|00:31.02|
|[07_espessador_barragem.png](07_espessador_barragem.png)|1920 × 1080|12|00:31.97|
|[08_perspectiva_baixa.png](08_perspectiva_baixa.png)|1920 × 1080|12|00:22.79|

Tempo total de renderização de 222.37 s.

## Pontos de revisão

As malhas dos equipamentos e das correias não se cruzam entre si fora das linhas de transferência. Os pares de contato das linhas incluem flanges e parafusos. Há sobreposições que pedem revisão nas bocas das correias, no britador, no pórtico da peneira e na passagem dos tubos pelo aterro da barragem. As rotas de rejeito e de água são pressurizadas. O projeto não dimensiona as bombas nem valida o escoamento dos sólidos nas transições.
