Você é REVISOR INDEPENDENTE de modelos 3D de uma planta de mineração (projeto D:\Projetos\planta-mineracao, Git; trabalhe nesta pasta). Você SÓ pode escrever arquivos dentro de docs/ (crie a pasta se não existir). Não edite scripts, .blend, renders nem nada fora de docs/. Não rode Blender. Não faça git commit. Não instale programas nem crie contas.

TAREFA: revise o moinho de bolas 3 x 5 m (renders em renders/r04/*.png; histórico em renders/r01..r03; código em scripts/moinho/moinho.py e scripts/lib/realista.py) comparando com FOTOS REAIS de moinhos de bolas industriais (overflow ball mills ~3 m de diâmetro, acionamento por coroa e pinhão, ex.: fabricantes FLSmidth, Metso, CITIC HIC, Outotec, Polysius). Pesquise na web fontes confiáveis (sites de fabricantes, catálogos, artigos técnicos, Wikimedia) e cite os links das fotos/referências usadas.

Escreva docs/REVISAO_GEMINI.md com EXATAMENTE 10 defeitos, ordenados por prioridade (1 = mais grave), cada um com:
- Título curto
- Imagem: qual render (arquivo) e onde na imagem (ex.: "02_frente.png, terço inferior direito")
- O que está errado vs. a realidade (com link de referência)
- Correção concreta e implementável em Blender por script (dimensões/proporções/materiais em números quando possível)
- Gravidade: alta / média / baixa
Foque em: proporções e peças faltando/erradas, peças flutuando ou atravessando, materiais artificiais, detalhes que denunciam modelo "de brinquedo". Seja específico; evite generalidades. Ao final, uma seção curta "O que já está bom".

Entregue com worker_done citando o arquivo criado e as principais fontes.
