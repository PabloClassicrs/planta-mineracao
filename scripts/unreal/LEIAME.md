# Montar a planta na Unreal 5.9

O script `montar_planta.py` roda em três etapas. Rode sempre na ordem abaixo.

| ETAPA | O que faz |
|---|---|
| `teste` (padrão) | Importa e monta **só a Moega**, para provar que nada derruba o editor |
| `importar` | Importa os FBX que faltam, **um por vez**, salvando cada um; ajusta a colisão |
| `montar` | Apaga a montagem anterior e o moinho manual; cria todos os atores (não importa nada) |

Menus: nome em português, com o nome em inglês entre parênteses.

## Antes, uma vez só

1. Faça backup do projeto (copie a pasta `D:\Projetos\unreal\PlantaUnreal`).
2. **Editar > Plugins** (Edit > Plugins): ligue o **Python Editor Script Plugin** e reinicie.
3. Abra o mapa e confirme que o Play está parado.
4. Abra **Janela > Log de Saída** (Window > Output Log). Na caixa de comando embaixo
   do log, troque `Cmd` para **`Python`**.

## Comandos (cole um por vez na caixa Python e aperte Enter)

Etapa 1, teste (só a Moega):
```python
import runpy; runpy.run_path(r"D:\Projetos\planta-mineracao\scripts\unreal\montar_planta.py", {"ETAPA": "teste"}, "__main__")
```
Confira se a Moega apareceu em **Planta > 01_Britagem > Moega**, no Organizador (Outliner).
Se apareceu, salve tudo com **Arquivo > Salvar Tudo** (File > Save All) e siga.

Etapa 2, importar:
```python
import runpy; runpy.run_path(r"D:\Projetos\planta-mineracao\scripts\unreal\montar_planta.py", {"ETAPA": "importar"}, "__main__")
```

Etapa 3, montar:
```python
import runpy; runpy.run_path(r"D:\Projetos\planta-mineracao\scripts\unreal\montar_planta.py", {"ETAPA": "montar"}, "__main__")
```
Depois disso, **Arquivo > Salvar Tudo** e aperte **Jogar** (Play) para ver o tambor,
o pinhão, os agitadores e os rastelos girando. Com o Play parado nada gira.

Outra forma, sem colar comandos: troque `ETAPA = globals().get("ETAPA", "teste")` no
topo do script pelo nome da etapa e use **Ferramentas > Executar Script Python...**
(Tools > Execute Python Script...).

## Se o editor fechar ou travar

- Abra de novo e rode **a mesma etapa**. Ela continua de onde parou.
- Antes de cada passo o script escreve em `export\unreal\montar_planta.log`, e o
  arquivo é gravado no disco na hora. A última linha diz em qual malha e etapa parou.
  Mande essa linha para mim.
- O progresso fica em `export\unreal\estado_unreal.json`. Um FBX que derrubar o editor
  3 vezes é pulado. Para tentar de novo, apague a entrada dele nesse arquivo.
- Malhas inválidas (sem triângulos, sem LOD ou com caixa vazia) não são tocadas.
  Elas aparecem no log como `INVÁLIDA` e os atores delas são pulados.

## Desfazer

**Editar > Desfazer "Montar planta"** (Ctrl+Z) desfaz os atores. As importações e a
colisão ficam salvas nos assets.

## Opções no topo do script

`USAR_TERRENO` (o terreno da planta, com o fosso da caixa de bombas), `NANITE`,
`CONTENT_ROOT` (`/Game/Planta`), `MAX_TENTATIVAS`.
