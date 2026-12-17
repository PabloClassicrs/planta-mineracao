"""Exemplo independente. Aceita -- destino.blend para testes em pasta temporária."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve()
sys.path.insert(0,str(here.parents[1]/'lib'))
import realista as R

R.reset()
R.usar('Base')
R.caixa('Sapata',(0,0,.08),(2,2,.16),R.con,.02)
for x in (-.65,.65):
    for y in (-.65,.65):
        R.perfil('Coluna',(x,y,.16),(x,y,1.46),'H',.14,.15,.012)
    R.perfil('Travessa',(x,-.77,1.53),(x,.77,1.53),'U',.14,.14,.012)
R.usar('Fixo')
R.cone('Fundo cônico',(0,0,1.23),.118,.72,.74,R.head)
R.cilindro('Caixa cilíndrica',(0,0,2.05),.72,.9)
R.cilindro('Tampa',(0,0,2.525),.76,.05,R.sheet)
R.tubo('Descarga',(0,0,.86),(0,0,.62),.236,parede=.012)
R.flange('Flange',(0,0,.598),R.Z,.212,.36,.044,quantidade=8)
R.conexao('descarga',(0,0,.576),-R.Z,.212)
R.conexao('entrada',(0,0,2.55),R.Z,.32,'sólidos')
R.close('a',(0,0,.69),(.25,-1,.20),1.45)
R.close('b',(.65,-.65,1.5),(.52,-1,.29),1.25)
teste=R.verificar()
assert not teste['sem_apoio'] and not teste['abaixo']
saida=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else here.parents[2]/'equipamentos'/'_exemplo.blend'
R.salvar(saida)
