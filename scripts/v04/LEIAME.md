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
