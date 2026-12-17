REGRAS COMUNS — FASE 1 (equipamentos realistas da planta). Projeto D:\Projetos\planta-mineracao (Git; trabalhe nesta pasta, sem worktree). Outros workers Codex trabalham em paralelo em OUTROS equipamentos: edite SOMENTE os seus arquivos listados. Não faça git commit (o coordenador Claude revisa e commita). Não toque em nada v01/v02/v03, nem em scripts/lib/ (só leitura; se faltar algo na lib, crie um helper local no seu script e reporte), nem em scripts/moinho/.

Referência de qualidade: o moinho aprovado (equipamentos/moinho.blend, renders/r04/ ou r03/). Mesmo nível: peças reais com parafusos, flanges, bevel, materiais PBR da lib, nada flutuando/atravessando, figura humana de escala.

Como trabalhar:
- Leia scripts/lib/LEIAME.md e use scripts/lib/realista.py.
- Um script por equipamento: scripts/equipamentos/<nome>.py → salva equipamentos/<nome>.blend.
- Renders: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python scripts/lib/render_equip.py -- equipamentos/<nome>.blend renders/<nome>/r01   (rodadas seguintes: r02, r03...). Defina CAM_close_a/b mostrando os detalhes mais importantes.
- GPU (RTX 5060, 8 GB) é compartilhada com outros workers: se o OptiX falhar por memória, espere ~1 min e tente de novo antes de cair para CPU.
- Origem no centro da base, Z=0 no piso acabado, fluxo principal no +X. Crie Empties CX_ em TODAS as entradas/saídas de material (a planta v04 vai ligar tubos e correias nelas). Peças móveis (rotores, volantes, agitadores, raspadores, polias) sob um Empty próprio, separadas do fixo.
- Dimensões: mantenha o envelope aproximado do blockout v02 (scripts/v02/montar.py) para caber no layout, salvo onde indicado; se a proporção real exigir mudar, mude e reporte o novo envelope.
- Pode baixar modelo pronto SÓ de fonte confiável e licença aberta (CC0/CC-BY: Poly Haven, ambientCG, Kenney, Smithsonian etc.), sem login; registre em modelos/CREDITOS.md (apenas acrescente linhas). Preferência: modelagem procedural própria.
- Rode a verificação da lib e só entregue sem falhas.

Entrega por worker_done (um único worker_done quando TODOS os seus equipamentos estiverem com r01 pronto): por equipamento — arquivos, envelope (X×Y×Z m), lista de CX_ com posição/diâmetro, tempo de render, saída da verificação, limitações.
