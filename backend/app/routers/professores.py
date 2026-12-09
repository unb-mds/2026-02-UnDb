from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core import cache_catalogo, cache_publico
from app.core.database import get_db
from pydantic import TypeAdapter
from app.schemas.avaliacao import (
    AvaliacaoAgregadaInsuficienteResponse,
    AvaliacaoAgregadaResponse,
    AvaliacaoAgregadaSuficienteResponse,
    PontoSemestreInsuficienteResponse,
    PontoSemestreSuficienteResponse,
    RecomendacaoPorSemestreResponse,
    SemestresElegiveisResponse,
)
from app.services import avaliacao_service
from app.schemas.institucional import (
    DisciplinaDetalheResponse,
    ProfessorDetalheResponse,
)
from app.schemas.comentario import ComentarioPublicoResponse
from app.services import comentario_service as comentario_svc
from app.services import institucional_service

_LISTA_PROFESSORES = TypeAdapter(list[ProfessorDetalheResponse])
_LISTA_DISCIPLINAS = TypeAdapter(list[DisciplinaDetalheResponse])
_LISTA_COMENTARIOS = TypeAdapter(list[ComentarioPublicoResponse])


router = APIRouter(prefix="/api/professores", tags=["professores"])


@router.get("", response_model=list[ProfessorDetalheResponse])
def listar_professores(
    session: Annotated[Session, Depends(get_db)],
    nome: str | None = None,
) -> list[ProfessorDetalheResponse]:
    return cache_catalogo.obter_ou_carregar(
        ("professores", nome),
        lambda: _LISTA_PROFESSORES.validate_python(
            institucional_service.listar_professores(session, nome)
        ),
    )


@router.get("/{professor_id}", response_model=ProfessorDetalheResponse)
def obter_professor(
    professor_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> ProfessorDetalheResponse:
    try:
        return cache_catalogo.obter_ou_carregar(
            ("professor", professor_id),
            lambda: ProfessorDetalheResponse.model_validate(
                institucional_service.obter_professor(session, professor_id)
            ),
        )
    except institucional_service.RecursoInstitucionalNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro


@router.get(
    "/{professor_id}/disciplinas",
    response_model=list[DisciplinaDetalheResponse],
)
def listar_disciplinas_do_professor(
    professor_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> list[DisciplinaDetalheResponse]:
    try:
        return cache_catalogo.obter_ou_carregar(
            ("disciplinas_do_professor", professor_id),
            lambda: _LISTA_DISCIPLINAS.validate_python(
                institucional_service.listar_disciplinas_do_professor(session, professor_id)
            ),
        )
    except institucional_service.RecursoInstitucionalNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro


@router.get(
    "/{professor_id}/disciplinas/{disciplina_id}",
    response_model=AvaliacaoAgregadaResponse,
)
def consultar_avaliacoes_professor_disciplina(
    professor_id: UUID,
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> AvaliacaoAgregadaResponse:
    try:
        return cache_publico.obter_ou_carregar(
            ("agregado", professor_id, disciplina_id),
            lambda: _agregado_para_resposta(
                avaliacao_service.consultar_agregado(session, professor_id, disciplina_id)
            ),
        )
    except avaliacao_service.RecursoNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro


@router.get(
    "/{professor_id}/disciplinas/{disciplina_id}/semestres",
    response_model=SemestresElegiveisResponse,
)
def listar_semestres_elegiveis(
    professor_id: UUID,
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> SemestresElegiveisResponse:
    """Opções de semestre cursado do formulário de avaliação (RF30, AC30-02)."""
    try:
        return cache_publico.obter_ou_carregar(
            ("semestres_elegiveis", professor_id, disciplina_id),
            lambda: SemestresElegiveisResponse(
                semestres=avaliacao_service.listar_semestres_elegiveis(
                    session, professor_id, disciplina_id
                )
            ),
        )
    except avaliacao_service.RecursoNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro


@router.get(
    "/{professor_id}/disciplinas/{disciplina_id}/recomendacao-por-semestre",
    response_model=RecomendacaoPorSemestreResponse,
)
def consultar_recomendacao_por_semestre(
    professor_id: UUID,
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> RecomendacaoPorSemestreResponse:
    """Evolução do percentual de recomendação por semestre (RF30, AC30-05)."""
    try:
        return cache_publico.obter_ou_carregar(
            ("recomendacao_por_semestre", professor_id, disciplina_id),
            lambda: _evolucao_para_resposta(
                avaliacao_service.consultar_recomendacao_por_semestre(
                    session, professor_id, disciplina_id
                )
            ),
        )
    except avaliacao_service.RecursoNaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro)) from erro


def _evolucao_para_resposta(
    consulta: avaliacao_service.RecomendacaoPorSemestre,
) -> RecomendacaoPorSemestreResponse:
    return RecomendacaoPorSemestreResponse(
        professor_id=consulta.professor_id,
        disciplina_id=consulta.disciplina_id,
        minimo_avaliacoes=consulta.minimo_avaliacoes,
        semestres=[
            PontoSemestreSuficienteResponse(
                semestre=ponto.semestre,
                dados_suficientes=True,
                recomenda=ponto.recomenda,
                total_avaliacoes=ponto.total_avaliacoes,
            )
            if ponto.dados_suficientes
            else PontoSemestreInsuficienteResponse(semestre=ponto.semestre, dados_suficientes=False)
            for ponto in consulta.semestres
        ],
    )


def _agregado_para_resposta(
    consulta: avaliacao_service.ConsultaAgregada,
) -> AvaliacaoAgregadaResponse:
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


@router.get(
    "/{professor_id}/disciplinas/{disciplina_id}/comentarios",
    response_model=list[ComentarioPublicoResponse],
)
def listar_comentarios_publicados(
    professor_id: UUID,
    disciplina_id: UUID,
    session: Annotated[Session, Depends(get_db)],
) -> list[ComentarioPublicoResponse]:
    """Lista comentarios publicados (visitante, sem necessidade de sessao)."""
    try:
        return cache_publico.obter_ou_carregar(
            ("comentarios_publicados", professor_id, disciplina_id),
            lambda: _LISTA_COMENTARIOS.validate_python(
                comentario_svc.listar_publicados(session, professor_id, disciplina_id),
                from_attributes=True,
            ),
        )
    except comentario_svc.RecursoNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(erro),
        ) from erro
