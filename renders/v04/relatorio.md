# Planta v04 · revisão 2

As cópias dos agitadores perderam a matriz inversa do objeto pai. A montagem agora a restaura. Após descontar a posição de cada tanque, o maior desvio entre as 310 peças girantes de cada conjunto e as do CIL1 foi de 0,0011 mm.

| Verificação | Resultado |
|---|---|
| Descarga do moinho | 2,94 m, caimento mínimo de 37,75° |
| Retorno de grossos | Ø 325 mm constante, caimento mínimo de 25,30°, adaptação no bocal de 204 mm |
| Recalque da caixa | 3 curvas até a entrada inferior da torre |
| Folgas horizontais | Moinho–CIL1 13,16 m, espessador–barragem 26,87 m |
| Travessias | CT04 com 8,11 m de vão e 5,76 m livres. Pórticos de água com 5,83 m livres |
| Continuidade | 24 ligações, incluindo as duas calhas de retidos, com erro máximo de 0,0305 mm |
| Apoio e cotas | 0 malhas sem caminho de apoio AABB, 6313 abaixo do piso, 0 fora das obras civis, fosso e retomada |
| Interseções BVH | 0 pares de equipamentos, 0 pares de linhas. Nenhuma colisão equipamento–correia. A caixa ocupa o espaço sob a mesa de descarga |
| v03 preservada | Hash Git original conferido, `0fe66118976d720eb0e3d9eab05ca1aca209e831` |

A montagem usa os grupos A, B, C e D r03 e o moinho r06. A praça ROM fica na cota 8,92 m com rampa de 9,59%. A pilha do grupo B mantém a galeria e os alimentadores a −3,50 m. Oversize e middlings descem a caçambas separadas. As bases dos CILs descem 0,20 m por estágio dentro da bacia comum. O tanque de processo de Ø 8 × 6 m recebe o overflow do espessador e a água recuperada da barragem, com retorno à caixa. As conexões auxiliares de ar, carvão, floculante, lavagem e selagem ficam disponíveis para futuras extensões.

**Limites da revisão.** O teste registrou 1361 pares de malhas em contato ou sobreposição, incluindo fixadores e flanges. Revisar as transições de sólidos, o pórtico da peneira e a interface da descarga com a lavagem da caixa antes de detalhar para fabricação. As sapatas assentam no dique. Os tubos passam acima dele. A verificação é geométrica, sem dimensionamento hidráulico ou estrutural.

[Posições, cotas e diâmetros](fluxos.json) · [Todas as medições e pares BVH](verificacao.json)

Montagem até as ligações em 270,6 s, verificação em 14,8 s e oito vistas Cycles OptiX 1920 × 1080 em 198,5 s de tempo registrado nos PNGs, sem a preparação das cenas. [01](01_isometrica_geral.png) · [02](02_topo.png) · [03](03_aerea_britagem.png) · [04](04_aerea_moagem_ciclones.png) · [05](05_close_circuito_moagem.png) · [06](06_cil.png) · [07](07_espessador_barragem.png) · [08](08_perspectiva_baixa.png)
