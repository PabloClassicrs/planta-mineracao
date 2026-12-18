"""Atualiza LEIAME após a verificação no Blender. Usa só a biblioteca padrão."""
from pathlib import Path
from collections import Counter
import json
import struct

out=Path(__file__).resolve().parents[2]/'export/unreal'
eq=json.loads((out/'layout.json').read_text())['equipamentos']
ver=json.loads((out/'verificacao.json').read_text())
counts=Counter(e['tipo'] for e in eq)
rows=[]
files=[]
tot=[0]*5
world=0
for tipo,n in counts.items():
    e=next(item for item in eq if item['tipo']==tipo)
    fbxs=[out/p for p in e['fbx']]
    pngs=sorted((out/tipo/'Textures').glob('*.png'))
    mats={m for p in e['partes'] for m in ver[p['mesh']]['fbx']['materiais']}
    expected={'T_'+m[2:]+'_'+c+'.png' for m in mats for c in ('BC','N','ORM')}
    assert expected=={p.name for p in pngs},(tipo,expected.symmetric_difference(p.name for p in pngs))
    size=2048 if tipo in ('moinho','britador','peneira','ciclones','caixa_bombas','tanque_cil','espessador') else 1024
    for p in pngs:
        with p.open('rb') as f:
            assert struct.unpack('>II',f.read(24)[16:])==(size,size),p
    tri=sum(ver[p['mesh']]['fbx']['tri'] for p in e['partes'])
    world+=tri*n
    fbx=sum(p.stat().st_size for p in fbxs)/1e6
    tex=sum(p.stat().st_size for p in pngs)/1e6
    vram=len(pngs)*size**2*4/3/1e6
    rows.append(f'| {tipo} | {n} | {tri:,} | {fbx:.2f} | {tex:.2f} | {len(mats)} × {size} | {vram:.2f} |')
    tot=[x+y for x,y in zip(tot,[tri,fbx,tex,len(pngs),vram])]
    files.append(f"- **{tipo}/** "+', '.join(p.name for p in fbxs)+'. Texturas em Textures/ com prefixos '+', '.join('T_'+m[2:] for m in sorted(mats))+'.')
tri,fbx,tex,png,vram=tot
assert vram<1500
def maxerr(k):
    return max(r[k] for r in ver.values())
for name,r in ver.items():
    for k in ('tri','materiais'):
        assert r['fonte'][k]==r['fbx'][k],(name,k)
    assert max(r[k] for k in ('pivo_mm','layout_mm','bbox_mm'))<.1
texto=f"""# Planta de mineração para Unreal

O layout reúne {len(eq)} entradas em {len(counts)} tipos, com {len(ver)} malhas distintas e {world:,} triângulos após instanciar os seis tanques. Os totais de disco e de VRAM contam cada arquivo uma vez, inclusive o moinho aprovado.

| Tipo | Instâncias | Triângulos por unidade | FBX MB | PNG MB | Grupos × resolução | VRAM MB |
|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""
| **Total único** | {len(eq)} | {tri:,} | {fbx:.2f} | {tex:.2f} | {png} PNG | **{vram:.2f}** |

MB decimais. Estimativa das texturas residentes com BC7 para cor e ORM e BC5 para normal, 1 byte por pixel e fator 4/3 para mipmaps. Exclui geometria, buffers e custos do motor. O moinho mantém os 12 grupos aprovados.

## Importação e arquivos

Interchange com Do Not Combine e Bake Meshes ligado. FBX Mesh + Empty, FBX Units Scale, frente −Y, topo Z, Apply Transform desligado. Recalcule as tangentes na importação para malhas com polígonos de mais de quatro lados. Cada prefixo abaixo tem três arquivos, com sufixos _BC.png (sRGB), _N.png (normal tangente OpenGL, inverter verde na Unreal) e _ORM.png (linear, R oclusão, G rugosidade, B metalicidade).

"""+'\n'.join(files)+"""

## Colisão complexa

"""+'\n'.join('- '+x for x in sorted({p['mesh'] for e in eq for p in e['partes'] if p['colisao']=='complexa'}))+"""

A cena otimizada agrupa peças por material. Os pisos incluem lotes de galvanizado e concreto inteiros, inclusive suportes solidários. A rampa, os pórticos e o acesso de fuga exclusivo do CIL6 ficam em Civil. O terreno opcional preserva os fossos. Tubulações ficam sem colisão. As demais malhas usam colisão simples.

## Movimento

Pivôs em centímetros locais da Unreal. X, −Y, Z do Blender multiplicados por 100. Sentido positivo pela regra da mão esquerda da Unreal em torno do eixo indicado. A coroa Z192 e o pinhão Z24 giram em sentidos opostos, com relação 8 para 1. Sem relação confirmada do redutor, o eixo motor segue o pinhão a 144 rpm. Tambores com raio de contato de 209 mm para velocidade de 2 m/s. Roletes estáticos.

| Instância | Malha | Pivô local | Eixo | rpm | Sentido |
|---|---|---|---|---:|---:|
"""
for e in eq:
    for p in e['partes']:
        if m:=p.get('movel'):
            texto+=f"| {e['id']} | {p['mesh']} | {m['pivo_local']} | {m['eixo_local']} | {m['rpm']} | {m['sentido']:+d} |\n"
texto+=f"""
## Verificação

Reimportação no Blender dos {sum(len(next(e for e in eq if e['tipo']==k)['fbx']) for k in counts)} FBX. Todas as contagens de triângulos e listas de materiais conferem com as malhas preparadas para exportação. Maiores desvios por coordenada de caixa envolvente e pivô de {maxerr('bbox_mm'):.6f} mm e {maxerr('pivo_mm'):.6f} mm. Maior distância entre pivô e layout de {maxerr('layout_mm'):.6f} mm. Consulte verificacao.json e os SM_*.json das pastas para medições em metros e erros em milímetros.

A cena de prova está em renders/export/planta_fbx.blend. Em renders/export/planta_comparacao.png a planta original aparece à esquerda e a montagem FBX à direita, com câmera e material neutro iguais para conferir posições. As figuras de escala foram omitidas e o FBX inclui os interiores dos CIL ocultos na fonte. A prova não valida o resultado na Unreal.

Para reproduzir, execute no Blender em segundo plano scripts/export/exportar_equipamento.py, depois scripts/export/verificar_equipamento.py primeiro com -- --fonte e depois sem argumentos. Por fim execute scripts/export/relatorio_equipamento.py com Python. O exportador ignora o moinho e aceita nomes de pastas após -- para lotes parciais.
"""
(out/'LEIAME.md').write_text(texto,encoding='utf8')
print(tot,world)
