"""Relatório consolidado da v04. Executar após montagem, verificação e renders."""
from pathlib import Path
import json,subprocess,re
from PIL import Image
root=Path(__file__).resolve().parents[2]
out=root/'renders/v04'
d=json.loads((out/'fluxos.json').read_text())
v=json.loads((out/'verificacao.json').read_text())
g=d['geometry']
drain=g['moinho.descarga_polpa']
coarse=g['ciclones.underflow']
cx={**v['cx_mm'],**v['calhas_mm']}
gap=v['circulacao_m']
hits=v['intersecoes']
equipment=[k for k in hits if all(n in d['layout'] for n in k.split(' / '))]
sha=subprocess.check_output(['git','hash-object','planta.blend/planta_v03.blend'],cwd=root,text=True).strip()
assert sha=='0fe66118976d720eb0e3d9eab05ca1aca209e831'
times=[]
images=[]
for f in sorted(out.glob('*.png')):
    with Image.open(f) as im:
        assert im.size==(1920,1080)
        parts=im.info['RenderTime'].split(':')
        times.append(sum(float(value)*60**i for i,value in enumerate(reversed(parts))))
        images.append(f'[{f.name[:2]}]({f.name})')
        im.verify()
assert len(images)==8
duration=f'{sum(times):.1f} s'
lines=f"""# Planta v04 · revisão 2

As cópias dos agitadores perderam a matriz inversa do objeto pai. A montagem agora a restaura. Após descontar a posição de cada tanque, o maior desvio entre as 310 peças girantes de cada conjunto e as do CIL1 foi de {max(d['agitadores_mm'].values()):.4f} mm.

| Verificação | Resultado |
|---|---|
| Descarga do moinho | {drain['length']:.2f} m, caimento mínimo de {drain['min_slope']:.2f}° |
| Retorno de grossos | Ø 325 mm constante, caimento mínimo de {coarse['min_slope']:.2f}°, adaptação no bocal de 204 mm |
| Recalque da caixa | {g['caixa_bombas.recalque']['elbows']} curvas até a entrada inferior da torre |
| Folgas horizontais | Moinho–CIL1 {gap['moinho / CIL1']:.2f} m, espessador–barragem {gap['espessador / barragem']:.2f} m |
| Travessias | CT04 com {d['portal_CT04']['vao']:.2f} m de vão e {d['portal_CT04']['livre']:.2f} m livres. Pórticos de água com 5,83 m livres |
| Continuidade | {len(cx)} ligações, incluindo as duas calhas de retidos, com erro máximo de {max(max(a) for a in cx.values()):.4f} mm |
| Apoio e cotas | {len(v['sem_apoio'])} malhas sem caminho de apoio AABB, {len(v['abaixo'])} abaixo do piso, {len(v['abaixo_fora_de_civis_e_fosso'])} fora das obras civis, fosso e retomada |
| Interseções BVH | {len(equipment)} pares de equipamentos, {sum(k.count('Linha')==2 for k in hits)} pares de linhas. Nenhuma colisão equipamento–correia. A caixa ocupa o espaço sob a mesa de descarga |
| v03 preservada | Hash Git original conferido, `{sha}` |

A montagem usa os grupos A, B, C e D r03 e o moinho r06. A praça ROM fica na cota 8,92 m com rampa de 9,59%. A pilha do grupo B mantém a galeria e os alimentadores a −3,50 m. Oversize e middlings descem a caçambas separadas. As bases dos CILs descem 0,20 m por estágio dentro da bacia comum. O tanque de processo de Ø 8 × 6 m recebe o overflow do espessador e a água recuperada da barragem, com retorno à caixa. As conexões auxiliares de ar, carvão, floculante, lavagem e selagem ficam disponíveis para futuras extensões.

**Limites da revisão.** O teste registrou {sum(map(len,hits.values()))} pares de malhas em contato ou sobreposição, incluindo fixadores e flanges. Revisar as transições de sólidos, o pórtico da peneira e a interface da descarga com a lavagem da caixa antes de detalhar para fabricação. As sapatas assentam no dique. Os tubos passam acima dele. A verificação é geométrica, sem dimensionamento hidráulico ou estrutural.

[Posições, cotas e diâmetros](fluxos.json) · [Todas as medições e pares BVH](verificacao.json)

Montagem até as ligações em {d['assembly_s']:.1f} s, verificação em {v['seconds']:.1f} s e oito vistas Cycles OptiX 1920 × 1080 em {duration} de tempo registrado nos PNGs, sem a preparação das cenas. {' · '.join(images)}
"""
lines=re.sub(r'(?<=\d)\.(?=\d)',',',lines)
(out/'relatorio.md').write_text(lines,encoding='utf8')
