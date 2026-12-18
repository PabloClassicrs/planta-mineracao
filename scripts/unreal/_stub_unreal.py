"""Editor vazio para simulação. Não acessa o projeto Unreal."""
from contextlib import nullcontext

ScopedEditorTransaction = nullcontext


def log(texto):
    print("[SIM]", texto)


def inventario():
    log("Registro simulado vazio. Reutilizaria malhas existentes pelo nome.")
    return {}


def limpar():
    log("Apagaria atores PlantaAuto e atores manuais só com SM_Moinho_*")
