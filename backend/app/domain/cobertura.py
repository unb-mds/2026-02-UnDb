"""Painel público de cobertura (RF32): regra pura, sem banco.

Cobertura é o percentual de professores, e de disciplinas, com pelo menos
`MIN_COBERTURA_N` avaliações (requisitos, seção 10). O painel mostra só
agregados: nenhum valor de critério, nenhuma ordenação por cobertura e nenhuma
contagem de quem está abaixo do mínimo (AC32-01, AC32-02 e AC32-05). As
unidades saem em ordem alfabética.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain.texto import normalizar_busca

# Decisão da #309. É outra constante que `MIN_AVALIACOES_EXIBICAO`, embora tenha o
# mesmo valor: a cobertura é uma métrica, o mínimo de exibição é regra de privacidade.
MIN_COBERTURA_N = 3


@dataclass(frozen=True)
class ItemAvaliado:
    """Um professor ou uma disciplina do catálogo, com o total de avaliações ativas."""

    unidade_codigo: str
    unidade_nome: str | None
    total_avaliacoes: int


@dataclass(frozen=True)
class Indicador:
    total: int
    com_minimo: int
    percentual: Decimal | None


@dataclass(frozen=True)
class CoberturaUnidade:
    codigo: str
    nome: str
    professores: Indicador
    disciplinas: Indicador


@dataclass(frozen=True)
class PainelCobertura:
    minimo_avaliacoes: int
    professores: Indicador
    disciplinas: Indicador
    unidades: list[CoberturaUnidade]


def _indicador(itens: list[ItemAvaliado], minimo: int) -> Indicador:
    total = len(itens)
    com_minimo = sum(1 for item in itens if item.total_avaliacoes >= minimo)
    if total == 0:
        return Indicador(total=0, com_minimo=0, percentual=None)
    percentual = (Decimal(com_minimo * 100) / total).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return Indicador(total=total, com_minimo=com_minimo, percentual=percentual)


def calcular_cobertura(
    professores: list[ItemAvaliado],
    disciplinas: list[ItemAvaliado],
    minimo: int = MIN_COBERTURA_N,
) -> PainelCobertura:
    nomes: dict[str, str] = {}
    por_unidade: dict[str, tuple[list[ItemAvaliado], list[ItemAvaliado]]] = {}
    for indice, itens in enumerate((professores, disciplinas)):
        for item in itens:
            if item.unidade_nome and item.unidade_codigo not in nomes:
                nomes[item.unidade_codigo] = item.unidade_nome
            por_unidade.setdefault(item.unidade_codigo, ([], []))[indice].append(item)

    unidades = [
        CoberturaUnidade(
            codigo=codigo,
            nome=nomes.get(codigo, codigo),
            professores=_indicador(do_professor, minimo),
            disciplinas=_indicador(da_disciplina, minimo),
        )
        for codigo, (do_professor, da_disciplina) in por_unidade.items()
    ]
    # Ordem alfabética, sem acento nem caixa influenciando; nunca por cobertura.
    unidades.sort(key=lambda unidade: (normalizar_busca(unidade.nome), unidade.codigo))

    return PainelCobertura(
        minimo_avaliacoes=minimo,
        professores=_indicador(professores, minimo),
        disciplinas=_indicador(disciplinas, minimo),
        unidades=unidades,
    )
