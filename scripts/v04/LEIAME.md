# Planta v04

Execute na raiz do projeto, com o Blender 5.3 no PATH ou com o caminho completo do executável.

```powershell
blender -b --factory-startup --python-exit-code 1 -P scripts/v04/montar.py -- verificar render
python scripts/v04/relatorio.py
```

Sem os argumentos após `--`, o script monta e salva a cena e a tabela de CX. A opção `verificar` registra as verificações em JSON. A opção `render` produz oito PNGs em Cycles. Para refazer somente algumas vistas da cena salva, use os números de dois dígitos.

```powershell
blender -b planta.blend/planta_v04.blend --python-exit-code 1 -P scripts/v04/render4.py -- 01 08
```

A geometria é importada das bibliotecas locais com link=False. O tanque é importado uma vez e as cópias compartilham malhas. As coleções são montadas fora da cena e ligadas no fim para evitar que as coleções homônimas das correias se misturem às dos equipamentos. As coordenadas em metros são definidas em montar.py. A torre de ciclones fica lateral ao moinho. O circuito de água segue a borda sul do terreno.

A verificação aplica os testes da biblioteca realista. Para evitar comparações quadráticas de todas as peças, a busca de vizinhos em verificar usa uma grade espacial em memória, preservando a tolerância AABB. Para cada par de grupos com envelopes sobrepostos, intersecoes recebe as malhas candidatas após filtro de envelopes. As peças de um mesmo ativo, os pedestais e as vias não entram nos pares BVH. O teste de apoio e piso inclui todas as malhas. Os contatos em juntas, parafusos e bocas aparecem nos resultados brutos. O ensaio de continuidade compara os centros extremos axiais da geometria das linhas com os marcadores em coordenadas mundiais.

## Revisão 2

A montagem aprovada usa os grupos A, B, C e D r03 e o moinho r06. A geração parte da cena vazia. O relatório lê os metadados com Pillow e confirma o hash Git da v03. Antes de reconstruir, aguarde o término de qualquer revisão de equipamentos em paralelo.

- `montar.py` importa coleções e preserva a matriz inversa ao substituir o pai das peças girantes.
- `fluxo.py` liga os CX e cria a CT04 com referência no piso da galeria.
- `site4.py`, `infra.py`, `refino.py` e `ajustes.py` criam terreno, acessos, suportes, utilidades e as duas caçambas.
- `check.py` mede os 22 trajetos e as duas calhas. `fluxos.json` guarda os CX em metros e as cotas de implantação. A folga horizontal entre o moinho e a caixa é zero por projeto, pois a caixa fica sob a mesa de descarga.
- `render4.py` começa pela vista 06. Durante o render, exclui objetos além da margem de 16 m do campo de visão e simplifica chanfros menores que 0,28 pixel. A geometria original fica preservada no arquivo salvo.

Para repetir as medições sobre o arquivo já salvo, execute `blender -b --factory-startup planta.blend/planta_v04.blend --python-exit-code 1 -P scripts/v04/verificar_cena.py` e depois `python scripts/v04/relatorio.py`. Essa verificação atualiza somente as tabelas.
