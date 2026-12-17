# Biblioteca realista · API v1

As assinaturas públicas abaixo estão congeladas. Amplie a biblioteca com novas funções e mantenha os scripts existentes compatíveis. Cada equipamento roda em um processo do Blender 5.3, com as dependências Python distribuídas pelo Blender.

## Primeiro equipamento

Crie um arquivo em `scripts/equipamentos/`. Use `_exemplo.py` como modelo. A importação é passiva. Chame `reset()` uma vez antes de acessar os materiais. Essa função limpa a cena atual em memória.

```python
from pathlib import Path
import sys
sys.dont_write_bytecode = True
here = Path(__file__).resolve()
sys.path.insert(0, str(here.parents[1] / 'lib'))
import realista as R

R.reset()
R.usar('Base')
R.caixa('Sapata', (0, 0, .10), (2, 1.5, .20), R.con)
R.usar('Fixo')
R.cilindro('Tanque', (0, 0, 1.20), .62, 2, R.paint)
R.conexao('entrada', (0, 0, 2.20), R.Z, .18, 'polpa')
R.close('a', (0, 0, 2.20), (.6, -1, .7), 1.8)
teste = R.verificar()
assert not teste['sem_apoio'] and not teste['abaixo']
R.salvar(here.parents[2] / 'equipamentos' / 'tanque_teste.blend')
```

