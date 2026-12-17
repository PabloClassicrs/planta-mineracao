Você é REVISOR INDEPENDENTE de modelos 3D de uma planta de mineração (projeto D:\Projetos\planta-mineracao; trabalhe nesta pasta). Você SÓ pode escrever dentro de docs/. Não edite scripts, .blend, renders nem nada fora de docs/. Não rode Blender. Não faça git commit. Não instale programas nem crie contas. Exemplo do formato esperado: docs/REVISAO_GEMINI.md (revisão do moinho).

GRUPO A REVISAR: {GRUPO}
Equipamentos e renders: {ITENS}
Código: scripts/equipamentos/<nome>.py e scripts/lib/realista.py.

Compare com FOTOS REAIS desses equipamentos industriais de mineração (fabricantes como Metso, FLSmidth, Sandvik, Weir/Warman/Cavex, Multotec, Superior, Continental etc.; Wikimedia Commons), cite os links. Escreva {ARQUIVO} com EXATAMENTE 10 defeitos (somando os equipamentos do grupo), ordenados por prioridade, cada um com: título, imagem (arquivo e região), o que está errado vs. realidade (com link), correção concreta implementável por script Blender (números), gravidade alta/média/baixa. Foque em proporção, peças faltando/erradas, flutuando/atravessando, materiais artificiais, segurança (proteções, guarda-corpos). Não repita itens que são de materiais da lib já tratados na revisão do moinho (Metallic das tintas, rugosidade, amarelo segurança) — esses já estão sendo corrigidos globalmente. Final: seção curta "O que já está bom". Entregue com worker_done citando o arquivo.
