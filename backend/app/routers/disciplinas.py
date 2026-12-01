from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core import cache_catalogo, cache_publico
from app.core.database import get_db
from pydantic import TypeAdapter
from app.schemas.avaliacao import (
    AvaliacaoAgregadaInsuficienteResponse,
    AvaliacaoAgregadaResponse,
    AvaliacaoAgregadaSuficienteResponse,
    ComparacaoProfessoresResponse,
)
from app.services import avaliacao_service
from app.schemas.institucional import (
    DisciplinaDetalheResponse,
    DisciplinaDestaqueResponse,
    TurmaInstitucionalResponse,
)
from app.services import institucional_service

_LISTA_DISCIPLINAS = TypeAdapter(list[DisciplinaDetalheResponse])
_LISTA_TURMAS = TypeAdapter(list[TurmaInstitucionalResponse])


router = APIRouter(prefix="/api/disciplinas", tags=["disciplinas"])


@router.get("/destaques", response_model=list[DisciplinaDestaqueResponse])
def listar_destaques(session: Annotated[Session, Depends(get_db)]):
    return institucional_service.listar_destaques(session)


@router.get("/{disciplina_id}/professores", response_model=ComparacaoProfessoresResponse)
def comparar_professores_da_disciplina(
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
    ordenar_por: Annotated[Literal["recomendacao"], Query(...)],
) -> ComparacaoProfessoresResponse:
    try:
        return cache_publico.obter_ou_carregar(
            ("comparacao", disciplina_id, ordenar_por),
            lambda: _comparacao_para_resposta(
                avaliacao_service.comparar_professores(
                    session,
                    disciplina_id,
                    ordenar_por=ordenar_por,
                )
            ),
        )
    except avaliacao_service.RecursoNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro


def _comparacao_para_resposta(comparacao) -> ComparacaoProfessoresResponse:
    return ComparacaoProfessoresResponse(
        disciplina=comparacao.disciplina,
        professores=[_para_resposta(resultado) for resultado in comparacao.professores],
    )


def _para_resposta(consulta: avaliacao_service.ConsultaAgregada) -> AvaliacaoAgregadaResponse:
    if consulta.criterios is None:
        return AvaliacaoAgregadaInsuficienteResponse(
            professor_id=consulta.professor_id,
            disciplina_id=consulta.disciplina_id,
            professor=consulta.professor,
            disciplina=consulta.disciplina,
            total_avaliacoes=consulta.total_avaliacoes,
            dados_suficientes=False,
        )

    return AvaliacaoAgregadaSuficienteResponse(
        professor_id=consulta.professor_id,
        disciplina_id=consulta.disciplina_id,
        professor=consulta.professor,
        disciplina=consulta.disciplina,
        total_avaliacoes=consulta.total_avaliacoes,
        dados_suficientes=True,
        didatica=consulta.criterios.didatica,
        dificuldade=consulta.criterios.dificuldade,
        chamada=consulta.criterios.chamada,
        disponibiliza_material=consulta.criterios.disponibiliza_material,
        qualidade_material=consulta.criterios.qualidade_material,
        recomenda=consulta.criterios.recomenda,
    )


@router.get("", response_model=list[DisciplinaDetalheResponse])
def listar_disciplinas(
    session: Annotated[Session, Depends(get_db)],
    codigo: str | None = None,
    nome: str | None = None,
    termo: str | None = None,
) -> list[DisciplinaDetalheResponse]:
    return cache_catalogo.obter_ou_carregar(
        ("disciplinas", codigo, nome, termo),
        lambda: _LISTA_DISCIPLINAS.validate_python(
            institucional_service.listar_disciplinas(session, codigo, nome, termo)
        ),
    )


@router.get("/{disciplina_id}", response_model=DisciplinaDetalheResponse)
def obter_disciplina(
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> DisciplinaDetalheResponse:
    try:
        return cache_catalogo.obter_ou_carregar(
            ("disciplina", disciplina_id),
            lambda: DisciplinaDetalheResponse.model_validate(
                institucional_service.obter_disciplina(session, disciplina_id)
            ),
        )
    except institucional_service.RecursoInstitucionalNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro


@router.get(
    "/{disciplina_id}/turmas",
    response_model=list[TurmaInstitucionalResponse],
)
def listar_turmas_da_disciplina(
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> list[TurmaInstitucionalResponse]:
    try:
        return cache_catalogo.obter_ou_carregar(
            ("turmas", disciplina_id),
            lambda: _LISTA_TURMAS.validate_python(
                institucional_service.listar_turmas_da_disciplina(session, disciplina_id)
            ),
        )
    except institucional_service.RecursoInstitucionalNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro
