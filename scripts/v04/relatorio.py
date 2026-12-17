"""python scripts/v04/relatorio.py após montar com -- verificar."""
from pathlib import Path
import json
out=Path(__file__).resolve().parents[2]/'renders/v04'
d=json.loads((out/'fluxos.json').read_text())
v=json.loads((out/'verificacao.json').read_text())
links=v['cx_mm']
allhits=v['intersecoes']
lines=['# Implantação v04','','Coordenadas em metros. Eixo X no sentido da britagem. Referência Z = 0 no terreno.','','|Equipamento|X|Y|Z|','|---|---:|---:|---:|']
for k,xyz in sorted(d['layout'].items(),key=lambda pair:pair[1][0]):
    lines.append('|'+k+'|'+'|'.join(f'{t:.3f}' for t in xyz)+'|')
lines+=['','## Correias','',', '.join(f'{k} {t:.2f}°' for k,t in d['angles'].items()),'','## Ligações','','Os erros são as distâncias dos centros das faces terminais ao CX em coordenadas mundiais.','','|Linha|Origem|Destino|Z inicial|Z final|Ø inicial|Ø final|Erro início mm|Erro fim mm|','|---|---|---|---:|---:|---:|---:|---:|---:|']
for i,(a,b,p,q,u,w,_) in enumerate(d['links'],1):
    x,y=links[a+' / '+b]
    lines.append(f'|{i:02}|{a}|{b}|{p:.4f}|{q:.4f}|{u:.4f}|{w:.4f}|{x:.4f}|{y:.4f}|')
lines+=['','## Verificação geométrica','',f"Montagem até as ligações em {d['assembly_s']:.1f} s. Verificação em {v['seconds']:.1f} s.",'',f"Com tolerância de 6 mm, {len(v['sem_apoio'])} malhas sem caminho AABB até o piso. Há {len(v['abaixo'])} malhas abaixo da cota zero, das quais {len(v['abaixo_fora_de_civis_e_fosso'])} fora das obras civis, pátio e caixa de bombas.",'',f"BVH encontrou {sum(map(len,allhits.values()))} pares de malhas em contato ou interseção. Inclui as conexões e seus fixadores. O arquivo verificacao.json lista todos os pares.",'','|Grupos|Pares|','|---|---:|']
for k,hits in allhits.items():lines.append(f'|{k}|{len(hits)}|')
lines+=['','O teste de apoio usa caixas envolventes. A continuidade dos eixos não garante vedação, desempenho hidráulico ou acesso de manutenção. O modelo é conceitual.']
if 'circulacao_m' in v:
    gaps=v['circulacao_m']
    key=min(gaps,key=gaps.get)
    lines+=['','## Circulação','',f'Menor separação horizontal entre envelopes de equipamentos de {gaps[key]:.3f} m no par {key}. A medição exclui tubulações, transportadores e obras civis.']
(out/'relatorio.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
try:
    from PIL import Image
except ImportError:
    Image=None
if Image and len(list(out.glob('*.png')))==8:
    lines+=['','## Renders','','Tempos informados pelo Blender nos PNGs.','','|Arquivo|Resolução|Amostras|Tempo|','|---|---:|---:|---:|']
    total=0
    for f in sorted(out.glob('*.png')):
        with Image.open(f) as im:
            duration=im.info['RenderTime']
            mins,secs=duration.split(':')
            total+=float(mins)*60+float(secs)
            lines.append(f"|[{f.name}]({f.name})|{im.width} × {im.height}|{im.info.get('cycles.ViewLayer.samples')}|{duration}|")
            im.verify()
    lines+=['',f'Tempo total de renderização de {total:.2f} s.']
lines+=['','## Pontos de revisão','','As malhas dos equipamentos e das correias não se cruzam entre si fora das linhas de transferência. Os pares de contato das linhas incluem flanges e parafusos. Há sobreposições que pedem revisão nas bocas das correias, no britador, no pórtico da peneira e na passagem dos tubos pelo aterro da barragem. As rotas de rejeito e de água são pressurizadas. O projeto não dimensiona as bombas nem valida o escoamento dos sólidos nas transições.']
(out/'relatorio.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
