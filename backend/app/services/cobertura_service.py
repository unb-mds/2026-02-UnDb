from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.cobertura import Indicador, calcular_cobertura
from app.repositories import cobertura_repository
from app.schemas.cobertura import (
    CoberturaResponse,
    CoberturaUnidadeResponse,
    IndicadorCoberturaResponse,
)


def _indicador(indicador: Indicador) -> IndicadorCoberturaResponse:
    return IndicadorCoberturaResponse(
        total=indicador.total,
        com_minimo=indicador.com_minimo,
        percentual=None if indicador.percentual is None else float(indicador.percentual),
    )


def obter_painel(db: Session) -> CoberturaResponse:
    painel = calcular_cobertura(
        cobertura_repository.contar_avaliacoes_por_professor(db),
        cobertura_repository.contar_avaliacoes_por_disciplina(db),
    )
    return CoberturaResponse(
        minimo_avaliacoes=painel.minimo_avaliacoes,
        # Instante do cálculo: com o cache curto, os números têm no máximo essa idade.
        atualizado_em=datetime.now(timezone.utc),
        professores=_indicador(painel.professores),
        disciplinas=_indicador(painel.disciplinas),
        unidades=[
            CoberturaUnidadeResponse(
                codigo=unidade.codigo,
                nome=unidade.nome,
                professores=_indicador(unidade.professores),
                disciplinas=_indicador(unidade.disciplinas),
            )
            for unidade in painel.unidades
        ],
    )
