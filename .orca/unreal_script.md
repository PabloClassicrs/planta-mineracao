# scripts/unreal/montar_planta.py: montagem da planta na Unreal 5.9 (Python do editor)

Proibido:
- NÃO abra nem altere D:\Projetos\PlantaUnreal;
- não rode a Unreal (não há como testar aqui);
- não faça commit.
Escreva só em scripts/unreal/.

Contexto: o usuário importou o moinho (export/unreal/moinho/*.fbx) na UE 5.9 com Interchange, "Do Not Combine", "Bake Meshes" ligado e chão em Z=0, e aprovou. Outro worker está exportando os demais equipamentos e gerando export/unreal/layout.json no formato de .orca/unreal_layout_schema.md (leia). Escreva contra esse formato. Para testar enquanto o arquivo real não sai, crie um layout de exemplo em scripts/unreal/exemplo_layout.json.

O script roda no editor, em Tools > Execute Python Script ou no Output Log em modo Python. Use apenas a API Python oficial da UE 5.x (módulo unreal) e cite no topo do arquivo os links da documentação da Epic usados. Requisitos:

1. CONFIG no topo:
   - caminho do layout.json (padrão: relativo ao próprio script, ../../export/unreal/layout.json, para o usuário rodar direto do repositório);
   - CONTENT_ROOT (/Game/Planta);
   - IMPORTAR (True: importa os FBX que ainda não existem no projeto; False: só monta);
   - SUBSTITUIR_ASSETS (False por padrão);
   - USAR_TERRENO (False).
2. IMPORTAÇÃO dos FBX ausentes via unreal.AssetImportTask (automated, replace conforme config):
   - pipeline Interchange com o equivalente a Do Not Combine / Bake Meshes, como o usuário fez;
   - texturas BC sRGB, N normal map, ORM linear (Masks, sRGB off);
   - material simples por grupo, se o import não criar.
   Antes de importar, procure no Asset Registry malhas com o mesmo nome em qualquer pasta (o moinho já importado pode estar em outra pasta) e reutilize-as.
3. MONTAGEM idempotente:
   - todo ator criado recebe a tag "PlantaAuto" e a pasta do outliner "Planta/<pasta_outliner>/<id>";
   - ao rodar de novo, apague antes todos os atores com essa tag;
   - apague também o moinho colocado à mão: qualquer ator cujas malhas sejam SM_Moinho_* e que não tenha a tag;
   - registre no log o que foi apagado e o que foi criado.
   Use transações do editor (ScopedEditorTransaction) para permitir desfazer.
4. COLISÃO para andar:
   - nas malhas com "colisao": "complexa", defina Collision Complexity = Use Complex Collision As Simple e o perfil BlockAll;
   - "simples": gere uma caixa/convexo simples se não houver;
   - "nenhuma": NoCollision.
   Isso é aplicado nos assets de malha e salvo.
5. ROTAÇÃO no próprio eixo:
   - para cada parte com "movel", crie um componente de cena posicionado no pivo_local, com a malha anexada a ele;
   - se a malha veio com a posição embutida (origem_na_malha auto → detecte pelos bounds: centro perto do pivô = embutida), aplique o deslocamento −pivo;
   - gire com RotatingMovementComponent (RotationRate em graus/s = rpm × 6, no eixo_local, bRotationInLocalSpace) ou equivalente.
   A relação de engrenagens vem de "engrenagens": a velocidade do pinhão é a da coroa × 8, em sentido oposto. Calcule a partir do layout, não fixe no código.
   Caminho recomendado: gerar um Blueprint por tipo (BP_<Tipo>) com SubobjectDataSubsystem e colocar instâncias. Se isso for frágil na API, documente a alternativa usada e o porquê.
6. Validação fora da Unreal:
   - scripts/unreal/validar_layout.py (Python puro) checa o layout.json: ids únicos, FBX existentes, malhas listadas presentes no FBX (leia os nomes no FBX binário ou via Blender), pivôs dentro do bbox, engrenagens coerentes;
   - um "modo simulação" do montar_planta.py com um stub do módulo unreal (scripts/unreal/_stub_unreal.py) que roda em Python normal e imprime o plano (o que apagaria, importaria e criaria), para provar que o script executa sem erro de sintaxe ou lógica;
   - rode os dois contra o exemplo e, quando existir, contra o layout.json real.
7. Escreva scripts/unreal/LEIAME.md com o PASSO A PASSO para o usuário, em linguagem simples:
   - onde clicar para habilitar o Python Editor Script Plugin;
   - como rodar o script;
   - o que esperar no log;
   - como rodar de novo;
   - como desfazer;
   - erros comuns.
