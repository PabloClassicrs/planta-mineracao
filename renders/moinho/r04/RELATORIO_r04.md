# Acabamento dos equipamentos · r04

## Materiais e exportação

Os 11 modelos usam o mesmo amarelo de segurança em protetores e guarda-corpos. Para o sRGB #F5B800, a conversão da biblioteca usa potência 2,2. A leitura do Blender deu **(0,915750, 0,487765, 0, 1)** tanto em Base Color quanto em diffuse_color. O metálico é zero e a rugosidade nominal é 0,50, com variação de ±0,05. No modo Sólido, selecione a cor por material para exibir diffuse_color.

O concreto combina juntas de serra a cada 3,4 m nas faces horizontais e painéis de 2,4 × 1,2 m nas verticais, com variação tonal e marcas dos tirantes. As juntas usam albedo e relevo procedural com distância de 10 mm. Isso não altera a malha de colisão. Um bake de albedo de 2048 × 2048 em uma amostra de 6 m confirmou contraste de 48% nas juntas de forma, 67% nos tirantes e 67% no corte de serra, medido no canal vermelho em relação à área vizinha. Para a Unreal, o resultado depende da densidade de texels e do bake desses canais.

## Revisão por equipamento

Cada pasta `renders/<nome>/r04` contém seis vistas de 1920 × 1080, Cycles OptiX com 40 amostras. Todos os equipamentos receberam o acabamento dos materiais. A tabela registra os ajustes específicos e os principais controles.

| Equipamento | Revisão e testes |
|---|---|
| Moinho | Novos guarda-corpos sobre consoles na frente dos dois pedestais e ao longo do acionamento. A canaleta ficou livre. Oito pares de proteções contra girante, guarda, acionamento e lubrificação passaram nos testes de interseção. |
| Moega | Funil, apoios, acionamento e vibrante verificados. A grelha de recebimento permanece desobstruída. |
| Britador | Plataforma e portinhola mantidas. Folga amostrada de 7 mm entre cubo e colar da guarda. |
| Peneira | Patamares laterais, dois lances de escada e bordas existentes preservados. Folga amostrada de 20,6 mm entre dobra e suporte. |
| Correia | Verificados girante contra plataforma e guarda. Preservados os dois lados da passarela, o patamar e o portão. |
| Pilha | Rodapés das defensas ajustados para 150 mm. Folga amostrada de 85,1 mm até o gabarito. |
| Caixa de bombas | Perímetro e portão mantidos. O render usa o corte de estúdio de `caixa_bombas.py` para mostrar as bombas enterradas. |
| Ciclones | Conferidos o patamar, os portões, a plataforma, o girante e a talha. Corredor livre mínimo de 922 mm. |
| Tanque CIL | Portinholas a 0,55 e 1,10 m. Folga amostrada de 165,8 mm entre cesta e transferência. |
| Espessador | Guarda-corpos e portão com travessas a 0,55 e 1,10 m. Banzos superiores levantados 100 mm para acomodar o corrimão. |
| Barragem | Portinhola da passarela ajustada. Rodapé frontal de 150 mm na balsa, com recorte circular no recalque e cabo elevado sobre a chapa. |

## Moinho e corte do CIL

A engrenagem passou em 49 poses sem colisões, com folga mínima amostrada de 0,7238 mm. A distância plataforma–girante tem limite inferior conservador de 140 mm em 360°. As folgas amostradas foram 193,4 mm entre plataforma e guarda e 22,28 mm entre girante e guarda. A escada ficou sem obstáculos nos 2,10 m verificados.

No [corte do CIL](../../tanque_cil/r04/07_corte.png), a metade frontal do costado, a escada e as chicanas dianteiras ficam ocultas e a seção da polpa é translúcida. O arquivo do tanque permanece completo. A vista pode ser reproduzida com `scripts/lib/render_equip.py -- equipamentos/tanque_cil.blend renders/tanque_cil/r04 --corte-cil`.

**Folga vertical da pá inferior ao fundo interno de 702,5 mm**, medida nos vértices avaliados com modificadores. A pá chega a Z = 1,04248 m e o fundo a Z = 0,34000 m. O anel estabilizador fica a 492,5 mm do fundo e a ponta da árvore a 520 mm.

## Alcance das verificações

As 41 conexões CX dos 11 arquivos foram comparadas com as do commit `93535589`. Os nomes, posições, direções, diâmetros e tipos permaneceram iguais. Os arquivos reabertos confirmaram a igualdade entre diffuse_color e a cor de base nominal dos materiais com Principled BSDF.

A verificação de apoio por caixas delimitadoras, com tolerância de 6 mm, encontrou zero objetos sem caminho até o solo e zero objetos abaixo do piso de referência em cada modelo. Os testes BVH dos pares definidos pelos geradores não encontraram interseções. As medições são geométricas e amostradas nas poses indicadas. O ensaio de bake foi realizado no Blender em uma amostra de concreto, sem validação da importação no Unreal.
