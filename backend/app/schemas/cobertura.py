from datetime import datetime

from pydantic import BaseModel


class IndicadorCoberturaResponse(BaseModel):
    """Quantos itens do catálogo atingiram o mínimo; nunca quantos ficaram abaixo dele."""

    total: int
    com_minimo: int
    percentual: float | None


class CoberturaUnidadeResponse(BaseModel):
    codigo: str
    nome: str
    professores: IndicadorCoberturaResponse
    disciplinas: IndicadorCoberturaResponse


class CoberturaResponse(BaseModel):
    minimo_avaliacoes: int
    atualizado_em: datetime
    professores: IndicadorCoberturaResponse
    disciplinas: IndicadorCoberturaResponse
    unidades: list[CoberturaUnidadeResponse]
