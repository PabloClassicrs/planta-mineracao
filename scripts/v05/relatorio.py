"""Python com NumPy e Pillow. Compõe os pares sem redimensionar os detalhes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
root=Path(__file__).resolve().parents[2]
out=root/'renders/v05'
tmp=root/'.orca/tmp'
def data(n):return json.loads((out/(n+'.json')).read_text(encoding='utf8'))
# antes = cópia exata da tag v04; montada = remontagem com os equipamentos r04, sem otimizar; depois = v05 final.
a,m,b,p=map(data,('antes','montada','depois','pivos'))
cols=(a,m,b)
def num(v):return f'{v:,}'.replace(',','.') if isinstance(v,int) else f'{v:.3f}'.replace('.',',')
def table(rows):
    return ('| Indicador | v04 em cópia | v05 montada (r04, sem otimizar) | v05 otimizada |\n|---|---:|---:|---:|\n'
        +''.join(f'| {name} | '+' | '.join(num(x) for x in xs)+' |\n' for name,*xs in rows))
def row(n,key):return (n,*(c[key] for c in cols))
def keyed(n,k,i):return (n,*(c[k].get(i,0) for c in cols))
rows=[('Objetos totais',*(sum(c['objects'].values()) for c in cols)),row('Visíveis','visible')]
rows.extend(keyed(n,'objects',n) for n in sorted(set(a['objects'])|set(b['objects'])))
rows.extend([row('Malhas únicas','meshes'),row('Usuários de malha','users'),row('Objetos com malha compartilhada','linked'),row('Triângulos avaliados','triangles'),('Modificadores',*(sum(c['modifiers'].values()) for c in cols))])
rows.extend(keyed(n,'modifiers',n) for n in ('BEVEL','ARRAY','BOOLEAN','SUBSURF','SOLIDIFY'))
rows.extend([row('Materiais','materials'),row('Materiais usados','used_materials'),('Arquivo em MB',*(c['size']/1e6 for c in cols)),row('Abertura em segundos','open')])
assert m['markers'].keys()==b['markers'].keys() and m['parents'].keys()==b['parents'].keys()
def delta(prefix):
    diffs=[np.abs(np.subtract(v,b['markers'][k])) for k,v in m['markers'].items() if k.startswith(prefix)]
    return len(diffs),max(d.max() for d in diffs)
def bbox(i,names):
    return max(np.abs(np.subtract(p['before'][k][i],p['after'][k][i])).max()*1000 for k in names)
cx,dc=delta('CX_');cam,dm=delta('CAM_')
assert dc<1e-6 and dm<1e-6
cx4=sum(k.startswith('CX_') for k in a['markers'])
r=f"""# Planta v05 · desempenho

A primeira coluna é a cópia exata da tag v04 (blob Git `d8ea383672bed91cc12874052174d5abb290919a`), equipamentos r03. A segunda é a planta_v05 remontada com os equipamentos r04 (commit 3f1fac5) pela montagem da v04, antes de otimizar. A terceira é a planta_v05 final, depois de `otimizar.py`. Cada medição usou Blender 5.3 em processo separado, abrindo o arquivo sem a interface. O tempo é de uma execução e depende do cache e da carga da máquina. O modo background não tem viewport, então não foi possível medir o redraw do modo Sólido. A contagem de visíveis inclui Empties, câmeras e luz. A contagem total inclui o interior dos tanques, que fica desligado.

{table(rows)}
O arquivo fica maior em disco porque a geometria dos modificadores passa a ser gravada. Em relação à montagem r04 sem otimizar, os objetos visíveis caem {100*(1-b['visible']/m['visible']):.1f}% e os triângulos {100*(1-b['triangles']/m['triangles']):.1f}%. Os triângulos somam, para cada face, o número de cantos menos dois, em cada instância avaliada.

## Quinze equipamentos com mais triângulos (montagem r04)

{table([keyed(n,'equipment',n) for n in sorted(m['equipment'],key=m['equipment'].get,reverse=True)[:15]])}
## Geometria e organização

O processamento identificou {num(p['geometries'])} geometrias de origem por hash. Os lotes estáticos usam equipamento e material. Cada grupo rígido conserva o Empty pai, com materiais por face. As malhas finais com mesma topologia e materiais passam por comparação das coordenadas locais com tolerância de 0,035 mm. Houve {p['reused']} reutilizações (linked duplicates). Todas as {num(p['sources'])} peças de origem entraram nos lotes. Os microchanfros de até 3 mm foram simplificados apenas nas fixações fora do moinho, dos ciclones e dos CIL. Nos três equipamentos de prova, os modificadores foram incorporados integralmente após revisão dos brilhos nas fixações a 3 m.

