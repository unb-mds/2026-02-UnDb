"""Semestre cursado informado na avaliação (RF30): regras puras, sem banco.

O semestre segue o formato `AAAA.N`, com N = 1 ou 2, o mesmo de `turmas.semestre`.
O semestre corrente é contado pelo calendário civil de Brasília: `AAAA.1` de janeiro
a junho e `AAAA.2` de julho a dezembro. O servidor rejeita semestre posterior a ele
(AC30-01).
"""

import re
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from app.domain.avaliacoes import percentual_recomendacao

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


@dataclass(frozen=True)
class ContagemSemestre:
    """Avaliações ativas de um par professor e disciplina com aquele semestre."""

    total: int
    recomendacoes: int


@dataclass(frozen=True)
class PontoSemestre:
    semestre: str
    dados_suficientes: bool
    recomenda: int | None = None
    total_avaliacoes: int | None = None


def recomendacao_por_semestre(
    contagens: dict[str, ContagemSemestre],
    semestres_elegiveis: list[str],
    minimo: int,
) -> list[PontoSemestre]:
    """Evolução da recomendação por semestre (RF30, AC30-05), em ordem cronológica.

    Uma única medida: o percentual inteiro de recomendação do RF13, só com as
    avaliações do semestre. Avaliação sem semestre fica fora (AC30-04). Semestre
    abaixo do mínimo sai sem valor nem contagem, e não é agrupado por ano. Os
    semestres elegíveis entram mesmo sem avaliação, para que a lista não revele em
    quais semestres há avaliações abaixo do mínimo.
    """
    pontos = []
    for semestre in ordenar(set(contagens) | set(semestres_elegiveis)):
        contagem = contagens.get(semestre)
        if contagem is None or contagem.total < minimo:
            pontos.append(PontoSemestre(semestre=semestre, dados_suficientes=False))
            continue
        pontos.append(
            PontoSemestre(
                semestre=semestre,
                dados_suficientes=True,
                recomenda=percentual_recomendacao(contagem.recomendacoes, contagem.total),
                total_avaliacoes=contagem.total,
            )
        )
    return pontos
