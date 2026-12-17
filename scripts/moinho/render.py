"""Atalho para o render comum. Aceita -- pasta_saida [--preview]."""
import runpy, sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or args[0]=='--preview':
    args.insert(0,str(root/'renders'/'r04'))
sys.argv=[sys.argv[0],'--',str(root/'equipamentos'/'moinho.blend'),*args]
runpy.run_path(str(root/'scripts'/'lib'/'render_equip.py'),run_name='__main__')
