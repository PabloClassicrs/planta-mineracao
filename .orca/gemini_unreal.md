Você é o redator técnico do projeto D:\Projetos\planta-mineracao (planta de mineração modelada no Blender 5.3 por script). Você SÓ pode escrever dentro de docs/. Não rode Blender, não instale programas, não crie contas, NÃO abra a Unreal Engine, não faça git commit.

TAREFA: escreva docs/UNREAL.md — passo a passo, em português, para o usuário importar a planta na Unreal Engine 5 (versão atual estável) a partir dos FBX que serão gerados em export/unreal/ (um FBX por equipamento, materiais PBR já "bakeados" em texturas 2K/1K: BaseColor, Normal, ORM ou Roughness/Metallic/AO separados; peças móveis como objetos separados com pivô no eixo de rotação; unidades em metros, Z para cima no Blender).

Use SOMENTE a documentação oficial da Epic (dev.epicgames.com/documentation) e cite os links em cada seção. Cubra:
1. Requisitos e criação do projeto (template recomendado, ray tracing/Lumen, configurações para RTX 5060 8 GB).
2. Configurações de exportação FBX no Blender compatíveis (escala 1.0 / Apply Unit, eixos Forward/Up, Smoothing Face, Tangent Space, sem leaf bones, Apply Transform, "Mesh" e "Empty") — explique o porquê de cada uma.
3. Importação na Unreal: FBX Import Options (Static Mesh, Combine Meshes on/off, normais/tangentes, Import Materials/Textures, Transform), Interchange vs. importador clássico, organização de pastas no Content Browser.
4. Texturas: sRGB on/off por tipo, compressão (Default, Normalmap, Masks), canal ORM, criação de Material Master + Material Instances.
5. Montagem da planta: posicionar equipamentos (coordenadas do Blender → Unreal: cm, eixo Y invertido), Datasmith como alternativa (e se vale a pena), Nanite para malhas densas, colisão.
6. Iluminação realista: Sky Atmosphere + Directional Light (sol) + Sky Light + Volumetric Clouds + Exponential Height Fog, Lumen, Post Process (exposição), HDRI Backdrop opcional.
7. Peças móveis (moinho girando, agitadores, raspadores do espessador, correias): Rotating Movement component e/ou Blueprint simples; texturas de correia em movimento (panner no material).
8. Terreno: Landscape ou malha do terreno exportada; materiais de cascalho/terra (Quixel/Fab, licenças).
9. Câmera/navegação e render: Movie Render Queue para imagens/vídeo; tour em primeira pessoa.
10. Checklist de problemas comuns (escala errada, normais invertidas, pivô deslocado, texturas lavadas por sRGB errado, lightmap UVs se não usar Lumen).

Seja prático e objetivo, com listas numeradas e valores concretos. Entregue com worker_done citando o arquivo.
