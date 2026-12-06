"""Semestre cursado informado na avaliação (RF30): regras puras, sem banco.

O semestre segue o formato `AAAA.N`, com N = 1 ou 2, o mesmo de `turmas.semestre`.
O semestre corrente é contado pelo calendário civil de Brasília: `AAAA.1` de janeiro
a junho e `AAAA.2` de julho a dezembro. O servidor rejeita semestre posterior a ele
(AC30-01).
"""

import re
from datetime import datetime
from zoneinfo import ZoneInfo

FORMATO_SEMESTRE = r"^[0-9]{4}\.[12]$"
_FORMATO = re.compile(FORMATO_SEMESTRE)
_FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


def formato_valido(semestre: str) -> bool:
    return _FORMATO.fullmatch(semestre) is not None


def _chave(semestre: str) -> tuple[int, int]:
    ano, periodo = semestre.split(".")
    return int(ano), int(periodo)


def semestre_corrente(instante: datetime) -> str:
    local = instante.astimezone(_FUSO_BRASILIA)
    return f"{local.year}.{1 if local.month <= 6 else 2}"


def posterior_ao_corrente(semestre: str, instante: datetime) -> bool:
    return _chave(semestre) > _chave(semestre_corrente(instante))


def ordenar(semestres: set[str] | list[str], *, decrescente: bool = False) -> list[str]:
    return sorted(semestres, key=_chave, reverse=decrescente)


def elegiveis(semestres_das_turmas: set[str], instante: datetime) -> list[str]:
    """Semestres oferecidos no formulário (AC30-02), do mais recente ao mais antigo.

    Valem os semestres em que há turma do professor na disciplina, no formato do
    RF30 e até o corrente. Sem nenhum, a avaliação segue sem semestre.
    """
    validos = {
        semestre
        for semestre in semestres_das_turmas
        if formato_valido(semestre) and not posterior_ao_corrente(semestre, instante)
    }
    return ordenar(validos, decrescente=True)
