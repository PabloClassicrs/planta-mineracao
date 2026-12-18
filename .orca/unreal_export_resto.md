# Exportar os demais equipamentos para a Unreal (padrão do moinho aprovado)

O usuário APROVOU na Unreal 5.9 o moinho exportado por scripts/export/exportar_moinho.py (Interchange, Do Not Combine, Bake Meshes ligado, chão em Z=0): cores, encaixe e proporção certos. Use esse script como padrão:
- bake PBR BC/N/ORM;
- FBX com Mesh + Empty, FBX Units Scale, axis_forward −Y / up Z, Apply Transform OFF;
- materiais simples só com as texturas;
- pivôs das peças móveis;
- reimportação e comparação.

Proibido:
- NÃO abra nem altere D:\Projetos\PlantaUnreal;
- NÃO re-exporte nem altere export/unreal/moinho/ (aprovado);
- não altere equipamentos/*.blend nem planta.blend/PLANTA_FUNCIONAL.blend: trabalhe em cópias em memória;
- não faça commit.

Trabalho:
1. Generalize o exportador em scripts/export/exportar_equipamento.py (o exportar_moinho.py fica intocado) e exporte para export/unreal/<tipo>/:
   - moega, britador, peneira, correias CT01..CT04 (cada uma é geometria própria);
   - pilha, caixa_bombas, ciclones;
   - tanque_cil (UM asset, instanciado 6 vezes pelo layout);
   - espessador, tanque de água de processo, barragem;
   - tubulações/linhas da planta (SM_Tubulacoes, pode ser dividido por área);
   - obras civis (SM_Civil: bases, pedestais, bacia de contenção, muro de arrimo, rampa, fossos, canaletas, pórticos);
   - SM_Terreno opcional (plano marrom liso COM os recortes dos fossos), em export/unreal/terreno/.
   Fonte: a geometria e as posições da planta.blend/PLANTA_FUNCIONAL.blend (otimizada, com as coleções por equipamento). Em cada equipamento, use a origem local do equipamento (como no moinho); as posições vão para o layout.json.
2. Separe, por equipamento, as malhas onde se anda: SM_<Tipo>_Pisos (pisos, grades, passarelas, escadas, plataformas, lajes).
3. Peças móveis em malhas próprias, com pivô no eixo:
   - agitador de cada CIL (eixo + impelidores + acoplamento girante);
   - eixo/rastelos do espessador;
   - tambores de acionamento das correias, se for barato.
   Roletes ficam estáticos.
4. Texturas: 2K para britador, peneira, ciclones, caixa_bombas, tanque_cil e espessador; 1K para o resto.
   - No máximo ~6 grupos de material por equipamento.
   - Estime a VRAM total (BC7/BC5 com mips) e mantenha abaixo de ~1,5 GB para a planta inteira, contando o moinho.
5. Gere export/unreal/layout.json EXATAMENTE no formato de .orca/unreal_layout_schema.md:
   - todos os equipamentos, incluindo o Moinho com os nomes de malha já existentes em export/unreal/moinho/*.fbx (leia os FBX ou o exportar_moinho.py);
   - colisão por malha;
   - peças móveis com pivo_local/eixo_local/rpm;
   - a entrada de engrenagens Coroa Z192 / Pinhão Z24.
   RPM sugeridos:
   - tambor 18 rpm (75% da crítica para Ø ~3 m);
   - pinhão 144 rpm, oposto;
   - SM_Moinho_EixoMotor: rpm do pinhão × relação do redutor, se conhecida (se não, igual ao pinhão e documente);
   - agitadores CIL 30 rpm;
   - rastelos do espessador 0,2 rpm;
   - tambores de correia coerentes com 2 m/s.
   Confirme no moinho.blend a posição do eixo do tambor e do eixo do pinhão para o layout.
6. Verificação (sem Unreal):
   - reimporte cada FBX no Blender e compare bbox, triângulos, materiais e pivôs com a fonte (erro em mm);
   - monte uma cena de prova só com os FBX reimportados nas posições do layout.json, convertidas de volta para Blender;
   - renderize a vista geral ao lado da PLANTA_FUNCIONAL em renders/export/planta_comparacao.png (mesma câmera);
   - o render precisa bater, nada pode ficar fora do lugar.
7. Relatório em export/unreal/LEIAME.md, com:
   - a lista de arquivos por equipamento;
   - triângulos;
   - MB de FBX e texturas;
   - VRAM estimada;
   - as malhas com colisão complexa;
   - as peças móveis com pivô, eixo e rpm.
Avise quando o layout.json estiver pronto (mensagem intermediária), porque outro worker escreve o script da Unreal com base nele.
