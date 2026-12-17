# Exportação Unreal do moinho (continuação; outro agente começou e parou por cota)

Antes de começar, veja o que já existe em scripts/export/ e export/unreal/moinho/ e continue a partir daí. Rode o Blender com: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python <script>. Não edite scripts/v05/otimizar.py (outro worker cuida dele). Não faça commit; avise ao terminar.

# v05 — Item 3: exportação Unreal, SÓ O MOINHO

Siga docs/UNREAL.md, seção 2 (FBX) e seção 4 (texturas: BC sRGB, N, ORM linear R=AO G=Rough B=Metal).

Regras:
- Trabalhe em cópia: export/unreal/moinho/ e scripts/export/.
- Não altere equipamentos/moinho.blend nem planta_v04.
- Terreno, piso, pessoas, câmeras e luzes ficam FORA do FBX. A base de concreto própria do moinho pode ir num FBX separado (SM_Moinho_Base).

Passos:
1. Abra uma cópia do moinho r04 e aplique otimizar_equipamento() de scripts/v05/otimizar.py.
2. Agrupe por material em poucas malhas estáticas e mantenha o Conjunto_Girante (casco, cabeças, coroa, munhões) separado, com pivô exatamente no eixo de rotação. O pinhão e o eixo do motor também podem girar: deixe-os separados se já forem.
3. Faça UV unwrap (smart project ou lightmap pack, ~4 px de margem) e o bake PBR 2K por grupo: BaseColor, Normal (OpenGL, ou converta para DirectX conforme UNREAL.md; diga qual), ORM empacotada. Grave os PNG em export/unreal/moinho/Textures com nomes T_Moinho_<Parte>_BC/_N/_ORM.
4. Crie materiais simples só com essas texturas e exporte export/unreal/moinho/SM_Moinho.fbx, com:
   - escala 1.0;
   - FBX Units Scale;
   - Apply Transform OFF;
   - só Mesh + Empty;
   - +X para frente / Z para cima, conforme UNREAL.md.
   Verifique que todos os objetos têm escala (1,1,1) e que nenhum tem escala negativa.
5. REIMPORTE o FBX numa cena limpa do Blender e compare com o original:
   - bbox geral e por peça móvel (erro em mm);
   - posição e orientação do pivô do Conjunto_Girante;
   - contagem de objetos, triângulos e materiais;
   - tamanho dos arquivos.
6. Gere renders/export/moinho_comparacao.png: original à esquerda, reimportado à direita, mesma câmera, iluminação neutra simples. Gere também um segundo par em close, e um terceiro com o Conjunto_Girante girado 45° no reimportado, provando o pivô.
7. Escreva export/unreal/moinho/LEIAME.md com:
   - a lista de arquivos;
   - os números de antes e depois (objetos, triângulos, materiais, MB);
   - a comparação.

PARE depois do moinho. Não exporte outros equipamentos.

## Adendo (prioridades do usuário)
- O moinho r04 está commitado (3f1fac5). Use equipamentos/moinho.blend.
- otimizar_equipamento() de scripts/v05/otimizar.py ainda está sendo refinado por outro worker. Não edite esse arquivo. Chame a função a partir do seu script, para que uma nova execução pegue a versão final.
- A otimização não pode remover detalhe visível: silhueta, dentes da coroa, escadas, guarda-corpos, grades, motores, tubulação, cores e parafusos visíveis ficam. Só fica mais leve.
- Na comparação lado a lado, inclua um close a ~3 m da coroa/pinhão. Se der para notar diferença, corrija antes de entregar.