A Outliner tem uma coleção por equipamento, as quatro correias, Tubulacoes e Civil. O piso marrom liso (#6B5A45, rugosidade 0,9, diffuse_color igual) preserva os recortes dos fossos. CIL_Interior reúne os eixos internos, impelidores, chicanas e cestas de peneiramento. Está excluída da camada e oculta no render. Para inspecionar, habilite as duas opções. Os acionamentos, as tampas e as pontes ficam à vista.

## Verificações

Os {cx} CX e os {cam} CAM conservam as matrizes mundiais entre a montagem r04 e a v05 otimizada (a v04 tinha {cx4} CX). A diferença máxima dos CX foi de {dc*1000:.6f} mm. Os {len(m['parents'])} pais com geometria permanecem independentes. A prova gira efetivamente {len(p['before'])} Empties em 30° no eixo local, mede os extremos mundiais dos vértices antes e depois do giro, na montagem e na versão otimizada, e restaura a posição. A ponte do espessador é fixa e fica separada do eixo dos raspadores.

| Conjunto | Eixo | Quantidade | Δ máximo em repouso (mm) | Δ máximo a 30° (mm) |
|---|---|---:|---:|---:|
"""
for title,keys in [('Moinho',['Conjunto_Girante']),('Agitadores',['CIL_Agitador']),('Rastelos',['Eixo dos raspadores']),('Britador',['Árvore e volantes','Polia motora']),('Tambores',['Cabeça','Cauda']),('Roletes',['Roletes'])]:
    group=[k for k in p['before'] if any(t in k for t in keys)]
    r+=f"| {title} | {p['before'][group[0]][0]} | {len(group)} | {bbox(1,group):.4f} | {bbox(2,group):.4f} |\n"
r+="""
## Provas visuais

Cada par usa a mesma câmera, luz solar e céu, com o equipamento isolado e o interior do CIL ligado. Cada fonte é um render Cycles OptiX de 1920 × 1080. O painel de 1920 × 1080 junta os dois recortes centrais de 960 × 1080, sem reamostragem. A diferença média absoluta dos canais RGB é medida antes das legendas. O ruído de amostragem e as coordenadas locais das texturas procedurais podem mudar entre lotes.

Os pares `comparacao_<equip>_<dist>.png` são a prova pedida (v04 à esquerda, v05 à direita). Neles aparecem também as mudanças intencionais dos equipamentos r04: amarelo RAL saturado, concreto com juntas e guarda-corpos. Para isolar a otimização, os pares `comparacao_<equip>_<dist>_r04.png` mostram a mesma montagem r04 sem otimizar à esquerda e otimizada à direita.

| Vista | Distância | v04 × v05: erro médio RGB em 255 | r04 sem otimizar × v05: erro médio RGB em 255 |
|---|---:|---:|---:|
"""
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23)
def pair(name,left,label,suffix):
    img=Image.new('RGB',(1920,1080))
    imgs=[]
    for j,ver in enumerate([left,'05']):
        im=Image.open(tmp/f'{ver}_{name}.png').convert('RGB')
        assert im.size==(1920,1080)
        im=im.crop((480,0,1440,1080))
        imgs.append(np.asarray(im,dtype=float))
        img.paste(im,(960*j,0))
    mae=np.abs(imgs[0]-imgs[1]).mean()
    print(name,suffix,mae)
    draw=ImageDraw.Draw(img)
    for x,txt in [(0,label),(960,'v05 otimizada')]:
        w=draw.textlength(txt+'   /   00 m',font=font)
        draw.rectangle((x+16,16,x+42+w,55),fill='#152432')
        draw.text((x+29,22),f'{txt}   /   {dist_m} m',font=font,fill='white')
    path=f'comparacao_{name}{suffix}.png'
    img.save(out/path)
    return path,mae
for eq in ('moinho','ciclones','cil'):
    for dist,dist_m in [('media',15),('perto',3)]:
        name=f'{eq}_{dist}'
        p4,e4=pair(name,'04','v04','')
        pr,er=pair(name,'base','r04 sem otimizar','_r04')
        assert er<15,name
        r+=f'| {eq} | {dist_m} m | [{e4:.2f}]({p4}) | [{er:.2f}]({pr}) |\n'
r+="""
As vistas [01](01_isometrica_geral.png) e [06](06_cil.png) mostram a planta com o piso simplificado e o interior desligado. A mudança do piso é intencional.

## Regeneração

Execute na raiz do repositório, com `blender` = `"C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python-exit-code 1`. `montar.py` usa os equipamentos de `equipamentos/` e a montagem da v04 em memória, gravando só na v05.

```powershell
blender --python scripts/v05/montar.py
blender --python scripts/v05/medir.py -- montada
Copy-Item planta.blend/planta_v05.blend .orca/tmp/v05base.blend
blender --python scripts/v05/otimizar.py
blender --python scripts/v05/medir.py -- depois
blender --python scripts/v05/render.py
blender --python scripts/v05/comparar.py -- 04
blender --python scripts/v05/comparar.py -- base
blender --python scripts/v05/comparar.py -- 05
python scripts/v05/relatorio.py
```

`antes.json` é a medição da cópia da tag v04 e não precisa ser refeita. A cópia em `.orca/tmp/v05base.blend` só serve para a prova `_r04`.

Para o exportador, importe `otimizar_equipamento(raiz)` de `scripts/v05/otimizar.py` numa cena de trabalho. A função aceita uma coleção, o nome de uma coleção ou um objeto pai. Ela substitui em memória as malhas procedurais da hierarquia e devolve estatísticas. Não salva arquivos nem reorganiza a cena.
"""
(out/'desempenho.md').write_text(r,encoding='utf8')