Execute no PowerShell a partir da raiz do projeto. O primeiro comando cria o exemplo. O segundo gera as imagens.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python-exit-code 1 --python scripts/equipamentos/_exemplo.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python-exit-code 1 --python scripts/lib/render_equip.py -- equipamentos/_exemplo.blend renders/_exemplo
```

O exemplo aceita `-- outro_destino.blend`. Para o moinho, substitua o script de geração por `scripts/moinho/moinho.py` e passe `-- equipamentos/moinho.blend renders/r04` ao renderizador. A opção final `--preview` produz prévias de 768 × 432 com 5 amostras. Sem essa opção são 1920 × 1080 e 40 amostras, com Cycles, denoise e seleção de dispositivo na ordem OptiX, CUDA e CPU.

## Convenções da planta

- Metros, Z para cima, origem no centro de referência da base, piso em Z = 0. Fluxo principal em +X. Frente vista de −Y. Vetores e posições usam a ordem (x, y, z), ângulos em radianos. `R.X`, `R.Y` e `R.Z` são vetores unitários.
- Use `Base`, `Fixo`, `Acionamento`, `Girante`, `Guarda` e `Plataforma` conforme necessário. Outras coleções funcionais são permitidas. Conexões ficam em `Conexões`, marcadores em `Referências`. Evite prefixos de versão nos nomes.
- Cada conjunto móvel tem um Empty no eixo de giro. Defina o pivô antes da geometria e gire-o só depois de montar. As coordenadas fornecidas aos helpers são mundiais. Use um pivô raiz por conjunto. `usar()` sem pai encerra a vinculação.
- Salve apenas o equipamento. O renderizador acrescenta céu, luzes, chão e operador de 1,75 m na sessão de render. A montagem final deve deslocar as raízes e preservar a hierarquia de seus filhos.

```python
pivo = R.vazio('Conjunto_Girante', (0, 0, 2.75), 'Girante')
R.usar('Girante', pivo)
R.cilindro('Tambor', (0, 0, 2.75), 1.55, 5, R.paint, eixo=R.X)
R.usar('Fixo')
```

## Cena e interfaces

| Função | Resultado |
|---|---|
| `reset()` | Cena vazia em metros com materiais e destino Fixo. |
| `colecao(nome)` | Obtém ou cria uma coleção sem trocar o destino. |
| `usar(nome, pai=None)` | Seleciona a coleção e o pai das próximas malhas. Retorna a coleção. |
| `vazio(nome, posicao=(0,0,0), colecao_nome=None, tamanho=.25)` | Empty independente. Nome duplicado gera erro. |
| `conexao(nome, posicao, direcao, diametro, tipo='polpa')` | Empty `CX_<nome>` na seção de união. Passe o nome sem prefixo. |
| `close(letra, alvo, direcao, largura, ocultar=())` | Empty `CAM_close_a` ou `CAM_close_b`. Use letra `'a'` ou `'b'`, vetor do alvo para a câmera e largura horizontal em metros no alvo. Exemplo de ocultação por vista `ocultar=['Guarda']`. |
| `salvar(arquivo)` | Cria os diretórios necessários, salva o .blend comprimido e devolve o caminho. |

Cada conexão aponta **para fora do equipamento**, inclusive na entrada. A posição é o centro da face livre do bocal ou da área reservada no chute. Use diâmetro livre em metros, ou equivalente circular da seção de sólidos. As propriedades são `tipo` (uma de `polpa`, `sólidos`, `água`, `ar`), `diametro_m` e `direcao` unitária no referencial inicial do equipamento. Depois de inserir e girar o equipamento na planta, leia `cx.matrix_world.translation` e `(cx.matrix_world.to_3x3() @ R.Z).normalized()` para obter o centro e o vetor mundiais. O eixo Z local do Empty coincide com a normal de saída.

| Moinho r04 | Centro (m) | Normal | Diâmetro (m) | Tipo |
|---|---|---|---|---|
| CX_alimentacao | (−5,205 / 0 / 4,210) | +Z | 0,860 | sólidos |
| CX_underflow | (−4,580 / 0 / 4,210) | +Z | 0,325 | polpa |
| CX_descarga_polpa | (4,742 / 0 / 1,014) | −Z | 0,396 | polpa |
| CX_rejeito | (5,660 / 0 / 2,750) | +X | 0,832 | sólidos |

Os dois primeiros pontos compartilham a moega. A flange de finos está a 1,014 m do piso. Para ligar por gravidade à caixa da v03, cuja borda está a 1,58 m, será preciso rebaixar a caixa ou elevar o moinho na integração. Reserve desnível adicional para a calha.

## Geometria

As funções criam objetos na coleção selecionada. O retorno é um objeto por primitiva ou uma lista de peças por conjunto. As malhas recebem bevel proporcional, normais endurecidas e suavização por ângulo. `rotacao` recebe um `mathutils.Quaternion`. Os eixos aceitam vetores não normalizados. A seção de cilindros e cones é centrada no eixo informado.

```python
caixa(nome, centro, dim, material=None, bevel=.006, rotacao=None)
chapa(nome, centro, largura, comprimento, espessura, material=None, rotacao=None)
cilindro(nome, centro, raio, comprimento, material=None, eixo=Z, faces=64, bevel=.003)
cone(nome, centro, raio_base, raio_topo, altura, material=None, eixo=Z, faces=64, bevel=.004)
tubo(nome, a, b, diametro, material=None, parede=0, faces=32)
perfil(nome, a, b, tipo, largura, altura, espessura, material=None, giro=0)
parafuso(posicao, eixo=Z, diametro=.024, comprimento=.06)
anel_parafusos(centro, eixo, raio, quantidade, diametro=.024, comprimento=.06, fase=0)
flange(nome, centro, eixo, diametro_interno, diametro_externo, espessura,
       material=None, quantidade=0, diametro_parafuso=.024)
