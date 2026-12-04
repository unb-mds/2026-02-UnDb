"""Consultas do painel de cobertura (RF32): só contagens, nenhum valor de critério."""

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.domain.cobertura import ItemAvaliado
from app.models.avaliacao import Avaliacao
from app.models.disciplina import Disciplina
from app.models.professor import Professor
from app.models.professor_correspondencia import ProfessorCorrespondencia
from app.models.unidade import Unidade


def _contar(db: Session, entidade, coluna_avaliacao, filtros=()) -> list[ItemAvaliado]:
    consulta = (
        select(entidade.departamento, Unidade.nome, func.count(Avaliacao.id))
        .select_from(entidade)
        .outerjoin(
            Unidade,
            and_(Unidade.codigo == entidade.departamento, Unidade.fonte == "SIGAA"),
        )
        .outerjoin(
            Avaliacao,
            and_(coluna_avaliacao == entidade.id, Avaliacao.excluido_em.is_(None)),
        )
        .where(*filtros)
        .group_by(entidade.id, entidade.departamento, Unidade.nome)
    )
    return [
        ItemAvaliado(unidade_codigo=codigo, unidade_nome=nome, total_avaliacoes=total)
        for codigo, nome, total in db.execute(consulta).all()
    ]


def contar_avaliacoes_por_professor(db: Session) -> list[ItemAvaliado]:
    # Mesmo universo do catálogo: registros reconciliados em outro professor ficam de fora.
    return _contar(
        db,
        Professor,
        Avaliacao.professor_id,
        (~Professor.id.in_(select(ProfessorCorrespondencia.origem_id)),),
    )


def contar_avaliacoes_por_disciplina(db: Session) -> list[ItemAvaliado]:
    return _contar(db, Disciplina, Avaliacao.disciplina_id)
