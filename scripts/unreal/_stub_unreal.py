"""Editor vazio para simulação. Não acessa o projeto Unreal.

O registro de assets simulado fica em REG_FILE (definido por montar_planta.py).
SIM_QUEBRADAS="SM_A,SM_B" simula malhas que importam quebradas.
"""
import json
import os
from contextlib import nullcontext

ScopedEditorTransaction = nullcontext
REG_FILE = None
QUEBRADAS = {n for n in os.environ.get("SIM_QUEBRADAS", "").split(",") if n}


def log(texto):
    print("[SIM]", texto)


def _ler():
    if REG_FILE and os.path.isfile(REG_FILE):
        with open(REG_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def inventario():
    return _ler()


def importar(pasta, nomes):
    reg = _ler()
    for n in nomes:
        reg[n] = [pasta + "/" + n]
    with open(REG_FILE, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=1)


def limpar():
    log("Apagaria atores PlantaAuto e atores manuais só com SM_Moinho_*")
