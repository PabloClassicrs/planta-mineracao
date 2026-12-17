"""Reconstrói a montagem a partir de equipamentos/, sem executar as saídas da v04."""
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent.parent/'v04'
def fonte(nome):
    src=(base/nome).read_text(encoding='utf-8-sig')
    if nome=='montar.py':
        assert src.count("R.salvar(")==1
        src=src.split("R.salvar(")[0].replace("'renders/v04'","'renders/v05'")
    if nome=='views.py':
        src=src.split("exec((here/'render4.py')")[0]
    assert 'renders/v04' not in src and '.save_as_mainfile(' not in src and 'R.salvar(' not in src
    return src
def montar():
    ctx={'__file__':str(base/'montar.py'),'__name__':'montagem_v05'}
    # Carrega os módulos de montagem em memória, mantendo aqui o único destino de gravação.
    for nome in ('montar.py','site4.py','fluxo.py','ajustes.py','refino.py','infra.py','views.py'):
        ctx['_'+nome[:-3]]=fonte(nome)
    for k,s in list(ctx.items()):
        if k.startswith('__'):continue
        for n in ('site4','fluxo','ajustes','refino','infra','views'):
            s=s.replace("exec((here/'"+n+".py').read_text('utf-8-sig'))","exec(_"+n+")")
        assert 'exec((here/' not in s
        ctx[k]=s
    exec(ctx['_montar'],ctx)
    bpy.context.preferences.filepaths.save_version=0
    ctx['R'].salvar(Path(__file__).resolve().parents[2]/'planta.blend/planta_v05.blend')
if __name__=='__main__':montar()
