"""Executar no Blender em background. Usa a própria cena v02, sem alterar o original."""
import bpy, math
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
project=here.parents[1]
source=project/'planta.blend'/'planta_v02.blend'
if Path(bpy.data.filepath).resolve()!=source:
    bpy.ops.wm.open_mainfile(filepath=str(source))
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
root=bpy.data.collections['Planta v02']
root.name='Planta v03'
for collection in root.children:
    collection.name=collection.name.replace('| v02','| v03')

# No arquivo novo apenas, substituir a bateria e os dois trechos antigos.
old=bpy.data.collections['06 Hidrociclones | v03']
for ob in list(old.objects):
    bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.collections.remove(old)
pipes=bpy.data.collections['Tubulações | v03']
obsolete=[o for o in pipes.objects if o.location.x<=-8]
assert len(obsolete)==2
for ob in obsolete: bpy.data.objects.remove(ob,do_unlink=True)

def run(name):
    f=here/(name+'.py')
    exec(compile(f.read_text(encoding='utf-8-sig'),str(f),'exec'),globals())

run('base')
aco,claro,azul,verde,ouro,piso,preto=[bpy.data.materials[k] for k in
    ['Aço','Metal claro','Azul industrial','Verde CIL','Segurança','Concreto','Borracha']]
uf=mat('UF | retorno de grossos',.92,.235,.042)
of=mat('OF | finos ao CIL',.012,.62,.79)
feed=mat('RC | recalque de polpa',.96,.68,.035)
polpa=mat('Polpa mineral',.28,.137,.05)
run('circuito')
run('verificar')
run('render')
print(bpy.ops.wm.save_as_mainfile(filepath=str(project/'planta.blend'/'planta_v03.blend')))
