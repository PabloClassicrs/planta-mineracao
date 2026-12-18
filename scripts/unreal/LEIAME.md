# Montar a planta no Unreal Editor

## Antes de começar

1. Salve uma cópia do mapa e faça backup dos assets. A montagem remove os atores com a tag **PlantaAuto** e os atores manuais cujas malhas estáticas são todas **SM_Moinho_***. A colisão é salva até nas malhas reutilizadas de outras pastas.
2. Abra **Edit > Plugins**, procure **Python Editor Script Plugin**, marque a caixa e reinicie o editor. Mantenha o Interchange habilitado.
3. Abra o mapa de destino, pare o Play e carregue os níveis e as células que contêm a planta. O script só encontra os atores carregados.
4. Confira se a exportação terminou. Mantenha `scripts/unreal`, `export/unreal/layout.json` e as pastas dos FBX na estrutura do repositório.

## Executar

Abra **Window > Output Log** (em algumas versões fica em **Developer Tools**). Escolha **Tools > Execute Python Script** e selecione `scripts/unreal/montar_planta.py`.

Também pode selecionar **Python** na caixa de comandos do Output Log e colar esta linha, ajustando a pasta se necessário.

```python
import runpy; runpy.run_path(r"D:\Projetos\planta-mineracao\scripts\unreal\montar_planta.py", run_name="__main__")
```

Aguarde a mensagem **Planta concluída**. O log mostra os arquivos a importar, os caminhos usados, os atores apagados e cada peça criada com posição, rotação, colisão e velocidade. No Outliner, expanda **Planta** e a pasta de cada setor. Clique em **Play** para ver o giro. Confira o chão, as passarelas e a posição do moinho antes de salvar o mapa.

## Repetir e desfazer

Rode o mesmo arquivo novamente para reconstruir a planta. Alterações manuais nos atores gerados serão perdidas. Para desfazer a montagem, pare o Play e use **Edit > Undo Montar planta** ou **Ctrl+Z** no editor de nível. Se houver falha durante a criação, desfaça a transação parcial antes de tentar novamente. Importações, materiais e alterações de colisão já salvos ficam fora dessa transação. Para revertê-los, restaure o backup.

## Opções no início de montar_planta.py

- `LAYOUT` aponta para o JSON real. Os FBX são relativos à pasta dele.
- `CONTENT_ROOT` escolhe o destino no Content Browser. O padrão é `/Game/Planta`.
- `IMPORTAR = True` procura nomes em todo o Asset Registry e importa arquivos com peças ausentes. Com `False`, todas as malhas precisam existir. A colisão ainda será configurada.
- `SUBSTITUIR_ASSETS = False` evita substituir assets durante a importação. Com `True`, reimporta os arquivos na pasta configurada. Em FBX com várias peças, o Interchange processa o arquivo inteiro.
- `USAR_TERRENO = False` deixa o terreno fora da montagem. Troque para `True` se quiser incluí-lo.

## Giro e materiais

Cada peça móvel tem um ator próprio com uma raiz de cena no pivô, uma malha filha e um Rotating Movement Component. Isso permite várias velocidades independentes sem editar e recompilar Blueprints. O movimento funciona no jogo sem executar Python a cada quadro.

O layout usa centímetros e graus no sistema de mão esquerda da Unreal. Em X, Y e Z, o sinal positivo segue respectivamente Roll, Pitch e Yaw do editor. O vetor do eixo e o campo `sentido` definem o sinal. Cada rpm vale 6 graus por segundo. A relação de dentes e `sentido_oposto` prevalecem sobre o rpm declarado da peça movida.

O script preserva materiais importados e preenche slots vazios com materiais por grupo. Procura imagens em **Textures** com nomes **T_Grupo_BC** (sRGB), **T_Grupo_N** (normal) e **T_Grupo_ORM** (Masks linear, oclusão em R, rugosidade em G e metal em B).

## Se algo der errado

- **Malha ausente ou ambígua** — confira o nome exato, inclusive o prefixo SM_. Se houver duplicatas, mantenha uma única referência ou coloque a correta no destino configurado. Na importação manual, use **Do Not Combine** e **Bake Meshes**.
- **FileNotFoundError** — espere a exportação terminar e confira o caminho mostrado. A montagem exige os arquivos das peças que faltam.
- **A peça gira fora do lugar** — em `origem_na_malha`, use `zero` para posição já embutida pelo Bake Meshes ou `pivo` para geometria centrada na origem da peça. Em `auto`, o script compara a distância do centro da caixa até o pivô e até zero.
- **Falha ao salvar** — verifique permissões e bloqueios no controle de versão.
- **AttributeError ou erro de Interchange** — copie a primeira mensagem e a linha indicada no Output Log. A integração com o editor 5.9 ainda precisa de teste dentro da Unreal.

## Conferir sem abrir a Unreal

No PowerShell, na raiz do repositório, use Python 3.10 ou mais recente. Não é necessário instalar pacotes.

```powershell
python scripts/unreal/validar_layout.py scripts/unreal/exemplo_layout.json
python scripts/unreal/montar_planta.py scripts/unreal/exemplo_layout.json
python scripts/unreal/validar_layout.py
python scripts/unreal/montar_planta.py
```

O exemplo usa os dois FBX reais do moinho. O validador lê FBX binários do exportador Blender, com transformações locais XYZ, e verifica nomes, caixas, pivôs, IDs e engrenagens. **AVISO** indica arquivo pendente e limita a verificação às malhas disponíveis. Repita após o fim da exportação.

A simulação usa um registro vazio e imprime **[SIM]**. Ela verifica o plano e as velocidades, sem modificar arquivos do projeto Unreal. Não testa a API do editor, os materiais renderizados, o movimento em Play ou a colisão em jogo.