grade(centro, comprimento, largura, altura=.038, passo=.04, material=None, giro=0)
guarda_corpo(a, b, altura=1.10, passo=1.3, material=None, rodape=True)
escada(inicio, fim, largura=.95, degraus=None, altura=1.10)
marinheiro(base, altura, largura=.52, passo=.29, gaiola=True)
```

- `dim` é a dimensão total XYZ. A chapa usa largura em X e espessura em Z. No cone, o raio de base fica no extremo negativo do eixo. Aceita ponta com raio zero.
- `tubo` liga os centros das extremidades, usando diâmetro externo. Parede zero produz cilindro cheio. Parede positiva abre a seção. `perfil` extruda I, H, U ou L (também `cantoneira`) entre os pontos, com giro sobre o eixo longitudinal.
- O parafuso nasce sob a cabeça e avança até a face da porca. O anel usa raio da circunferência dos centros e fase em fração do passo angular. A flange devolve o anel metálico e adiciona fixações quando `quantidade` é positiva.
- A grade tem origem na superfície superior e barras portantes em X antes do giro em Z. Passe os pontos do guarda-corpo na altura de circulação, incluindo nas rampas. O rodapé tem 150 mm. Na escada, informe o centro inferior no piso e a borda do patamar de chegada. A altura opcional é do corrimão. A escada marinheiro fica no plano XZ com a gaiola para −Y. São representações para visualização, sem dimensionamento estrutural.
- Para malha própria use `mesh(n, v, f, m, pos=(0,0,0), b=.004, q=None, key=None)` com vértices locais, faces por índices, material, posição, bevel e quaternion. Mantenha `key=None` para malha independente. Primitivas repetidas podem compartilhar dados. Antes de editar vértices individuais faça `o.data = o.data.copy()`.

## Materiais

Use os atributos de `R` após `R.reset()`, ou as mesmas chaves em `R.materiais`. Para abrir uma cena existente chame `R.paleta()` uma vez em vez de limpar a cena.

| Chaves | Aplicações |
|---|---|
| `paint`, `head`, `dark` | Esmalte azul petróleo, fundido azul ardósia, estrutura grafite |
| `bearing`, `gearbox`, `sheet`, `motor` | Mancal grafite, redutor cinza-azulado, chapa basalto, motor verde |
| `yellow`, `railpaint` | Guarda amarela envelhecida e amarelo do guarda-corpo |
| `steel`, `iron`, `zinc` | Aço usinado, aço carbono, galvanizado para grade |
| `con`, `rub`, `pu` | Concreto, borracha, revestimento de poliuretano |
| `slurry`, `ore`, `white` | Água turva, minério, marfim |

O esmalte e o concreto têm poeira fina modulada por Z. O piso de render usa as posições das conexões para localizar a sujeira. Para exceções, `mat(name, color, metal=.4, rough=.44, grain=0)` recebe cor hexadecimal RGB de seis dígitos sem #. Nomes já existentes reutilizam o material anterior.

## Verificação e imagens

- `verificar(pares=(), piso=0., tolerancia=.006)` imprime o relatório e devolve um dicionário de listas `sem_apoio`, `abaixo`, `intersecoes`. Por exemplo, `R.verificar([('Girante','Guarda'), ('Plataforma','Girante')])`. O grafo de contato usa caixas alinhadas aos eixos e a tolerância em metros. Uma caixa pode abranger vazios. Inspecione também as imagens.
- `intersecoes(a,b)` devolve pares de nomes cujas superfícies se cruzam por BVH. `folga(a,b)` devolve distância em metros e imprime os pares próximos. Ambos aceitam nomes ou objetos de coleção, incluindo filhos. Os cálculos avaliam modificadores na pose atual. A distância é amostrada dos vértices às superfícies nos dois sentidos. Pode superestimar folgas entre arestas. Contatos coincidentes podem aparecer como interseções e contenção total pode passar sem cruzar superfícies. Teste separadamente as rotações e os encaixes intencionais.
- O renderizador enquadra por projeção das caixas das malhas visíveis e inclui o operador. Para escolher onde ele fica, use `R.vazio('CAM_escala', (x,y,0), 'Referências')`. Sem marcadores de close, as vistas de detalhe usam duas regiões do maior eixo. Confira o enquadramento com prévias e prefira os marcadores para detalhes específicos.
- Arquivos gerados em ordem são `01_geral.png`, `02_frente.png`, `03_lado.png`, `04_topo.png`, `05_close_a.png` e `06_close_b.png`. A iluminação, a figura e o piso de apresentação ficam apenas no render.
